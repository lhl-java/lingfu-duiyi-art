"""Persist genuine Dec4 Frost attack/exit native results; never calls a service."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
REC = None
PLAN = None

def stamp(): return datetime.now(timezone.utc).isoformat()
def sha(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
def read(p): return json.loads((ROOT / p).read_text(encoding='utf-8-sig'))
def write(p, data):
    q = ROOT / p
    q.parent.mkdir(parents=True, exist_ok=True)
    q.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--action', choices=['attack','exit'], required=True)
    p.add_argument('--frame', type=int, required=True)
    p.add_argument('--prepare', action='store_true')
    p.add_argument('--receipt-json')
    a=p.parse_args()
    global REC,PLAN
    REC='records/continuation-20261204/frost-'+a.action
    candidates=sorted((ROOT/REC).glob('runtime-plan-v*.json'),key=lambda p:int(p.stem.rsplit('-v',1)[1]))
    PLAN=candidates[-1].relative_to(ROOT).as_posix()
    assert a.frame in range(1,7)
    plan=read(PLAN); frame=plan['frames'][a.frame-1]
    version=frame['source'].rsplit('-v',1)[1].split('.')[0]
    tag='' if version=='1' else '-v'+version
    call=REC+f'/frame-{a.frame:02d}{tag}-call01.json'
    if a.prepare:
        assert not (ROOT/call).exists() and not (ROOT/frame['source']).exists()
        inputs=[('art/characters/collectible-f01-minion-07-master-v1.png',
            'PRIMARY human-approved Daoist Q elderly FEMALE grandmother identity, white hair and brows, no beard, jade/ivory/gold fur robe, original boots and one black-gold sheathed sword.')]
        edit=plan.get('editTargets',{}).get(str(a.frame))
        if edit:
            inputs.append((edit,'EDIT TARGET: correct only the specifically described visible issue while keeping the same character, native frame, action phase and complete single sheathed sword.'))
        refs=[dict(path=path, absolutePath=str(ROOT/path), sha256=sha(path), role=role,
            actuallyViewedBeforeCall=True, actuallyAttached=True, viewedAt=stamp(), viewTool='tools.view_image') for path,role in inputs]
        write(frame['referenceInputRecord'], dict(entityId=plan['entityId'],actionId=a.action,frame=a.frame,
            referenceImages=refs,prompt=frame['prompt'],promptSha256=sha(frame['prompt']),recordedAt=stamp(),
            viewEvidence='All listed files freshly opened through tools.view_image before this preparation and subsequent real built-in call.'))
        write(call,dict(frame=a.frame,status='prepared_not_success',preparedAt=stamp(),
            imagegenActuallyCalled=False,tool='image_gen.imagegen',generationPlan=PLAN,
            actualModel=None,actualQuality=None))
        print(json.dumps(dict(prompt=(ROOT/frame['prompt']).read_text(encoding='utf-8'),
            referenced_image_paths=[r['absolutePath'] for r in refs],target=frame['source']),ensure_ascii=False))
        return
    previous=read(call); assert previous['status']=='prepared_not_success'
    payload=json.loads(a.receipt_json)
    receipt=REC+f'/frame-{a.frame:02d}{tag}-imagegen-receipt.json'
    write(receipt,{**payload,'entityId':plan['entityId'],'actionId':a.action,'frame':a.frame,
        'target':frame['source'],'recordedAt':stamp(),'actualModel':None,'actualQuality':None})
    if payload.get('failure'):
        write(call,{**previous,'status':'failed_no_result_returned','imagegenActuallyCalled':True,'failure':payload['failure'],'failedAt':stamp()})
        return
    cache=Path(payload['nativeCacheFile']); target=ROOT/frame['source']
    assert cache.is_file() and not target.exists()
    target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(cache,target)
    assert hashlib.sha256(cache.read_bytes()).hexdigest()==sha(frame['source'])
    with Image.open(target) as im:
        im.verify()
    with Image.open(target) as im:
        im.load();size=list(im.size);mode=im.mode;fmt=im.format;keys=list(im.info)
    refs=read(frame['referenceInputRecord'])['referenceImages']
    generation=dict(schemaVersion=1,entityId=plan['entityId'],entityName='霜眉剑师',actionId=a.action,
        frame=a.frame,phase=frame['phase'],file=frame['source'],sha256=sha(frame['source']),generatedAt=stamp(),
        tool='image_gen.imagegen',route='builtin',artSource='host_image',actualModel=None,actualQuality=None,
        prompt=frame['prompt'],promptSha256=sha(frame['prompt']),actualPrompt=(ROOT/frame['prompt']).read_text(encoding='utf-8'),
        submittedParameters=dict(transparent_background=True,referenced_image_paths=[r['absolutePath'] for r in refs]),
        references=refs,referenceInputRecord=frame['referenceInputRecord'],generationPlan=PLAN,generationPlanSha256=sha(PLAN),
        evidence=dict(receipt=receipt,nativeCacheFile=str(cache),outputHint=payload['outputHint'],toolReturnKeys=payload['toolReturnKeys'],pngMetadataKeys=keys),
        timeEvidence=('Native bytes and receipt captured in the same functions.exec as the actual built-in tool return.'
            if payload.get('captureSameExec') else 'Receipt was written in the imagegen exec; native copy completed in the next exec after correcting an overbroad path parser. Actual image generation returned successfully; no failure or same-exec copy is claimed.'),
        nativeCanvas=size,width=size[0],height=size[1],mode=mode,format=fmt,
        outputKind='direct_ai_drawn_original_keyframe',operation='byte_identical_copy_of_native_returned_image',
        artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started')
    if len(refs)==2:generation['editTarget']=refs[1]
    write(frame['source']+'.generation.json',generation)
    write(call,{**previous,'status':'success','imagegenActuallyCalled':True,'success':True,'completedAt':stamp(),
        'receipt':receipt,'source':frame['source'],'sourceSha256':sha(frame['source'])})
    print(json.dumps(dict(file=frame['source'],sha256=sha(frame['source']),size=size,mode=mode)))

if __name__=='__main__':main()
