#!/usr/bin/python3
"""Classify a factory run's failures into repair classes (read-only, runs on the build server).

  ssh HOST python3 - RUN_ID < tools/triage-failures.py

Each failed or dependency-blocked item is matched against known failure signatures
from its retained sbuild log or dose fallout. Classes:

  configure-cache      build tries to run target code while cross compiling; examine, then answer or disable it
  host-python          python3 resolved for the target; cross-role override (docs/cross-build-roles.md)
  indep-dependency     Build-Depends-Indep needed for the target; covered by the arch/indep split
  waiting-producer     a dependency is built by another source in the plan; reschedule after it lands
  missing-producer     a dependency's source is not in the plan; plan intake
  compile-error        compiler/linker/test failure; needs human or agent review with the log excerpt
  unclassified         none of the above; review

Prints JSON: per-item class, evidence line and suggested action, plus counts per class.
"""
import glob, json, re, sys
from pathlib import Path

BASE = Path('/srv/data1/tabor-build/linux-live-001')
run = sys.argv[1]
work = BASE / 'work'
# Authenticated frozen Debian metadata: which dependency names are Architecture: all.
native = work / (sys.argv[2] if len(sys.argv) > 2 else 'apps-producers-audit-20261119-001') / 'NativePackages'
arch_all = set()
if native.is_file():
    name = None
    for line in native.open(errors='replace'):
        if line.startswith('Package: '):
            name = line.split()[1]
        elif line.startswith('Architecture: all') and name:
            arch_all.add(name)
plan = {}
for stage_plan in (work / run).glob('*-plan.json'):
    plan.update({p: stage_plan.stem for p in json.loads(stage_plan.read_text()).get('packages', [])})

SIGNATURES = [
    ('configure-cache', re.compile(r'checking (.+?)\.\.\. configure: error: .*|cannot run test program while cross compiling')),
    ('host-python', re.compile(r'python3(-dev|-all)?:powerpcspe .*not installable|Depends: python3:powerpcspe')),
    ('compile-error', re.compile(r'(error: |undefined reference to|internal compiler error|Error [0-9]+$|FAIL: )')),
]
UNSAT = re.compile(r'Depends: ([a-z0-9][a-z0-9+.-]*)(?::powerpcspe)?(?: \([^)]*\))? but it is not (?:installable|going to be installed)')


def classify_log(log):
    lines = log.read_text(errors='replace').splitlines()
    cache_check = next((l for l in lines if 'cannot run test program while cross compiling' in l), None)
    if cache_check:
        probe = next((l for l in reversed(lines[:lines.index(cache_check)]) if l.startswith('checking ')), cache_check)
        return 'configure-cache', probe.split('...')[0]
    for line in lines:
        if SIGNATURES[1][1].search(line):
            return 'host-python', line.strip()
    unsat = [m.group(1) for l in lines for m in [UNSAT.search(l)] if m]
    if unsat:
        return 'dependency', sorted(set(unsat))
    errors = [l.strip() for l in lines if SIGNATURES[2][1].search(l) and 'dpkg-buildpackage' not in l]
    if errors:
        return 'compile-error', errors[0][:240]
    return 'unclassified', (lines[-1] if lines else '')[:240]


items = []
for receipt in sorted(work.glob(run + '-*/receipt.json')):
    try:
        stage = json.loads(receipt.read_text())
    except ValueError:
        continue
    for it in stage.get('items') or []:
        status = str(it.get('status'))
        if 'fail' not in status and 'block' not in status:
            continue
        log = Path(it.get('work', '')) / 'sbuild.log'
        kind, evidence = classify_log(log) if log.is_file() else ('unclassified', 'no sbuild.log retained')
        items.append({'package': it.get('package'), 'stage': receipt.parent.name.removeprefix(run + '-'),
                      'status': status, 'class': kind, 'evidence': evidence, 'log': str(log)})

fallout = work / run / 'fallout.json'
for x in json.loads(fallout.read_text()) if fallout.is_file() else []:
    if x.get('kind') != 'debian-dependency-blocked':
        continue
    deps = [r['missing']['pkg'].get('unsat-dependency', '') for r in x.get('reasons', []) if 'missing' in r]
    items.append({'package': x.get('package'), 'stage': x.get('stage'), 'status': 'dependency-blocked',
                  'class': 'dependency', 'evidence': deps})

ACTION = {
    'configure-cache': 'examine the check; answer it with a known e500v2 value or disable it (cache value, build option or patch), then continue',
    'host-python': 'add a cross-role override so Python build tooling resolves :native',
    'indep-dependency': 'covered by the arch/indep split from recondition-20261120-003 onward',
    'compile-error': 'needs review: read the log excerpt and patch the source or toolchain',
    'unclassified': 'needs review',
}
for item in items:
    if item['class'] == 'dependency':
        names = item['evidence'] if isinstance(item['evidence'], list) else [item['evidence']]
        bare = [n.split()[0].split(':')[0] for n in names if n]
        if bare and all(n in arch_all for n in bare):
            item['class'], item['action'] = 'indep-dependency', ACTION['indep-dependency']
            continue
        in_plan = [n for n in names if any(n.split(':')[0].startswith(p.split('.')[0]) for p in plan)]
        item['class'] = 'waiting-producer' if in_plan else 'missing-producer'
        item['action'] = ('reschedule after its producer is admitted' if in_plan else
                          'plan intake for the producing source of ' + ', '.join(names[:3]))
    else:
        item['action'] = ACTION[item['class']]

counts = {}
for item in items:
    counts[item['class']] = counts.get(item['class'], 0) + 1
json.dump({'run': run, 'counts': counts, 'items': items}, sys.stdout, indent=1)
