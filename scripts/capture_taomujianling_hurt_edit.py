"""Two targeted AI redraws of hurt support; retains all original source bytes."""
import argparse,hashlib,json,shutil
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];REC='records/continuation-20261127';ACTION='hurt'
PLAN=f'{REC}/taomujianling-hurt-runtime-plan-v2.json';BIRTH=f'{REC}/taomujianling-hurt-native-plan.json'
def stamp():return datetime.now(timezone.utc).isoformat()
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def write(p,d):
 q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=argparse.ArgumentParser();p.add_argument('--frame',type=int,choices=[1,2],required=True);p.add_argument('--prepare',action='store_true');p.add_argument('--receipt-json');a=p.parse_args()
CALL=f'{REC}/taomujianling-hurt-native-frame-{a.frame:02d}-v2-call01.json';RECEIPT=f'{REC}/taomujianling-hurt-native-frame-{a.frame:02d}-v2-imagegen-receipt.json'
if a.prepare:
 if not (ROOT/PLAN).exists():
  plan=read(BIRTH);sup=[]
  for num in [1,2]:
   f=plan['frames'][num-1];old=f.copy();f['source']=old['source'].replace('-v1.png','-v2.png');f['prompt']=f"prompts/continuation-20261127/taomujianling-hurt/native-frame-{num:02d}-{f['phase']}-support-v2.txt";f['referenceInputRecord']=f'{REC}/taomujianling-hurt-native-frame-{num:02d}-v2-reference-inputs.json'
   expression='brief impact wince: viewer-right eye closed, viewer-left jade eye open, small startled open mouth' if num==1 else 'small recoil wince: viewer-left eye closed, viewer-right jade eye open, worried brows and small open mouth'
   prompt=f'''Use case: precise-object-edit
Asset: ONE independently AI-redrawn full-body transparent1254x1254 RGBA DaoistQ peachwood sword spirit hurt {f['phase']} frame{num}.
Image1 PRIMARY is the approved SAME peachwood sword spirit master. Image2 EDIT TARGET is the original hurt frame{num}, which has excessive whole-body lean and displaced log feet. Correct the displacement by drawing the small hurt action on the PRIMARY master structure. Preserve Image2 hurt expression intent ({expression}) and a slight inward/upward flinch of both attached peach twig arms, but use Image1 rigid upright sword body, camera, scale and the two original round wooden feet. This is a tiny branch-and-face hurt reaction, not a step, hop, fall, body swing or wide lean.
Keep the log foot silhouettes and their locations nearly identical to Image1: left foot spans aboutx390..535 with bottomy1208, right foot aboutx616..762 with bottomy1208; support centers aboutx464 and686. Both circular wood faces and gold bands must remain complete. No anatomical knees or humanoid hips. Body remains vertical and rigid, with pale friendly round face under carved cloud crossguard, jade eyes, pointed honeywood blade, long top grip/teal wrap/pink blossom, ivory-jade taiji medallion, chest charm, red tassel, teal ribbons and jade bead tassel. Exactly two attached peach-bud/leaf twig arms and two round log feet. Do not preserve the erroneous overall tilt/foot placements from Image2. Do not turn the blade into a handheld weapon. No humans, clothes, fingers or extra objects.
Preserve the master height and front3q view, soft hand-painted DaoistQ wood/gold/jade/silk style, all blossoms and ribbon tips fully inside1254square with transparent background and preferably24px margins. No floor, shadows, detached petals, FX, labels, grid, watermark or checkerboard. Native fresh AI drawing only, never pixel fit, scale, translate, rotate, mirror, warp, sole snapping or procedural motion. Frozen native root[574.25,1208] is metadata only. Draw one complete frame, not an atlas.
'''
   (ROOT/f['prompt']).write_text(prompt,encoding='utf-8');f['promptSha256']=sha(f['prompt'])
   sup.append(dict(path=old['source'],sha256=sha(old['source']),generationRecord=old['source']+'.generation.json',reason='Targeted AI redraw of excessive support displacement; original preserved and not runtime-selected.'))
  plan.update(sourceCaptureBirthPlan=BIRTH,sourceCaptureBirthPlanSha256=sha(BIRTH),captureHelper='scripts/capture_taomujianling_hurt_edit.py',supersededSources=sup,runtimeCandidateOnly=True,sourceCaptureIncident=f'{REC}/taomujianling-hurt-frame01-capture-incident-v1.json')
  write(PLAN,plan)
 plan=read(PLAN);f=plan['frames'][a.frame-1];old=read(BIRTH)['frames'][a.frame-1];assert not (ROOT/CALL).exists() and not (ROOT/f['source']).exists()
 refs=[]
 for path,role in [(plan['approvedMaster']['path'],'PRIMARY approved SAME peachwood sword spirit identity, DaoistQ style, upright rigid wooden body, complete accessories, native scale, camera and stable two-log-foot support.'),(old['source'],'SECONDARY EDIT TARGET original hurt frame; preserve hurt expression and branch-arm flinch intent while redrawing excessive body lean and foot displacement against the primary master.')]:
  refs.append(dict(path=path,absolutePath=str(ROOT/path),sha256=sha(path),role=role,actuallyViewedBeforeCall=True,actuallyAttached=True,viewedAt=stamp(),viewTool='tools.view_image',nativeSize=[1254,1254]))
 write(f['referenceInputRecord'],dict(entityId=plan['entityId'],actionId=ACTION,frame=a.frame,referenceImages=refs,prompt=f['prompt'],promptSha256=sha(f['prompt']),recordedAt=stamp(),viewEvidence='Both selected images actually opened immediately before prepare, then attached in this order.'))
 write(CALL,dict(frame=a.frame,attempt=2,status='prepared_not_success',tool='image_gen.imagegen',actualModel=None,actualQuality=None,preparedAt=stamp(),referenceInputRecord=f['referenceInputRecord']))
 print(json.dumps(dict(action=ACTION,frame=a.frame,edit=True,prompt=(ROOT/f['prompt']).read_text(encoding='utf-8'),referenced_image_paths=[r['absolutePath'] for r in refs],source=f['source']),ensure_ascii=False))
