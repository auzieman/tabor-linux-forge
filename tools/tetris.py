#!/usr/bin/python3
"""Grind a set of target sources to built packages on the build server, repairing mechanical blockers.

  sudo systemd-run --unit=tabor-tetris-TAG python3 tetris.py --tag TAG --project SUBMISSION/project \
      --prepared work/.../prepared-sources.json --targets firefox-esr geany ...

Each round audits the targets plus any producers taken in so far, banks mechanical
repairs, builds everything the solver accepts with run-ready-sbuild-batch.py, then
classifies failures. It stops when a round makes no progress.

Mechanical repairs (written to the submission registry and to repairs.jsonl):
  binnmu-skew       an SPE binary conflicts with a native Multi-Arch package that is only a
                    Debian binNMU ahead (X vs X+bN): request binary_nmu N
  producer-intake   a missing :powerpcspe dependency is built by a source not yet taken in:
                    add that source to the next round (bounded by --max-intake)
Everything else lands in blocked.json with a repair prompt: the package, class, solver
reason or log excerpt, and what a fix must decide. Nothing is guessed.
"""
import argparse, hashlib, json, re, subprocess, sys, time
from pathlib import Path

BASE = Path('/srv/data1/tabor-build/linux-live-001')
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('--tag', required=True)
p.add_argument('--project', type=Path, required=True)
p.add_argument('--prepared', type=Path, required=True, help='prepared-sources.json map, relative to the base')
p.add_argument('--native-audit', default='work/browser-java-preflight-20261125-001')
p.add_argument('--registry', default='profiles/port-package-overrides-demo-native-tools-20261119.json')
p.add_argument('--plan-template', default='work/workstation-mass-20261120-007/desktop-services-plan.json')
p.add_argument('--targets', nargs='+', required=True)
p.add_argument('--max-rounds', type=int, default=10)
p.add_argument('--max-intake', type=int, default=40)
p.add_argument('--jobs', type=int, default=3, choices=range(1, 13), metavar='1-12',
               help='parallel make jobs per package build (run-ready-sbuild-batch.py caps reviewed jobs at 12)')
p.add_argument('--concurrency', type=int, default=2)
p.add_argument('--indep', action='store_true',
               help='build the Architecture: all half natively (build_mode indep); pairs with an --arch-only run')
p.add_argument('--arch-only', action='store_true', help='build arch-dependent packages only (Build-Depends-Indep ignored); for sources whose Architecture: all packages already exist')
p.add_argument('--check-audit', type=Path, help='dry run: classify an existing audit against a scratch registry and exit')
a = p.parse_args()

state_dir = Path(__import__('tempfile').mkdtemp()) if a.check_audit else BASE / 'work' / f'tetris-{a.tag}'
state_dir.mkdir(exist_ok=True)
state_path = state_dir / 'state.json'
state = json.loads(state_path.read_text()) if state_path.exists() else {
    'targets': a.targets, 'producers': [], 'rounds': [], 'blocked': {}, 'done': []}
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
registry_path = a.project / a.registry
if a.check_audit:
    registry_path = state_dir / 'registry.json'
    registry_path.write_text((a.project / a.registry).read_text())


def save():
    state_path.write_text(json.dumps(state, indent=2) + '\n')
    lines = [f'# tetris {a.tag}: {len(state["done"])} built, {len(state["blocked"])} blocked', '']
    for name, b in sorted(state['blocked'].items()):
        lines += [f'## {name} ({b["class"]})', '', b['prompt'], '']
    (state_dir / 'blocked.md').write_text('\n'.join(lines))


# Sources that build compilers, linkers or the C library. A dependency chain reaching one of
# these means a feature upstream is pulling in a toolchain (webkit -> ... -> mpich -> gfortran).
TOOLCHAIN_SOURCES = {'gcc-defaults', 'binutils', 'glibc', 'rustc', 'rustc-web', 'cargo', 'llvm-defaults',
                     'gcc-mingw-w64', 'mpi-defaults', 'mpich', 'openmpi'}


def bank(kind, source, detail):
    with (state_dir / 'repairs.jsonl').open('a') as f:
        f.write(json.dumps({'time': int(time.time()), 'kind': kind, 'source': source, **detail}) + '\n')
    print('repair', kind, source, detail, flush=True)


def index(path):
    out = {}
    name = None
    for line in path.open(errors='replace'):
        if line.startswith('Package: '):
            name = line.split()[1]; out[name] = {}
        elif name and ':' in line and not line.startswith(' '):
            k, v = line.split(':', 1); out[name][k] = v.strip()
    return out


