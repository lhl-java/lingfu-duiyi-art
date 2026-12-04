"""Isolated Dec4 Frost attack/exit packaging using the existing pixel-exact pipeline."""
import argparse
import json
import sys
from pathlib import Path
import package_shuangmeijianshi_candidate as base

ROOT=base.ROOT
ACTION=None

def paths(action):
    assert action in ['attack','exit']
    rec=f'records/continuation-20261204/frost-{action}'
    plans=sorted((ROOT/rec).glob('runtime-plan-v*.json'),key=lambda p:int(p.stem.rsplit('-v',1)[1]))
    plan=plans[-1].relative_to(ROOT).as_posix()
    version=int(plans[-1].stem.rsplit('-v',1)[1])
    prefix=f'qa/continuation-20261204/frost-{action}/{action}'+(f'-runtime-v{version}' if version>3 else '')
    return dict(plan=plan,prefix=prefix,
        source=f'animations/{base.EID}/front3q/{action}/source',
        output=f'delivery/animations/{base.EID}/front3q/{action}',
        measure=prefix+'-native-measurements.json',obs=prefix+'-manual-observation.json',
        qa=prefix+'-candidate.json',reg=prefix+'-registration.json',refs=rec+'/reference-list.json',
        refmd=rec+'/reference-list.md',review=rec+'/review-items.json',owned=rec+'/owned-files.json')

def protected(action):
    plan=base.read(paths(action)['plan'])
    files={paths(action)['plan'],plan['sharedRootRegistration'],
        'scripts/capture_frost_actions_dec4.py','scripts/package_frost_actions_dec4.py',
        'scripts/package_shuangmeijianshi_candidate.py'}
    for f in plan['frames']:
        g=base.read(f['source']+'.generation.json')
        files.update([f['source'],f['source']+'.generation.json',f['prompt'],
            f['referenceInputRecord'],g['evidence']['receipt'],g['generationPlan']])
        files.update(r['path'] for r in g['references'])
    files.update(base.rel(p) for p in (ROOT/f'records/continuation-20261204/frost-{action}').glob('*call*.json'))
    return [dict(path=p,sha256=base.sha(p)) for p in sorted(files)]

base.paths=paths
base.protected=protected

def verify(action):
    path=ROOT/'scripts/verify_shuangmeijianshi_candidate.py'
    saved=sys.argv;sys.argv=[str(path),action]
    try:exec(compile(path.read_text(encoding='utf-8-sig'),str(path),'exec'),{'__name__':'__main__'})
    finally:sys.argv=saved

def owned(action):
    ps=paths(action);files=set();rec=f'records/continuation-20261204/frost-{action}'
    for directory in [rec,f'qa/continuation-20261204/frost-{action}',
            f'previews/continuation-20261204/frost-{action}',ps['output'],ps['source']]:
        files.update(base.rel(p) for p in (ROOT/directory).rglob('*') if p.is_file())
    files.update(['scripts/capture_frost_actions_dec4.py','scripts/package_frost_actions_dec4.py'])
    wrapper=f'records/continuation-20261204/review-frost-{action}-items.json'
    if (ROOT/wrapper).exists():files.add(wrapper)
    files.discard(ps['owned'])
    dependencies=['art/characters/collectible-f01-minion-07-master-v1.png',
        'delivery/characters/collectible-f01-minion-07/master.png',
        'records/continuation-20261127/shuangmeijianshi-registration-plan.json',
        'scripts/package_shuangmeijianshi_candidate.py','scripts/verify_shuangmeijianshi_candidate.py',
        'delivery/fonts/NotoSansSC-Variable.ttf']
    base.write(ps['owned'],dict(entityId=base.EID,entityName='霜眉剑师',actionId=action,
        recordedAt=base.stamp(),fileCount=len(files),files=[dict(path=p,absolutePath=str(ROOT/p),
            bytes=(ROOT/p).stat().st_size,sha256=base.sha(p)) for p in sorted(files)],
        dependencies=[dict(path=p,sha256=base.sha(p)) for p in dependencies],
        scope='Dec4 Frost action-specific production only; no global inventory/Git writes.',
        status='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started',
        newAcceptedActions=0))
    print(json.dumps(dict(action=action,owned=ps['owned'],fileCount=len(files),sha256=base.sha(ps['owned']))))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['attack','exit']);p.add_argument('mode',choices=['inspect','package','verify','owned']);a=p.parse_args()
    (ROOT/Path(paths(a.action)['prefix']).parent).mkdir(parents=True,exist_ok=True)
    if a.mode=='inspect':base.inspect(a.action)
    elif a.mode=='package':base.package(a.action)
    elif a.mode=='verify':verify(a.action)
    else:owned(a.action)
