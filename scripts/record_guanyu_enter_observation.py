"""Record GuanYu enter inspection after actual tools.view_image calls; no image mutation."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'qa/continuation-20261127/guanyu-enter'
BASE = 'delivery/animations/classic-sanguo-guanyu/front3q/enter'
MASTER = 'classic-expansion-20261129/guanyu-master-v1/source.png'
FORMAL = 'classic-expansion-20261129/guanyu-master-v1/master.png'

def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()

def write(path, data):
    assert not (ROOT / path).exists(), 'Observation exists; preserve the prior inspection record'
    (ROOT / path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def record(mode):
    measure = read(PREFIX + '-native-measurements.json')
    for protected in measure['protectedSourceHashes']:
        assert sha(protected['path']) == protected['sha256']
    assert sha(MASTER) == '53291fe8b3a49a31d49c4771a4347318b173aa89edd49069eba10ee8dabcb717'
    assert sha(FORMAL) == '3a2a5956bb7a0385e836c1ada72660de7fba2dd00541944dfd0136a1a57608bc'
    assert sha('records/continuation-20261127/guanyu-registration-plan.json') == '05fd492a921e75f383b7d0cd5b5ad71d87703510b651f1c8580d619f558bd37b'
    common = dict(entityId='classic-sanguo-guanyu', entityName='关羽', actionId='enter',
        recordedAt=datetime.now(timezone.utc).isoformat(), actualViewTool='tools.view_image',
        artAcceptance='candidate_pending_user_review', status='candidate_pending_user_review',
        userReviewConfirmed=False, unityValidation='not_started', unityValidatedActions=0,
        wholeActionOriginalSpeedPlaybackActuallyViewed=False, noGUIBrowserOrEngineInspection=True)
    if mode == 'native':
        frames = measure['frames'][1:]
        sources = [f['file'] for f in frames]
        files = [MASTER, FORMAL, PREFIX + '-native-contact.png', PREFIX + '-native-boot-grid.png'] + sources
        observations = [
            'Head/chest lower and eyelids narrow in gather; knees compress. The green cap tails fold closer to the body, with rightmost visible silhouette1045 versus master1099. Anatomical right hand at viewer-left holds one full upright guandao; opposite left hand remains empty at belt. Both boots and complete gold shaft tail remain visible.',
            'Head/chest rise and eyes open. Viewer-right knee/boot turn inward and forward; bottom7px support proxy775/1224 versus master793/1220. Viewer-left support431/1224 remains near master431/1225. This contour evidence does not establish an exact8px forward-only step. Beard becomes fuller and cap tails extend again.',
            'Chest opens, left empty hand at viewer-right stays near belt and both boots spread slightly. Left boot proxy412.5/1227 and right808/1224 versus master431/1225 and793/1220. Blade tip remains complete with28px top margin. Beard, sleeve and robe expand; one guandao remains in the original holding hand.',
            'Reveal shows composed friendly closed-mouth smile and open chest. Both boots return near master regions429/1225 and795/1220. White wide sleeves, green robe hem and cap tails spread farthest right to1148. Two hands, one whole crescent blade, dragon socket, red weapon tassel, shaft and rounded gold finial remain visible.',
            'Shoulders/robe/cap tails relax toward the ready stance. Empty left hand stays at belt; right hand holds the upright blade. Beard shape, shoulder guard cloud details and robe motifs change from reveal. Boot proxies431/1224 and792/1221 are near master but do not prove continuous ground contact.',
            'Ready stance is close to accepted mother identity: red face, thick slanted brows, long dark beard, green cap and two patterned tails, green/ivory/gold clothing and boots. Both hands retain their ownership, full original weapon is visible. End drawing is independent; exact ready-to-idle transition has not been watched or accepted.'
        ]
        areas = []
        for source in sources:
            with Image.open(ROOT / source) as image:
                areas.append(sum(image.getchannel('A').histogram()[9:]))
        warning = lambda identifier, value, threshold: dict(id=identifier, value=value, threshold=threshold, files=sources)
        warnings = [
            warning('entry_step_and_ground_support_continuity_pending',
                dict(observation='Frame2 viewer-right boot moves inward while its knee/ankle turn; frame3 stance widens to both sides, then reveal returns near master. All changes are retained in native coordinates without fitting. Exact8px forward-only motion is not verified.',
                    master=measure['frames'][0]['feet'], frames=[dict(frame=i+1, feet=f['feet']) for i, f in enumerate(frames)]),
                'Original-speed whole-action foot, weight-shift and anatomy review required. Fixed boot ROI contours are proxies, never root-registration instructions.'),
            warning('head_beard_cap_tail_and_robe_volume_continuity_pending',
                dict(observation='Gather lowers the face and narrows the cap-tail envelope; open/reveal phases broaden sleeves, beard and trailing cloth. Head, beard locks, cap folds, shoulder ornament and cloud patterns are independently redrawn. Neither static silhouettes nor fixed root metadata prove stable body volume.',
                    silhouetteAlphaAbove8Areas=areas, visibleBBoxes=[f['visibleAlphaAbove8BBox'] for f in frames]),
                'Whole-action head/body/cloth/beard continuity and ready-to-idle transition remain unapproved.'),
            warning('guandao_hand_and_rigid_prop_continuity_pending',
                'All six full native drawings retain one complete upright green/silver crescent guandao in anatomical right hand viewer-left and empty left hand viewer-right near belt. No extra arm, second weapon or cropped tip/finial seen. Grip fingers, dragon socket, curve, apparent shaft angle, tassel and opposite hand drawing vary.',
                'Original-speed hand anatomy and rigid-prop continuity remain pending; identity and completeness are static observations only.'),
            warning('entry_reveal_and_recovery_rhythm_unvalidated',
                'Six frames80/80/80/120/100/100ms=560ms; reveal240 at frame4 start is an art cue. No external FX added. Static native inspection does not establish original-speed entrance/recovery rhythm or runtime event behavior.',
                'User complete-action original-speed review and Unity import/event/runtime checks remain pending.')
        ]
        common.update(actuallyInspectedNativeContactAndBootGrid=True, actuallyInspectedNativeMaster=True,
            actuallyInspectedFormalMaster=True, actuallyOpenedAllSixNativeSources=True,
            viewedFiles=[dict(path=f, absolutePath=str(ROOT/f), sha256=sha(f)) for f in files],
            generationEvidenceNote='Prior worker receipts/reference-inputs record a fresh actual mother view and actual attachment before each successful call, with same-exec raw copy. This resumed packaging inspection made no new generation call.',
            actualSuccessfulNativeGenerations=6, newAiCallsDuringResumedPackaging=0,
            anchorTopLeft=[657,1270], sourceAnchorTopLeft=[612,1225], sourceOffset=[45,45], scale=1, perFrameTranslation=[0,0],
            identityReview='Actual accepted native/formal mother, every full native frame, light/dark contact and1:1 boot grid were opened. Recognisable Daoist chibi GuanYu: red face, slanted dark brows, very long black beard, folded green/gold/jade cap with two right-flowing tails, jade/ivory/gold cloud clothing and boots. Mother is accepted; this new action remains candidate.',
            limbReview='Two arms/hands and two boots visible in all six. Original right holding hand at viewer-left, empty left at viewer-right. No obvious extra limb observed. Finger/anatomical continuity remains pending.',
            perFrameObservations=[dict(frame=i+1, phase=p, observed=o) for i,(p,o) in enumerate(zip(['gather','step','present','reveal','recover','ready'],observations))],
            footProxyCaveat=measure['footProxyCaveat'], warnings=warnings)
        write(PREFIX + '-manual-observation.json', common)
    else:
        files = [BASE + '/previews/contact-light-dark.png', BASE + '/previews/contact-128-light-dark.png']
        common.update(actuallyViewed=True, outputContactsActuallyViewed=True,
            viewedFiles=[dict(path=f, absolutePath=str(ROOT/f), sha256=sha(f)) for f in files],
            observations={
                '512':'All six exported frames remain clear in light and dark. Red face, long beard, green cloth cap, gold/jade front, green/ivory robe and complete upright crescent guandao identify GuanYu. Both boots and the weapon finial are inside the cells. Gather lowers head/eyes; open/reveal broadens sleeve and cap tails; step/present feet, beard locks, blade/dragon and gold cloud ornament vary. No opaque rectangular backdrop seen. Static readability does not accept continuity.',
                '128':'Red face, dark beard, green cap/clothing and upright blade remain recognisable at128 on both backgrounds. Gold dragon/finger/cloud details reduce. Gather/open/reveal/ready differences can still be distinguished; small stance and robe-envelope changes remain. No original-speed motion judgment is claimed.',
                'registration':'Uniform45px padding preserves all native coordinates. Shared root612,1225 ->657,1270 stays identical metadata, with guandao finial excluded. No per-frame fitting, translation or rescaling was applied.'},
            sourceMasterActuallyViewed=True, wholeActionPlaybackReason='No GUI/browser/player automation used. GIF frame counts/durations and HTML source are technically checked separately; static contacts do not constitute watching real-time playback.',
            newAiCallsDuringInspection=0, newBuiltinGenerationsThisBatch=6)
        write(PREFIX + '-post-package-visual-observation.json', common)
    print(json.dumps(dict(mode=mode, recorded=True, userReviewConfirmed=False, unityValidatedActions=0)))

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode', choices=['native','exported'])
    record(parser.parse_args().mode)
