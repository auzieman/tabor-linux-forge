#!/usr/bin/python3
"""Read-only factory progress report for the build server.

Pipe it over SSH: ssh HOST python3 - SINCE_EPOCH < tools/factory-progress.py
Prints JSON: live build processes, receipts that changed since SINCE_EPOCH grouped
into completed/failed/other, stale in-flight receipts and the archive snapshots.
"""
import json, subprocess, sys, time
from pathlib import Path

ROOT = Path('/srv/data1/tabor-build/linux-live-001')
WORK, SNAPSHOTS = ROOT / 'work', ROOT / 'archive' / 'snapshots'
since = int(sys.argv[1]) if len(sys.argv) > 1 else int(time.time()) - 86400
IN_FLIGHT = {'running', 'sbuild-running', 'building', 'preparing', 'waiting-for-prior-run'}
BUILD_PROCS = ('run-port-build.py', 'run-ready-sbuild-batch.py', 'run-sbuild-package.py', 'sbuild',
               'dpkg-buildpackage')


def kind(status):
    s = str(status)
    if s in IN_FLIGHT:
        return 'in-flight'
    if 'fail' in s or 'blocked' in s:
        return 'failed'
    if 'not-built' in s:
        return 'other'
    if '-built' in s or s.startswith('completed') or s in ('passed', 'pass', 'compiled'):
        return 'completed'
    return 'other'


procs = [r.strip()[:200] for r in subprocess.check_output(['ps', '-eo', 'args='], text=True).splitlines()
         if any(Path(a).name in BUILD_PROCS for a in r.split()[:3])]

changed = {'completed': [], 'failed': [], 'in-flight': [], 'other': []}
stale = 0
for receipt in WORK.glob('*/receipt.json'):
    try:
        mtime = int(receipt.stat().st_mtime)
        data = json.loads(receipt.read_text()) if mtime >= since or not procs else None
    except (OSError, ValueError):
        continue
    if data is None or not isinstance(data, dict):
        continue
    status = data.get('status')
    if mtime >= since:
        row = {'dir': receipt.parent.name, 'status': status, 'mtime': mtime}
        if data.get('package'):
            row['package'] = data['package']
        packages = data.get('packages')
        if isinstance(packages, dict):
            row['debs'] = sum(k.endswith('.deb') for k in packages)
        if data.get('error'):
            row['error'] = str(data['error'])[:200]
        changed[kind(status)].append(row)
    if not procs and status in IN_FLIGHT:
        stale += 1

snapshots = []
for snap in sorted(SNAPSHOTS.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True)[:5]:
    release = snap / 'dists' / 'tabor-trixie' / 'Release'
    row = {'name': snap.name, 'mtime': int(snap.stat().st_mtime), 'indexed': release.exists()}
    if release.exists():
        row['sha256'] = subprocess.check_output(['sha256sum', str(release)], text=True).split()[0]
        index = release.parent / 'main' / 'binary-powerpcspe' / 'Packages'
        if index.exists():
            row['packages'] = index.read_text().count('\nPackage: ') + 1
    snapshots.append(row)

for rows in changed.values():
    rows.sort(key=lambda r: r['mtime'])
json.dump({'generated': int(time.time()), 'since': since, 'build_processes': procs,
           'changed': changed, 'stale_in_flight': stale, 'snapshots': snapshots,
           'current': str((ROOT / 'archive' / 'current').resolve().name)}, sys.stdout)
