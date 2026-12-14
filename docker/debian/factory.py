#!/usr/bin/env python3
"""Run frozen Debian source/dependency intake in a disposable factory container."""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--reviewed-audit', type=Path, help='Audit directory containing hashed patched build requests')
p.add_argument('--targets', type=Path, default=Path('/config/targets.txt'))
p.add_argument('--work', type=Path, default=Path('/work'))
p.add_argument('--snapshot', default=os.environ.get('TABOR_DEBIAN_SNAPSHOT', '20261102T220000Z'))
p.add_argument('--metadata-only', action='store_true', help='Resolve source URIs and probe dependencies without downloading source archives')
p.add_argument('--install-deps', action='store_true', help='Attempt to install build dependencies in this disposable container')
p.add_argument('--constraint', action='append', default=[], metavar='PACKAGE=VERSION')
a = p.parse_args()
if not re.fullmatch(r'\d{8}T\d{6}Z', a.snapshot):
    p.error('snapshot must look like 20261102T220000Z')
if os.geteuid() != 0:
    p.error('APT intake requires root inside the disposable container')
targets = []
target_lines = ([x['source'] for x in json.loads((a.reviewed_audit / 'build-requests.json').read_text())['requests']] if a.reviewed_audit else a.targets.read_text().splitlines())
for raw in target_lines:
    name = raw.split('#', 1)[0].strip()
    if not name:
        continue
    if not re.fullmatch(r'[a-z0-9][a-z0-9+.-]*', name):
        p.error('invalid Debian source name: ' + name)
    if name not in targets:
        targets.append(name)
if not targets:
    p.error('target list is empty')
run = a.work / 'runs' / (datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + str(os.getpid()))
run.mkdir(parents=True, exist_ok=False)
cache = a.work / 'cache' / 'apt-archives'
cache.mkdir(parents=True, exist_ok=True)
(cache / 'partial').mkdir(exist_ok=True)
source_cache = a.work / 'cache' / 'sources'
source_cache.mkdir(parents=True, exist_ok=True)
receipt = {'schema': 'tabor.factory-intake.v1', 'status': 'running', 'snapshot': a.snapshot, 'targets': targets, 'install_deps': a.install_deps, 'metadata_only': a.metadata_only, 'items': [], 'built_packages': False, 'target_installed': False}
receipt_file = run / 'receipt.json'
def save():
    tmp = receipt_file.with_suffix('.tmp')
    tmp.write_text(json.dumps(receipt, indent=2) + '\n')
    tmp.replace(receipt_file)
def invoke(cmd, log, cwd=None):
    with log.open('w') as stream:
        return subprocess.run(cmd, cwd=cwd, stdout=stream, stderr=subprocess.STDOUT, env={**os.environ, 'LC_ALL': 'C', 'DEBIAN_FRONTEND': 'noninteractive'}).returncode
save()
print('Factory intake:', run, flush=True)
# The source lists and architecture live only in this disposable container.
for file in Path('/etc/apt/sources.list.d').glob('*'):
    if file.is_file() or file.is_symlink():
        file.unlink()
base = 'https://snapshot.debian.org/archive/'
lines = []
for archive, suite in [('debian', 'trixie'), ('debian', 'trixie-updates'), ('debian-security', 'trixie-security')]:
    url = base + archive + '/' + a.snapshot + '/'
    lines += [f'deb [arch=amd64 check-valid-until=no] {url} {suite} main', f'deb-src [check-valid-until=no] {url} {suite} main']
for name in ('spe', 'sdk'):
    repo = Path('/inputs') / name
    if (repo / 'Packages').exists() or (repo / 'Packages.gz').exists():
        lines.append(f'deb [trusted=yes] file:/inputs/{name} ./')
Path('/etc/apt/sources.list').write_text('\n'.join(lines) + '\n')
if invoke(['dpkg', '--add-architecture', 'powerpcspe'], run / 'architecture.log') != 0 or invoke(['apt-get', '-o', 'Acquire::Retries=3', 'update'], run / 'apt-update.log') != 0:
    receipt['status'] = 'setup-failed'; save(); sys.exit(1)
if a.reviewed_audit:
    code = invoke([sys.executable, '/usr/local/bin/probe-reviewed-build-requests.py', '--audit', str(a.reviewed_audit), '--output', str(run / 'reviewed-probe')], run / 'reviewed-probe.log')
    receipt.update(status='completed' if code == 0 else 'completed-with-fallout', reviewed_audit=True, reviewed_probe_exit=code)
    save()
    print('Reviewed APT preflight:', receipt['status'], run, flush=True)
    sys.exit(code)
for name in targets:
    print('Checking', name, flush=True)
    dest = run / name
    dest.mkdir()
    sources = source_cache / name
    sources.mkdir(exist_ok=True)
    item = {'source': name, 'status': 'running'}
    receipt['items'].append(item); save()
    source_command = ['apt-get', 'source', '--download-only', '--only-source']
    if a.metadata_only:
        source_command.append('--print-uris')
    item['source_download_exit'] = invoke(source_command + [name], dest / 'source.log', cwd=sources)
    item['source_archives_downloaded'] = not a.metadata_only and item['source_download_exit'] == 0
    apt = ['apt-get', '--simulate', '--no-install-recommends', '-P', 'cross,nocheck', '--host-architecture', 'powerpcspe', 'build-dep', name]
    report = ['/usr/local/bin/report-apt-probe', '--target', name, '--output', str(dest / 'apt-probe.json')]
    for constraint in a.constraint:
        report += ['--constraint', constraint]
    item['probe_report_exit'] = invoke(report + ['--'] + apt, dest / 'report.log')
    if item['probe_report_exit'] == 0:
        probe = json.loads((dest / 'apt-probe.json').read_text())
        item['apt_simulation_exit'] = probe['exit_code']
        item['constraint_mismatches'] = [x for x in probe['constraints'] if x['status'] == 'mismatch']
    if a.install_deps:
        install = ['apt-get', '-y', '--no-remove', '--no-install-recommends', '-P', 'cross,nocheck', '-o', 'Dir::Cache::archives=' + str(cache), '--host-architecture', 'powerpcspe', 'build-dep', name]
        item['install_deps_exit'] = invoke(install, dest / 'install-deps.log')
    item['status'] = 'checked' if item.get('source_download_exit') == 0 and item.get('apt_simulation_exit') == 0 and not item.get('constraint_mismatches') and (not a.install_deps or item.get('install_deps_exit') == 0) else 'needs-attention'
    save()
receipt['status'] = 'completed' if all(x['status'] == 'checked' for x in receipt['items']) else 'completed-with-fallout'
save()
print('Factory intake:', receipt['status'], run, flush=True)
sys.exit(0 if receipt['status'] == 'completed' else 1)
