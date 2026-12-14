#!/usr/bin/python3
"""Map APT build-dependency fallout to candidate Debian source producers."""
import argparse
import collections
import hashlib
import json
import re
from pathlib import Path
from debian.deb822 import Packages

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--packages', type=Path, required=True)
parser.add_argument('--plan', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('logs', type=Path, nargs='+')
args = parser.parse_args()
queued = set(json.loads(args.plan.read_text())['packages'])
producers = collections.defaultdict(set)
with args.packages.open(encoding='utf-8') as stream:
    for item in Packages.iter_paragraphs(stream):
        name = item.get('Package')
        if name:
            producers[name].add(item.get('Source', name).split()[0])
groups = collections.defaultdict(lambda: {'consumers': set(), 'candidate_sources': set()})
inputs = []
for path in args.logs:
    data = path.read_bytes()
    inputs.append({'file': str(path), 'sha256': hashlib.sha256(data).hexdigest()})
    consumer = path.name.removesuffix('-build-dep.log')
    for match in re.finditer(r'(?:Depends|PreDepends):\s+([a-zA-Z0-9+.-]+):powerpcspe[^\n]*?but it is (?:not installable|not going to be installed)', data.decode(errors='replace')):
        binary = match.group(1)
        groups[binary]['consumers'].add(consumer)
        groups[binary]['candidate_sources'].update(producers[binary])
rows = []
for binary, group in groups.items():
    sources = sorted(group['candidate_sources'])
    rows.append({'binary': binary, 'consumers': sorted(group['consumers']),
                 'candidate_sources': sources, 'sources_in_plan': [s for s in sources if s in queued]})
rows.sort(key=lambda row: (-len(row['consumers']), row['binary']))
result = {'scope': 'APT reported dependencies, not proof of missing artifacts or architecture eligibility; resolve versions and alternatives with Debian.',
          'packages_index_sha256': hashlib.sha256(args.packages.read_bytes()).hexdigest(),
          'inputs': inputs, 'dependencies': rows}
args.output.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'logs': len(inputs), 'dependency_names': len(rows),
                  'unmapped_names': sum(not row['candidate_sources'] for row in rows)}, indent=2))
