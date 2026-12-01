"""Freeze six peaceful original Songwen exit poses before native builtin generation."""
import ast
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EID = 'collectible-f01-minion-03'
MASTER = f'art/characters/{EID}-master-v1.png'
FORMAL = f'delivery/characters/{EID}/master.png'
PLAN = 'records/continuation-20261127/minion03-exit-native-plan.json'
PHASES = ['lower', 'prepare', 'sidestep', 'lookback', 'collect', 'settle']
DURATIONS = [80, 80, 80, 80, 80, 160]
POSES = [
    'LOWER / peaceful departure preparation. Begin from the accepted wide stance with both boots grounded in their original perspective regions. Relax shoulders and extend the anatomical LEFT elbow a little so its hand at VIEWER-RIGHT lowers the SAME fully SHEATHED sword grip only about8 native pixels. Tilt the complete sheath slightly toward viewer-right, never draw its blade, so its complete rounded gold tip remains near the original floor level and safely inside canvas. Anatomical right fist remains at viewer-left waist and relaxes. Head stays recognisable front3q, eyes open, warm small closed-mouth smile. Newly draw wrist/elbow/shoulder and cloth changes; no rigid sprite shift.',
    'PREPARE / turn head before leaving. Preserve the lowered single fully sheathed sword at viewer-right in anatomical LEFT hand; right fist stays near viewer-left waist. Turn the head and gaze gently about10degrees toward viewer-right, while preserving a recognisable two-eye front3q face. Upper chest follows only a little; hips stay supported, viewer-left boot planted, viewer-right knee softens. Keep the short squared beard, head size, jade disc and stocky body constant. Calm expression; ribbons and separate red tassels lag gently. True neck/shoulder/knee articulation, no whole-image rotation or mirrored camera.',
    'SIDESTEP / one quiet short side step toward viewer-right. Keep viewer-left boot as grounded support near its original position; flex the viewer-right knee and advance its boot only about20native pixels toward viewer-right with the toe slightly raised. Pelvis articulates modestly between the legs, never translate the whole image. Head looks gently along viewer-right departure direction. Anatomical LEFT hand at viewer-right still visibly wraps the same sword handle, complete brown/gold sheath lowered slightly with tip fully in frame; right fist remains viewer-left waist. Open robe hem around stepping knee. No sword swing, blade draw, attack or scale change.',
    'LOOKBACK / friendly farewell during the step. Viewer-right boot has just planted at the short-step location, viewer-left knee begins following. Shoulders remain gently turned toward viewer-right while head turns back toward the viewer, both brown eyes open and a small warm closed-mouth smile. Preserve the accepted front3q camera, stocky middle-aged face and short dark beard; no profile/back view. Anatomical LEFT hand at viewer-right keeps one complete fully sheathed sword, right fist near viewer-left waist. Sleeves, gold ribbons and two separate red tassels follow with restrained lag. Fresh articulated look-back pose, never previous frame replay.',
    'COLLECT / following-foot collection, custom:leave at400ms. Bend the viewer-left knee/ankle to collect its boot inward only about15native pixels toward viewer-right while the viewer-right boot supports the body at the small-step position. Balance hips between the boots, avoid global translation. Head keeps a gentle look back toward viewer with small farewell smile. Anatomical LEFT hand at viewer-right maintains its grip on the same full brown/gold SHEATHED sword, whose entire tip stays visible near floor level. Right fist/elbow relax near viewer-left waist. Ribbons and robe hem settle. Normal full character opacity; leave is runtime metadata, never fade or erase pixels.',
    'SETTLE / quiet fully visible end hold160ms. Complete the small step in a relaxed balanced front3q stance close to accepted framing, both boots grounded, following viewer-left boot slightly collected toward viewer-right. Head steadies with both eyes open and small friendly farewell smile; shoulders, elbows, knees and cloth finish settling. Anatomical LEFT hand remains at viewer-right on the same single completely SHEATHED brown/gold sword, lowered a little with complete rounded gold tip visible safely inside canvas. Right fist stays near viewer-left waist. New complete anatomical end pose, no copied master, duplicate or reverse frame. Hold normal opacity; removal/fade/FX belong separately to runtime.'
]

def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()