def built_versions():
    """Source -> {(source version, binNMU)} with a complete built package set."""
    done = {}
    for f in (BASE / 'work').glob('*/receipt.json'):
        try:
            d = json.loads(f.read_text())
        except (ValueError, OSError):
            continue
        # Indep-only receipts (Architecture: all data packages) don't make a source's libraries exist.
        if d.get('binary_output_mode') == 'indep-only' or d.get('host_architecture') == 'amd64':
            continue
        # Stage outputs can satisfy explicit build dependencies, but never finish
        # the normal source request or cancel its required full rebuild.
        if any(d.get(key) for key in ('bootstrap', 'bootstrap_assembly', 'build_root_only', 'required_full_rebuild')):
            continue
        if {'stage1', 'stage2'} & set(d.get('build_profiles', '').split(',')):
            continue
        if d.get('status') == 'debian-packages-built-not-target-installed' and d.get('package_set', {}).get('complete'):
            done.setdefault(d.get('package'), set()).add((d.get('source_version'), int(d.get('binary_nmu') or 0)))
    return done


def ensure_sdk_mount(plan):
    """A server reboot drops the shared SDK's read-only bind mount and every build then stops in
    its wrapper. Restore it through the manifest-verifying path the factory already provides."""
    defaults = json.loads((a.project / plan['defaults']).read_text())
    root = json.loads((BASE / defaults['native_root_receipt']).read_text())
    if not root.get('shared_sdk'):
        return
    subprocess.run(['/usr/bin/python3', '-c',
                    'import json,sys;from pathlib import Path;from shared_sdk_mount import ensure_read_only,require_read_only\n'
                    's=json.loads(Path(sys.argv[1]).read_text())["shared_sdk"]\n'
                    'ensure_read_only(Path(s["path"]),json.loads((Path(sys.argv[2])/s["manifest"]).read_text()));require_read_only(s["path"])',
                    str(BASE / defaults['native_root_receipt']), str(BASE)], cwd=a.project / 'scripts', check=True)


def audit(rnd, sources):
    out = BASE / 'work' / f'tetris-{a.tag}-r{rnd:02d}-audit'
    if out.exists():
        # A rerun after a crashed audit: keep the evidence, take the name back.
        prior = json.loads((out / 'receipt.json').read_text()).get('status') if (out / 'receipt.json').exists() else None
        assert prior != 'debian-dependency-audit-completed', f'{out} already completed'
        n = 1
        while out.with_name(f'{out.name}-failed-{n}').exists():
            n += 1
        out.rename(out.with_name(f'{out.name}-failed-{n}'))
    subprocess.run(['/usr/bin/python3', str(a.project / 'scripts/audit-sbuild-dependencies.py'), '--project', str(a.project),
                    '--base', str(BASE), '--output', str(out), '--reuse-native-audit', str(BASE / a.native_audit),
                    '--prepared-sources', str(BASE / a.prepared), '--registry', str(registry_path),
                    *(['--arch-only'] if a.arch_only else []), *(['--indep-only'] if a.indep else []), '--sources', *sources],
                   check=True)
    r = json.loads((out / 'receipt.json').read_text())
    assert r['status'] == 'debian-dependency-audit-completed', r['status']
    return out


def binnmu(name, n, why):
    reg = json.loads(registry_path.read_text())
    entry = reg['packages'].setdefault(name, {})
    if entry.get('binary_nmu') == n:
        return False
    entry.update(binary_nmu=n, binary_nmu_reason=why)
    registry_path.write_text(json.dumps(reg, indent=2) + '\n')
    return True


