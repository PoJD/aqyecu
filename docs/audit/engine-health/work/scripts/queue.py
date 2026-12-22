"""Read-only queue. Run with python3 -I from aqyecu. No capture is opened."""
import argparse
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

WORK = Path(__file__).resolve().parents[1]
FIELDS = ('summary', 'method', 'evidence', 'limitations', 'follow_up')
LEVELS = ('critical', 'high', 'medium', 'low', 'info')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def load(folder):
    manifest = read(folder / 'MANIFEST.json')
    tasks = {}
    for task in read(folder / 'tasks/queue.json'):
        key = task['id']
        require(re.fullmatch('[A-Z][0-9]{2}', key) and key not in tasks, f'bad or duplicate ID {key}')
        require(all(dep in tasks for dep in task['requires']), f'{key}: dependency missing or out of order')
        require(task['title'] and task['acceptance'], f'{key}: empty scope')
        tasks[key] = task
    require(list(tasks)[0] == 'P01' and list(tasks)[-1] == 'F01', 'pilot and final must bookend queue')
    covered = {'F01'}
    for key in reversed(tasks):
        if key in covered:
            covered.update(tasks[key]['requires'])
    require(covered == set(tasks), f'orphan tasks: {sorted(tasks.keys() - covered)}')
    return manifest, tasks


def template(manifest, task, done):
    return dict(task=task['id'], basis=digest([manifest, task, [done[k] for k in task['requires']]]),
                state='draft', **dict.fromkeys(FIELDS, ''), scripts={}, findings=[])


def start(manifest, task, done):
    record = template(manifest, task, done)
    record.update(state='in_progress', started_at=datetime.now(timezone.utc).isoformat(timespec='seconds'))
    return record


def evaluate(folder, manifest, tasks):
    done, blocked, ready, active = {}, {}, [], {}
    paths = {p.stem: p for p in (folder / 'results').glob('*.json')}
    require(paths.keys() <= tasks.keys(), 'unknown result ID')
    for key, task in tasks.items():
        eligible = all(k in done for k in task['requires'])
        if key not in paths:
            if eligible:
                ready.append(key)
            continue
        require(eligible, f'{key}: unfinished prerequisite')
        result = read(paths[key])
        expected = template(manifest, task, done)
        require(result['task'] == key and result['basis'] == expected['basis'], f'{key}: stale or mismatched basis')
        if result['state'] == 'in_progress':
            stamp = datetime.fromisoformat(result['started_at'])
            require(stamp.tzinfo is not None, f'{key}: start needs a timezone')
            expected.update(state='in_progress', started_at=result['started_at'])
            require(result == expected, f'{key}: keep partial evidence in scratch')
            active[key] = stamp.astimezone(ZoneInfo('Europe/Prague')).strftime('%Y-%m-%d %H:%M:%S %Z')
            continue
        require(result['state'] in ('done', 'blocked'), f'{key}: draft is not a checkpoint')
        for name in FIELDS:
            require(isinstance(result[name], str) and result[name].strip(), f'{key}: missing {name}')
        require(isinstance(result['scripts'], dict), f'{key}: expected script hashes')
        if key == 'P01' and result['state'] == 'done':
            require(result['scripts'], 'P01 needs its counter')
        for name, checksum in result['scripts'].items():
            require(re.fullmatch(key + r'[-_a-zA-Z0-9]*\.py', name), f'{key}: bad script name')
            script = folder / 'scripts' / name
            require(hashlib.sha256(script.read_bytes()).hexdigest() == checksum, f'{key}: changed script {name}')
        require(isinstance(result['findings'], list), f'{key}: expected list of findings')
        for n, finding in enumerate(result['findings'], 1):
            require(finding['id'] == f'{key}.{n}' and finding['severity'] in LEVELS, f'{key}: invalid finding')
            for field in ('claim', 'evidence', 'impact', 'action'):
                require(finding[field].strip(), f'{key}.{n}: missing {field}')
        if result['state'] == 'done':
            done[key] = result
        else:
            blocked[key] = result
    if 'F01' in done:
        require((folder / 'FINAL.md').read_text().strip() != (folder / 'FINAL.template.md').read_text().strip()
                and (folder / 'FINAL.md').read_text().strip(), 'missing final report')
    return done, blocked, ready, active


def short(value):
    return ' '.join(value.split()).replace('|', '/').replace('<', '&lt;')[:180]


