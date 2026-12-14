#!/usr/bin/env python3
from pathlib import Path
from debian.deb822 import Packages
import json,hashlib,subprocess,re
import argparse
p=argparse.ArgumentParser(description='Compare an installed-base manifest/reference closure with a real SPE archive; no package installation or compilation')
for name in ('base','manifest','audit','output'): p.add_argument('--'+name,type=Path,required=True)
a=p.parse_args(); b=a.base; w=a.output; w.mkdir(exist_ok=False)
manifest=json.loads(a.manifest.read_text())
audit=a.audit; ar=json.loads((audit/'receipt.json').read_text()); native=audit/'NativePackages'; assert hashlib.sha256(native.read_bytes()).hexdigest()==ar['native_packages_sha256']
with native.open() as f: records=list(Packages.iter_paragraphs(f))
repo=w/'reference-repository';repo.mkdir();(repo/'Packages').symlink_to(native)
for n in ('lists/partial','cache/archives/partial'): (w/n).mkdir(parents=True)
(w/'status').touch();(w/'sources.list').write_text('deb [trusted=yes] file:'+str(repo)+' ./\n')
opts=['-o','Dir::State::status='+str(w/'status'),'-o','Dir::State::lists='+str(w/'lists'),'-o','Dir::Cache='+str(w/'cache'),'-o','Dir::Etc::sourcelist='+str(w/'sources.list'),'-o','Dir::Etc::sourceparts=-','-o','APT::Architecture=amd64','-o','APT::Architectures::=amd64','-o','Debug::NoLocking=true','-o','APT::Install-Recommends=false','-o','APT::Install-Suggests=false']
with (w/'reference-update.log').open('w') as f: subprocess.run(['apt-get',*opts,'update'],stdout=f,stderr=subprocess.STDOUT,check=True)
seeds=sorted(set(manifest['include'])|{r['Package'] for r in records if r.get('Essential')=='yes' or r.get('Priority')=='required'})
r=subprocess.run(['apt-get',*opts,'--simulate','install',*seeds],capture_output=True,text=True);(w/'reference-solver.log').write_text(r.stdout+r.stderr);assert r.returncode==0,r.stderr
needed={m.group(1).split(':')[0] for m in re.finditer(r'^Inst (\S+)',r.stdout,re.M)};assert set(manifest['include'])<=needed
with (b/'archive/current/dists/tabor-trixie/main/binary-powerpcspe/Packages').open() as f: target={x['Package']:dict(x) for x in Packages.iter_paragraphs(f)}
retained={}
for p in (b/'work').glob('*/receipt.json'):
 try:d=json.loads(p.read_text())
 except Exception:continue
 if d.get('status') not in ('debian-packages-built-not-target-installed','frozen-debian-architecture-all-cached'):continue
 for file in d.get('packages',{}):retained.setdefault(file.split('_',1)[0],[]).append({'receipt':str(p.relative_to(b)),'file':file,'compiler':d.get('compiler'),'bootstrap':bool(d.get('bootstrap') or d.get('required_full_rebuild') or d.get('build_root_only'))})
byname={}
for r in records:byname.setdefault(r['Package'],dict(r))
rows=[]
for name in sorted(needed):
 ref=byname.get(name,{});source=ref.get('Source',name).split()[0]; rows.append({'package':name,'explicit_seed':name in manifest['include'],'status':'published' if name in target else ('retained-review-required' if name in retained else 'missing'),'source':source,'reference_architecture':ref.get('Architecture'),'reference_version':ref.get('Version'),'published_version':target.get(name,{}).get('Version'),'retained':retained.get(name,[])})
report={'scope':'Installed-base manifest plus frozen Debian Essential/Required closure solved by native amd64 APT; reference package-role inventory, not SPE installability or complete installer udeb closure','manifest_sha256':hashlib.sha256(a.manifest.read_bytes()).hexdigest(),'native_packages_sha256':ar['native_packages_sha256'],'target_archive':str((b/'archive/current').resolve().relative_to(b)),'seed_count':len(manifest['include']),'required_count':len(rows),'published_count':sum(x['status']=='published' for x in rows),'gaps':[x for x in rows if x['status']!='published'],'packages':rows,'installer_udeb_gate':'Not expanded by this installed-base reference check; frozen debian-installer package lists and platform config remain a separate required inventory'}
(w/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k not in ('packages','gaps')},indent=2));print(json.dumps(report['gaps'],indent=2))