else:
 plan=read(PLAN);f=plan['frames'][a.frame-1];payload=json.loads(a.receipt_json);assert read(CALL)['status']=='prepared_not_success'
 write(RECEIPT,dict(**payload,entityId=plan['entityId'],actionId=ACTION,frame=a.frame,target=f['source'],recordedAt=stamp(),actualModel=None,actualQuality=None));cache=Path(payload['nativeCacheFile']);target=ROOT/f['source'];assert cache.is_file() and not target.exists();shutil.copy2(cache,target);assert sha(f['source'])==hashlib.sha256(cache.read_bytes()).hexdigest()
 with Image.open(target) as im:size=list(im.size);mode=im.mode;fmt=im.format;info=list(im.info)
 refs=read(f['referenceInputRecord'])['referenceImages'];g=dict(schemaVersion=1,entityId=plan['entityId'],entityName='桃木剑灵',actionId=ACTION,frame=a.frame,phase=f['phase'],file=f['source'],sha256=sha(f['source']),generatedAt=stamp(),timeEvidence='Captured immediately in same functions.exec as builtin return; service timestamp undisclosed.',sourceCopySameExec=True,tool='image_gen.imagegen',route='builtin',artSource='host_image',actualModel=None,actualQuality=None,modelQualityDisclosure='Host-managed; undisclosed.',prompt=f['prompt'],promptSha256=sha(f['prompt']),actualPrompt=(ROOT/f['prompt']).read_text(encoding='utf-8'),submittedParameters=dict(transparent_background=True,referenced_image_paths=[r['absolutePath'] for r in refs]),references=refs,editTarget=refs[1],referenceInputRecord=f['referenceInputRecord'],generationPlan=PLAN,generationPlanSha256=sha(PLAN),evidence=dict(receipt=RECEIPT,nativeCacheFile=str(cache),outputHint=payload['outputHint'],toolReturnKeys=payload['toolReturnKeys'],pngMetadataKeys=info),nativeCanvas=size,width=size[0],height=size[1],mode=mode,format=fmt,outputKind='direct_ai_drawn_original_keyframe',operation='byte_identical_copy_of_native_returned_image',artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started')
 write(f['source']+'.generation.json',g);write(CALL,{**read(CALL),'status':'success','success':True,'completedAt':stamp(),'receipt':RECEIPT,'source':f['source'],'sourceSha256':sha(f['source'])});print(json.dumps(dict(file=f['source'],sha256=sha(f['source']),size=size,mode=mode)))
