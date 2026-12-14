#!/usr/bin/python3
"""Publish the cumulative Tabor archive and test app installs on the board. Run from the laptop.

  tools/publish-cumulative.py --select-only          what would be admitted now
  tools/publish-cumulative.py                        select, sign a new snapshot, deliver, simulate installs

1. select   tools/select-archive-inputs.py on the build server picks the newest admitted
            build of every source with the pinned project's own admission rules.
2. sign     the project's scripts/build-private-apt-archive.py (via sudo) writes a new signed
            snapshot archive/snapshots/cumulative-YYYYMMDD-NNN, sharing archive/objects payloads.
3. deliver  the snapshot is copied to the board as /srv/tabor-cumulative/<id>, `current` is
            repointed, and one extra apt source (tabor-cumulative.sources) uses it. The board's
            existing archive and overlays stay untouched; Release has NotAutomatic: yes, so
            nothing installed is upgraded behind your back.
4. test     apt update, then apt-get install --simulate for each target app; results are
            printed and kept with the selection under docs/builds/<id>/.
"""
import argparse, json, shlex, subprocess, sys, time
from pathlib import Path

FORGE = Path(__file__).resolve().parents[1]
SERVER, BOARD = 'tabor-r730-build', 'root@192.168.1.249'
ROOT = '/srv/data1/tabor-build'
BASE = ROOT + '/linux-live-001'
ARCHIVE = BASE + '/archive'
SSH = ['ssh', '-o', 'BatchMode=yes', '-o', 'LogLevel=ERROR']
APPS = ['x11-apps', 'mousepad', 'galculator', 'geany', 'firefox-esr', 'libreoffice-writer', 'gimp']


BUILT_NAMES = """import json, sys
from pathlib import Path
base = Path(sys.argv[1]); names = set()
for receipt in RECEIPTS:
    names |= {n.split('_')[0] for n in json.loads((base / receipt).read_text())['packages'] if n.endswith('.deb')}
print(json.dumps({'names': sorted(names)}))
"""


def ssh(host, command, stdin=None, check=True):
    out = subprocess.run(SSH + [host, command], input=stdin, capture_output=True, text=True)
    if check and out.returncode:
        sys.exit(f'{host}: {command[:80]}…\n{out.stderr.strip()[-1500:]}')
    return out.stdout


def json_out(text):
    return json.loads(text[text.index('{'):])  # the server's SSH banner can precede it


