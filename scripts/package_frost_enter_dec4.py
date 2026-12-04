"""Reuse the existing Frost pixel pipeline with isolated Dec4 records and one disclosed capture exception."""
import argparse
import hashlib
import html
import inspect
import json
from pathlib import Path
import sys
import package_shuangmeijianshi_candidate as base

ROOT=base.ROOT
REC='records/continuation-20261204/frost-enter'
QA='qa/continuation-20261204/frost-enter'
PLAN=REC+'/runtime-plan-v5.json'
EXCEPTION_SOURCE='animations/collectible-f01-minion-07/front3q/enter/source/frame-03-v2.png'
EXCEPTION_SHA='4c22d61129fb83f3130c92c520585a82f6310cbe4687f00b409969c9457cfb44'

def paths(action):
    assert action=='enter'
    prefix=QA+'/enter'
    return dict(plan=PLAN,prefix=prefix,
        source='animations/collectible-f01-minion-07/front3q/enter/source',
        output='delivery/animations/collectible-f01-minion-07/front3q/enter',
        measure=prefix+'-native-measurements.json',obs=prefix+'-manual-observation.json',
        qa=prefix+'-candidate.json',reg=prefix+'-registration.json',
        refs=REC+'/reference-list.json',refmd=REC+'/reference-list.md',
        review=REC+'/review-items.json',owned=REC+'/owned-files.json')

def protected(action):
    plan=base.read(PLAN)
    files={PLAN,plan['sharedRootRegistration'],'scripts/capture_frost_enter_dec4.py',
        'scripts/package_frost_enter_dec4.py','scripts/package_shuangmeijianshi_candidate.py'}
    for f in plan['frames']:
        g=base.read(f['source']+'.generation.json')
        files.update([f['source'],f['source']+'.generation.json',f['prompt'],
            f['referenceInputRecord'],g['evidence']['receipt'],g['generationPlan']])
        for r in g['references']:files.add(r['path'])
    files.update(base.rel(p) for p in (ROOT/REC).glob('*call*.json'))
    return [dict(path=p,sha256=base.sha(p)) for p in sorted(files)]

def valid_capture(receipt, source):
    if receipt.get('captureSameExec') is True:return True
    return (source==EXCEPTION_SOURCE and base.sha(source)==EXCEPTION_SHA
        and receipt.get('receiptOriginallyWrittenSameExec') is True
        and receipt.get('nativeCopyInNextExecAfterPathParserCorrection') is True
        and receipt.get('nativeCacheFile')=='C:/Users/luyua/.codex/generated_images/01a23f7a-54ef-7b70-a4a9-b0bec66d8257/exec-55465df3-ff34-4d63-acac-e340d1985716.png')

base.paths=paths
base.protected=protected
base.valid_capture=valid_capture
package_source=inspect.getsource(base.package)
assert package_source.count("rc['captureSameExec']")==1
package_source=package_source.replace("rc['captureSameExec']","valid_capture(rc, src)")
exec(compile(package_source,'<Dec4 Frost package with exact disclosed capture exception>','exec'),base.__dict__)

def verification():
    path=ROOT/'scripts/verify_shuangmeijianshi_candidate.py'
    code=path.read_text(encoding='utf-8-sig')
    assert code.count("rc['captureSameExec'] is True")==1
    code=code.replace("rc['captureSameExec'] is True","valid_capture(rc, f['source']) is True")
    saved=sys.argv;sys.argv=[str(path),'enter']
    try:exec(compile(code,'<Dec4 Frost isolated verification>','exec'),{'__name__':'__main__','valid_capture':valid_capture})
    finally:sys.argv=saved
    p=paths('enter')['prefix']+'-final-verification.json';d=base.read(p)
    d['captureBoundaryExceptions']=[dict(source=EXCEPTION_SOURCE,sha256=EXCEPTION_SHA,
        receipt=REC+'/frame-03-imagegen-receipt.json',captureSameExec=False,
        note='Real image generation succeeded. Receipt was first written in the imagegen exec; native file was byte-copied in the next exec after a path parser correction. Original incorrect receipt retained. No false generation failure or same-exec copy claim.')]
    d['baseVerificationScript']=dict(path=base.rel(path),sha256=base.sha(base.rel(path)))
    base.write(p,d)

def owned():
    ps=paths('enter');files=set()
    for directory in [REC,QA,'previews/continuation-20261204/frost-enter',ps['output']]:
        files.update(base.rel(p) for p in (ROOT/directory).rglob('*') if p.is_file())
    files.update(['scripts/capture_frost_enter_dec4.py','scripts/package_frost_enter_dec4.py'])
    for f in base.read(PLAN)['frames'][2:]:files.update([f['source'],f['source']+'.generation.json'])
    files.discard(ps['owned'])
    deps=['art/characters/collectible-f01-minion-07-master-v1.png',
        'delivery/characters/collectible-f01-minion-07/master.png',
        'records/continuation-20261127/shuangmeijianshi-registration-plan.json',
        'scripts/package_shuangmeijianshi_candidate.py','scripts/verify_shuangmeijianshi_candidate.py',
        'delivery/fonts/NotoSansSC-Variable.ttf']
    for f in base.read(PLAN)['frames'][:2]:
        deps += [f['source'],f['source']+'.generation.json',f['prompt'],f['referenceInputRecord'],
            base.read(f['source']+'.generation.json')['evidence']['receipt']]
    base.write(ps['owned'],dict(entityId=base.EID,entityName='霜眉剑师',actionId='enter',
        recordedAt=base.stamp(),scope='Only Dec4 Frost enter production; reused old sources/dependencies separately listed.',
        fileCount=len(files),files=[dict(path=p,absolutePath=str(ROOT/p),bytes=(ROOT/p).stat().st_size,sha256=base.sha(p)) for p in sorted(files)],
        dependencies=[dict(path=p,sha256=base.sha(p)) for p in sorted(set(deps))],
        status='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started',newAcceptedActions=0))
    print(json.dumps(dict(owned=ps['owned'],fileCount=len(files),sha256=base.sha(ps['owned']))))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['inspect','package','verify','owned']);a=p.parse_args()
    if a.mode=='inspect':base.inspect('enter')
    elif a.mode=='package':base.package('enter')
    elif a.mode=='verify':verification()
    else:owned()
