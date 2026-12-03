"""Capture at most two real built-in nine-tine master edits; never modify accepted v1."""
import argparse,hashlib,json,shutil
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
BASE='classic-expansion-20261129/zhubajie-master-v2-nine-tines'
MASTER='classic-expansion-20261129/zhubajie-master-v1/source.png'
CROP=BASE+'/references/rake-head-native-crop.png'
def stamp():return datetime.now(timezone.utc).isoformat()
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def write(p,d):
 q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=argparse.ArgumentParser();p.add_argument('--attempt',type=int,choices=[1,2],required=True);p.add_argument('--prepare',action='store_true');p.add_argument('--receipt-json');p.add_argument('--correction-note');args=p.parse_args()
folder=f'{BASE}/attempt-{args.attempt:02d}';source=folder+'/source.png';prompt=folder+'/prompt.txt';ri=folder+'/reference-inputs.json';call=folder+'/call.json';receipt=folder+'/imagegen-receipt.json';plan=BASE+'/candidate-plan.json'
if args.prepare:
 assert not (ROOT/source).exists() and not (ROOT/call).exists()
 assert sha(MASTER)=='a5fda772f0960cd2dc0bcda427fea2a5a9320a22c57a85fe2a61af1e4fce5055'
 if not (ROOT/plan).exists():write(plan,dict(entityId='classic-xiyou-zhubajie',purpose='Separate prop-count revision candidate only; accepted v1 never replaced.',nativeCanvas=[1254,1254],deliveryCanvas=[1344,1344],uniformPadding=[45,45],sourceScale=1,maximumActualAttempts=2,requiredTines=9,requiredInternalTines=7,requiredOuterTines=2,requiredGaps=8,parentMaster=MASTER,parentMasterSha256=sha(MASTER),detailReference=CROP,detailReferenceSha256=sha(CROP),status='pending_prop_revision_user_review',userReviewConfirmed=False,releaseReady=False,unityValidation='not_started',globalContractInventoryRegistrationPlansModified=False))
 text='''Use case: precise-object-edit.
Asset: ONE original native1254x1254 RGBA full-body hand-painted Daoist Q-version Zhu Bajie master PROP REVISION candidate for 灵符对弈.
INPUT1 EDIT TARGET: the project's accepted Zhu Bajie v1 full-body native master. Preserve its entire character identity, original pose, front-three-quarter camera, original body scale and framing. Its gold rake head currently has TEN separate downward pointed ends and is WRONG; do not copy that count.
INPUT2 SUPPORTING DETAIL: an unmarked native1:1 crop of that SAME old ten-tip gold rake head, only to preserve gold/cloud decoration, material, curved tooth style, perspective and wooden-pole connection. This crop also shows the old WRONG count; it is NOT a nine-tooth pattern.
MAKE ONE PRECISE CHANGE: redraw ONLY the broad GOLD RAKE HEAD so it has EXACTLY NINE downward-curved separate pointed teeth TOTAL, with EXACTLY EIGHT visible open gaps. Count both outermost descending hooks as actual teeth: LEFT OUTER TOOTH + SEVEN INNER TEETH + RIGHT OUTER TOOTH = NINE. The gold top crossbar must have only these nine downward tips. No extra tenth hook at either outer rim, no ornamental downward spur, no hidden duplicate/back row, no extra short tine beside the socket. Spread the nine teeth coherently across the original head width, same curved tips and solid warm-gold thickness. The two outer edges each terminate in ONE of the nine teeth. The old extra tenth downward outer hook must NOT survive as a border decoration. Make every one of the EIGHT inter-tooth gaps clearly visible so the nine separate sharp ends are countable. No numbers or counting labels in the artwork.
Preserve the cloud-scroll crest/top gold knob and ornate gold socket; keep their identity and connection to ONE complete straight wooden shaft in anatomical RIGHT hand at VIEWER-LEFT. Do not bend, shorten, sever or duplicate the wood pole, change the hand side, add a weapon, or turn the rake into a spear/staff/fork. Opposite anatomical LEFT hand VIEWER-RIGHT stays EMPTY touching the belly in the existing pose.
LOCK EVERYTHING ELSE TO INPUT1: very rotund soft pink pig; huge exposed round bare belly and navel, round cheeks, broad pig snout/two nostrils, two large floppy ears, big brown eyes, short sparse dark chin bristles, cheerful open mouth; black folded hat with warm-gold cloud band/round green jade and two black ties flowing viewer-right; dark jade-green gold-cloud OPEN robe with ivory lining, ivory puffy trousers, brown knotted rope sash, ochre/gold apron, brown/ivory gold-laced shoes; small pink CORKSCREW TAIL visible at viewer-right. Never slim the pig, turn him human, close the robe/cover belly, hide/drop tail, change fingers/feet, alter pose, shift head/body/camera or redraw costume.
TECHNICAL: one complete full-body native1254square PNG, genuinely transparent background, normal painted opacity. Keep original body height and grounded shoes; full head/ties/ears/tail/feet/rake and comfortable transparent margins. No whole-image translation, rotation, scaling, warp, mirror, crop, fit-to-frame, montage or panels. No floor, shadow disk, glow, haze, particles, FX, extra person/object, text, labels, digits, watermark or border. Only the nine-tooth gold rake head is revised.
'''
 if args.correction_note:
  assert args.attempt==2;text+='\nSECOND AND FINAL REAL ATTEMPT — targeted correction from actual inspection: '+args.correction_note+'\nKeep the same two original image inputs and all character/body invariants; still exactly9 total tips and8 open gaps.\n'
 (ROOT/folder).mkdir(parents=True,exist_ok=True);(ROOT/prompt).write_text(text,encoding='utf-8')
 refs=[]
 for path,role in [(MASTER,'EDIT TARGET accepted v1 same-actor Daoist Q-version identity/body/costume/native scale and pose; only its verified TEN-tip rake head is to be redrawn to exactly NINE, with v1 preserved.'),(CROP,'SUPPORTING unmarked native1:1 crop[80,100,500,390] of the same v1 ten-tip defect; gold/cloud style, tooth curvature, perspective and socket detail only, NOT a correct count template.')]:
  refs.append(dict(path=path,absolutePath=str(ROOT/path),sha256=sha(path),role=role,actuallyViewedBeforeCall=True,actuallyAttached=True,viewedAt=stamp(),viewTool='tools.view_image'))
 write(ri,dict(entityId='classic-xiyou-zhubajie',candidate='zhubajie-master-v2-nine-tines',attempt=args.attempt,referenceImages=refs,prompt=prompt,promptSha256=sha(prompt),referenceComposite=None,viewEvidence='Full accepted v1 source and unmarked native1:1 crop actually opened fresh with tools.view_image before this call; both exact absolute paths attached.',recordedAt=stamp()))
 write(call,dict(attempt=args.attempt,status='prepared_not_success',preparedAt=stamp(),tool='image_gen.imagegen',actualModel=None,actualQuality=None,referenceInputRecord=ri))
 print(json.dumps(dict(prompt=text,referenced_image_paths=[r['absolutePath'] for r in refs],transparent_background=True,source=source),ensure_ascii=False))