def latest_project():
    """The pinned project of the most recent submission: the code that decides admission."""
    run = ssh(SERVER, f'ls -t {BASE}/submissions | head -1').strip()
    return run, f'{BASE}/submissions/{run}/project'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--select-only', action='store_true')
    ap.add_argument('--previous', default='headless-20261115-002',
                    help='published snapshot whose frozen Architecture: all inputs carry forward')
    ap.add_argument('--apps', nargs='*', default=APPS)
    ap.add_argument('--all-seeds', nargs='*', default=[],
                    help='Additional Architecture:all runtime dependencies to cache from authenticated frozen metadata')
    ap.add_argument('--native-audit', default='work/apps-producers-audit-20261119-001',
                    help='authenticated frozen Debian metadata used to cache Architecture: all halves')
    a = ap.parse_args()

    run, project = latest_project()
    print(f'Admission rules from submission {run}')
    with open(FORGE / 'tools/select-archive-inputs.py') as script:
        sel = json_out(ssh(SERVER, 'python3 - ' + ' '.join(map(shlex.quote, [
            project, BASE, f'{ARCHIVE}/snapshots/{a.previous}/manifest.json'])), stdin=script.read()))
    rep = sel['report']
    print(f"Selected {rep['sources_selected']} sources, {rep['binaries_selected']} binaries; "
          f"rejected: {rep['rejected_receipts']}")
    if rep.get('split_sources_waiting'):
        print('Waiting for their Architecture: all half:', ', '.join(sorted(rep['split_sources_waiting'])))
    if a.select_only:
        return

    day = time.strftime('%Y%m%d')
    existing = ssh(SERVER, f'ls {ARCHIVE}/snapshots').split()
    n = 1 + max([int(x.rsplit('-', 1)[1]) for x in existing if x.startswith(f'cumulative-{day}-')] or [0])
    ident = f'cumulative-{day}-{n:03d}'
    record = FORGE / 'docs/builds' / ident
    record.mkdir(parents=True)
    (record / 'manifest.json').write_text(json.dumps(sel['manifest'], indent=1) + '\n')
    (record / 'selection-report.json').write_text(json.dumps(rep, indent=1) + '\n')

    # Unpatched split sources take Debian's own Architecture: all packages, hash-checked
    # against the frozen snapshot metadata (the archive builder verifies them again).
    seeds = sorted(set(a.all_seeds) | {n for names in rep.get('frozen_arch_all_needed', {}).values() for n in names})
    if seeds:
        cache = f'work/frozen-arch-all-{ident}'
        out = subprocess.run(SSH + [SERVER, 'sudo -n python3 ' + ' '.join(map(shlex.quote, [
            f'{project}/scripts/cache-frozen-architecture-all.py', '--base', BASE,
            '--audit', f'{BASE}/{a.native_audit}', '--archive', f'{ARCHIVE}/snapshots/{a.previous}',
            '--output', f'{BASE}/{cache}', '--exact-file-cdn', '--seeds', *seeds]))],
            capture_output=True, text=True)
        print('Frozen Architecture: all cache:', (out.stdout.strip().splitlines() or out.stderr.strip().splitlines() or ['?'])[-1])
        if out.returncode == 0:
            digest = ssh(SERVER, f'sha256sum {BASE}/{cache}/receipt.json').split()[0]
            item = {'receipt': f'{cache}/receipt.json', 'receipt_sha256': digest,
                    'kind': 'frozen-debian-architecture-all', 'component': 'main'}
            # The cache also brings the seeds' dependencies; ones built from source win.
            cached = json_out(ssh(SERVER, f'cat {BASE}/{cache}/receipt.json'))['packages']
            shadowed = sorted({n.split('_')[0] for n in cached} & set(rep['selected_binaries']))
            if shadowed:
                item.update(exclude_packages=shadowed, exclusion_reason='binary built from source in this snapshot')
            sel['manifest']['inputs'].append(item)
        else:
            sys.exit('Architecture: all cache incomplete; not publishing split sources without their data half')
        (record / 'manifest.json').write_text(json.dumps(sel['manifest'], indent=1) + '\n')

    # Built-from-source binaries win over Debian's frozen Architecture: all copies, in every
    # frozen item (carried ones too). Names come from the build receipts themselves: a split
    # source's data half is its own receipt and is not in selected_binaries.
    builds = [i['receipt'] for i in sel['manifest']['inputs'] if i.get('kind') == 'debian-build']
    built = set(json_out(ssh(SERVER, 'python3 - ' + shlex.quote(BASE), stdin=BUILT_NAMES.replace('RECEIPTS', repr(builds), 1)))['names'])
    for item in sel['manifest']['inputs']:
        if item.get('kind') != 'frozen-debian-architecture-all':
            continue
        cached = json_out(ssh(SERVER, f'cat {BASE}/{item["receipt"]}'))['packages']
        shadowed = sorted({n.split('_')[0] for n in cached if n.endswith('.deb')} & built)
        if shadowed:
            item.update(exclude_packages=sorted(set(item.get('exclude_packages', [])) | set(shadowed)),
                        exclusion_reason='binary built from source in this snapshot')
    (record / 'manifest.json').write_text(json.dumps(sel['manifest'], indent=1) + '\n')

    manifest = f'{ARCHIVE}/manifests/{ident}.json'
    ssh(SERVER, f'sudo -n install -d {ARCHIVE}/manifests && sudo -n tee {manifest} >/dev/null',
        stdin=json.dumps(sel['manifest'], indent=1))
    print(ssh(SERVER, 'sudo -n python3 ' + ' '.join(map(shlex.quote, [
        f'{project}/scripts/build-private-apt-archive.py', '--project', project, '--base', BASE,
        '--manifest', manifest, '--output', f'{ARCHIVE}/snapshots/{ident}',
        '--gnupg-home', f'{ROOT}/archive-signing', '--object-store', f'{ARCHIVE}/objects',
        '--image-id', ident]))).strip())

    # Deliver: stream the snapshot through the laptop (the board has no route to the R730).
    stream = subprocess.Popen(SSH + [SERVER, f'sudo -n tar -C {ARCHIVE}/snapshots -chf - {ident}'],
                              stdout=subprocess.PIPE)
    subprocess.run(SSH + [BOARD, f'mkdir -p /srv/tabor-cumulative && tar -C /srv/tabor-cumulative -xf -'],
                   stdin=stream.stdout, check=True)
    assert stream.wait() == 0, 'snapshot copy from the build server failed'
    ssh(BOARD, f"""set -e
cd /srv/tabor-cumulative && ln -sfn {ident} current
cat > /etc/apt/sources.list.d/tabor-cumulative.sources <<'EOF'
Types: deb
URIs: file:/srv/tabor-cumulative/current
Suites: tabor-trixie
Components: main
Signed-By: /srv/tabor-cumulative/current/keyrings/tabor-archive.gpg
EOF""")
    update = ssh(BOARD, 'apt-get update 2>&1 | tail -3', check=False)
    print('Board apt update:', update.strip().splitlines()[-1] if update.strip() else '?')

    results = {}
    for app in a.apps:
        out = subprocess.run(SSH + [BOARD, f'apt-get install --simulate {shlex.quote(app)}'],
                             capture_output=True, text=True)
        text = out.stdout + out.stderr
        if out.returncode == 0:
            results[app] = {'installable': True,
                            'new_packages': sum(l.startswith('Inst ') for l in text.splitlines())}
        else:
            reasons = [l.strip() for l in text.splitlines() if 'Depends:' in l]
            if 'Unable to locate package' in text or 'no installation candidate' in text:
                reasons.insert(0, 'not published yet')
            results[app] = {'installable': False, 'blockers': reasons[:6] or [text.strip().splitlines()[-1]]}
    (record / 'install-simulation.json').write_text(json.dumps(results, indent=1) + '\n')
    print(f'\n{ident} on the board. Install simulation:')
    for app, r in results.items():
        print(f"  {app:20} " + (f"installable ({r['new_packages']} packages)" if r['installable']
                                 else 'blocked: ' + '; '.join(r['blockers'][:2])))


if __name__ == '__main__':
    main()
