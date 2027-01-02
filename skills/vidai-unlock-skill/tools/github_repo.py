#!/usr/bin/env python3
"""The GitHub repo with a full copy of this skill, its old versions, the script file, the idea list and every new item made for a video.
   python3 tools/github_repo.py get WORK_FOLDER             copy the engine into the work folder, add the items saved on GitHub, compare the skill versions, show the mistakes list
   python3 tools/github_repo.py save WORK_FOLDER "note"     upload new or fixed items from WORK_FOLDER/engine/saved/
   python3 tools/github_repo.py heads WORK_FOLDER           bring the private face pictures of the leaders into WORK_FOLDER/engine/heads
   python3 tools/github_repo.py mistake "what went wrong" "what to check next time"
Reading needs no login. Saving: call the add_repo tool (owner disnw2aa, repo vq-mira-7284, access push) first."""
import csv, datetime, glob, json, os, re, shutil, subprocess, sys
OWNER, REPO = 'disnw2aa', 'vq-mira-7284'
URL = os.environ.get('GITHUB_REPO_URL') or f'https://github.com/{OWNER}/{REPO}'      # the variable is only for tests
SKILL = 'vidai-unlock-skill'
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
REF = '+refs/heads/main:refs/remotes/origin/main'
BUNDLE = os.path.join('engine', 'saved_items.json')      # in the skill file he saves, all saved drawings are in this one file (limit of 200 files, no zip inside)
PRIVATE = os.path.join('engine', 'heads')      # face pictures made from his sheets: only in the skill file he saves, NEVER on GitHub (the repo is public)
KINDS = ('person', 'place', 'icon', 'flag', 'symbol', 'dress')


def folder():
    if os.environ.get('ASSETS_DIR'): return os.path.abspath(os.environ['ASSETS_DIR'])
    return os.path.join('/home/claude' if os.path.isdir('/home/claude') else os.path.expanduser('~'), REPO)


def git(*a, ok=False, cwd=None):
    r = subprocess.run(['git', *a], cwd=cwd or folder(), capture_output=True, text=True)
    if r.returncode and not ok: raise RuntimeError(f'git {a[0]}: ' + r.stderr.strip()[-400:])
    return r


def heads(engine, *more):
    """bring the private face pictures into engine/heads from this skill, the saved skill in Claude or a folder given by hand"""
    t = os.path.join(engine, 'heads'); n = 0
    for d in [*more, os.path.join(ROOT, PRIVATE), *sorted(glob.glob(os.path.expanduser(f'~/.claude/skills/synced/*/{SKILL}/{PRIVATE}')))]:
        for f in sorted(glob.glob(os.path.join(d, '*.png'))):
            q = os.path.join(t, os.path.basename(f))
            if not os.path.exists(q): os.makedirs(t, exist_ok=True); shutil.copy(f, q); n += 1
    have = sorted({os.path.basename(f).rsplit('_', 1)[0] for f in glob.glob(os.path.join(t, '*.png'))}); print(f'face pictures: {" ".join(have) or "none"} ({n} added)'); return have


def today(): return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).strftime('%d-%m-%Y')


def version_of(d):
    p = os.path.join(d, 'VERSION'); return open(p).read().strip() if os.path.exists(p) else '1.1'


def pull():
    """path of the GitHub copy, up to date"""
    d = folder()
    if not os.path.isdir(os.path.join(d, '.git')): git('clone', '-q', '--filter=blob:none', URL, d, cwd=os.path.dirname(d))
    else: git('fetch', '-q', 'origin', REF); git('merge', '-q', '--ff-only', 'origin/main')
    return d


def push(paths, message):
    """commit only these paths and upload them; True if something was uploaded"""
    git('add', '-A', '-f', '--', *paths)
    if git('diff', '--cached', '--quiet', ok=True).returncode: git('commit', '-q', '-m', message)
    elif not git('rev-list', 'origin/main..HEAD').stdout.strip(): return False
    r = git('push', '-q', 'origin', 'HEAD:main', ok=True)
    if r.returncode:                                          # another chat saved something first
        try: git('pull', '-q', '--rebase', 'origin', 'main')
        except RuntimeError as e:
            git('rebase', '--abort', ok=True); raise SystemExit(f'NOT UPLOADED: GitHub has other changes in the same files. Compare them by hand, never force. ({e})')
        r = git('push', '-q', 'origin', 'HEAD:main', ok=True)
        if r.returncode: raise SystemExit(f'NOT UPLOADED: call the add_repo tool for {OWNER}/{REPO} with access "push", then run the same command again. ({r.stderr.strip()[-300:]})')
    git('fetch', '-q', 'origin', REF)
    if git('rev-parse', 'HEAD').stdout != git('rev-parse', 'origin/main').stdout: raise SystemExit('NOT UPLOADED: GitHub does not show the new commit')
    return True