else:
 data=json.loads(args.receipt_json);assert read(call)['status']=='prepared_not_success'
 if data.get('failure'):
  write(call,{**read(call),'status':'failed_no_result_returned','success':False,'failure':data['failure'],'failedAt':stamp()});raise SystemExit
 write(receipt,dict(**data,recordedAt=stamp(),target=source,actualModel=None,actualQuality=None))
 cache=Path(data['nativeCacheFile']);target=ROOT/source;assert cache.is_file() and not target.exists();shutil.copy2(cache,target)
 assert hashlib.sha256(cache.read_bytes()).hexdigest()==sha(source)
 with Image.open(target) as im:size=list(im.size);mode=im.mode;fmt=im.format;info=list(im.info)
 refs=read(ri)['referenceImages']
 write(source+'.generation.json',dict(schemaVersion=1,entityId='classic-xiyou-zhubajie',entityName='猪八戒',candidate='zhubajie-master-v2-nine-tines',attempt=args.attempt,file=source,sha256=sha(source),generatedAt=stamp(),timeEvidence='Native PNG/receipt/generation captured immediately in same functions.exec as builtin return; service timestamp undisclosed.',tool='image_gen.imagegen',route='builtin',artSource='host_image',actualModel=None,actualQuality=None,modelQualityDisclosure='Host-managed; actual model and quality undisclosed.',prompt=prompt,promptSha256=sha(prompt),actualPrompt=(ROOT/prompt).read_text(encoding='utf-8'),submittedParameters=dict(transparent_background=True,referenced_image_paths=[r['absolutePath'] for r in refs]),references=refs,referenceInputRecord=ri,candidatePlan=plan,candidatePlanSha256=sha(plan),evidence=dict(receipt=receipt,nativeCacheFile=str(cache),outputHint=data['outputHint'],toolReturnKeys=data['toolReturnKeys'],pngMetadataKeys=info),nativeCanvas=size,width=size[0],height=size[1],mode=mode,format=fmt,outputKind='direct_ai_edited_prop_revision_candidate',operation='byte_identical_copy_of_native_returned_image',status='pending_prop_revision_user_review',artAcceptance='pending_prop_revision_user_review',userReviewConfirmed=False,releaseReady=False,unityValidation='not_started',acceptedV1Modified=False))
 write(call,{**read(call),'status':'success','success':True,'completedAt':stamp(),'source':source,'sourceSha256':sha(source),'receipt':receipt})
 print(json.dumps(dict(source=source,sha256=sha(source),size=size,mode=mode)))