def status(manifest, tasks, done, blocked, ready, active):
    lines = ['# R6 and C14 · resume here', '',
             f"Snapshot `{manifest['id']}` · {len(done)}/{len(tasks)} completed · {len(active)} in progress · {len(blocked)} blocked.",
             '', 'Read [SPEC.md](SPEC.md) before resuming. Run from the repository root.', '',
             '`python3 -I docs/audit/engine-health/work/scripts/queue.py check`', '',
             '`python3 -I docs/audit/engine-health/work/scripts/queue.py next`', '']
    for key, stamp in active.items():
        lines.extend([f"**In progress · {key} · {tasks[key]['title']}** · started {stamp}", ''])
    if ready:
        key = ready[0]
        lines.append(f"**Next: {key} · {tasks[key]['title']}**")
        lines.extend(['', tasks[key]['acceptance']])
    elif active:
        lines.append("Waiting for active tasks to finish.")
    elif blocked:
        lines.append('**No runnable task. Resolve the blockers below.**')
    else:
        lines.append('**Queue complete.** Review [the draft](FINAL.md) separately before publication.')
    if 'P01' not in done:
        lines.extend(['', 'Pilot only. End the batch after P01 and verify recovery in a fresh session.'])
    elif len(done) == 1 and not active:
        lines.extend(['', 'First resume: verify the remote P01 result and its counter before starting the next task.'])
    for key, result in blocked.items():
        lines.extend(['', f"**{key} blocked** · {short(result['follow_up'])}"])
    lines += ['', '[Task definitions](tasks/queue.json) · [Inputs](MANIFEST.json) · [Findings](findings/INDEX.md) · [Prior work](INVENTORY.md)',
              '', '| ID | State | Scope | Requires |', '|---|---|---|---|']
    for key, task in tasks.items():
        state = 'done' if key in done else 'blocked' if key in blocked else 'ready' if key in ready else 'waiting'
        if key in active:
            state = '**in progress**'
        label = f'[{key}](results/{key}.json)' if key in done or key in blocked else key
        lines.append(f"| {label} | {state} | {task['title']} | {', '.join(task['requires']) or '—'} |")
    return '\n'.join(lines) + '\n'


def index(tasks, done, blocked):
    lines = ['# Working findings', '', 'Provisional IDs only. An empty register does not establish safety.', '']
    for key in tasks:
        for item in (done.get(key) or blocked.get(key) or {}).get('findings', []):
            lines.append(f"- [{item['id']}](../results/{key}.json) · {item['severity']} · {short(item['claim'])}")
    if len(lines) == 4:
        lines.append('No findings recorded yet.')
    return '\n'.join(lines) + '\n'


def inputs(manifest, tasks):
    """Check committed path and blob identities without materializing any fixtures."""
    trees = {}
    for name, rev in manifest['repositories'].items():
        repo = '.' if name == 'aqyecu' else '../' + name
        listing = subprocess.check_output(['git', '-C', repo, 'ls-tree', '-r', rev], text=True)
        trees[name] = {path: meta.split()[-1] for meta, path in
                       (line.split('\t', 1) for line in listing.splitlines())}
    aq = trees['aqyecu']
    for number, cap in manifest['captures'].items():
        require(aq.get(cap['path']) == cap['blob'], f'capture {number}: blob mismatch')
    audit = 'docs/audit/engine-health/'
    for task in tasks.values():
        for token in task['inputs']:
            if re.fullmatch(r'\d+-\d+', token):
                first, last = map(int, token.split('-'))
                ok = first <= last and all(str(i) in manifest['captures'] for i in range(first, last + 1))
            elif token.isdigit():
                ok = token in manifest['captures']
            elif re.fullmatch(r'A\d{3}', token):
                ok = any(path.startswith(audit + token + '-') and path.endswith('.md') for path in aq)
            elif token.startswith(('C/', 'M/')):
                ok = token[2:] in trees[{'C':'canfuel', 'M':'mfd15'}[token[0]]]
            else:
                path = token.replace('H/', 'docs/engine-health/', 1) if '/' in token else audit + token
                ok = path in aq
            require(ok, f"{task['id']}: missing input {token}")
    print('Pinned Git trees, task paths and capture blob IDs match. No replay.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['check', 'inputs', 'start', 'next', 'template', 'status', 'findings'])
    parser.add_argument('key', nargs='?')
    args = parser.parse_args()
    manifest, tasks = load(WORK)
    done, blocked, ready, active = evaluate(WORK, manifest, tasks)
    pages = {'status': (WORK / 'STATUS.md', status(manifest, tasks, done, blocked, ready, active)),
             'findings': (WORK / 'findings/INDEX.md', index(tasks, done, blocked))}
    if args.action == 'check':
        for path, content in pages.values():
            require(content == path.read_text(encoding='utf-8'), f'regenerate {path.name}')
        print(f'OK: {len(done)}/{len(tasks)} done, {len(blocked)} blocked, active {list(active)}, next {ready[:1]}')
    elif args.action == 'inputs':
        inputs(manifest, tasks)
    elif args.action in pages:
        print(pages[args.action][1], end='')
    else:
        key = args.key or (ready[0] if ready else None)
        if not key:
            print('Work in progress.' if active else 'Resolve blockers.' if blocked else 'Queue complete.')
            return
        if args.action == 'start':
            require(key in ready, f'{key}: cannot start a task that is not ready')
            print(json.dumps(start(manifest, tasks[key], done), indent=2))
            return
        require(key in ready or key in blocked or key in active, f'{key}: already complete or waiting')
        item = tasks[key] if args.action == 'next' else template(manifest, tasks[key], done)
        print(json.dumps(item, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, TypeError, AttributeError, IndexError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f'Queue check failed: {error}')
