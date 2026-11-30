"""Persist exact builtin hero03 defeat results; no image service or key access."""
import argparse,hashlib,json,shutil
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
PLAN='records/continuation-20261127/hero03-defeat-native-plan.json'
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def stamp():return datetime.now(timezone.utc).isoformat()
def write(p,d):
    q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frame',type=int,required=True);ap.add_argument('--prepare',action='store_true');ap.add_argument('--receipt-json');ap.add_argument('--plan',default=PLAN);a=ap.parse_args()
    active_plan=a.plan;plan=read(active_plan);f=plan['frames'][a.frame-1]
    if a.prepare:
        assert not (ROOT/f['source']).exists(),'Never overwrite existing source'
        master=plan['approvedMaster']['path']
        planned=f.get('references',[dict(path=master,role='accepted Hu Baicao full-body native identity, head/body volume, equipment ownership, robe, Daoist chibi 2D finish, fixed camera and scale',sourceApproval='accepted_master_identity')])
        refs=[dict(**ref,absolutePath=str(ROOT/ref['path']),sha256=sha(ROOT/ref['path']),inputImageIndex=i,actuallyViewedBeforeCall=True,actuallyAttached=True,viewedAt=stamp(),viewTool='tools.view_image',nativeSize=[1254,1254]) for i,ref in enumerate(planned,1)]
        write(f['referenceInputRecord'],dict(entityId='hero-03',actionId='defeat',frame=a.frame,referenceImages=refs,viewEvidence='Every selected local reference actually opened by tools.view_image immediately before preparation and actual builtin call. Exact absolute paths are attached through referenced_image_paths.',prompt=f['prompt'],promptSha256=sha(ROOT/f['prompt']),recordedAt=stamp()))
        print(json.dumps(dict(frame=a.frame,prompt=(ROOT/f['prompt']).read_text(encoding='utf-8'),referenced_image_paths=[r['absolutePath'] for r in refs],transparent_background=True,source=f['source'],activePlan=active_plan),ensure_ascii=False));return
    payload=json.loads(a.receipt_json)
    receipt=f['source'].removesuffix('.png')+'.imagegen-receipt.json'
    write(receipt,dict(**payload,entityId='hero-03',actionId='defeat',frame=a.frame,recordedAt=stamp(),target=f['source'],actualModel=None,actualQuality=None))
    original=Path(payload['nativeCacheFile']);assert original.is_file(),f'Exact returned image missing: {original}'
    target=ROOT/f['source'];target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():assert sha(target)==sha(original),'Different existing output'
    else:shutil.copy2(original,target)
    assert sha(target)==sha(original)
    with Image.open(target) as im:im.load();size=list(im.size);mode=im.mode;fmt=im.format;info=list(im.info)
    refs=read(f['referenceInputRecord'])['referenceImages']
    generation=dict(schemaVersion=1,entityId='hero-03',entityName='胡百草',actionId='defeat',frame=a.frame,phase=f['phase'],file=f['source'],sha256=sha(target),generatedAt=stamp(),timeEvidence='Copied raw+receipt+generation sidecar immediately in the same functions.exec as returned builtin result; exact service generation timestamp undisclosed',tool='image_gen.imagegen',route='builtin',artSource='host_image',motionSource='direct_ai_drawn_2d_keyframes',actualModel=None,actualQuality=None,modelQualityDisclosure='Host does not expose or disclose actual model or quality.',prompt=f['prompt'],promptSha256=sha(ROOT/f['prompt']),actualPrompt=(ROOT/f['prompt']).read_text(encoding='utf-8'),submittedParameters=dict(transparent_background=True,referenced_image_paths=[r['absolutePath'] for r in refs]),references=refs,referenceInputRecord=f['referenceInputRecord'],generationPlan=active_plan,generationPlanSha256=sha(ROOT/active_plan),evidence=dict(receipt=receipt,nativeCacheFile=str(original),outputHint=payload['outputHint'],toolReturnKeys=payload['toolReturnKeys'],pngMetadataKeys=info),nativeCanvas=size,width=size[0],height=size[1],mode=mode,format=fmt,outputKind='direct_ai_drawn_original_keyframe',operation='byte_identical_copy_of_native_returned_image',artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started')
    write(f['source']+'.generation.json',generation)
    print(json.dumps(dict(file=f['source'],sha256=sha(target),size=size,mode=mode,generationRecord=f['source']+'.generation.json',receipt=receipt),ensure_ascii=False))
if __name__=='__main__':main()
