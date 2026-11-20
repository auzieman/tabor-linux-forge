#!/usr/bin/python3
"""Select the newest clean build of every source for one cumulative archive.

Runs on the build server (read-only) and prints a build-private-apt-archive.py
manifest plus a selection report as one JSON document:

  ssh HOST python3 - PROJECT BASE PREVIOUS_MANIFEST < tools/select-archive-inputs.py

PROJECT is the pinned toolchain checkout (its scripts/distribution_artifacts.py and
profiles/compiler-policy.json decide admission), BASE the build area receipts are
relative to, PREVIOUS_MANIFEST the currently published snapshot's manifest, whose
frozen Architecture: all inputs carry forward.

Per source, only receipts passing the archive's own check_receipt are candidates;
the highest Debian version wins, then the newest receipt. Every selected .deb must
be present beside its receipt. A binary produced by two selected sources is kept
from the newer receipt and recorded as an explicit exclusion on the other.

Split builds (package_set scope 'arch') are admitted only with their Architecture: all
half: a native indep-only build of the same source version, or, for unpatched
sources, Debian's own packages (listed under frozen_arch_all_needed for the publish
step to cache). Otherwise the source waits and is reported.
"""
import hashlib, json, re, sys
from pathlib import Path
import apt_pkg

project, base, previous = (Path(x) for x in sys.argv[1:4])
sys.path.insert(0, str(project / 'scripts'))
from distribution_artifacts import check_receipt  # noqa: E402

apt_pkg.init()
policy = json.loads((project / 'profiles/compiler-policy.json').read_text())
rejected, candidates, indep_halves = {}, {}, {}
for receipt in sorted((base / 'work').glob('*/receipt.json')):
    try:
        record = json.loads(receipt.read_text())
    except (OSError, ValueError):
        continue
    if not isinstance(record, dict) or record.get('status') != 'debian-packages-built-not-target-installed':
        continue
    source = record.get('package')
    try:
        check_receipt(record, policy)
    except (ValueError, KeyError, TypeError) as exc:
        rejected.setdefault(str(exc)[:90], []).append(receipt.parent.name)
        continue
    debs = {n: e['sha256'] for n, e in record.get('packages', {}).items() if n.endswith('.deb')}
    missing = [n for n in debs if not (receipt.parent / n).is_file()]
    if not source or not debs or missing:
        rejected.setdefault('payload missing beside receipt', []).append(receipt.parent.name)
        continue
    pset = record.get('package_set') or {}
    row = {'receipt': receipt, 'version': record.get('binary_version') or record.get('source_version') or '0',
           'source_version': record.get('source_version'), 'mtime': receipt.stat().st_mtime, 'debs': debs,
           'scope': pset.get('scope', 'full'), 'arch_all': pset.get('arch_all_declared', []),
           'patched': bool(record.get('patched_source')) or re.search(r'\+(spe|tabor)', str(record.get('source_version'))) is not None}
    (indep_halves if row['scope'] == 'indep' else candidates).setdefault(source, []).append(row)

chosen = {}
for source, rows in candidates.items():
    best = rows[0]
    for row in rows[1:]:
        order = apt_pkg.version_compare(row['version'], best['version'])
        if order > 0 or (order == 0 and row['mtime'] > best['mtime']):
            best = row
    chosen[source] = best

# Pair split builds with their Architecture: all half.
paired, frozen_needed, waiting = {}, {}, {}
for source, row in list(chosen.items()):
    if row['scope'] != 'arch' or not row['arch_all']:
        continue
    halves = [h for h in indep_halves.get(source, []) if h['source_version'] == row['source_version']]
    if halves:
        paired[source] = max(halves, key=lambda h: h['mtime'])
    elif not row['patched']:
        frozen_needed[source] = row['arch_all']
    else:
        waiting[source] = 'patched source: native Architecture: all half not built yet'
        del chosen[source]

# Binary name -> newest selected source; older producers get explicit exclusions.
owner, exclusions = {}, {}
for source, row in sorted(chosen.items(), key=lambda kv: kv[1]['mtime']):
    for name in row['debs']:
        binary = name.split('_')[0]
        if binary in owner:
            exclusions.setdefault(owner[binary], set()).add(binary)
        owner[binary] = source

sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
inputs = []
for source, row in sorted(chosen.items()):
    item = {'receipt': str(row['receipt'].relative_to(base)), 'receipt_sha256': sha(row['receipt']),
            'kind': 'debian-build', 'component': 'main'}
    if source in exclusions:
        item['exclude_packages'] = sorted(exclusions[source])
        item['exclusion_reason'] = 'binary also produced by a newer selected source build'
    if len(exclusions.get(source, ())) < len({n.split('_')[0] for n in row['debs']}):
        inputs.append(item)
for source, half in sorted(paired.items()):
    inputs.append({'receipt': str(half['receipt'].relative_to(base)), 'receipt_sha256': sha(half['receipt']),
                   'kind': 'debian-build', 'component': 'main'})
prior = json.loads(previous.read_text())
frozen = []
for item in (i for i in prior['inputs'] if i['kind'] == 'frozen-debian-architecture-all'):
    # A binary now built from source supersedes Debian's frozen copy (tzdata, fonts, ...).
    held = json.loads((base / item['receipt']).read_text()).get('packages', {})
    shadowed = sorted({n.split('_')[0] for n in held if n.endswith('.deb')} & set(owner))
    item = {k: v for k, v in item.items() if k not in ('exclude_packages', 'exclusion_reason')}
    if shadowed:
        item.update(exclude_packages=shadowed, exclusion_reason='binary built from source in this snapshot')
    if len(shadowed) < sum(n.endswith('.deb') for n in held):
        frozen.append(item)
prior_sources = {i['receipt'] for i in prior['inputs']}

manifest = {'schema': 1, 'architectures': ['powerpcspe'], 'suite': prior['suite'], 'components': ['main'],
            'status': 'Cumulative newest clean GCC14 builds per source; apt installation unvalidated',
            'inputs': inputs + frozen}
json.dump({
    'manifest': manifest,
    'report': {
        'sources_selected': len(inputs),
        'binaries_selected': sum(len(chosen[s]['debs']) for s in chosen) - sum(len(v) for v in exclusions.values()),
        'carried_frozen_all_inputs': len(frozen),
        'previous_inputs_still_selected': len(prior_sources & {i['receipt'] for i in inputs}),
        'previous_debian_inputs': sum(i['kind'] == 'debian-build' for i in prior['inputs']),
        'split_sources_paired_with_native_indep': sorted(paired),
        'frozen_arch_all_needed': frozen_needed,
        'split_sources_waiting': waiting,
        'cross_source_exclusions': {k: sorted(v) for k, v in sorted(exclusions.items())},
        'selected_binaries': sorted(owner),
        'rejected_receipts': {k: len(v) for k, v in sorted(rejected.items(), key=lambda kv: -len(kv[1]))},
        'rejected_examples': {k: v[:5] for k, v in rejected.items()},
    },
}, sys.stdout, indent=1)
