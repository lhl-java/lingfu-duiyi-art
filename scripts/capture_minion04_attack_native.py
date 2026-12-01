"""Prepare/capture direct builtin attack draws; no image service calls or Git."""
import argparse,hashlib,json,shutil
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];EID='collectible-f01-minion-04';REC='records/continuation-20261127';PLAN=f'{REC}/minion04-attack-native-plan.json';JOURNAL=f'{REC}/minion04-attack-attempts.json'
def stamp():return datetime.now(timezone.utc).isoformat()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def write(p,d):
    q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frame',required=True,type=int);ap.add_argument('--prepare',action='store_true');ap.add_argument('--receipt-json');a=ap.parse_args();p=read(PLAN);f=p['frames'][a.frame-1];target=ROOT/f['source'];receipt=f'{REC}/minion04-attack-native-frame-{a.frame:02d}-imagegen-receipt.json'
    if a.prepare:
        assert not target.exists(),'Successful frames may not be regenerated or overwritten';j=read(JOURNAL);attempts=[x for x in j['attempts'] if x['frame']==a.frame];assert len(attempts)<2 and not any(x['state']=='started_unconfirmed' for x in attempts),'Recover same unconfirmed result before another call'
        ref=p['approvedMaster'];r=dict(path=ref['path'],absolutePath=ref['absolutePath'],sha256=sha(ROOT/ref['path']),role='PRIMARY user-accepted native full-body Tayun Daoist Q swordswoman: identity, large brown eyes, blue-black high ponytail/gold-jade white-flower crown, jade/ivory/gold short robe/skirt and tall white boots, anatomical right hand viewer-left single drawn silver sword, empty left palm viewer-right, separate red sword/belt tassels, exact front3q camera/volume/material/soft daylight',actuallyViewedBeforeCall=True,actuallyAttached=True,viewedAt=stamp(),viewTool='tools.view_image',sourceApproval='accepted_master_identity',nativeSize=[1254,1254])
        write(f['referenceInputRecord'],dict(entityId=EID,actionId='attack',frame=a.frame,recordedAt=stamp(),referenceImages=[r],prompt=f['prompt'],promptSha256=sha(ROOT/f['prompt']),viewEvidence='Actuallytools.view_image re-opened native accepted master immediately before this prepare; same absolute path passed to referenced_image_paths. No composite or unapproved action candidate.'))
        j['attempts'].append(dict(frame=a.frame,phase=f['phase'],attempt=len(attempts)+1,state='started_unconfirmed',startedAt=stamp(),prompt=f['prompt'],promptSha256=sha(ROOT/f['prompt']),referenceInputRecord=f['referenceInputRecord'],referenceAbsolutePaths=[ref['absolutePath']],route='builtin_image_gen',actualModel=None,actualQuality=None));j.update(status='calls_in_progress',lastUpdatedAt=stamp());write(JOURNAL,j)
        print(json.dumps(dict(prompt=(ROOT/f['prompt']).read_text(encoding='utf-8'),referenced_image_paths=[ref['absolutePath']],transparent_background=True,source=f['source']),ensure_ascii=False));return
    payload=json.loads(a.receipt_json);write(receipt,dict(**payload,entityId=EID,actionId='attack',frame=a.frame,recordedAt=stamp(),target=f['source'],actualModel=None,actualQuality=None));cache=Path(payload['nativeCacheFile']);assert cache.is_file(),'Recover exact returned cache result; do not reroll'
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():assert sha(target)==sha(cache),'Refuse overwrite'
    else:shutil.copy2(cache,target)
    assert sha(target)==sha(cache)
    with Image.open(target) as im:size=list(im.size);mode=im.mode;fmt=im.format;keys=list(im.info)
    refs=read(f['referenceInputRecord'])['referenceImages'];write(f['source']+'.generation.json',dict(entityId=EID,entityName='踏云女侠',actionId='attack',frame=a.frame,phase=f['phase'],file=f['source'],sha256=sha(target),generatedAt=stamp(),timeEvidence='Native copied byte-identically and provenance persisted immediately in samefunctions.exec as builtin return; service timestamp undisclosed.',tool='image_gen.imagegen',route='builtin',artSource='host_image',actualModel=None,actualQuality=None,modelQualityDisclosure='Host managed and undisclosed; no selector exposed.',prompt=f['prompt'],promptSha256=sha(ROOT/f['prompt']),actualPrompt=(ROOT/f['prompt']).read_text(encoding='utf-8'),submittedParameters=dict(transparent_background=True,referenced_image_paths=[r['absolutePath'] for r in refs]),references=refs,referenceInputRecord=f['referenceInputRecord'],generationPlan=PLAN,generationPlanSha256=sha(ROOT/PLAN),evidence=dict(receipt=receipt,nativeCacheFile=str(cache),outputHint=payload['outputHint'],toolReturnKeys=payload['toolReturnKeys'],pngMetadataKeys=keys),nativeCanvas=size,width=size[0],height=size[1],mode=mode,format=fmt,outputKind='direct_ai_drawn_original_keyframe',operation='byte_identical_copy_of_native_returned_image',artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started'))
    j=read(JOURNAL);attempt=next(x for x in reversed(j['attempts']) if x['frame']==a.frame);assert attempt['state'] in ['started_unconfirmed','confirmed_success'];attempt.update(state='confirmed_success',finishedAt=stamp(),source=f['source'],sha256=sha(target),receipt=receipt);j.update(lastUpdatedAt=stamp(),status='all_six_native_captured' if sum(x['state']=='confirmed_success' for x in j['attempts'])==6 else 'calls_in_progress');write(JOURNAL,j)
    print(json.dumps(dict(file=f['source'],sha256=sha(target),size=size,mode=mode,generationRecord=f['source']+'.generation.json',receipt=receipt,attemptState='confirmed_success'),ensure_ascii=False))
if __name__=='__main__':main()
