#!/usr/bin/env python3
"""Verify a reviewed GCC14 export and replay ordinary Debian sbuild requests.

No source selection or dependency solving is performed here; sbuild/apt own it.
The default is preflight only. Inputs are read-only and results are retained.
"""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from binary_package_completeness import package_set


def verify(manifest):
    base = manifest.resolve().parent
    data = json.loads(manifest.read_text())
    if data['schema'] != 1 or data['architecture'] != 'powerpcspe' or data['gcc_major'] != 14:
        raise ValueError('Expected a schema1 GCC14 powerpcspe export')
    if not re.fullmatch(r'[0-9a-f]{40}', data['toolchain_commit']):
        raise ValueError('Pin the authoritative toolchain commit')
    def pinned(item):
        path = (base / item['path']).resolve()
        if Path(item['path']).is_absolute() or not path.is_relative_to(base):
            raise ValueError('Input path escapes export')
        with path.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        if digest != item['sha256']:
            raise ValueError('SHA256 mismatch: ' + item['path'])
        return path
    root = pinned(data['build_root'])
    proof = json.loads(pinned(data['qualification']).read_text())
    if proof['gcc_major'] != 14 or proof['status'] != 'qualified':
        raise ValueError('A qualified GCC14 foundation is required')
    if proof['build_root_sha256'] != data['build_root']['sha256']:
        raise ValueError('Qualification refers to another build root')
    if proof['toolchain_commit'] != data['toolchain_commit']:
        raise ValueError('Qualification and export toolchain commits differ')
    jobs = []
    names = set()
    from debian.deb822 import Dsc
    for source in data['sources']:
        name = source['name']
        if name in names or not re.fullmatch(r'[a-z0-9][a-z0-9+.-]*', name):
            raise ValueError('Invalid or duplicate source name')
        names.add(name)
        dsc = pinned(source['dsc'])
        files = {pinned(item): item['sha256'] for item in source['files']}
        with dsc.open() as stream:
            control = Dsc(stream)
        if control['Source'] != name:
            raise ValueError('DSC source name differs')
        for item in control['Checksums-Sha256']:
            path = (dsc.parent / item['name']).resolve()
            if files.get(path) != item['sha256']:
                raise ValueError('Unpinned DSC member: ' + item['name'])
        profiles = source.get('profiles', ['cross', 'nocheck'])
        if not isinstance(profiles, list) or not all(isinstance(x, str) and re.fullmatch(r'[a-z0-9][a-z0-9+.-]*', x) for x in profiles):
            raise ValueError('Invalid build profile')
        if 'cross' not in profiles or {'stage1', 'stage2'} & set(profiles):
            raise ValueError('Final replay requires cross and excludes bootstrap profiles')
        nmu = source.get('binary_nmu', 0)
        if type(nmu) is not int or nmu < 0:
            raise ValueError('Invalid binary revision')
        jobs.append((source, dsc, profiles))
    if not jobs:
        raise ValueError('No reviewed source requests')
    return data, root, jobs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--output', type=Path, default=Path('/results'))
    parser.add_argument('--jobs', type=int, default=4)
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    if not 1 <= args.jobs <= 4:
        parser.error('--jobs must be between1 and4')
    data, root, jobs = verify(args.manifest)
    print(f'Verified {len(jobs)} source requests; GCC14 qualified build-root hash matches', flush=True)
    if not args.execute:
        return
    args.output.mkdir(parents=True, exist_ok=True)
    receipt = dict(status='running', manifest_sha256=hashlib.sha256(args.manifest.read_bytes()).hexdigest(),
                   toolchain_commit=data['toolchain_commit'], items=[], target_booted=False)
    record = args.output / 'receipt.json'
    if record.exists():
        raise ValueError('Use a new results directory; prior results are never overwritten')
    def save():
        record.write_text(json.dumps(receipt, indent=2) + '\n')
    save()
    for source, dsc, profiles in jobs:
        dest = args.output / source['name']
        dest.mkdir(exist_ok=False)
        # This hook checks the actual compiler inside each disposable build root.
        hook = 'test "$(powerpc-linux-gnuspe-gcc -dumpversion | cut -d. -f1)" = 14'
        command = ['sbuild', '--chroot-mode=unshare', '--chroot=' + str(root),
                   '--build=amd64', '--host=powerpcspe', '--dist=trixie',
                   '--arch-any', '--arch-all', '--profiles=' + ','.join(profiles),
                   '--jobs=' + str(args.jobs), '--chroot-setup-commands=' + hook]
        if source.get('binary_nmu'):
            command.remove('--arch-all')
            command.append('--no-arch-all')
            command += ['--binNMU=' + str(source['binary_nmu']),
                        '--make-binNMU=' + source['binary_nmu_reason']]
        command.append(str(dsc))
        item = dict(source=source['name'], command=command, status='running')
        receipt['items'].append(item)
        save()
        with (dest / 'build.log').open('w') as log:
            result = subprocess.run(command, cwd=dest, stdout=log, stderr=subprocess.STDOUT)
        item.update(status='built-not-target-installed' if result.returncode == 0 else 'failed', exit=result.returncode)
        from debian.deb822 import Dsc
        def arch_matches(host, pattern):
            return subprocess.run(['dpkg-architecture', '-a' + host, '-i' + pattern], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
        produced = [subprocess.check_output(['dpkg-deb', '-f', str(f), 'Package'], text=True).strip() for pattern in ('*.deb', '*.udeb') for f in dest.glob(pattern)]
        item['package_set'] = package_set(Dsc(dsc.open()).get('Package-List', ''), produced, 'powerpcspe', arch_matches)
        if result.returncode == 0 and not item['package_set']['complete']:
            item['status'] = 'built-incomplete-package-set'
        item['outputs'] = [{ 'path': p.name, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest() }
                           for p in sorted(dest.glob('*.deb'))]
        save()
    receipt['status'] = 'completed-with-failures' if any(x['exit'] or not x['package_set']['complete'] for x in receipt['items']) else 'built-not-target-installed'
    save()
    if receipt['status'] == 'completed-with-failures':
        raise SystemExit(1)

if __name__ == '__main__':
    main()
