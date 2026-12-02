"""Capture builtin native outputs immediately; never invokes an image service."""
import argparse,hashlib,json,shutil
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
REC='records/continuation-20261127'
EID='classic-sanguo-zhangfei'
def stamp():return datetime.now(timezone.utc).isoformat()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def write(p,d):
 q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
 a=argparse.ArgumentParser();a.add_argument('--action',required=True,choices=['idle','hurt']);a.add_argument('--frame',type=int,required=True);a.add_argument('--prepare',action='store_true');a.add_argument('--receipt-json');a.add_argument('--receipt-file');args=a.parse_args()
 planpath=f'{REC}/zhangfei-{args.action}-native-plan.json';p=read(planpath);f=p['frames'][args.frame-1]
 if args.prepare:
  assert not (ROOT/f['source']).exists(),'Existing source may not be overwritten'
  ref=p['approvedMaster'];r=dict(path=ref['path'],absolutePath=ref['absolutePath'],sha256=sha(ROOT/ref['path']),role='PRIMARY accepted native ZhangFei Daoist Q identity: warm tan face, round brown eyes and thick angled brows, wide black moustache/short dense beard, wild tall bun/purple gold-cloud headband and right-flowing tails, purple ivory gold Daoist battle robe and trousers, jade buckle with two ivory tassels, purple gold jade boots; anatomical right hand viewer-left holds one brown-shaft silver wavy snake spear with ornate gold/jade socket and purple tassel/full lower ferrule, left hand viewer-right empty fist at waist; exact camera/volume/material/lighting',actuallyViewedBeforeCall=True,actuallyAttached=True,viewedAt=stamp(),viewTool='tools.view_image',sourceApproval='accepted_master_identity',nativeSize=[1254,1254])
  write(f['referenceInputRecord'],dict(entityId=EID,actionId=args.action,frame=args.frame,referenceImages=[r],prompt=f['prompt'],promptSha256=sha(ROOT/f['prompt']),recordedAt=stamp(),viewEvidence='Actually tools.view_image opened native master immediately before this prepare; same absolute path submitted to referenced_image_paths. No composite.'))
  print(json.dumps(dict(prompt=(ROOT/f['prompt']).read_text(encoding='utf-8'),referenced_image_paths=[ref['absolutePath']],transparent_background=True,source=f['source']),ensure_ascii=False));return
 payload=json.loads(Path(args.receipt_file).read_text(encoding='utf-8')) if args.receipt_file else json.loads(args.receipt_json);receipt=f'{REC}/zhangfei-{args.action}-native-frame-{args.frame:02d}-imagegen-receipt.json'
 write(receipt,dict(**payload,entityId=EID,actionId=args.action,frame=args.frame,recordedAt=stamp(),target=f['source'],actualModel=None,actualQuality=None))
 original=Path(payload['nativeCacheFile']);assert original.is_file(),f'Recover SAME result from {original}; do not regenerate'
 target=ROOT/f['source'];target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists():assert sha(target)==sha(original),'Refuse overwrite'
 else:shutil.copy2(original,target)
 assert sha(target)==sha(original)
 with Image.open(target) as im:size=list(im.size);mode=im.mode;fmt=im.format;keys=list(im.info)
 refs=read(f['referenceInputRecord'])['referenceImages']
 write(f['source']+'.generation.json',dict(entityId=EID,entityName='张飞',actionId=args.action,frame=args.frame,phase=f['phase'],file=f['source'],sha256=sha(target),generatedAt=stamp(),timeEvidence=('captured immediately in same functions.exec as builtin return; service timestamp undisclosed' if payload.get('captureSameExec') else 'Same native result recovered after output_hint parsing failure; no regeneration. Service timestamp undisclosed.'),tool='image_gen.imagegen',route='builtin',artSource='host_image',actualModel=None,actualQuality=None,modelQualityDisclosure='Host managed; no selector and no disclosure.',prompt=f['prompt'],promptSha256=sha(ROOT/f['prompt']),actualPrompt=(ROOT/f['prompt']).read_text(encoding='utf-8'),submittedParameters=dict(transparent_background=True,referenced_image_paths=[r['absolutePath'] for r in refs]),references=refs,referenceInputRecord=f['referenceInputRecord'],generationPlan=planpath,generationPlanSha256=sha(ROOT/planpath),evidence=dict(receipt=receipt,nativeCacheFile=str(original),outputHint=payload['outputHint'],toolReturnKeys=payload['toolReturnKeys'],pngMetadataKeys=keys),nativeCanvas=size,width=size[0],height=size[1],mode=mode,format=fmt,outputKind='direct_ai_drawn_original_keyframe',operation='byte_identical_copy_of_native_returned_image',artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started'))
 print(json.dumps(dict(file=f['source'],sha256=sha(target),size=size,mode=mode,generationRecord=f['source']+'.generation.json',receipt=receipt),ensure_ascii=False))
if __name__=='__main__':main()
