#!/usr/bin/env python3
"""One recorded desktop run; Debian's existing audit/build tools own resolution."""
import hashlib,json,pathlib,shutil,subprocess,time
from debian.deb822 import Sources
B=pathlib.Path('/srv/data1/tabor-build/linux-live-001')
W=B/'work/desktop-full-20261116-001-prep'
P=B/'submissions/desktop-full-20261116-001/project'
INDEX=B/'work/wide-desktop-dependency-probes-002'
AUDIT=B/'work/x-smoke-closure-20261115-001/desktop-services-dependency-audit'
state={'status':'preparing','built':False,'installed':False}
def save(): (W/'receipt.json').write_text(json.dumps(state,indent=2)+'\n')
def run(args,label):
 state['step']=label;save()
 with (W/(label+'.log')).open('w') as f:
  subprocess.run(list(map(str,args)),stdout=f,stderr=subprocess.STDOUT,check=True)
def script(name,*args): return ['python3',P/'scripts'/name,*args]
def intake(names,label,reasons=None,audit=AUDIT):
 dest=B/'work'/('desktop-full-'+label+'-20261116-001')
 args=script('plan-port-dependency-intake.py','--audit',audit,'--source-indexes',INDEX,'--output',dest)
 if names:
  rev=W/(label+'-reviewed.json');rev.write_text(json.dumps(reasons or {n:'Producer required by full Debian desktop installation' for n in names},indent=2))
  args+=['--only-producers',*names,'--reviewed-producers',rev]
 run(args,label+'-intake');return dest
def cache_register(intaked,label):
 out=B/'work'/('desktop-full-'+label+'-cache-20261116-001');cache=B/('desktop-full-'+label+'-source-cache-001')
 run(script('cache-port-dependency-sources.py','--intake',intaked,'--source-indexes',INDEX,'--cache',cache,'--output',out,'--exact-file-cdn'),label+'-cache')
 lock=json.loads((out/'sources.lock.json').read_text());rel='profiles/desktop-full-'+label+'.lock.json';shutil.copy2(out/'sources.lock.json',P/rel)
 with (intaked/'candidate-Sources').open() as f: metadata={s['Package']:s for s in Sources.iter_paragraphs(f,use_apt_pkg=False)}
 for n in lock['components']:
  if n not in builder['packages']:builder['packages'].append(n)
  builder.setdefault('package_inputs',{})[n]={'source_lock':rel,'source_cache':cache.name}
  if metadata[n]['Architecture']=='all':builder['package_inputs'][n].update(arch_only=False,indep_only=True)
 (P/'profiles/images/debian-package-builder.json').write_text(json.dumps(builder,indent=2)+'\n')
 state.setdefault('acquisition_failures',[]).extend(json.loads((out/'receipt.json').read_text()).get('failures',[]));save()
 return set(lock['components'])
try:
 save();shutil.copytree(B/'submissions/vm132-gap-20261116-002/project',P)
 builder=json.loads((P/'profiles/images/debian-package-builder.json').read_text())
 req=json.loads((W/'requirements.json').read_text())
 selected={x['source'] for x in req['packages'] if not x['installed_version']}
 state['required_sources']=sorted(selected);save()
 missing=selected-set(builder['packages'])
 if missing:cache_register(intake(sorted(missing),'desktop'),'desktop')
 available=selected & set(builder['packages'])
 # Debian's source metadata audit discovers prerequisite producers; it is not a custom resolver.
 audit=W/'requirements-audit'
 run(script('audit-sbuild-dependencies.py','--project',P,'--base',B,'--output',audit,'--reuse-native-audit',AUDIT,'--registry',P/'profiles/port-package-overrides.json','--sources',*sorted(available)),'requirements-audit')
 deps=intake(None,'prerequisites',audit=audit)
 discovered=set(json.loads((deps/'source-intake-plan.json').read_text())['components'])
 missingdeps=discovered-set(builder['packages'])
 if missingdeps:
  bounded=intake(sorted(missingdeps),'prerequisites-selected',audit=audit)
  cache_register(bounded,'prerequisites')
 available|=discovered & set(builder['packages'])
 state['prerequisite_sources']=sorted(discovered);state['unavailable_sources']=sorted((selected|discovered)-set(builder['packages']));save()
 scopefile=P/'profiles/port-build-scope.json';scope=json.loads(scopefile.read_text())
 state['superseded_scope_deferrals']={n:scope['deferred_candidates'].pop(n) for n in sorted(available) if n in scope.get('deferred_candidates',{})}
 scopefile.write_text(json.dumps(scope,indent=2)+'\n')
 plan=json.loads((P/'profiles/sbuild/vm132-gap-20261116-002.json').read_text())
 plan.update(packages=sorted(available),bootstrap_packages=[],force_full_rebuild=[],concurrency=4,run_prefix='desktop-full-20261116-001',unit_prefix='desktop-full-001-build',scope='Full Debian E/X/login/audio requirements and Debian-reported build prerequisites; fall through independent failures',build_jobs={n:4 for n in available})
 # Pure data packages need Debian's native -A path, not a target -B attempt.
 indep=[]
 for n in sorted(available):
  inputs=builder.get('package_inputs',{}).get(n,{})
  if inputs.get('indep_only'):indep.append(n)
 plan['packages']=sorted(available-set(indep))
 (P/'profiles/sbuild/desktop-full-20261116-001.json').write_text(json.dumps(plan,indent=2)+'\n')
 state.update(status='waiting-for-predecessor',cross_sources=len(plan['packages']),independent_sources=len(indep));save()
 predecessor=B/'work/vm132-gap-20261116-002/receipt.json'
 while json.loads(predecessor.read_text()).get('status')=='running':time.sleep(15)
 # Do not overlap any existing workers, including independent controllers.
 while any(subprocess.run(['systemctl','is-active','--quiet',u]).returncode==0 for u in ['tabor-port-pipeline','tabor-port-pipeline-next','tabor-indep-batch']):time.sleep(15)
 if indep:
  ia=W/'independent-audit'
  run(script('audit-sbuild-dependencies.py','--project',P,'--base',B,'--output',ia,'--reuse-native-audit',AUDIT,'--registry',P/'profiles/port-package-overrides.json','--indep-only','--sources',*indep),'independent-audit')
  ip=dict(plan,packages=indep,build_mode='indep',initial_audit=str(ia.relative_to(B)),initial_audit_sha256=hashlib.sha256((ia/'receipt.json').read_bytes()).hexdigest(),run_prefix='desktop-full-indep-20261116-001',unit_prefix='desktop-full-indep-001')
  ipath=P/'profiles/sbuild/desktop-full-indep-20261116-001.json';ipath.write_text(json.dumps(ip,indent=2)+'\n')
  run(script('run-ready-sbuild-batch.py','--project',P,'--base',B,'--plan',ipath,'--output',B/'work/desktop-full-indep-20261116-001'),'independent-builds')
 state['status']='building';save()
 run(script('run-port-build.py','--project',P,'--base',B,'--plan',P/'profiles/sbuild/desktop-full-20261116-001.json','--native-audit',AUDIT,'--output',B/'work/desktop-full-20261116-001'),'cross-builds')
 state['status']='finished-review-fallout';save()
except BaseException as e:
 state.update(status='failed',error=str(e));save();raise
