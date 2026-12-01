"""Record actual Codex static visual observations, without granting user approval."""
import argparse, json
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PREFIX='qa/continuation-20261127/tingfeng-attack'
OBS=PREFIX+'-manual-observation.json'
def stamp():return datetime.now(timezone.utc).isoformat()
def write(data):(ROOT/OBS).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def native():
    assert not (ROOT/OBS).exists()
    m=json.loads((ROOT/(PREFIX+'-native-measurements.json')).read_text(encoding='utf-8'))
    files=[r['file'] for r in m['frames'][1:]]
    warnings=[]
    for side,label in enumerate(['viewer_left','viewer_right']):
        feet=[r['feet'][side] for r in m['frames'][1:]];base=m['frames'][0]['feet'][side]
        xs=[r['bottom7pxSupportXProxy'] for r in feet];ys=[r['soleBottomYExclusive'] for r in feet]
        warnings.append(dict(id=label+'_boot_support_variation',value=dict(bottom7pxSupportXProxyRangeNativePx=[min(xs),max(xs)],xSpanNativePx=max(xs)-min(xs),soleBottomYExclusiveRangeNativePx=[min(ys),max(ys)],ySpanNativePx=max(ys)-min(ys),soleOffsetFromAcceptedNativeMasterPx=[min(ys)-base['soleBottomYExclusive'],max(ys)-base['soleBottomYExclusive']]),threshold='Grounded sword-practice contacts should look stable. The lowest7px support-band proxy responds to contour changes and does not measure entire-foot sliding. User original-speed review required.',files=files))
    warnings += [
        dict(id='head_body_volume_and_front3q_continuity_pending',value='Same child identity and short Q proportions persist; frame3 lowers/turns the head and leans the shoulder into the practice cut. Small apparent head, sleeve, trouser and robe volumes change across independent drawings.',threshold='User complete640ms action review must judge camera/volume continuity and intended knee/shoulder articulation. No automatic visual PASS.',files=files),
        dict(id='two_hand_peachwood_sword_continuity_pending',value='All six show two hands together on one warm-brown wooden sword. Grip spacing, gold guard orientation, wooden blade angle/apparent length and tassel contour vary; frame2 blade is raised, frame3 extends right, frame4 drops, frame5 retracts and frame6 returns.',threshold='User original-speed review must confirm hand anatomy, grip ownership, weapon volume and return timing. No hand/prop approval claimed.',files=files),
        dict(id='practice_cut_expression_and_pacing_pending',value='100/140/70/90/100/140ms, hit@240ms at frame3 start. Frame2 has open cheerful mouth, frame3 determined exhale, frame4 open smile, frames1/5/6 closed-mouth smiles. The rapid70ms contact-to-follow transition may need human pacing judgment.',threshold='Exact timing obeys the contract; subjective attack weight, expression changes and idle transition remain unapproved.',files=files)
    ]
    write(dict(entityId='collectible-f01-minion-01',entityName='听风剑童',actionId='attack',recordedAt=stamp(),reviewer='Codex actual static image inspection; not user approval or human signoff',inspectionTool='tools.view_image',actuallyInspectedNativeContactAndBootGrid=True,inspectedImages=['art/characters/collectible-f01-minion-01-master-v1.png',PREFIX+'-native-contact.png',PREFIX+'-native-boot-grid.png'],sourceAnchorTopLeft=[511,1172],anchorTopLeft=[556,1217],anchorBasis='Existing accepted native master logical root plus uniform45px padding; intentional perspective-asymmetric boot soles retained. This metadata never moves or fits an individual frame.',sourceToOutputOffset=[45,45],sourceScale=1,perFrameTranslation=[0,0],uniformAlphaCleanupThresholdInclusive=8,observations=[
        'The accepted native full-body mother image was freshly opened with tools.view_image and actually attached as referenced_image_paths for every one of six calls. No composite or other action reference was used.',
        'All six actual host outputs were1254x1254RGBA. Their native pixels were copied byte-identically with sidecar and receipt before generatedImage in the same functions.exec; actual model and quality remain null.',
        'Actual native light/dark contact shows brown topknot and gold cloud headband/ribbons, jade/ivory/gold embroidered robe, ivory trousers, jade/gold boots and a single warm-brown complete peachwood sword with gold guard/red tassel. Both hands visibly share its grip in every pose.',
        'Ready bends and sets the elbows; windup raises the grip/blade with bent elbows; contact extends shoulders/elbows/wrists into empty-air training with deeper knees; follow lowers the blade; retract draws the grip toward the abdomen; settle returns close to ready. Distinct original draws, no copied/reversed frame or whole-sprite transformation.',
        'Complete bun, ribbons, wood tip, red tassel and both boots remain inside each native square, no visible clipping. Minimum visible alpha>8 native margin is66px. Light/dark contact shows no background, floor, cast shadow, victim, blood or separate slash FX.',
        'Actual fixed1:1 boot grid preserves the master perspective height difference. Candidate left sole1173..1177 (span4px;1..5px below master), right1127..1130 (span3px;0..3px below master). Left bottom-band support proxy276.5..280 (span3.5px), right740.5..763.5 (span23px). Whole boot silhouettes remain similar; proxy shifts alone do not establish whole-foot translation.',
        'Head/chest turn and lower during frame3, and drawn volumes, robe folds, fingers, gold guard and wooden-sword apparent length vary subtly. These remain human review issues. Frame4 returns to a broad smile soon after the70ms contact; pacing and expression transition need original-speed review.',
        'Code only produces technical annotations, previews, uniform alpha<=8 cleanup,45px padding and atlas packaging. RGB is kept unchanged in the native-to-delivery operation; no foot snapping, source fit, local repair or per-frame translation/scaling is applied.'
    ],warnings=warnings,status='candidate_pending_user_review',artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started'))
    print(OBS)
def packaged():
    d=json.loads((ROOT/OBS).read_text(encoding='utf-8'))
    assert not d.get('packagedContactInspection')
    d['packagedContactInspection']=dict(recordedAt=stamp(),tool='tools.view_image',actuallyOpened=['delivery/animations/collectible-f01-minion-01/front3q/attack/previews/contact-light-dark.png','delivery/animations/collectible-f01-minion-01/front3q/attack/previews/contact-128-light-dark.png'],observations=[
        'Actual512 and128 light/dark contact previews show six complete distinct silhouettes and readable preparation/raised-sword/contact/downward-follow/retraction/settle. Gold ribbons, jade/ivory clothes and one brown wooden sword retain their identity.',
        'Labels and six cells are complete on both light and dark rows at both sizes. No clipping, extra character, extra weapon, scenery or slash FX observed. Both hands remain visible at the shared grip; fine finger/anatomy detail and volume continuity remain review items.',
        'Four GIF files were independently reopened to confirm6frames at100/140/70/90/100/140ms=640ms, with a nonlooping runtime manifest. HTML single-pass player has six paths, stops at640ms and presents the hit cue at240ms. No actual browser/GUI/Unity runtime playback was performed.',
        'No subjective real-time human playback approval occurred. Feet, head/body/weapon volume, expression switches and motion pacing remain pending user review.'
    ],subjectivePlaybackAcceptance=False,artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started')
    write(d);print(OBS)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['native','packaged']);a=p.parse_args()
    native() if a.mode=='native' else packaged()
