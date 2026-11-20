#!/usr/bin/python3
"""Read-only index of a Forge build-server work tree.

Runs on the build server (pipe it: ssh HOST python3 - < tools/index-work-tree.py)
and prints one JSON document to stdout. It never writes to the work tree.

Records each work directory's receipt status, then rolls attempts up per source
package so the factory's real state is visible in one place:
  - best accepted build (status with retained .deb payloads) per package/version
  - attempts superseded by a later accepted build of the same package/version
  - receipts still claiming in-flight work while no build process is running
"""
import json, os, subprocess, sys, time
from pathlib import Path

work = Path(sys.argv[1] if len(sys.argv) > 1 else '/srv/data1/tabor-build/linux-live-001/work')
IN_FLIGHT = {'running', 'sbuild-running', 'building', 'preparing', 'waiting-for-prior-run'}
BUILT = {'debian-packages-built-not-target-installed', 'signed-binary-archive-built-not-target-installed',
         'native-toolchain-package-built-not-installed'}
BUILD_PROCS = ('run-port-build.py', 'run-ready-sbuild-batch.py', 'run-sbuild-package.py', 'sbuild',
               'dpkg-buildpackage', 'qemu-system-ppc')


def family(name):
    parts = name.split('-')
    for i, part in enumerate(parts):
        if part[:1].isdigit():
            return '-'.join(parts[:i]) or name
    return name


def live_build_processes():
    rows = subprocess.check_output(['ps', '-eo', 'args='], text=True).splitlines()
    return [r for r in rows if any(Path(a).name in BUILD_PROCS for a in r.split()[:3])]


dirs = []
for entry in sorted(work.iterdir()):
    if not entry.is_dir():
        continue
    row = {'dir': entry.name, 'family': family(entry.name), 'mtime': int(entry.stat().st_mtime)}
    receipt = entry / 'receipt.json'
    try:
        data = json.loads(receipt.read_text())
    except FileNotFoundError:
        row['status'] = None
        row['receipt'] = 'missing'
    except (OSError, ValueError) as exc:
        row['status'] = None
        row['receipt'] = 'unreadable: ' + str(exc)[:120]
    else:
        if not isinstance(data, dict):
            data = {}
        row['status'] = data.get('status')
        row['receipt_mtime'] = int(receipt.stat().st_mtime)
        for key in ('package', 'source_version', 'method'):
            if data.get(key) is not None:
                row[key] = data[key]
        packages = data.get('packages')
        if isinstance(packages, dict):
            debs = {k: v.get('sha256') for k, v in packages.items()
                    if k.endswith('.deb') and isinstance(v, dict)}
            if debs:
                row['debs'] = debs
        if data.get('error'):
            row['error'] = str(data['error'])[:300]
    dirs.append(row)

live = live_build_processes()
stale = [r['dir'] for r in dirs if r.get('status') in IN_FLIGHT] if not live else []

by_package = {}
for row in dirs:
    if row.get('package'):
        by_package.setdefault(row['package'], []).append(row)

packages = {}
superseded = []
for name, rows in sorted(by_package.items()):
    rows.sort(key=lambda r: r.get('receipt_mtime', r['mtime']))
    accepted = [r for r in rows if r.get('status') in BUILT and r.get('debs')]
    latest = rows[-1]
    summary = {'attempts': len(rows), 'latest_dir': latest['dir'], 'latest_status': latest.get('status')}
    if accepted:
        best = accepted[-1]
        summary.update(accepted_dir=best['dir'], accepted_version=best.get('source_version'),
                       accepted_debs=len(best['debs']))
        for r in rows:
            if r is not best and r.get('source_version') == best.get('source_version') \
                    and r.get('receipt_mtime', r['mtime']) < best.get('receipt_mtime', best['mtime']):
                superseded.append(r['dir'])
    else:
        failures = [r for r in rows if r.get('error')]
        if failures:
            summary['last_error'] = failures[-1]['error']
    packages[name] = summary

statuses = {}
for row in dirs:
    statuses[str(row.get('status'))] = statuses.get(str(row.get('status')), 0) + 1

json.dump({
    'generated': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
    'host': os.uname().nodename,
    'work': str(work),
    'live_build_processes': live,
    'summary': {
        'directories': len(dirs),
        'without_receipt': sum(r.get('receipt') == 'missing' for r in dirs),
        'source_packages': len(packages),
        'packages_with_accepted_build': sum('accepted_dir' in p for p in packages.values()),
        'packages_without_accepted_build': sum('accepted_dir' not in p for p in packages.values()),
        'superseded_attempts': len(superseded),
        'stale_in_flight_receipts': len(stale),
        'statuses': dict(sorted(statuses.items(), key=lambda kv: -kv[1])),
    },
    'stale_in_flight': stale,
    'superseded': sorted(superseded),
    'packages': packages,
    'directories': dirs,
}, sys.stdout, indent=1, sort_keys=False)