def main():
    contract = json.loads((ROOT / 'animations/action-contract.json').read_text(encoding='utf-8-sig'))
    action = next(x for x in contract['actions'] if x['id'] == f'anim-{EID}-portrait-exit')
    entity = next(x for x in contract['entities'] if x['id'] == EID)
    inv = json.loads((ROOT / 'records/art-inventory.json').read_text(encoding='utf-8-sig'))
    master = next(x for x in inv['items'] if x['id'] == f'master-{EID}')
    assert master['artAcceptance'] == 'accepted' and master['userReview']['status'] == 'confirmed'
    assert entity['masterStatus'] == 'accepted_master_identity'
    assert sha(FORMAL) == action['approvedMaster']['sha256'] == master['userReview']['candidate']['sha256']
    assert sha(MASTER) == '0e065e7bb4c0ab46db07f181fee3bcfd28c8afb5cd13141a18239c2c6aac59f1'
    spec = action['designSpecification']
    assert spec['kind'] == 'oneshot' and spec['targetFrames'] == 6 and spec['targetDurationMs'] == 560
    assert spec['events'] == [dict(name='custom:leave', atMs=400)]
    assert not (ROOT / PLAN).exists()
    # Copy the already established identity prose into the new standalone prompts.
    # This script does not modify or import the other action owner's helper.
    tree = ast.parse((ROOT / 'scripts/prepare_minion03_idle_hurt_native.py').read_text(encoding='utf-8'))
    base = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'BASE' for t in n.targets))
    base = base.replace('Keep boots near original footprint regions;', 'A short deliberate side-step may articulate one boot20px and collect the following boot15px; keep the same overall framing and head/body scale;')
    base = base.replace('Sword is upright beside the viewer-right leg', 'Sword stays largely upright, slightly lowered and gently tilted beside the viewer-right leg')
    frames = []
    for index, (phase, duration, pose) in enumerate(zip(PHASES, DURATIONS, POSES), 1):
        prompt = f'prompts/continuation-20261127/minion03-exit/native-frame-{index:02d}-{phase}-v1.txt'
        file = ROOT / prompt
        assert not file.exists()
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(base.replace('POSE_REQUEST', f'Action exit, frame{index}/6, start{sum(DURATIONS[:index-1])}ms, duration{duration}ms: {pose}'), encoding='utf-8')
        frames.append(dict(frame=index, phase=phase, durationMs=duration, startMs=sum(DURATIONS[:index-1]),
            prompt=prompt, promptSha256=sha(prompt), source=f'animations/{EID}/front3q/exit/source/frame-{index:02d}-v1.png',
            referenceInputRecord=f'records/continuation-20261127/minion03-exit-native-frame-{index:02d}-reference-inputs.json'))
    plan = dict(entityId=EID, entityName='松纹剑侍', actionId='exit', contractActionId=action['id'],
        recordedAt=datetime.now(timezone.utc).isoformat(), tool='image_gen.imagegen', route='builtin_image_gen', artSource='host_image',
        actualModel=None, actualQuality=None, approvedMaster=dict(path=MASTER, absolutePath=str(ROOT / MASTER), sha256=sha(MASTER), approval='user_accepted_native_master'),
        formalApprovedMaster=dict(path=FORMAL, sha256=sha(FORMAL)), sourceNativeCanvas=[1254, 1254],
        actualNativeSizePolicy='Requested1254; no size selector. Preserve and report actual returned size; never resize source.',
        deliveryCanvas=[1344, 1344], sourceOffset=[45, 45], sourceScale=1, sourceAnchorTopLeft=[620, 1216],
        anchorTopLeft=[665, 1261], anchorBasis='Same Songwen logical root as idle/hurt/enter. Metadata only; never fit or move a drawing.',
        perFrameTransformsForbidden=True, uniformAlphaCleanupThresholdInclusive=8, frames=frames, durationsMs=DURATIONS,
        totalDurationMs=560, loop=False, events=spec['events'], maxAttemptsPerFrame=2,
        status='candidate_pending_user_review', artAcceptance='candidate_pending_user_review', userReviewConfirmed=False, unityValidation='not_started',
        notes=['Primary and sole generation reference is this same-character user-accepted native master; no unapproved enter/idle/hurt candidates or other characters attached.',
            'Freshly tools.view_image native master immediately before EACH generation and attach its actual absolute path.',
            'Same functions.exec return -> receipt + raw byte-identical project source + generation sidecar -> generatedImage. Preserve native cache.',
            'Maximum2 real attempts per frame. Record errors/abort truthfully; recover same returned result first. Never regenerate an already successful frame.',
            'Only builtin image_gen; no paid API/CLI/GUI/browser/Git. Old enter owned set frozen; do not modify shared inventory/docs or other actions.',
            'Only alpha<=8 set0 with RGB retained plus45px zeroRGBA padding. No per-frame fit/scale/image shift/rotation/mirroring/warp/copy/reverse.',
            'Character fully visible and normal opacity in all PNGs; leave400 is runtime metadata only. User full-action approval and Unity are pending.'])
    path = ROOT / PLAN
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(plan=PLAN, sha256=sha(PLAN), frames=6, durationsMs=DURATIONS, totalDurationMs=560), ensure_ascii=False))

if __name__ == '__main__':
    main()
