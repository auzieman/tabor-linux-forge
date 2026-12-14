#!/usr/bin/env python3
"""MATE/Plank driver: use the existing Debian intake, source and tetris workers.

No compiler, dependency solver or substitute build engine is implemented here.
Run on the R730, initially with --phase prepare, then audit, then build.
The plan bounds producer intake; unknown dependencies remain explicit holds.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--prepared', type=Path, required=True)
    parser.add_argument('--tag', required=True)
    parser.add_argument('--phase', choices=['all', 'prepare', 'audit', 'build', 'bundle'], required=True)
    parser.add_argument('--parent-audit', type=Path, required=True)
    parser.add_argument('--source-indexes', type=Path, required=True)
    parser.add_argument('--source-cache', default='mate-plank-reviewed-source-cache')
    parser.add_argument('--source-cache-receipt', default='work/mate-plank-reviewed-source-cache-20261129')
    args = parser.parse_args()
    base, project = args.base.resolve(), args.project.resolve()
    assert project.is_relative_to(base / 'submissions'), 'Use a reviewed server submission'
    plan = read(args.plan)
    assert plan['architecture'] == 'powerpcspe'
    assert plan['max_intake'] == 0, 'Only explicitly reviewed producers may join this batch'
    task = args.plan.parent
    scripts = project / 'scripts'
    registry_path = project / 'profiles/port-package-overrides-demo-native-tools-20261119.json'
    selected = list(dict.fromkeys([*plan['sources'], *plan['reviewed_dependencies']]))

    def run(script, *arguments):
        subprocess.run(['python3', str(script), *map(str, arguments)], check=True)

    if args.phase == 'all':
        arguments = sys.argv[1:]
        position = next(i for i, value in enumerate(arguments)
                        if value == '--phase' or value.startswith('--phase='))
        for phase in ['prepare', 'audit', 'build', 'bundle']:
            invocation = arguments.copy()
            if invocation[position] == '--phase':
                invocation[position + 1] = phase
            else:
                invocation[position] = '--phase=' + phase
            run(Path(__file__), *invocation)
        return

    if args.phase == 'prepare':
        cache_proof = base / args.source_cache_receipt
        cached = read(cache_proof / 'receipt.json')
        assert cached['status'] == 'source-archives-cached-not-built'
        lock = read(cache_proof / 'sources.lock.json')
        extra = {n: why for n, why in plan['reviewed_dependencies'].items()
                 if n not in lock['components']}
        if extra:
            review = task / 'dependency-producers.json'
            write(review, extra)
            intake = base / 'work' / (args.tag + '-dependency-intake')
            extra_proof = base / 'work' / (args.tag + '-dependency-cache')
            if not extra_proof.exists():
                assert not intake.exists(), 'Inspect retained failed intake before retrying'
                run(scripts / 'plan-port-dependency-intake.py',
                    '--audit', args.parent_audit, '--source-indexes', args.source_indexes,
                    '--output', intake, '--only-producers', *extra,
                    '--reviewed-producers', review, '--cache', base / (args.tag + '-dependency-source-cache'),
                    '--cache-output', extra_proof)
            assert read(extra_proof / 'receipt.json')['status'] == 'source-archives-cached-not-built'
        sources = {n: (lock, args.source_cache) for n in lock['components']}
        if extra:
            extra_lock = read(extra_proof / 'sources.lock.json')
            sources.update({n: (extra_lock, args.tag + '-dependency-source-cache') for n in extra_lock['components']})
        profile_path = project / 'profiles/images/debian-package-builder.json'
        profile, registry, prepared = read(profile_path), read(registry_path), read(args.prepared)
        default = read(project / 'profiles/sbuild/libx11.json')
        for name in selected:
            source_lock, cache = sources[name]
            component = source_lock['components'][name]
            for entry in component['files']:
                path = base / cache / entry['filename']
                assert path.name == entry['filename'] and digest(path) == entry['sha256'], path
            lock_relative = 'profiles/mate-plank-' + name + '.lock.json'
            write(project / lock_relative, {**source_lock, 'components': {name: component}})
            if name not in profile['packages']:
                profile['packages'].append(name)
            profile['package_inputs'][name] = {'source_lock': lock_relative, 'source_cache': cache}
            # Preserve any existing reviewed architecture/native-tool correction.
            override = registry['packages'].setdefault(name, {})
            override.setdefault('build_profiles', 'cross,nocheck')
            override.setdefault('purpose', plan['sources'].get(name, plan['reviewed_dependencies'].get(name)))
            spec = dict(default)
            for key in ['source_patch', 'quilt_patch_series', 'configure_cache']:
                spec.pop(key, None)
            if override.get('spec'):
                reviewed = read(project / override['spec'])
                assert reviewed['package'] == name
                for key in ['source_patch', 'quilt_patch_series']:
                    if key in reviewed:
                        spec[key] = reviewed[key]
            spec.update(package=name, source_lock=lock_relative, source_cache=cache,
                        prepare_only=True, build_profiles=override['build_profiles'])
            spec_path = task / ('prepare-' + name + '.json')
            write(spec_path, spec)
            output = base / 'work' / (args.tag + '-source-' + name)
            if not output.exists():
                run(scripts / 'run-sbuild-package.py', '--project', project, '--base', base,
                    '--spec', spec_path, '--output', output)
            receipt = output / 'receipt.json'
            record = read(receipt)
            assert record['status'] == 'debian-source-prepared-not-built', receipt
            assert record['package'] == name
            prepared[name] = {'receipt': str(receipt.relative_to(base)), 'receipt_sha256': digest(receipt)}
            write(args.prepared, prepared)
            write(profile_path, profile)
            write(registry_path, registry)
            print('Prepared', name, component['version'], flush=True)
        write(task / 'source-preparation-summary.json', {
            'status': 'prepared-not-compiled', 'sources': selected,
            'plan_sha256': digest(args.plan), 'prepared_map_sha256': digest(args.prepared),
            'target_execution': False, 'target_installation': False})
        return

    summary = read(task / 'source-preparation-summary.json')
    assert summary['sources'] == selected and summary['plan_sha256'] == digest(args.plan)
    assert summary['prepared_map_sha256'] == digest(args.prepared), 'Prepared inputs changed after review'
    if args.phase == 'audit':
        output = base / 'work' / (args.tag + '-audit')
        run(scripts / 'audit-sbuild-dependencies.py', '--project', project, '--base', base,
            '--output', output, '--reuse-native-audit', args.parent_audit,
            '--prepared-sources', args.prepared, '--registry', registry_path,
            '--sources', *selected)
        return

    controller = project / 'tools/tetris.py'
    if args.phase == 'build':
        assert controller.exists(), 'Stage the maintained tools/tetris.py in this submission'
        assert 'inside sbuild' in ' '.join(plan['guards']), 'Record the recipe-regeneration exception'
        native = plan['native_sources']
        common = ['--project', project, '--prepared', args.prepared.relative_to(base),
                  '--native-audit', args.parent_audit.relative_to(base), '--max-intake', 0,
                  '--max-rounds', plan['max_rounds'], '--jobs', plan['build_jobs'],
                  '--concurrency', plan['concurrency']]
        run(controller, '--tag', args.tag + '-native', *common, '--indep', '--targets', *native)
        run(controller, '--tag', args.tag + '-target', *common,
            '--targets', *(n for n in selected if n not in native))
        states = {suffix: read(base / 'work' / ('tetris-' + args.tag + '-' + suffix) / 'state.json')
                  for suffix in ['native', 'target']}
        done = set().union(*(set(state['done']) for state in states.values()))
        missing = sorted(set(selected) - done)
        write(task / 'build-summary.json', {
            'status': 'blocked' if missing else 'complete-package-builds-not-installed',
            'missing_sources': missing,
            'blocked': {suffix: state.get('blocked', {}) for suffix, state in states.items()},
            'target_execution': False, 'target_installation': False})
        if missing:
            raise SystemExit('Build holds retained in build-summary.json: ' + ', '.join(missing))
        return

    # A bundle is permitted only after every selected source has a complete set.
    results = []
    for suffix in ['native', 'target']:
        state = read(base / 'work' / ('tetris-' + args.tag + '-' + suffix) / 'state.json')
        results.extend(state['done'])
    missing = set(selected) - set(results)
    assert not missing, 'Not ready for delivery: ' + ', '.join(sorted(missing))
    bundle = task / 'bundle'
    assert not bundle.exists(), 'Retain the existing bundle'
    bundle.mkdir()
    included = set()
    prepared = read(args.prepared)
    expected_versions = {}
    for name in selected:
        proof = base / prepared[name]['receipt']
        assert digest(proof) == prepared[name]['receipt_sha256']
        expected_versions[name] = read(proof)['source_version']
    for receipt in sorted((base / 'work').glob('*/receipt.json')):
        record = read(receipt)
        if record.get('package') not in selected or record.get('status') != 'debian-packages-built-not-target-installed':
            continue
        if not record.get('package_set', {}).get('complete') or record.get('bootstrap') or record.get('required_full_rebuild'):
            continue
        if record.get('source_version') != expected_versions[record['package']]:
            continue
        for filename, info in record.get('packages', {}).items():
            expected = info['sha256'] if isinstance(info, dict) else info
            source = receipt.parent / filename
            assert source.is_file() and digest(source) == expected, source
            arch = subprocess.check_output(['dpkg-deb', '-f', str(source), 'Architecture'], text=True).strip()
            assert arch in ['powerpcspe', 'all'], 'Do not deliver build-host binaries: ' + source.name
            destination = bundle / source.name
            if destination.exists():
                assert digest(destination) == expected, 'Conflicting retained package: ' + source.name
            else:
                shutil.copy2(source, destination)
            included.add(record['package'])
    assert set(selected) <= included, 'Complete receipts missing; do not send a partial bundle'
    (bundle / 'SHA256SUMS').write_text(''.join(digest(p) + '  ' + p.name + '\n' for p in sorted(bundle.glob('*.deb'))))
    print('Verified bundle:', bundle, '\nRun an APT installation simulation on the board before installing.')


if __name__ == '__main__':
    main()
