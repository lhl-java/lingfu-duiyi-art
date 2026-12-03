"""Capture the one permitted LinChong hurt straight-spear edit without replacing v1."""
import argparse, hashlib, json, shutil
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
REC='records/continuation-20261127'
PREFIX=f'{REC}/linchong-hurt-native-frame-01-v2'
BIRTH=f'{REC}/linchong-hurt-native-plan.json'
RUNTIME=f'{REC}/linchong-hurt-runtime-plan-v2.json'
SOURCE='animations/classic-shuihu-linchong/front3q/hurt/source/frame-01-v2.png'
PROMPT='prompts/continuation-20261127/linchong-hurt/native-frame-01-impact-v2-straight-spear.txt'
RI=PREFIX+'-reference-inputs.json'; RECEIPT=PREFIX+'-imagegen-receipt.json'; CALL=PREFIX+'-call02.json'

def stamp(): return datetime.now(timezone.utc).isoformat()
def sha(path): return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
def read(path): return json.loads((ROOT/path).read_text(encoding='utf-8'))
def write(path,data):
    p=ROOT/path; p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

p=argparse.ArgumentParser(); p.add_argument('--prepare',action='store_true'); p.add_argument('--receipt-json'); args=p.parse_args()
if args.prepare:
    assert not (ROOT/RUNTIME).exists() and not (ROOT/SOURCE).exists() and not (ROOT/CALL).exists()
    plan=read(BIRTH); old=plan['frames'][0]['source']; master=plan['approvedMaster']['path']
    text='''Use case: precise-object-edit.
Asset: ONE native1254x1254 RGBA full-body Daoist Q-version LinChong hurt IMPACT keyframe for 灵符对弈, duration70ms.
Image1 PRIMARY STYLE/IDENTITY REFERENCE is the user-accepted native LinChong master. Image2 EDIT TARGET is the actual hurt frame01-v1 with a bent green spear. Preserve Image2 surprised wide brown eyes, pinched brow, tiny o mouth, short thin moustache/pointed goatee, fair face, green jade/gold warrior cloth cap and flowing tails, ivory/gold cloud robe and trousers, teal shoulders, green/gold cape, rope belt/jade buckle/red tassel, empty LEFT hand viewer-right open near waist, grounded two boots, body volume, camera, placement and painted materials.
CHANGE ONLY THE SPEAR STRAIGHTNESS AND ITS GRIP ARTICULATION AS NEEDED. Render exactly ONE FULL RIGID STRAIGHT SPEAR: silver leaf tip, gold/jade socket, dark-green pole, anatomical RIGHT hand viewer-left around the pole, and gold lower finial must all lie on ONE SINGLE STRAIGHT AXIS. The entire green pole from just below gold socket through grip and to gold finial must be ruler-straight with parallel edges; no bend, bow, kink, S curve, elbow, disconnected section, duplicate shaft or pivot at hand. Prefer the nearly upright slight viewer-right downward slope of Image1. Keep the full original spear length and both ends safely inside square; adjust only wrist/elbow to meet this single axis if required, never curve pole to chase hand. The existing Image2 shaft bending viewer-right below grip then back viewer-left at the bottom is the defect to remove. ONE continuous pole should remain visibly straight even where it passes near the ivory trousers.
Both hands stay on current sides; opposite hand remains empty. Keep same grounded boots and original body scale. No whole-body/image translation, rotation, warp, scaling, crop, fit-to-frame, mirror or programmatic correction. Aim24px transparent margin, preserving whole silver point and gold lower finial without shortening. Genuine transparent background, full painted opacity, no backdrop/floor/shadow/FX/wound/particles/text/border/grid or extra item. One complete edited image, no panels.
'''
    (ROOT/PROMPT).write_text(text,encoding='utf-8')
    refs=[]
    for path,role in [(master,'PRIMARY user-accepted native LinChong identity, Daoist Q-version painted style, costume, full rigid straight green-shaft silver spear, native scale and camera'),(old,'EDIT TARGET actual hurt impact frame01-v1: preserve surprised impact pose, face, both hands and boots; correct visibly bent green spear into ONE complete rigid straight axis with minimal grip articulation')]:
        refs.append(dict(path=path,absolutePath=str(ROOT/path),sha256=sha(path),role=role,actuallyViewedBeforeCall=True,actuallyAttached=True,viewedAt=stamp(),viewTool='tools.view_image'))
    write(RI,dict(entityId=plan['entityId'],actionId='hurt',frame=1,referenceImages=refs,prompt=PROMPT,promptSha256=sha(PROMPT),recordedAt=stamp(),viewEvidence='Both accepted native master and actual failed hurt frame01-v1 opened with tools.view_image immediately before prepare; both absolute paths attached.'))
    plan.update(recordedAt=stamp(),runtimeSelectionVersion=2,sourceCaptureBirthPlan=BIRTH,sourceCaptureBirthPlanSha256=sha(BIRTH),revisionReason='One precise image edit of visibly bent hurt frame01 green spear; v1 image, prompt, receipt and birth capture plan preserved.',supersededSources=[dict(path=old,sha256=sha(old),generationRecord=old+'.generation.json',reason='Visibly curved green shaft; excluded from selected runtime frames.')])
    plan['frames'][0].update(source=SOURCE,prompt=PROMPT,promptSha256=sha(PROMPT),referenceInputRecord=RI,sourceCapturePlan=RUNTIME,sourceCaptureAttempt=2)
    for f in plan['frames'][1:]: f.update(sourceCapturePlan=BIRTH,sourceCapturePlanSha256=sha(BIRTH))
    write(RUNTIME,plan)
    write(CALL,dict(frame=1,attempt=2,status='prepared_not_success',preparedAt=stamp(),tool='image_gen.imagegen',actualModel=None,actualQuality=None,referenceInputRecord=RI))
    print(json.dumps(dict(action='hurt',frame=1,prompt=text,referenced_image_paths=[r['absolutePath'] for r in refs],transparent_background=True),ensure_ascii=False))
