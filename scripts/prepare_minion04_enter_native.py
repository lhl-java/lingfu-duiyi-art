"""Freeze six original Tayun enter poses with her accepted inventory native master."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EID = 'collectible-f01-minion-04'
MASTER = f'art/characters/{EID}-master-v1.png'
FORMAL = f'delivery/characters/{EID}/master.png'
PLAN = 'records/continuation-20261127/minion04-enter-native-plan.json'
PHASES = ['gather', 'step', 'present', 'reveal', 'recover', 'ready']
DURATIONS = [80, 80, 80, 120, 100, 100]
BASE = "Use case: identity-preserve\nAsset type: one original native1254x1254 RGBA full-body hand-painted2D Daoist Q-version animation keyframe for 灵符对弈, 踏云女侠, collectible-f01-minion-04.\nImage1 is the USER-ACCEPTED native full-body master, the sole actual image input and exact authority for identity, costume, proportions, equipment ownership, materials, palette, painting, camera, lighting and composition. Do not invent from the name or substitute the card's airborne pose.\nIDENTITY LOCK: same youthful Chinese chibi swordswoman, oversized round head and short body, large warm brown eyes, small nose, cheerful face. Very long deep blue-black high ponytail flowing broadly viewer-left, ornate gold/jade crown and small white five-petal flower ornaments, matching jade/gold earrings. Short jade-green Daoist robe with ivory/gold wide sleeves and layered ivory skirt, gold cloud motifs, large round green jade belt fitting, white flowers, dark green/gold wristguards. Exactly two separate red tassels: sword tassel near viewer-left hilt and belt tassel at viewer-right hip. Tall white rounded boots with jade-green/gold floral cuffs/toecaps and small green bows. Same warm clean painted shading and festive jade/ivory/gold/red palette. No new costume, beard, extra crown, hat, cloak, scabbard or other person.\nEQUIPMENT/SIDE LOCK: exactly ONE straight double-edged SILVER SWORD with same ornate gold guard, central round jade setting, gold/brown handle, jade beads and red tassel. Anatomical RIGHT hand at VIEWER-LEFT wraps the hilt; blade extends almost horizontally to VIEWER-LEFT, fully drawn and unobstructed. This is NOT the sheathed weapon of another character. Anatomical LEFT arm extends to VIEWER-RIGHT, hand an OPEN PALM with natural fingers, never holds a second object. Keep wrist connection and finger anatomy, never swap hands, mirror, shorten/cut sword, duplicate blade, add scabbard or detached finger.\nCAMERA/FRAMING LOCK: exact accepted master front3q camera and native1254 composition. Master visiblealpha>8 box approximately[49,68,1155,1202]. Same head/body/weapon volume and warm soft daylight lighting, long hair/ribbons and blade tip fully inside with safe margin. Original viewer-left white boot sole1202, viewer-right sole1190 (use image). Logical root [797,1202] is metadata only, NOT a translation instruction. Keep original boot footprint regions and perspective sole-height difference; only the explicitly requested small arrival step may articulate a boot slightly forward. Articulate joints, face, folds, hair and tassels; do not move/scale/rigidly rotate the whole image, change camera, fit/trim/warp/mirror or crop extremities.\nOUTPUT: exactly one complete character, one absolute pose, square1254x1254 RGBA PNG with genuine transparent background. No cloud, ground shadow, scene, floor, checkerboard pixels, grid, frame, panels, text, labels, particles, glow, trail, sword slash, dust, blood, injury or external effects. Preserve accepted Daoist Q-version art style without inventing holiday props.\nPOSE_REQUEST\nRender one independently drawn anatomical pose, not a transformed or duplicated still.\n"
POSES = [
    'GATHER / calm entrance anticipation. Compress the knees a little while both white boots remain near their accepted original perspective support positions. Lower chin and chest slightly, eyelids softly lowered, friendly small smile. Anatomical RIGHT hand at viewer-left retains the single complete silver sword, forearm lowering only a little while blade still extends safely toward viewer-left at near-horizontal harmless angle. Anatomical LEFT empty hand at viewer-right remains an open palm with natural fingers. Long ponytail, ribbons, sleeves and layered skirt gather gently. Fresh full anatomical drawing, not a globally lowered or scaled master.',
    'STEP / small controlled final arrival step. Keep viewer-right boot planted near its accepted perspective region, bend and articulate viewer-left knee to place its boot only slightly forward toward the viewer, about10native pixels, without overall sprite translation. Raise head halfway and open eyes. Chest/shoulders begin opening; right hand viewer-left maintains one complete original silver sword at safe near-horizontal angle, left hand viewer-right stays empty open palm. Slight natural lag in long ponytail/ribbons/skirt. Keep identical head/body/sword scale. No lunge or attack.',
    'PRESENT / complete the short arrival step. Set both boots near the accepted grounded broad stance, straighten chest/head nearly to master ready posture, eyes open and cheerful smile. Extend the anatomical RIGHT forearm at viewer-left just a little to present the same complete silver sword, blade pointing left at its accepted safe angle. Anatomical LEFT arm at viewer-right opens the empty palm gently. Long ponytail/ribbons and skirt open slightly in response. Preserve one sword, two hands, natural five-finger palm silhouette and exact native head/body volume. Not a sword swing or spell.',
    'REVEAL / friendly entrance highlight at240ms. Proud but warm open chest, steady head and both eyes open, bright cheerful small open-mouth smile. Anatomical RIGHT hand at viewer-left confidently presents the same straight silver sword with gold/jade guard, blade near-horizontal toward viewer-left and its entire tip safely inside canvas. Anatomical LEFT open palm at viewer-right presents outward only slightly. Shoulders/elbows/knees articulate, but no new body mass, camera, scale or overall translation. Both boots grounded near original perspective regions. Ponytail/ribbons and skirt flare gently; no glow, slash, FX or extra object.',
    'RECOVER / ease back from reveal. Relax chest and shoulders halfway toward master resting posture, head steadies and cheerful mouth softens. Right elbow at viewer-left eases inward while its hand continuously grips the one complete silver sword, keeping blade to viewer-left; left elbow at viewer-right softens while hand remains empty open palm. Knees soften modestly, boots near master stance. Long ponytail, ribbons, skirt and two separate red tassels start settling. Independently draw this intermediate recovery, not frame3 reused or reverse playback.',
    'READY / settled entrance end hold. Return close to accepted front3q full-body ready stance, both white boots grounded at original different perspective heights. Same large brown eyes open, recognisable joyful youthful face, small cheerful smile and unchanged oversized head/short body proportions. Anatomical RIGHT hand remains viewer-left with one full silver sword, blade extended safely left at accepted near-horizontal angle. Anatomical LEFT arm/empty open palm remains viewer-right. Long dark ponytail, crown/white flowers, ribbons, skirt and tassels finish settling. Fresh full ready drawing, no copied master or duplicate earlier frame. End ready for idle.'
]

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
    assert sha(MASTER) == 'e9cfa58257bea6cf18991196de040263961176dc65331c3e432d116be4c3cd93'
    spec = action['designSpecification']
    assert spec['kind'] == 'oneshot' and spec['targetFrames'] == 6 and spec['targetDurationMs'] == 560
    assert spec['events'] == [dict(name='custom:reveal', atMs=240)]
    assert not (ROOT / PLAN).exists()
    frames = []
    for index, (phase, duration, pose) in enumerate(zip(PHASES, DURATIONS, POSES), 1):
        prompt = f'prompts/continuation-20261127/minion04-enter/native-frame-{index:02d}-{phase}-v1.txt'
        file = ROOT / prompt
        assert not file.exists()
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(BASE.replace('POSE_REQUEST', f'Action enter, frame{index}/6, start{sum(DURATIONS[:index-1])}ms, duration{duration}ms: {pose}'), encoding='utf-8')
        frames.append(dict(frame=index, phase=phase, durationMs=duration, startMs=sum(DURATIONS[:index-1]), prompt=prompt,
            promptSha256=sha(prompt), source=f'animations/{EID}/front3q/enter/source/frame-{index:02d}-v1.png',
            referenceInputRecord=f'records/continuation-20261127/minion04-enter-native-frame-{index:02d}-reference-inputs.json'))
    plan = dict(entityId=EID, entityName='踏云女侠', actionId='enter', contractActionId=action['id'],
        recordedAt=datetime.now(timezone.utc).isoformat(), tool='image_gen.imagegen', route='builtin_image_gen', artSource='host_image',
        actualModel=None, actualQuality=None, approvedMaster=dict(path=MASTER, absolutePath=str(ROOT / MASTER), sha256=sha(MASTER), approval='user_accepted_native_master'),
        formalApprovedMaster=dict(path=FORMAL, sha256=sha(FORMAL)), inventorySourceDesignPath=master['sourceDesignPath'], sourceNativeCanvas=[1254, 1254],
        actualNativeSizePolicy='Requested1254; no size selector. Preserve/report actual returned dimensions; never resize native source.',
        deliveryCanvas=[1344, 1344], sourceOffset=[45, 45], sourceScale=1, sourceAnchorTopLeft=[797, 1202], anchorTopLeft=[842, 1247],
        anchorBasis='Own accepted native master boot proxies639.5,1202 and954,1190 -> rounded midpoint797, lower sole1202. Same entity idle/hurt root; no artwork fitting.',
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
    print(json.dumps(dict(plan=PLAN, sha256=sha(PLAN), frames=6, sourceRoot=[797, 1202], outputRoot=[842, 1247]), ensure_ascii=False))

if __name__ == '__main__':
    main()
