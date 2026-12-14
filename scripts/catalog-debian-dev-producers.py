#!/usr/bin/python3
"""Inventory development binary names and source producers from a Debian Packages index.

This is an intake inventory, not an assertion that amd64 binaries exist or are
buildable on another architecture. Retain the input hash and resolve source
versions against authenticated Sources metadata before scheduling builds.
"""
import argparse
import hashlib
import json
from pathlib import Path

from debian.deb822 import Packages

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--packages', type=Path, required=True)
parser.add_argument('--plan', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
plan = json.loads(args.plan.read_text())
queued = set(plan['packages'])
producers = {}
digest = hashlib.sha256()
with args.packages.open('rb') as stream:
    for chunk in iter(lambda: stream.read(1024 * 1024), b''):
        digest.update(chunk)
with args.packages.open(encoding='utf-8') as stream:
    for package in Packages.iter_paragraphs(stream):
        binary = package.get('Package', '')
        if not binary.endswith('-dev'):
            continue
        source = package.get('Source', binary).split()[0]
        producers.setdefault(source, set()).add(binary)
names = set().union(*producers.values()) if producers else set()
result = {
    'scope': 'Development package names in the supplied binary index; architecture eligibility and source versions require separate authenticated source review.',
    'packages_index_sha256': digest.hexdigest(),
    'plan_sha256': hashlib.sha256(args.plan.read_bytes()).hexdigest(),
    'dev_binary_names': len(names),
    'source_producers': len(producers),
    'producers_in_plan': len(set(producers) & queued),
    'producers_not_in_plan': len(set(producers) - queued),
    'producers': {source: {'binaries': sorted(binaries), 'in_plan': source in queued}
                  for source, binaries in sorted(producers.items())},
}
args.output.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({k: v for k, v in result.items() if k != 'producers'}, indent=2))
