import csv, json, os, subprocess, sys, tempfile
# python3 ideas.py list              the idea list
# python3 ideas.py add rows.json     rows.json = [["Not done yet", "title", "short description", "views", "channel"], ...]     views and channel may be ""
# python3 ideas.py done "title of the idea in the list" "title of our video" "short description"
# python3 ideas.py views "title in the list" 583000
URL = os.environ.get('IDEAS_REPO') or 'https://github.com/disnw2aa/vq-mira-7284'
F, HEAD, PARTS = 'records/content-ideas.csv', ['Part', 'Title', 'Short description', 'Views', 'From'], ('Done', 'Not done yet')
d = os.path.join(tempfile.mkdtemp(), 'repo'); cmd, args = sys.argv[1], sys.argv[2:]
def git(*a, cwd=d): return subprocess.run(['git', *a], cwd=cwd, check=True, capture_output=True, text=True).stdout
key = lambda t: ' '.join(t.lower().split()); num = lambda v: int(''.join(c for c in str(v) if c.isdigit()) or 0)
def read(name, head):
    p = os.path.join(d, name); rows = list(csv.reader(open(p, encoding='utf-8', newline='')))[1:] if os.path.exists(p) else []
    return [(r + [''] * len(head))[:len(head)] for r in rows]
def change(rows):
    if cmd == 'add':
        n = 0
        for part, title, text, *more in json.load(open(args[0], encoding='utf-8')):
            if part not in PARTS or not title.strip(): raise SystemExit(f'wrong row: {part} | {title}')
            if any(key(r[1]) == key(title) for r in rows): print('already in the list:', title); continue
            rows.append(([part, title.strip(), text.strip()] + [str(m) for m in more] + ['', ''])[:5]); n += 1
        return f'{n} added'
    if cmd == 'views':
        hit = [r for r in rows if key(r[1]) == key(args[0])]
        if not hit: raise SystemExit('this title is not in the list')
        hit[0][3] = str(num(args[1])); return 'views saved'
    if cmd == 'done':
        old, title, text = args
        rows[:] = [r for r in rows if not (r[0] == 'Not done yet' and key(r[1]) in (key(old), key(title)))]
        if not any(r[0] == 'Done' and key(r[1]) == key(title) for r in rows): rows.append(['Done', title.strip(), text.strip(), '', 'Vidai Unlock'])
        return 'saved as Done'
    raise SystemExit('unknown command: ' + cmd)
for attempt in range(3):
    subprocess.run(['rm', '-rf', d]); git('clone', '-q', '--depth', '1', '--filter=blob:none', '--sparse', URL, d, cwd='/'); git('sparse-checkout', 'set', 'records')
    if cmd == 'list':
        rows = read(F, HEAD)
        for part in PARTS:
            some = sorted((r for r in rows if r[0] == part), key=lambda r: -num(r[3])); print(f'## {part}: {len(some)}')
            for r in some: print('-', r[1], '|', r[2], '|', r[3] or 'no views', '|', r[4])
        break
    name, head = F, HEAD; rows = read(name, head); msg = change(rows)
    with open(os.path.join(d, name), 'w', encoding='utf-8', newline='') as f: csv.writer(f, lineterminator='\n').writerows([head] + rows)
    git('add', '--sparse', name)
    if not git('status', '--porcelain').strip(): print('nothing new to save'); break
    git('-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '-m', 'Content ideas list')
    try: git('push', '-q', 'origin', 'HEAD:main'); print(msg, '| uploaded to GitHub |', len(rows), 'rows'); break
    except subprocess.CalledProcessError as e: err = e.stderr       # someone saved in between: read again and retry
else: raise SystemExit('NOT SAVED: ' + err[-300:])
