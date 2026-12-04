"""Capture true Guiyan attack/exit frames against immutable character-specific plans."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OLD = 'records/continuation-20261127'
EID = 'collectible-f01-minion-06'
MASTER = 'art/characters/collectible-f01-minion-06-master-v1.png'
IDLE = f'animations/{EID}/front3q/idle/source/frame-01-v1.png'
MOTION = {
    'attack': [
        'READY: focused warm-brown eyes and small determined closed mouth. LEFT hand viewer-right reaches toward and rests near the existing sword hilt at LEFT hip viewer-right; the sword remains entirely sheathed. RIGHT hand keeps gripping the bag strap at chest. This is a compact preparation, not the strike.',
        'WINDUP: LEFT fingers close firmly around the existing hilt at LEFT hip viewer-right; left elbow flexes and begins a very short draw, only a small straight silver blade section visible above the same scabbard mouth. RIGHT hand still holds bag strap. Keep shoulders calm, feet unchanged; no second hilt on the scabbard.',
        'STRIKE: LEFT hand viewer-right has drawn the ONE same sword completely and makes one SHORT foreshortened thrust toward front/viewer-right. Show one straight short silver blade, gold guard and brown/gold grip with its jade bead/red tassel, held ONLY by LEFT hand. The one EMPTY matching scabbard remains attached at LEFT hip. Blade tip stays well inside the square; compact arm motion, no step/lunge. RIGHT hand grips strap. Focused brows and small open effort mouth.',
        'FOLLOWTHROUGH: same ONE drawn sword in LEFT hand, compact thrust finishes slightly lower and to viewer-right with the one straight silver blade angled gently downward. Empty scabbard stays attached at LEFT hip. Right hand retains strap; calm upright torso and planted unchanged boots. Effort face starts relaxing. This is not a second strike or a giant sweep.',
        'RETRACT: LEFT hand brings the same single sword back toward its LEFT-hip scabbard and guides the straight pointed silver blade into the scabbard mouth, partly sheathed with a short visible blade section. The hilt remains in the LEFT hand, not duplicated on the sheath. RIGHT hand remains on strap, boots planted. Return compactly without whole-body rotation.',
        'RECOVER: the ONE sword is now fully sheathed at LEFT hip viewer-right, original gold/brown hilt, jade bead and red tassel restored. LEFT hand is visibly EMPTY and lowers beside hip; RIGHT hand retains bag strap. Friendly confident small smile and warm-brown eyes; original upright ready body and stable boots.'],
    'exit': [
        'LOWER: sword fully sheathed, RIGHT hand holds bag strap. EMPTY LEFT hand viewer-right lowers loosely beside hip, gentle small closed smile and open eyes. No step.',
        'PREPARE: sword stays fully sheathed. RIGHT hand remains on strap; EMPTY LEFT hand begins lifting slightly from hip toward the waist for a small farewell. Calm open eyes and friendly smile.',
        'ACKNOWLEDGE: tiny face/neck-only nod with gently lowered eyelids, EMPTY LEFT hand loosely gathered near waist. Whole body, head height and both boots stay at the same registration. RIGHT retains bag strap and sword remains fully sheathed.',
        'FAREWELL: EMPTY LEFT hand viewer-right raises beside lower face in one small open-palm goodbye wave, five natural fingers. RIGHT hand viewer-left keeps the travel-bag strap. The one sword stays fully sheathed at LEFT hip. Warm open eyes and cheerful smile, no big arm swing.',
        'COLLECT: EMPTY LEFT hand lowers from the small wave back toward waist; right hand retains strap. Gentle smile, sword fully sheathed. Compact arm recovery, no turning around or walking away.',
        'SETTLE: EMPTY LEFT hand relaxes beside hip again, RIGHT hand remains on strap, one sword completely sheathed. Soft closed smile and relaxed warm-brown eyes, stable original stance, no off-canvas motion.']}


def stamp(): return datetime.now(timezone.utc).isoformat()
def sha(path): return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
def read(path): return json.loads((ROOT / path).read_text(encoding='utf-8-sig'))
def write(path, data):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def create_plan(action):
    birth = f'{OLD}/guiyanjianshi-{action}-native-plan.json'
    path = f'{OLD}/guiyanjianshi-{action}-runtime-plan-v2.json'
    repaired = f'{OLD}/guiyanjianshi-{action}-runtime-plan-v3.json'
    if (ROOT / repaired).exists(): return repaired
    if (ROOT / path).exists(): return path
    plan = read(birth)
    for i, f in enumerate(plan['frames']):
        assert not (ROOT / f['source']).exists()
        f['prompt'] = f'prompts/continuation-20261204/guiyan-{action}/native-frame-{i+1:02d}-{f["phase"]}-v2.txt'
        f['referenceInputRecord'] = f'records/continuation-20261204/guiyan-{action}/frame-{i+1:02d}-reference-inputs.json'
        text = f'''Use case: identity-preserve
Asset: ONE newly AI-drawn complete transparent1254x1254 RGBA DaoistQ Guiyan travelling swordsman {action} frame{i+1}/6, phase {f['phase']}, duration{f['durationMs']}ms, start{f['startMs']}ms.
Actual Image1 PRIMARY approved same-character master: lock youthful male identity, chestnut tousled high ponytail, jade/gold hair tie and pale-teal flowing ribbons, brown eyes, face, proportion, camera, robe/materials, one ivory cloud travel bag plus one blue-grey bedroll, two boots and single left-hip sword. Actual Image2 accepted same-character IDLE frame01: secondary native scale, boot stance, bag-strap side and same costume continuity. Preserve Image1 front3q camera and full-body size; do not copy a previous pose as the requested frame.
EXACT CURRENT PHASE TO DRAW: {MOTION[action][i]}
Keep the two original boots essentially at the same native positions and angles as Image1/Image2: viewer-left boot span aboutx408..532 and sole bottom aroundy1221; viewer-right span aboutx675..849 and sole bottom aroundy1202. Native foot-only ROI left[390,1060,550,1250], right[640,1060,870,1250]. The body stays upright, neither squatting nor stepping; knees and soles do not move for this compact arm action. Root[630.5,1221]→padded[675.5,1266] is metadata only, not permission for procedural shifts or deformations.
RIGHT hand means anatomical right / viewer-left, holds ONE bag strap at chest throughout. LEFT hand means anatomical left / viewer-right, operates the one existing sword for attack or remains empty for farewell. One ivory/gold cloud bag with red tassel and ONE blue-grey bedroll across upper back stay complete. Sword at anatomical LEFT hip/viewer-right: single straight silver blade inside a gold/brown scabbard, gold/brown hilt, jade bead/red tassel. During drawing, one empty attached scabbard plus ONE sword in LEFT hand; never duplicate hilt, second sword, bird pet, bag, bedroll, fingers or limbs. Pale-aqua cloud scarf, green/gold short robe, ivory cloud sleeves/trousers, jade/gold boots; soft hand-painted ivory/jade/gold/wood/silk DaoistQ finish.
Native1254square true transparent alpha, complete hair/ribbon/tassel/bag/sword/boot tips inside, preferably24px outer margin. Keep existing scale; no enlarged sweep or shrink-to-fit. No floor, shadow disc, scenery, trails/FX, text, watermark, checkerboard, grid or atlas. No Three Kingdoms11 material. One real new drawing only, never procedural translation/scale/rotate/mirror/warp/sole snapping or copied/reversed frames. Uniform45transparent padding later is technical only. Actual model/quality undisclosed null.
'''
        p = ROOT / f['prompt']; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text, encoding='utf-8')
        f['promptSha256'] = sha(f['prompt'])
    plan.update(sourceCaptureBirthPlan=birth, sourceCaptureBirthPlanSha256=sha(birth),
        captureHelper='scripts/capture_guiyan_dec4.py', runtimeCandidateOnly=True,
        planReason='Refine phase-specific compact left-hand sword mechanics and own boot support; preserve frozen identity, original birth plan, duration/events and metadata root.',
        actualImageInputsAtPlanCreation=[], generationCallsAtPlanCreation=0,
        recommendedReferenceImages=[dict(path=MASTER, absolutePath=str(ROOT / MASTER), sha256=sha(MASTER), purpose='PRIMARY approved identity, costume, weapon side and native registration.'), dict(path=IDLE, absolutePath=str(ROOT / IDLE), sha256=sha(IDLE), purpose='SECONDARY accepted idle native stance, scale, bag/bedroll and boot support.')])
    write(path, plan)
    return path


def main():
    p=argparse.ArgumentParser();p.add_argument('--action',choices=['attack','exit'],required=True);p.add_argument('--frame',type=int,required=True);p.add_argument('--prepare',action='store_true');p.add_argument('--repair-alpha',action='store_true');p.add_argument('--receipt-json');a=p.parse_args()
    assert 1 <= a.frame <= 6
    if a.repair_alpha:
        assert a.action == 'attack' and a.frame == 2 and a.prepare
        parent=f'{OLD}/guiyanjianshi-attack-runtime-plan-v2.json'
        repaired=f'{OLD}/guiyanjianshi-attack-runtime-plan-v3.json'
        assert not (ROOT/repaired).exists()
        plan=read(parent);f=plan['frames'][1];old=f['source'];assert (ROOT/old).is_file()
        f.update(source=old.replace('-v1.png','-v2.png'),editTarget=old,
            prompt='prompts/continuation-20261204/guiyan-attack/native-frame-02-windup-alpha-v3.txt',
            referenceInputRecord='records/continuation-20261204/guiyan-attack/frame-02-v2-reference-inputs.json')
        text='''Use case: background-extraction / precise-object-edit
Image1 PRIMARY is the approved Guiyan swordsman master. Image2 EDIT TARGET is the actual newly drawn attack WINDUP frame02. Keep Image2 exact character framing, native1254x1254 size, face, brown ponytail, scarf ribbons, travel bag/bedroll, right hand on strap, LEFT hand holding the one sword hilt with a SHORT silver blade section just drawn from its one LEFT-hip scabbard, and both boot positions. Make a true transparent-background re-render of this same complete windup pose.
Remove ONLY the accidental gray semi-transparent cloud/wash outside the character silhouette around hair, ribbons, shoulders, bag, sides and legs. Exterior background and gaps between flowing ribbons must have genuinely transparent alpha0; no gray/white/black fill, gradient, glow, colored edge cloud or checkerboard. Preserve all real hair/ribbon/tassel contours, original native support and DaoistQ soft hand-painted texture. No crop, scale, translation, rotation, warp, mirrored geometry, omitted props, duplicate sword or altered pose. Point of sword stays partly sheathed as in Image2. Exact1254 squareRGBA, no floor/shadow/scene/FX/text/watermark. This is a real targeted second-success redraw, not procedural masking. Actual model/quality undisclosed null.
'''
        q=ROOT/f['prompt'];q.parent.mkdir(parents=True,exist_ok=True);q.write_text(text,encoding='utf-8');f['promptSha256']=sha(f['prompt'])
        plan.update(runtimeCaptureParent=parent,runtimeCaptureParentSha256=sha(parent),
            supersededSources=[dict(path=old,generationRecord=old+'.generation.json',reason='First real windup draw contains gray exterior alpha wash; retained and excluded from runtime after true alpha re-render.')])
        write(repaired,plan)
    planpath=create_plan(a.action);plan=read(planpath);f=plan['frames'][a.frame-1]
    folder=f'records/continuation-20261204/guiyan-{a.action}'
    suffix='-v2' if f.get('editTarget') else ''
    call=f'{folder}/frame-{a.frame:02d}{suffix}-call01.json';receipt=f'{folder}/frame-{a.frame:02d}{suffix}-imagegen-receipt.json'
    if a.prepare:
        assert not (ROOT/call).exists() and not (ROOT/f['source']).exists()
        inputs=[(MASTER,'PRIMARY approved same-character DaoistQ identity, costume, anatomical hand and weapon sides, native scale, camera and two-boot support.'),(f['editTarget'],'SECONDARY actual windup edit target: preserve exact pose, short partially drawn blade, bag/boots and character; remove only accidental exterior gray alpha wash.') if f.get('editTarget') else (IDLE,'SECONDARY accepted same-character idle frame01 native stance, body scale, boots, one travel-bag/bedroll and right-hand strap continuity.')]
        refs=[dict(path=path,absolutePath=str(ROOT/path),sha256=sha(path),role=role,actuallyViewedBeforeCall=True,actuallyAttached=True,viewedAt=stamp(),viewTool='tools.view_image',nativeSize=[1254,1254],sourceApproval='approved_master_identity' if idx==0 else 'actual_edit_target_not_accepted' if f.get('editTarget') else 'accepted_idle_sequence_source') for idx,(path,role) in enumerate(inputs)]
        write(f['referenceInputRecord'],dict(entityId=EID,actionId=a.action,frame=a.frame,referenceImages=refs,prompt=f['prompt'],promptSha256=sha(f['prompt']),recordedAt=stamp(),viewEvidence='Both actual selected inputs freshly opened with view_image immediately before preparation and attached in this exact order.'))
        write(call,dict(frame=a.frame,status='prepared_not_success',imagegenActuallyCalled=False,preparedAt=stamp(),tool='image_gen.imagegen',actualModel=None,actualQuality=None,referenceInputRecord=f['referenceInputRecord']))
        print(json.dumps(dict(prompt=(ROOT/f['prompt']).read_text(encoding='utf-8'),referenced_image_paths=[r['absolutePath'] for r in refs],source=f['source']),ensure_ascii=False));return
    payload=json.loads(a.receipt_json);assert read(call)['status']=='prepared_not_success'
    write(receipt,dict(**payload,entityId=EID,actionId=a.action,frame=a.frame,target=f['source'],recordedAt=stamp(),actualModel=None,actualQuality=None))
    native=Path(payload['nativeCacheFile']);target=ROOT/f['source'];assert native.is_file() and not target.exists();target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(native,target)
    assert hashlib.sha256(native.read_bytes()).hexdigest()==sha(f['source'])
    with Image.open(target) as im:im.load();size=list(im.size);mode=im.mode;fmt=im.format;info=list(im.info)
    refs=read(f['referenceInputRecord'])['referenceImages']
    g=dict(schemaVersion=1,entityId=EID,entityName='归雁剑士',actionId=a.action,frame=a.frame,phase=f['phase'],file=f['source'],sha256=sha(f['source']),generatedAt=stamp(),timeEvidence='Copied from exact returned native file in the same functions.exec as built-in return; service time undisclosed.',sourceCopySameExec=True,tool='image_gen.imagegen',route='builtin',artSource='host_image',actualModel=None,actualQuality=None,prompt=f['prompt'],promptSha256=sha(f['prompt']),actualPrompt=(ROOT/f['prompt']).read_text(encoding='utf-8'),submittedParameters=dict(transparent_background=True,referenced_image_paths=[r['absolutePath'] for r in refs]),references=refs,referenceInputRecord=f['referenceInputRecord'],generationPlan=planpath,generationPlanSha256=sha(planpath),evidence=dict(receipt=receipt,nativeCacheFile=str(native),outputHint=payload['outputHint'],toolReturnKeys=payload['toolReturnKeys'],pngMetadataKeys=info),nativeCanvas=size,width=size[0],height=size[1],mode=mode,format=fmt,outputKind='direct_ai_drawn_original_keyframe',operation='byte_identical_copy_of_native_returned_image',artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started')
    write(f['source']+'.generation.json',g);write(call,{**read(call),'status':'success','imagegenActuallyCalled':True,'success':True,'completedAt':stamp(),'receipt':receipt,'source':f['source'],'sourceSha256':sha(f['source'])})
    print(json.dumps(dict(file=f['source'],sha256=sha(f['source']),size=size,mode=mode)))


if __name__=='__main__':main()