else:
    data=json.loads(args.receipt_json); assert read(CALL)['status']=='prepared_not_success'
    if data.get('failure'):
        write(CALL,{**read(CALL),'status':'failed_no_result_returned','failure':data['failure'],'success':False,'failedAt':stamp()}); raise SystemExit
    write(RECEIPT,dict(**data,entityId='classic-shuihu-linchong',actionId='hurt',frame=1,recordedAt=stamp(),target=SOURCE,actualModel=None,actualQuality=None))
    native=Path(data['nativeCacheFile']); target=ROOT/SOURCE
    assert native.is_file() and not target.exists(); shutil.copy2(native,target)
    assert hashlib.sha256(native.read_bytes()).hexdigest()==sha(SOURCE)
    with Image.open(target) as im: size=list(im.size); mode=im.mode; fmt=im.format; info=list(im.info)
    refs=read(RI)['referenceImages']
    g=dict(schemaVersion=1,entityId='classic-shuihu-linchong',entityName='林冲',actionId='hurt',frame=1,phase='impact',file=SOURCE,sha256=sha(SOURCE),generatedAt=stamp(),timeEvidence='Captured immediately in same functions.exec as builtin return; service timestamp undisclosed.',tool='image_gen.imagegen',route='builtin',artSource='host_image',actualModel=None,actualQuality=None,modelQualityDisclosure='Host-managed; tool discloses neither actual model nor quality.',prompt=PROMPT,promptSha256=sha(PROMPT),actualPrompt=(ROOT/PROMPT).read_text(encoding='utf-8'),submittedParameters=dict(transparent_background=True,referenced_image_paths=[r['absolutePath'] for r in refs]),references=refs,referenceInputRecord=RI,generationPlan=RUNTIME,generationPlanSha256=sha(RUNTIME),sourceCaptureBirthPlan=BIRTH,sourceCaptureBirthPlanSha256=sha(BIRTH),evidence=dict(receipt=RECEIPT,nativeCacheFile=str(native),outputHint=data['outputHint'],toolReturnKeys=data['toolReturnKeys'],pngMetadataKeys=info),nativeCanvas=size,width=size[0],height=size[1],mode=mode,format=fmt,outputKind='direct_ai_edited_original_keyframe',operation='byte_identical_copy_of_native_returned_image',editTarget=refs[1],artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started')
    write(SOURCE+'.generation.json',g)
    write(CALL,{**read(CALL),'status':'success','success':True,'source':SOURCE,'sourceSha256':sha(SOURCE),'receipt':RECEIPT,'completedAt':stamp()})
    print(json.dumps(dict(source=SOURCE,size=size,mode=mode,sha256=sha(SOURCE))))
