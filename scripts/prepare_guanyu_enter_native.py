"""Freeze six original GuanYu enter poses with her accepted inventory native master."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EID = 'classic-sanguo-guanyu'
MASTER = 'classic-expansion-20261129/guanyu-master-v1/source.png'
FORMAL = 'classic-expansion-20261129/guanyu-master-v1/master.png'
PLAN = 'records/continuation-20261127/guanyu-enter-native-plan.json'
PHASES = ['gather', 'step', 'present', 'reveal', 'recover', 'ready']
DURATIONS = [80, 80, 80, 120, 100, 100]
BASE = 'Use case: identity-preserve\nAsset type: ONE original native1254x1254 RGBA full-body hand-painted2D Daoist Q-version ENTER animation keyframe for 灵符对弈, 关羽, classic-sanguo-guanyu.\nImage1 is the USER-ACCEPTED native GuanYu full-body master from this project classic package. It is the SOLE actual image input and exact authority for identity, head/body volume, costume, guandao shape/ownership, camera, daylight, painted materials and native composition. No action candidate or other character is supplied.\nIDENTITY LOCK: same red/vermilion-faced chibi GuanYu with oversized rounded head and short stocky body, large brown almond eyes, thick dark strongly slanted eyebrows, small composed friendly closed-mouth smile, long black moustache and very long flowing black beard down over the chest toward the belt. Preserve the specific accepted face and beard. Green folded cloth cap/headscarf with gold cloud band, round pale-jade front setting and two long green/gold cloud-patterned tails flowing viewer-right; dark hair under the cap. Deep jade-green cloud-patterned robe, ivory/gold wide sleeves and puffed trousers, ornate warm-gold shoulder guard at viewer-right, jade/gold belt with ONE round pale-jade centre and red belt tassel; green/ivory/gold rounded boots. Same polished soft painted shading and warm soft daylight. No younger clean-shaven face, short beard, different cap, new crown, armor suit, cloak, mount, outfit or person.\nWEAPON / OWNERSHIP LOCK: exactly ONE complete long GUANDAO held upright by anatomical RIGHT hand at VIEWER-LEFT. Preserve the same broad green/silver crescent blade, curved pointed upper tip, inner secondary hook, ornate golden dragon-head socket with green eye, small jade/bead ornament and red weapon tassel, long dark-jade shaft and rounded golden lower finial. Blade and shaft are one continuous weapon. Keep the full upper tip and lower finial safely in canvas. The opposite anatomical LEFT hand at VIEWER-RIGHT rests relaxed near belt/hip; it is empty and never becomes a second weapon grip. Preserve wrist/finger connections. Never mirror/swap sides, shorten or crop pole, change blade to a straight sword/axe/spear, add a second guandao, sheath, glow or detached hand.\nCAMERA / ROOT LOCK: exact accepted front3q camera, native1254 square framing and head/body/weapon scale. Source visiblealpha>8 box approximately[151,33,1099,1225]. Native boot support: viewer-left bottom7px x431/sole1225, viewer-right x793/sole1220. Logical root[612,1225] is metadata only, never a translation instruction; keep original perspective sole difference. The long weapon shaft end nearx310/y1200 is NOT a boot/root. Weapon remains largely upright and near its original height/side so its tip does not run out of the upper frame. True newly drawn shoulder/elbow/hip/knee/ankle/face/beard articulation only, no camera move, zoom, whole-sprite translation/rotation/scale, fitting/warping/mirroring, cropping or transform-only pose. Only the explicitly requested tiny final arrival step may change one boot slightly; preserve all extremities with at least20px margin.\nOUTPUT: exactly one complete character in one absolute pose, square1254x1254 RGBA PNG, genuinely transparent background. No floor/shadow, scenery, checkerboard pixels, sheet/grid/panel, text/labels, border, other person, mount, glow, particles, cloud, slash trail, dust, spell, impact, injury or external FX. Normal full painted opacity. Preserve project Daoist chibi festive jade/ivory/gold/red style without adding holiday props.\nPOSE_REQUEST\nRender this single fresh complete anatomical drawing with accepted GuanYu identity and full original guandao; never copy or reverse another frame.\n'
POSES = ['GATHER / calm entrance anticipation. Soften both knees a little with both boots still near the original accepted support regions. Lower chin/chest slightly and softly lower eyelids, preserving composed friendly mouth and long beard shape. Anatomical right hand at viewer-left holds the same upright guandao at near-original shaft position/height; bend elbow/shoulder a little rather than lowering the whole weapon or image. Empty left hand stays near viewer-right waist. Beard, cap tails and sleeves gather gently. Fresh joint pose, no whole-character shrink or translation.', 'STEP / one small controlled final arrival step. Keep viewer-left boot as support near its accepted footprint. Articulate viewer-right knee/ankle so its boot moves only a small amount forward toward the viewer, about8native pixels, without an overall image shift. Raise head halfway, open eyes and chest. Right hand viewer-left maintains one largely upright full guandao at original side/height with entire crescent tip and gold shaft tail visible; empty left hand stays near viewer-right belt/hip. Long beard and cap tails lag softly, preserving original body/face volume. No lunge, attack or blade swing.', 'PRESENT / complete arrival and meet viewer. Set both boots back near the accepted grounded broad stance, straighten chest/head almost to ready height, eyes open and subtle proud friendly smile. Anatomical right shoulder/elbow at viewer-left articulates slightly outward to present the same single guandao; keep shaft largely upright and full weapon within its original safe height envelope. Anatomical left empty hand stays near viewer-right waist. Long beard settles along the chest, green cap tails open a little. New shoulder/hip/knee/cloth drawing, never a shifted master.', 'REVEAL / ceremonial entrance highlight at240ms. Open chest/shoulders modestly, lift chin only a little and show composed confident friendly expression with both brown eyes open. Anatomical right hand at viewer-left confidently presents the original upright green-shaft guandao, broad green/silver curved blade and gold dragon socket clearly readable, entire tip and lower gold finial visible. Empty left hand remains at viewer-right belt/hip. Both boots grounded near original perspective support regions; original stocky Q head/body volume remains. Beard, robe edges and headscarf tails open gently. Ordinary character reveal only: no attack, glowing eyes, magic or particles.', 'RECOVER / soften from the display. Relax chest and right elbow halfway toward the accepted resting pose while right hand at viewer-left continuously grips the same upright complete guandao at the original side. Empty left hand/elbow at viewer-right relax near the belt, chin returns toward master gaze, knees soften. Long beard, headscarf tails, sleeves and two distinct red tassels settle with small natural lag. Keep the exact red face, cap, shoulder guard, robe and weapon design. Fresh intermediate recovery, not frame3 reused or reverse playback.', 'READY / settled entrance end hold. Return close to the accepted full-body front3q broad stance: both boots grounded at their original different perspective sole heights, steady oversized head, open brown eyes and small composed friendly smile. Anatomical right hand viewer-left retains one upright full green/silver curved-blade guandao with gold dragon socket, complete long shaft and golden tail; empty anatomical left hand viewer-right rests at belt/hip. Long black beard, green cap tails, sleeves and tassels finish settling. Fresh ready drawing, never copied master pixels or duplicated earlier frame. Ready to transition to idle.']

def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()

def main():
    contract = json.loads((ROOT / 'animations/action-contract.json').read_text(encoding='utf-8-sig'))
    inventory = json.loads((ROOT / 'records/art-inventory.json').read_text(encoding='utf-8-sig'))
    action = next(x for x in contract['actions'] if x['id'] == f'anim-{EID}-portrait-enter')
    entity = next(x for x in contract['entities'] if x['id'] == EID)
    master = next(x for x in inventory['items'] if x['id'] == f'master-{EID}')
    assert master['sourceDesignPath'] == MASTER and master['artAcceptance'] == 'accepted' and master['userReview']['status'] == 'confirmed'
    assert entity['masterStatus'] == 'accepted_master_identity'
    assert sha(FORMAL) == action['approvedMaster']['sha256'] == master['userReview']['candidate']['sha256']
    assert sha(MASTER) == '53291fe8b3a49a31d49c4771a4347318b173aa89edd49069eba10ee8dabcb717'
    spec = action['designSpecification']
    assert spec['kind'] == 'oneshot' and spec['targetFrames'] == 6 and spec['targetDurationMs'] == 560
    assert spec['events'] == [dict(name='custom:reveal', atMs=240)]
    assert not (ROOT / PLAN).exists()
    registrationPath = 'records/continuation-20261127/guanyu-registration-plan.json'
    registration = json.loads((ROOT / registrationPath).read_text(encoding='utf-8'))
    assert sha(registrationPath) == '05fd492a921e75f383b7d0cd5b5ad71d87703510b651f1c8580d619f558bd37b'
    assert registration['sourceAnchorTopLeft'] == [612, 1225] and registration['anchorTopLeft'] == [657, 1270]
    assert registration['nativeMaster']['sha256'] == sha(MASTER) and registration['formalApprovedMaster']['sha256'] == sha(FORMAL)
    frames = []
    for index, (phase, duration, pose) in enumerate(zip(PHASES, DURATIONS, POSES), 1):
        prompt = f'prompts/continuation-20261127/guanyu-enter/native-frame-{index:02d}-{phase}-v1.txt'
        file = ROOT / prompt
        assert not file.exists()
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(BASE.replace('POSE_REQUEST', f'Action enter, frame{index}/6, start{sum(DURATIONS[:index-1])}ms, duration{duration}ms: {pose}'), encoding='utf-8')
        frames.append(dict(frame=index, phase=phase, durationMs=duration, startMs=sum(DURATIONS[:index-1]), prompt=prompt,
            promptSha256=sha(prompt), source=f'animations/{EID}/front3q/enter/source/frame-{index:02d}-v1.png',
            referenceInputRecord=f'records/continuation-20261127/guanyu-enter-native-frame-{index:02d}-reference-inputs.json'))
    plan = dict(entityId=EID, entityName='关羽', actionId='enter', contractActionId=action['id'],
        recordedAt=datetime.now(timezone.utc).isoformat(), tool='image_gen.imagegen', route='builtin_image_gen', artSource='host_image',
        actualModel=None, actualQuality=None, approvedMaster=dict(path=MASTER, absolutePath=str(ROOT / MASTER), sha256=sha(MASTER), approval='user_accepted_native_master'),
        formalApprovedMaster=dict(path=FORMAL, sha256=sha(FORMAL)), inventorySourceDesignPath=master['sourceDesignPath'], sharedRootRegistration=registrationPath, sharedRootRegistrationSha256=sha(registrationPath), rootIndependentlyRecomputedBeforeGeneration=True, sourceNativeCanvas=[1254, 1254],
        actualNativeSizePolicy='Requested1254; no size selector. Preserve/report actual returned dimensions; never resize native source.',
        deliveryCanvas=[1344, 1344], sourceOffset=[45, 45], sourceScale=1, sourceAnchorTopLeft=[612, 1225], anchorTopLeft=[657, 1270],
        anchorBasis='Own accepted native boot proxies431,1225 and793,1220 -> midpoint612, lower boot1225. Shaft finial excluded. Shared same-character registration independently checked before generation; no fitting.',
        perFrameTransformsForbidden=True, uniformAlphaCleanupThresholdInclusive=8, frames=frames, durationsMs=DURATIONS,
        totalDurationMs=560, loop=False, events=spec['events'], maxAttemptsPerFrame=2,
        status='candidate_pending_user_review', artAcceptance='candidate_pending_user_review', userReviewConfirmed=False, unityValidation='not_started',
        notes=['Only primary/actual generation image is this character inventory.sourceDesignPath accepted native master. No unapproved idle/hurt/other-action source or other character attached.',
            'Freshly tools.view_image this exact native master before EACH call; submit its actual absolute referenced_image_paths.',
            'Same functions.exec return -> receipt + byte-identical project source + generation sidecar -> generatedImage. Preserve original cache.',
            'At most2 real attempts per frame; successful native frames never regenerated. Record actual failed/aborted/unconfirmed outcomes truthfully and recover same result first.',
            'Only builtin image_gen. No API/CLI/paid route, GUI/browser/CUA/Git or shared inventory/docs mutation. All earlier owned sets frozen.',
            'Only alpha<=8 to0 with RGB unchanged then45px zeroRGBA pad. No fit/scale/per-frame translation/rotation/mirroring/warp/copy/reverse.',
            'Candidate only. User whole-action original-speed approval and Unity import/runtime verification remain pending. No gameplay/card rules added.'])
    path = ROOT / PLAN
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(plan=PLAN, sha256=sha(PLAN), frames=6, sourceRoot=[612, 1225], outputRoot=[657, 1270]), ensure_ascii=False))

if __name__ == '__main__':
    main()