def repair_audit(out, native):
    """Return (repairs made, sources blocked this round with prompts)."""
    report = json.loads((out / 'dependency-report.json').read_text())['report']
    src_of = {n: f.get('Source', n).split()[0] for n, f in native.items()}
    # Virtual names (gir1.2-*-dev and friends) resolve to whichever source's binary Provides them.
    for n, f in native.items():
        for virtual in f.get('Provides', '').split(','):
            virtual = virtual.strip().split(' ')[0]
            if virtual:
                src_of.setdefault(virtual, f.get('Source', n).split()[0])
    known = set(state['targets']) | set(state['producers'])
    repairs, blocked = 0, {}
    for item in report:
        if item['status'] == 'ok':
            continue
        name = item['package']
        for reason in item.get('reasons', []):
            if 'missing' in reason:
                dep = reason['missing']['pkg'].get('unsat-dependency', '')
                bare = dep.split(':')[0].split()[0]
                if native.get(bare, {}).get('Architecture') == 'all':
                    blocked[name] = ('arch-all-for-target', f'{name} needs `{dep}`, but {bare} is Architecture: all. '
                                     'Decide whether the dependency should resolve :native (cross-role override) '
                                     'or be built for the target as data.')
                    continue
                producer = src_of.get(bare)
                if producer is None:
                    blocked[name] = ('no-producer', f'{name} needs `{dep}`; no Debian source in the frozen index '
                                     'produces it. Check for a renamed package or drop the dependency with a patch.')
                elif producer in known:
                    continue  # waiting on a producer already in the plan
                elif producer not in inventory:
                    blocked[name] = ('needs-intake', f'{name} needs `{dep}` from source {producer}, which is not in the '
                                     'registered source inventory. Run plan-port-dependency-intake.py --only-producers '
                                     f'{producer} --cache against this audit, register the lock in '
                                     'profiles/images/debian-package-builder.json, then rerun.')
                elif producer in TOOLCHAIN_SOURCES or producer.startswith(('gcc-', 'llvm-toolchain-', 'openjdk-')):
                    blocked[name] = ('toolchain-intake', f'{name} needs `{dep}` from {producer}, a toolchain source. '
                                     'Rebuilding compilers is never a mechanical repair: cut the chain where a feature '
                                     'pulls it in (see repairs.jsonl for the path) or qualify the toolchain separately.')
                elif len(state['producers']) >= a.max_intake:
                    blocked[name] = ('intake-limit', f'{name} needs `{dep}` from source {producer}; intake limit '
                                     f'{a.max_intake} reached. Review the chain before raising it.')
                else:
                    state['producers'].append(producer); known.add(producer); repairs += 1
                    bank('producer-intake', producer, {'for': name, 'dependency': dep})
            elif 'conflict' in reason:
                c = reason['conflict']
                fixed = False
                for side in ('pkg1', 'pkg2'):
                    pkg = c[side]
                    if pkg.get('architecture') != 'powerpcspe':
                        continue
                    nat = native.get(pkg['package'], {})
                    nver, sver = nat.get('Version', ''), pkg['version']
                    m = re.fullmatch(re.escape(sver) + r'\+b(\d+)', nver)
                    if m and nat.get('Multi-Arch') in ('same', None):
                        src = src_of.get(pkg['package'], pkg['package'])
                        if binnmu(src, int(m.group(1)), f'native {pkg["package"]} is {nver}; SPE {sver} conflicts '
                                  f'({json.dumps(c[side if side == "pkg1" else "pkg1"])[:200]})'):
                            repairs += 1; fixed = True
                            bank('binnmu-skew', src, {'binary': pkg['package'], 'native': nver, 'spe': sver, 'for': name})
                            if src not in known:
                                state['producers'].append(src); known.add(src)
                        else:
                            fixed = True
                if not fixed:
                    blocked[name] = ('conflict', f'{name}: solver conflict\n\n```json\n{json.dumps(c, indent=1)[:1500]}\n```\n\n'
                                     'Not a plain binNMU skew. Decide which side to rebuild or patch.')
            else:
                blocked[name] = ('solver', f'{name}: unrecognised solver reason\n\n```json\n{json.dumps(reason)[:1500]}\n```')
    return repairs, blocked


FAIL = [
    ('missing-files', re.compile(r'dh_install: warning: (\S+) missing files: (.*)')),
    ('configure-cache', re.compile(r'cannot run test program while cross compiling')),
    ('openmp', re.compile(r"don't know how to enable OpenMP|omp\.h: No such file")),
    ('compile-error', re.compile(r'(error: |undefined reference to|internal compiler error)')),
]


def classify(log):
    lines = log.read_text(errors='replace').splitlines() if log.is_file() else []
    for kind, rx in FAIL:
        for i, line in enumerate(lines):
            if rx.search(line) and 'dpkg-buildpackage' not in line:
                excerpt = '\n'.join(lines[max(0, i - 25):i + 5])
                return kind, excerpt
    return 'unclassified', '\n'.join(lines[-40:])


HINT = {
    'missing-files': 'A disabled feature still has files listed in debian/*.install. Remove those lines in the '
                     'source patch (or restore the feature), bump +speN, re-prepare.',
    'configure-cache': 'Configure tries to run target code. Answer the check with a known e500v2 value, disable it, '
                       'or build natively on the board.',
    'openmp': 'Needs the OpenMP-capable SDK (14.2.0+spe6 candidate) or a patch building without OpenMP.',
    'compile-error': 'Read the excerpt; patch the source, the toolchain, or try a native board build.',
    'unclassified': 'Read the log tail.',
}

native = index(BASE / a.native_audit / 'NativePackages')
# Sources the audit accepts: the factory's registered source inventory.
inventory = set(json.loads((a.project / 'profiles/images/debian-package-builder.json').read_text())['packages'])
if a.check_audit:
    print(repair_audit(a.check_audit, native)); print(open(state_dir / 'repairs.jsonl').read() if (state_dir / 'repairs.jsonl').exists() else ''); sys.exit()
