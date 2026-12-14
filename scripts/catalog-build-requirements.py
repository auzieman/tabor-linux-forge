#!/usr/bin/env python3
"""Catalog every active declared dependency group; Debian dose/APT still own readiness."""
import argparse, hashlib, json, subprocess
from pathlib import Path
from debian.deb822 import Packages, Sources, PkgRelation
p=argparse.ArgumentParser(description=__doc__)
for key in ('sources','native','target','queue','registry','output'):
 p.add_argument('--'+key,type=Path,required=True)
p.add_argument('--requests',type=Path,help='Recorded patched DSC build requests from the audited batch')
a=p.parse_args()
queue=json.loads(a.queue.read_text())['packages']
registry=json.loads(a.registry.read_text()).get('packages',{})
with a.sources.open() as f: sources={x['Package']:x for x in Sources.iter_paragraphs(f,use_apt_pkg=False)}
def index(path):
 out={}
 with path.open() as f:
  for x in Packages.iter_paragraphs(f,use_apt_pkg=False):
   for n in [x['Package']]+[v['name'] for g in (PkgRelation.parse_relations(x['Provides']) if x.get('Provides') else []) for v in g]:out.setdefault(n,[]).append(x)
 return out
native=index(a.native);target=index(a.target)
requests = {}
if a.requests:
 receipt=json.loads((a.requests.parent/'receipt.json').read_text())
 assert hashlib.sha256(a.requests.read_bytes()).hexdigest()==receipt['build_requests_sha256']
 requests={x['source']:x for x in json.loads(a.requests.read_text())['requests']}

reduce_program='''use Dpkg::Deps qw(deps_parse); use JSON::PP; local $/; my $r=decode_json(<STDIN>); my $d=deps_parse($r->{deps},build_dep=>1,reduce_arch=>1,host_arch=>$r->{host},build_arch=>$r->{build},reduce_profiles=>1,build_profiles=>$r->{profiles}); die "dependency parse failed" unless defined $d; print $d->output;'''
rows=[];new={};ambiguous=[];not_audited=[]
for name in queue:
 if name not in sources:
  not_audited.append(name);continue
 s=sources[name];options=registry.get(name,{})
 request=requests.get(name)
 if a.requests and not request:
  not_audited.append(name);continue
 if request:
  from debian.deb822 import Dsc
  dsc=(a.requests.parent/request['dsc']).resolve()
  assert dsc.is_relative_to(a.requests.parent.resolve())
  assert hashlib.sha256(dsc.read_bytes()).hexdigest()==request['sha256']
  with dsc.open() as stream:s=Dsc(stream)
 profiles=(request['profiles'] if request else options.get('build_profiles','cross,nocheck')).split(',')
 mode=request.get('binary_mode','arch-and-indep') if request else 'arch-and-indep'
 host=request.get('host_architecture','powerpcspe') if request else 'powerpcspe'
 build=request.get('build_architecture','amd64') if request else 'amd64'
 fields=['Build-Depends']
 if mode!='indep-only':fields.append('Build-Depends-Arch')
 if mode!='arch-only-binnmu':fields.append('Build-Depends-Indep')
 # Audited DSCs already include registry additions; do not append them twice.
 extras=[] if request else options.get('extra_build_depends',[])
 deps=', '.join([s[k] for k in fields if s.get(k)]+extras)
 if not deps:continue
 reduced=subprocess.check_output(['perl','-e',reduce_program],input=json.dumps({'deps':deps,'profiles':profiles,'host':host,'build':build}),text=True)
 for group in PkgRelation.parse_relations(reduced):
  alternatives=[]
  for dep in group:
   n=dep['name'];q=dep.get('archqual');nr=native.get(n,[]);tr=(native if host==build else target).get(n,[])
   native_ok=bool(nr) and (q=='native' or any(x.get('Architecture')=='all' or x.get('Multi-Arch')=='foreign' or (q=='any' and x.get('Multi-Arch')=='allowed') for x in nr))
   target_ok=q!='native' and bool(tr)
   producers=sorted({x.get('Source',x['Package']).split()[0] for x in nr})
   alternatives.append({'binary':n,'qualifier':q,'version':dep.get('version'),'inventory_present':native_ok or target_ok,'producer_candidates':producers})
  missing=not any(x['inventory_present'] for x in alternatives)
  row={'consumer':name,'host_architecture':host,'profiles':profiles,'alternatives':alternatives,'missing_from_inventory':missing}
  rows.append(row)
  if missing:
   choices=set(x for alt in alternatives for x in alt['producer_candidates'])
   if len(choices)==1:
    src=next(iter(choices))
    if src not in queue:new.setdefault(src,[]).append(name+': '+ ' | '.join(x['binary'] for x in alternatives))
   else:ambiguous.append(row)
r={'scope':'Declared active full build dependencies including independent outputs and override dependencies for selected source queue; presence is NOT version/coinstallation readiness. Alternatives retained; Debian dose/APT remain authoritative.', 'sources':queue,'groups':rows,'missing_producers_not_queued':new,'alternative_or_unmapped_review':ambiguous}
r['sources_without_current_request']=not_audited
r['input_sha256']={str(path.name):hashlib.sha256(path.read_bytes()).hexdigest() for path in [a.sources,a.native,a.target,a.queue,a.registry]+([a.requests] if a.requests else [])}
a.output.mkdir(exist_ok=False)
(a.output/'catalog.json').write_text(json.dumps(r,indent=2)+'\n')
(a.output/'reviewed-producers.json').write_text(json.dumps({k:'; '.join(v) for k,v in new.items()},indent=2)+'\n')
print(json.dumps({'sources':len(queue),'declared_groups':len(rows),'missing_groups':sum(x['missing_from_inventory'] for x in rows),'unqueued_producers':list(new),'alternative_or_unmapped_groups':len(ambiguous)}))
