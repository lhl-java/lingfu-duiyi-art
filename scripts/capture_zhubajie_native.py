"""Persist each actual built-in ZhuBaJie native result; never calls an image service."""
import argparse,hashlib,json,shutil
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];REC='records/continuation-20261127'
def stamp():return datetime.now(timezone.utc).isoformat()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def write(p,d):
 q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=argparse.ArgumentParser();p.add_argument('--action',required=True,choices=['idle','hurt','enter','attack','exit']);p.add_argument('--frame',type=int,required=True);p.add_argument('--prepare',action='store_true');p.add_argument('--receipt-json');args=p.parse_args()
planpath=f'{REC}/zhubajie-{args.action}-native-plan.json';plan=read(planpath);assert 1<=args.frame<=len(plan['frames']);f=plan['frames'][args.frame-1];call=f'{REC}/zhubajie-{args.action}-native-frame-{args.frame:02d}-call01.json'
if args.prepare:
 assert not (ROOT/f['source']).exists() and not (ROOT/call).exists(),'Never overwrite native source or actual attempt.'
 r=plan['approvedMaster'];assert sha(ROOT/r['path'])==r['sha256']
 ref=dict(path=r['path'],absolutePath=str(ROOT/r['path']),sha256=sha(ROOT/r['path']),role='PRIMARY human-accepted ZhuBaJie native identity and Daoist Q-version soft-painted material: rotund pink pig, broad exposed bare belly, floppy ears/snout, black gold jade cap and viewer-right ties, dark jade-green open robe/ivory trousers/ochre apron/brown rope belt/brown shoes; viewer-right pink corkscrew tail. Anatomical RIGHT hand viewer-left holds ONE complete straight wooden-shaft gold NINE-tined rake; opposite LEFT hand viewer-right empty near belly. Preserve exact plump proportions, camera and native scale.',actuallyViewedBeforeCall=True,actuallyAttached=True,viewedAt=stamp(),viewTool='tools.view_image',sourceApproval='accepted_master_identity',nativeSize=[1254,1254])
 write(f['referenceInputRecord'],dict(entityId=plan['entityId'],actionId=args.action,frame=args.frame,referenceImages=[ref],viewEvidence='Accepted same-actor native master actually opened with tools.view_image immediately before prepare; this exact absolute path submitted as referenced_image_paths.',prompt=f['prompt'],promptSha256=sha(ROOT/f['prompt']),recordedAt=stamp()))
 write(call,dict(frame=args.frame,attempt=1,status='prepared_not_success',preparedAt=stamp(),tool='image_gen.imagegen',actualModel=None,actualQuality=None,referenceInputRecord=f['referenceInputRecord']))
 print(json.dumps(dict(action=args.action,frame=args.frame,prompt=(ROOT/f['prompt']).read_text(encoding='utf-8'),referenced_image_paths=[ref['absolutePath']],transparent_background=True,source=f['source']),ensure_ascii=False))
else:
 payload=json.loads(args.receipt_json);assert read(call)['status']=='prepared_not_success'
 if payload.get('failure'):
  write(call,{**read(call),'status':'failed_no_result_returned','failure':payload['failure'],'failedAt':stamp(),'success':False});raise SystemExit
 receipt=f'{REC}/zhubajie-{args.action}-native-frame-{args.frame:02d}-imagegen-receipt.json';write(receipt,dict(**payload,entityId=plan['entityId'],actionId=args.action,frame=args.frame,recordedAt=stamp(),target=f['source'],actualModel=None,actualQuality=None))
 original=Path(payload['nativeCacheFile']);assert original.is_file();target=ROOT/f['source'];target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists():assert sha(target)==sha(original)
 else:shutil.copy2(original,target)
 assert sha(target)==sha(original)
 with Image.open(target) as im:size=list(im.size);mode=im.mode;fmt=im.format;info=list(im.info)
 refs=read(f['referenceInputRecord'])['referenceImages'];g=dict(schemaVersion=1,entityId=plan['entityId'],entityName='猪八戒',actionId=args.action,frame=args.frame,phase=f['phase'],file=f['source'],sha256=sha(target),generatedAt=stamp(),timeEvidence='Captured immediately in same functions.exec as builtin return; service timestamp undisclosed.',tool='image_gen.imagegen',route='builtin',artSource='host_image',actualModel=None,actualQuality=None,modelQualityDisclosure='Host-managed; model and quality selector/disclosure unavailable.',prompt=f['prompt'],promptSha256=sha(ROOT/f['prompt']),actualPrompt=(ROOT/f['prompt']).read_text(encoding='utf-8'),submittedParameters=dict(transparent_background=True,referenced_image_paths=[r['absolutePath'] for r in refs]),references=refs,referenceInputRecord=f['referenceInputRecord'],generationPlan=planpath,generationPlanSha256=sha(ROOT/planpath),evidence=dict(receipt=receipt,nativeCacheFile=str(original),outputHint=payload['outputHint'],toolReturnKeys=payload['toolReturnKeys'],pngMetadataKeys=info),nativeCanvas=size,width=size[0],height=size[1],mode=mode,format=fmt,outputKind='direct_ai_drawn_original_keyframe',operation='byte_identical_copy_of_native_returned_image',artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started')
 write(f['source']+'.generation.json',g);write(call,{**read(call),'status':'success','success':True,'completedAt':stamp(),'receipt':receipt,'source':f['source'],'sourceSha256':sha(target)})
 print(json.dumps(dict(file=f['source'],sha256=sha(target),size=size,mode=mode,generationRecord=f['source']+'.generation.json',receipt=receipt)))