for rnd in range(len(state['rounds']) + 1, a.max_rounds + 1):
    done = built_versions()
    state['producers'] = [s for s in state['producers'] if s in inventory]
    pending = [s for s in dict.fromkeys(state['targets'] + state['producers']) if s not in state['done']]
    if not pending:
        print('all targets built'); break
    out = audit(rnd, pending)
    requests = {r['source']: r['version'] for r in json.loads((out / 'build-requests.json').read_text())['requests']}
    # A source whose requested version is already built completely is done; don't rebuild it.
    nmu = {n: int(e.get('binary_nmu') or 0) for n, e in json.loads(registry_path.read_text())['packages'].items()}
    for s in pending:
        if (requests.get(s), nmu.get(s, 0)) in done.get(s, set()) and s not in state['done']:
            state['done'].append(s); state['blocked'].pop(s, None)
    pending = [s for s in pending if s not in state['done']]
    repairs, blocked = repair_audit(out, native)
    report = json.loads((out / 'dependency-report.json').read_text())['report']
    ready = [x['package'] for x in report if x['status'] == 'ok' and x['package'] in pending]
    rec = {'round': rnd, 'audit': str(out.relative_to(BASE)), 'pending': pending, 'ready': ready, 'repairs': repairs,
           'built': [], 'failed': []}
    state['rounds'].append(rec)
    for name, (kind, prompt) in blocked.items():
        state['blocked'][name] = {'class': kind, 'round': rnd, 'prompt': prompt}
    save()
    if ready:
        w = BASE / 'work' / f'tetris-{a.tag}-r{rnd:02d}-wave'
        w.mkdir()
        plan = json.loads((BASE / a.plan_template).read_text())
        if a.indep:
            plan['build_mode'] = 'indep'
        plan.update(packages=ready, concurrency=a.concurrency, build_jobs={n: a.jobs for n in ready}, arch_only=a.arch_only,
                    full_build_sources=[] if a.arch_only else ready, indep_packages=[], initial_audit=str(out.relative_to(BASE)),
                    initial_audit_sha256=sha(out / 'receipt.json'), prepared_sources=str(a.prepared),
                    run_prefix=f'tetris-{a.tag}-r{rnd:02d}', unit_prefix=f'tetris-{a.tag}-r{rnd:02d}',
                    scope=f'tetris {a.tag} round {rnd}: dependency-ready targets and producers',
                    # The template's failure history belongs to its own batch; carried over it put
                    # changed sources (xorg-server +spe3) on retry_hold. Tetris stops on no progress.
                    prior_failures=[])
        (w / 'plan.json').write_text(json.dumps(plan, indent=2) + '\n')
        ensure_sdk_mount(plan)
        subprocess.run(['/usr/bin/python3', str(a.project / 'scripts/run-ready-sbuild-batch.py'), '--project', str(a.project),
                        '--base', str(BASE), '--plan', str(w / 'plan.json'), '--output', str(w / 'builds')])
        receipt = w / 'builds/receipt.json'
        batch = json.loads(receipt.read_text()) if receipt.exists() else {}
        items = batch.get('latest_items', [])
        for hold in batch.get('role_holds', []):
            # The batch's cross-role check (e.g. a target Python in native generator deps) holds a
            # package without building it; surface the prescribed split instead of a silent round.
            state['blocked'][hold['package']] = {'class': 'role-hold', 'round': rnd,
                'prompt': f'{hold["package"]} held by the batch role check: ' + '; '.join(
                    f'{i.get("dependency")}: {i.get("reason")} (use {i.get("native_tool")} + {i.get("target_library")})'
                    for i in hold.get('issues', []))}
        for it in items:
            if it['status'] == 'debian-packages-built-not-target-installed':
                rec['built'].append(it['package']); state['done'].append(it['package']); state['blocked'].pop(it['package'], None)
            elif 'fail' in str(it['status']):
                kind, excerpt = classify(Path(it.get('work', '')) / 'sbuild.log')
                rec['failed'].append(it['package'])
                state['blocked'][it['package']] = {'class': kind, 'round': rnd, 'log': str(Path(it.get('work', '')) / 'sbuild.log'),
                    'prompt': f'{it["package"]} failed to build ({kind}). {HINT[kind]}\n\nLog: {it.get("work")}/sbuild.log\n\n```\n{excerpt[-3000:]}\n```'}
            elif it.get('retry_hold') or it['status'] == 'evaluation-required':
                state['blocked'][it['package']] = {'class': 'held', 'round': rnd,
                    'prompt': f'{it["package"]} was not built: batch status {it["status"]}, hold {it.get("retry_hold")}. '
                              f'See {w}/builds/receipt.json.'}
        save()
    print(f'round {rnd}: ready={ready} built={rec["built"]} failed={rec["failed"]} repairs={repairs} '
          f'blocked={sorted(state["blocked"])}', flush=True)
    if not rec['built'] and not repairs:
        print('no progress; see', state_dir / 'blocked.md'); break
save()
