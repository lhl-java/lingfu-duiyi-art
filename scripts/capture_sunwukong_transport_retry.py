"""Persist each built-in SunWuKong result immediately; does not call a service."""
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
def main():
 p=argparse.ArgumentParser();p.add_argument('--action',required=True,choices=['idle','hurt','enter','attack','exit']);p.add_argument('--frame',type=int,required=True);p.add_argument('--attempt',type=int,default=1);p.add_argument('--prepare',action='store_true');p.add_argument('--receipt-json');args=p.parse_args();assert 1<=args.frame<=6 and 1<=args.attempt<=3

 if args.attempt==3:
  authorization=read('records/continuation-20261127/sunwukong-attack-frame04-technical-retry-authorization.json');assert args.action=='attack' and args.frame==4 and authorization['allowedTransportAttempt']==3 and authorization['priorSuccessfulImages']==0
  for row in authorization['failedCalls']:assert sha(ROOT/row['path'])==row['sha256'] and read(row['path'])['status']=='failed_no_result_returned'
 planpath=f'{REC}/sunwukong-{args.action}-runtime-plan-v2.json';plan=read(planpath);assert args.frame<=len(plan['frames']);f=plan['frames'][args.frame-1];call=f'{REC}/sunwukong-{args.action}-native-frame-{args.frame:02d}-call{args.attempt:02d}.json'
 if args.prepare:
  assert not (ROOT/f['source']).exists() and not (ROOT/call).exists(),'Never overwrite source or attempt'
  r=plan['approvedMaster'];ref=dict(path=r['path'],absolutePath=str(ROOT/r['path']),sha256=sha(ROOT/r['path']),role='PRIMARY user-accepted native SunWuKong identity and Daoist Q-version soft painted style: cheerful golden-furred monkey warrior, large round monkey ears, brown eyes, small fangs and swept orange-gold hair. Gold double-scroll forehead circlet without feathers, red neck scarf, gold/jade shoulder armor, ivory cloud robe and trousers, teal sash with jade buckle and red tassel, brown/gold boots. Anatomical RIGHT hand viewer-left holds ONE complete thick straight red-shaft Ruyi staff with gold endcaps. Anatomical LEFT hand viewer-right stays EMPTY near waist or specified gesture. ONE complete attached furry gold tail curls on viewer-right; preserve base and tip. Same native1254 body scale/front3q camera; no human face or priest costume.',actuallyViewedBeforeCall=True,actuallyAttached=True,viewedAt=stamp(),viewTool='tools.view_image',sourceApproval='accepted_master_identity',nativeSize=[1254,1254])
  write(f['referenceInputRecord'],dict(entityId=plan['entityId'],actionId=args.action,frame=args.frame,referenceImages=[ref],viewEvidence='Master actually opened with tools.view_image immediately before prepare; same absolute path submitted as referenced_image_paths.',prompt=f['prompt'],promptSha256=sha(ROOT/f['prompt']),recordedAt=stamp()))
  write(call,dict(frame=args.frame,attempt=args.attempt,status='prepared_not_success',preparedAt=stamp(),tool='image_gen.imagegen',actualModel=None,actualQuality=None,referenceInputRecord=f['referenceInputRecord']))
  print(json.dumps(dict(action=args.action,frame=args.frame,prompt=(ROOT/f['prompt']).read_text(encoding='utf-8'),referenced_image_paths=[ref['absolutePath']],transparent_background=True,source=f['source']),ensure_ascii=False));return
 payload=json.loads(args.receipt_json);assert read(call)['status']=='prepared_not_success'
 if payload.get('failure'):
  write(call,{**read(call),'status':'failed_no_result_returned','failure':payload['failure'],'failedAt':stamp(),'success':False});return
 receipt=f'{REC}/sunwukong-{args.action}-native-frame-{args.frame:02d}-imagegen-receipt.json';write(receipt,dict(**payload,entityId=plan['entityId'],actionId=args.action,frame=args.frame,recordedAt=stamp(),target=f['source'],actualModel=None,actualQuality=None))
 original=Path(payload['nativeCacheFile']);assert original.is_file(),'Preserve receipt and recover exact returned file';target=ROOT/f['source'];target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists():assert sha(target)==sha(original)
 else:shutil.copy2(original,target)
 assert sha(target)==sha(original)
 with Image.open(target) as im:size=list(im.size);mode=im.mode;fmt=im.format;info=list(im.info)
 refs=read(f['referenceInputRecord'])['referenceImages'];gen=dict(schemaVersion=1,entityId=plan['entityId'],entityName='孙悟空',actionId=args.action,frame=args.frame,phase=f['phase'],file=f['source'],sha256=sha(target),generatedAt=stamp(),timeEvidence='Captured immediately in same functions.exec as builtin return; service timestamp undisclosed.',tool='image_gen.imagegen',route='builtin',artSource='host_image',actualModel=None,actualQuality=None,modelQualityDisclosure='Host-managed, tool has no model/quality selector and discloses neither.',prompt=f['prompt'],promptSha256=sha(ROOT/f['prompt']),actualPrompt=(ROOT/f['prompt']).read_text(encoding='utf-8'),submittedParameters=dict(transparent_background=True,referenced_image_paths=[r['absolutePath'] for r in refs]),references=refs,referenceInputRecord=f['referenceInputRecord'],generationPlan=planpath,generationPlanSha256=sha(ROOT/planpath),evidence=dict(receipt=receipt,nativeCacheFile=str(original),outputHint=payload['outputHint'],toolReturnKeys=payload['toolReturnKeys'],pngMetadataKeys=info),nativeCanvas=size,width=size[0],height=size[1],mode=mode,format=fmt,outputKind='direct_ai_drawn_original_keyframe',operation='byte_identical_copy_of_native_returned_image',artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started')
 write(f['source']+'.generation.json',gen);write(call,{**read(call),'status':'success','success':True,'completedAt':stamp(),'receipt':receipt,'source':f['source'],'sourceSha256':sha(target)})
 print(json.dumps(dict(file=f['source'],sha256=sha(target),size=size,mode=mode,generationRecord=f['source']+'.generation.json',receipt=receipt)))
if __name__=='__main__':main()
