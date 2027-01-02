#!/usr/bin/env python3
"""Finish an update: back up the old version, number the new one, fill the record sheet, upload, build the file to send.
   python3 tools/release.py diff NEW                      what really changed against GitHub (read it before filling the record)
   python3 tools/release.py publish NEW OUT_FOLDER --added "..." --changed "..." --removed "..." --why "..."
NEW = an edited copy of the skill folder (named vidai-unlock-skill) or the edited script file (vidai-unlock-script-writer.md).
Write "Nothing" where nothing was added, changed or removed. Numbers go 1.1, 1.2 ... 1.9, 2, 2.1. An old backup or row is never overwritten."""
import argparse, csv, difflib, io, os, shutil, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import github_repo as gh
FIELDS = ['Version', 'Date', 'Added', 'Changed', 'Removed', 'Why', 'Files changed', 'Backup file']
SCRIPT = 'vidai-unlock-script-writer.md'


def next_version(v):
    big, _, small = v.partition('.'); n = int(small or 0) + 1
    return str(int(big) + 1) if n > 9 else f'{big}.{n}'


def files(root):
    return {os.path.relpath(os.path.join(d, f), root) for d, _, fs in os.walk(root) if '__pycache__' not in d.split(os.sep) for f in fs if not f.endswith('.pyc') and not os.path.relpath(os.path.join(d, f), root).startswith((gh.PRIVATE, gh.BUNDLE))}      # the private face pictures never go to GitHub or into the backups there


def rd(*p): return open(os.path.join(*p), 'rb').read()


def pack(root, out, how=zipfile.ZIP_DEFLATED, private=False):
    with zipfile.ZipFile(out, 'w', how) as z:
        small = [f for f in sorted(files(root)) if private and f.startswith(os.path.join('engine', 'saved') + os.sep)]      # Claude saves a skill with at most 200 files: the saved drawings go in as one zip, `get` opens it again
        for f in sorted(files(root) - set(small)): z.write(os.path.join(root, f), os.path.join(gh.SKILL, f))
        if small:
            b = io.BytesIO()
            with zipfile.ZipFile(b, 'w', how) as q: [q.write(os.path.join(root, f), os.path.basename(f)) for f in small]
            z.writestr(os.path.join(gh.SKILL, gh.BUNDLE), b.getvalue())
        if private:                                                          # only the file for him holds the face pictures
            d = os.path.join(root, gh.PRIVATE)
            for f in sorted(os.listdir(d)) if os.path.isdir(d) else []: z.write(os.path.join(d, f), os.path.join(gh.SKILL, gh.PRIVATE, f))
    return out


def show(a, b, name):
    try: x, y = a.decode('utf-8').splitlines(), b.decode('utf-8').splitlines()
    except UnicodeDecodeError: return
    print(f'\n--- {name}'); print('\n'.join(l for l in difflib.unified_diff(x, y, lineterm='', n=0) if not l.startswith(('---', '+++', '@@'))))


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ('diff', 'publish'): raise SystemExit(__doc__)
    new = os.path.abspath(sys.argv[2]); script = os.path.isfile(new)
    if not script and not os.path.exists(os.path.join(new, 'SKILL.md')): raise SystemExit(new + ' is not the skill folder or the script file')
    repo = gh.pull(); kind = 'script-writer' if script else 'video-skill'; cur = os.path.join(repo, 'skills', kind if script else gh.SKILL)
    if script:
        added, removed = [], []; changed = [SCRIPT] if rd(cur, SCRIPT) != rd(new) else []
    else:
        for f in files(os.path.join(cur, 'engine', 'saved')):               # items saved during videos are never lost by an update
            t = os.path.join(new, 'engine', 'saved', f)
            if not os.path.exists(t): os.makedirs(os.path.dirname(t), exist_ok=True); shutil.copy(os.path.join(cur, 'engine', 'saved', f), t)
        a, b = files(cur), files(new); added, removed = sorted(b - a), sorted(a - b); changed = sorted(f for f in a & b if f != 'VERSION' and rd(cur, f) != rd(new, f))
    if sys.argv[1] == 'diff':
        for t, l in (('NEW FILE', added), ('CHANGED', changed), ('REMOVED FILE', removed)):
            for f in l: print(f'{t}: {f}')
        for f in changed: show(rd(cur, f), rd(new) if script else rd(new, f), f)
        return
    p = argparse.ArgumentParser(); p.add_argument('out')
    for k in ('added', 'changed', 'removed', 'why'): p.add_argument('--' + k, required=True)
    a = p.parse_args(sys.argv[3:])
    if not all(getattr(a, k).strip() for k in ('added', 'changed', 'removed', 'why')): raise SystemExit('fill every column; write "Nothing" where it is nothing')
    if not (added or changed or removed): raise SystemExit('nothing changed: no new version')
    if gh.git('status', '--porcelain').stdout.strip(): raise SystemExit('the GitHub copy has changes that are not uploaded: look at them first')
    start = gh.git('rev-parse', 'HEAD').stdout.strip(); box = os.path.join(repo, 'old-versions', kind); sheet = os.path.join(box, 'version-records.csv')
    rows = list(csv.DictReader(open(sheet, encoding='utf-8', newline=''))); old = gh.version_of(cur); num = next_version(old); ext = '.md' if script else '.skill'
    if rows[-1]['Version'] != old: raise SystemExit(f'the sheet ends at {rows[-1]["Version"]} but GitHub has {old}: check before going on')
    back = os.path.join(box, f'{kind}-{old}{ext}')
    if os.path.exists(back): raise SystemExit(back + ' is already there: never overwrite a backup')
    if script: shutil.copy(os.path.join(cur, SCRIPT), back)
    else:
        pack(cur, back, zipfile.ZIP_STORED)                                  # stored, not squeezed: git then keeps only the differences
        with zipfile.ZipFile(back) as z:
            if z.testzip() or len(z.namelist()) != len(files(cur)): raise SystemExit('the backup is not good, nothing was replaced')
        open(os.path.join(new, 'VERSION'), 'w').write(num + '\n'); shutil.rmtree(cur); shutil.copytree(new, cur, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', 'heads'))
    if script: shutil.copy(new, os.path.join(cur, SCRIPT)); open(os.path.join(cur, 'VERSION'), 'w').write(num + '\n')
    note = '; '.join(f'{t}: {", ".join(l)}' for t, l in (('new', added), ('changed', changed), ('removed', removed)) if l)
    with open(sheet, 'a', encoding='utf-8', newline='') as f:
        csv.DictWriter(f, FIELDS, lineterminator='\n').writerow(dict(zip(FIELDS, (num, gh.today(), a.added, a.changed, a.removed, a.why, note, f'{kind}-{num}{ext} (made at the next update)'))))
    try: gh.push(['skills', 'old-versions'], f'{kind} {num}')
    except (SystemExit, RuntimeError) as e: gh.git('reset', '-q', '--hard', start); raise SystemExit(f'NOT PUBLISHED, nothing was lost. {e}')
    os.makedirs(a.out, exist_ok=True); out = os.path.join(a.out, SCRIPT if script else gh.SKILL + '.skill')
    if script: shutil.copy(new, out) if os.path.abspath(out) != new else None
    else: gh.heads(os.path.join(new, 'engine')); pack(new, out, private=True)
    if not script:
        n = len(zipfile.ZipFile(out).namelist()); print(f'{n} files in the skill file (limit 200)' + (': TOO MANY, put more small files together before sending' if n > 200 else ''))
    print(f'backup: {os.path.basename(back)} | new version: {num} | uploaded to GitHub\nsend this file: {out}')


if __name__ == '__main__': main()