def about(f):
    """first line of a saved item: # kind | name | what it is"""
    q = [x.strip() for x in open(f, encoding='utf-8').readline().lstrip('#').split('|')]
    if len(q) != 3 or q[0] not in KINDS or os.path.basename(f) != f'{q[0]}_{q[1]}.py' or not re.fullmatch(r'\w+', q[1]):
        raise SystemExit(f'{f}: name it <kind>_<name>.py and start it with "# <kind> | <name> | <what it is>", kind = {" ".join(KINDS)}')
    return q


def get(work):
    mine = os.path.join(work, 'engine')
    if not os.path.isdir(mine): shutil.copytree(os.path.join(ROOT, 'engine'), mine, ignore=shutil.ignore_patterns('__pycache__')); print('engine copied to', mine)
    os.makedirs(os.path.join(mine, 'saved'), exist_ok=True); heads(mine); z = os.path.join(mine, 'saved_items.json')
    if os.path.exists(z):
        for f, text in json.load(open(z, encoding='utf-8')).items():
            q = os.path.join(mine, 'saved', os.path.basename(f))
            if not os.path.exists(q): open(q, 'w', encoding='utf-8').write(text)
        os.remove(z)
    try: d = pull()
    except RuntimeError as e:
        print(f'WARNING: GitHub cannot be reached, the saved people, places and icons are only there. Try again; if it still fails, tell the user in one line and draw what is needed new. ({e})'); return
    g = os.path.join(d, 'skills', SKILL); n = 0
    for f in sorted(glob.glob(os.path.join(g, 'engine', 'saved', '*.py'))):
        t = os.path.join(mine, 'saved', os.path.basename(f))
        if not os.path.exists(t): shutil.copy(f, t); n += 1
    print(f'{n} saved items added from GitHub'); a, b = version_of(ROOT), version_of(g); print(f'skill version: this one {a}, GitHub {b}')
    if a != b: print(f'DIFFERENT: tell the user in one line that Claude has {a} but GitHub has {b}, and ask which one to use')
    for f in sorted(glob.glob(os.path.join(mine, 'saved', '*.py'))): print('  saved:', ' | '.join(about(f)))
    rows = list(csv.DictReader(open(os.path.join(d, 'records', 'mistakes.csv'), encoding='utf-8', newline='')))
    for r in rows: print('  CHECK:', r['Mistake'], '->', r['Check next time'])


def save(work, note):
    new = sorted(glob.glob(os.path.join(work, 'engine', 'saved', '*.py'))); [about(f) for f in new]
    d = pull(); t = os.path.join(d, 'skills', SKILL, 'engine', 'saved'); os.makedirs(t, exist_ok=True); n = []
    for f in new:
        q = os.path.join(t, os.path.basename(f))
        if not os.path.exists(q) or open(q, 'rb').read() != open(f, 'rb').read(): shutil.copy(f, q); n.append(os.path.basename(f))
    print(('uploaded to GitHub: ' + ' '.join(n)) if push([os.path.relpath(t, d)], 'New items: ' + note) else 'nothing new to upload')


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'get': os.makedirs(a[1], exist_ok=True); get(os.path.abspath(a[1]))
    elif len(a) == 2 and a[0] == 'heads': heads(os.path.join(os.path.abspath(a[1]), 'engine'))
    elif len(a) == 3 and a[0] == 'save': save(os.path.abspath(a[1]), a[2])
    elif len(a) == 3 and a[0] == 'mistake':
        d = pull(); p = os.path.join(d, 'records', 'mistakes.csv')
        with open(p, 'a', encoding='utf-8', newline='') as f: csv.writer(f, lineterminator='\n').writerow([today(), a[1], a[2]])
        print('uploaded to GitHub' if push(['records/mistakes.csv'], 'Mistakes list') else 'nothing new')
    else: raise SystemExit(__doc__)
