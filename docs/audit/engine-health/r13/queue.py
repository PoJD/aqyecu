"""R6–R13 supplementary queue. Reuse the R6 record validator without changing its inputs."""
from pathlib import Path
import argparse
import importlib.util
import json

root = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('workflow', root.parent / 'work/scripts/queue.py')
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)
manifest = q.read(root / 'MANIFEST.json')
tasks = {t['id']: t for t in manifest['tasks']}
done, blocked, ready, active = q.evaluate(root, manifest, tasks)
q.require(len(active) <= 3, 'capacity exceeded')
parser = argparse.ArgumentParser()
parser.add_argument('action', choices='start check next status findings template'.split())
parser.add_argument('key', nargs='?')
a = parser.parse_args()
status = ['# R6 to R13 · independent review', '',
          f"Reviewed revision `{manifest['revision']}` · [Scope](MANIFEST.json) · [Findings](findings/INDEX.md)", '',
          f'{len(done)}/{len(tasks)} complete · {len(active)} in progress · {len(blocked)} blocked', '',
          '| Task | State | Scope |', '| --- | --- | --- |']
for k, task in tasks.items():
    state = 'done' if k in done else 'blocked' if k in blocked else 'in progress' if k in active else 'ready' if k in ready else 'waiting'
    label = f'[{k}](results/{k}.json)' if k in done or k in blocked or k in active else k
    status.append(f"| {label} | {state} | {task['title']} |")
pages = {'status': ('STATUS.md', '\n'.join(status)+'\n'),
         'findings': ('findings/INDEX.md', q.index(tasks, done, blocked))}
if a.action in pages:
    print(pages[a.action][1], end='')
elif a.action == 'check':
    for name, value in pages.values():
        q.require((root / name).read_text() == value, 'regenerate '+name)
    print(status[4], 'active', list(active), 'ready', ready)
else:
    k = a.key or (ready[0] if ready else None)
    if a.action == 'next' and not k:
        print('Work in progress.' if active else 'Resolve blockers.' if blocked else 'Queue complete.')
    else:
        q.require(k in ready or k in active, 'not ready or active')
        if a.action == 'start':
            q.require(k in ready and len(active) < 3, 'not available')
            obj = q.start(manifest, tasks[k], done)
        else:
            obj = tasks[k] if a.action == 'next' else q.template(manifest, tasks[k], done)
        print(json.dumps(obj, indent=2))
