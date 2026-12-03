"""Freeze approved sword-family identities and future action prompts; no rendering."""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
REC='records/continuation-20261127'
ACTORS={
 'taomujianling':(5,'桃木剑灵',
  'An anthropomorphic peachwood SWORD SPIRIT, not a human carrying a sword: one broad short pointed honey-brown carved wooden blade body, friendly pale round face inset below ornate cloud-scroll gold/wood crossguard, big teal-jade eyes, exactly two peach-bud/leaf twig arms and two round log feet. Grip rises above face with teal wrap and one pink peach blossom at pommel; jade/ivory taiji crossguard medallion, round jade chest charm, small ivory bead/red tassel, teal ribbons and jade-bead tassel remain complete. No human hair, skin limbs, clothing or extra held weapon.',
  'Four subtle independently drawn spirit poses: rest, twig arms slightly perk with leaf/ribbon response, brief closed-eye blink, arms relax and eyes reopen. Wooden blade body stays rigid and the two log feet stay grounded; do not inflate the wooden body like lungs.',
  'Small branch/shoulder flinch with impact expression, gentle rigid-body brace on log feet, ease, friendly recovery; never bend the wooden blade into rubber, break branches or add human joints.',
  'Friendly spirit arrival: twig arms gather, expression brightens, arms open a little, cheerful reveal, branches collect, stable ready. Keep log feet grounded; no jump or new petals.',
  'A compact twig-arm warding strike: ready, small arm preparation, one short forward branch-arm strike, followthrough, retract, settle. Body remains the single intact wooden sword, never a handheld prop; log feet brace without a wide jump. No added standalone effect.',
  'Gentle twig-arm farewell: lower arms, prepare, small friendly nod, one branch waves with attached buds, collect branches, settle. No fading, shrinking or detached blossom.'),
 'guiyanjianshi':(6,'归雁剑士',
  'Cheerful young male travelling swordsman with chestnut tousled hair/high ponytail, jade-gold hair tie/pale-teal ribbons, warm brown eyes and rounded youthful face. Pale-aqua cloud travel scarf, green/gold short robe, ivory cloud trousers/sleeves, jade/gold boots. One ivory gold-cloud travel bag/red tassel and one blue-grey bedroll across upper back. Anatomical RIGHT hand viewer-left holds bag strap; LEFT hand viewer-right near hip. Exactly one sheathed gold/brown sword at anatomical LEFT hip viewer-right, with jade bead/red tassel. No bird pet or second bag/sword.',
  'Four breathing poses: rest, slight chest/shoulder inhale, brief blink, exhale. RIGHT keeps bag strap and sword stays sheathed at LEFT hip; bag, bedroll and scarf retain their volume.',
  'Brief impact, small knee/shoulder recoil, ease, recovery. RIGHT retains bag strap and LEFT stays near hip; sword remains sheathed. No bag spill, lost bedroll or whole-image shift.',
  'Small grounded arrival: gather knees, look up, LEFT hand gives a modest greeting, cheerful reveal, hand returns beside sheath, relaxed ready. RIGHT holds bag strap throughout.',
  'One compact LEFT-hand sword attack: ready with sword sheathed at LEFT hip viewer-right; LEFT grips its existing hilt; draw the one short silver blade into a controlled close thrust, follow through a small angle, return that same blade into its one attached scabbard, settle with empty LEFT hand. RIGHT holds bag strap throughout. Hilt gold/brown grip, jade bead and red tassel belong to the same single sword; an empty scabbard during drawing is not a second sword. Never switch hands, add another weapon or sweep beyond safe canvas.',
  'Small LEFT-hand farewell, nod, collect hand to hip and settle. RIGHT retains bag strap; sword fully sheathed, bag/bedroll/scarf intact. No walk off-canvas or scale change.'),
 'shuangmeijianshi':(7,'霜眉剑师',
  'Kind elderly FEMALE grandmother sword teacher, softly rounded wrinkled face, warm brown eyes, thick white frost eyebrows, no beard/moustache, silver-white compact high bun with gold-cloud jade hairpin/tiny ivory flowers and jade ribbons. Jade-green/ivory robe with thick ivory FUR collar/sleeves/hem, warm-gold clouds, dark-jade loose trousers, low dark-jade ivory-soled boots/gold-jade clasps, jade rings/green tassels. Two elderly feminine hands stack on ONE SHEATHED sword pommel slightly viewer-left in front. Long charcoal-jade gold-decorated scabbard, white-jade taiji charm, jade ornaments/green tassels. Never a man, young girl, cane, exposed blade or second sword.',
  'Four gentle breathing poses: rest, small shoulder inhale, soft blink, exhale. Both hands remain naturally stacked on the one sheathed sword pommel; fur, age wrinkles and grounded feet stay consistent.',
  'Gentle impact expression, slight knee/shoulder brace while BOTH hands retain the pommel, ease, kind recovery. Sword remains fully sheathed. No falling, injury, lost fur or age change.',
  'Quiet teacher arrival: slight gather, attentive gaze, small upper-hand greeting while lower hand retains pommel, warm reveal, upper hand returns, stable two-hand rest. One full upright sheath stays supported.',
  'A restrained teaching tap with ONE fully sheathed sword: ready, both hands load gently, raise the same intact scabbard only slightly and make a short controlled forward/down tap, absorb followthrough, retract, return both hands to pommel and upright sheath. No exposed blade, wide swing, cane transformation or extra sword. Feet remain grounded and age/body volume remain.',
  'Kind nod and small upper-hand farewell while lower hand keeps pommel, collect both hands and settle. Sheathed sword, fur, hairpin, jade ornaments and all ribbons complete. No disappearance or shrinking.')
}
TIMING={
 'idle':(['rest','inhale','blink','exhale'],[500,420,180,500],True),
 'hurt':(['impact','recoil','ease','recover'],[70,90,100,140],False),
 'enter':(['gather','prepare','present','reveal','collect','ready'],[80,80,80,120,100,100],False),
 'attack':(['ready','windup','strike','followthrough','retract','recover'],[100,140,70,90,100,140],False),
 'exit':(['lower','prepare','acknowledge','farewell','collect','settle'],[80,80,80,80,80,160],False)}

def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def main():
 contract=read('animations/action-contract.json');entities={e['id']:e for e in contract['entities']};actions={a['id']:a for a in contract['actions']}
 inventory={r['id']:r for r in read('records/art-inventory.json')['items']}
 measures={r['entityId']:r for r in read(REC+'/sword-followup-measurements-v1.json')['measurements']}
 outputs={};entries=[];now=datetime.now(timezone.utc).isoformat()
 def queue(p,value):outputs[p]=(json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode()
 for actor,(number,name,identity,*motions) in ACTORS.items():
  eid=f'collectible-f01-minion-{number:02d}';entity=entities[eid];m=measures[eid];row=inventory[entity['masterAssetId']]
  assert row['artAcceptance']=='accepted' and row['userReview']['status']=='confirmed'
  proof=row['userReview'];assert sha(proof['evidence'])==proof['evidenceSha256']
  native=dict(path=m['source'],absolutePath=str(ROOT/m['source']),sha256=m['sourceSha256']);formal=dict(path=m['formalApprovedMaster'],absolutePath=str(ROOT/m['formalApprovedMaster']),sha256=m['formalSha256'])
  assert sha(native['path'])==native['sha256'] and sha(formal['path'])==formal['sha256']
  # Ground uses the first row after the last >8-alpha sole pixel. The earlier
  # measurement snapshot explicitly records inclusive last-pixel coordinates.
  point=[m['candidateRootNative'][0],m['candidateRootNative'][1]+1];padded=[point[0]+45,point[1]+45]
  regpath=f'{REC}/{actor}-registration-plan.json'
  reg=dict(entityId=eid,entityName=name,recordedAt=now,status='frozen_metadata_only',nativeMaster=native,formalApprovedMaster=formal,
   approvalEvidence=proof['evidence'],approvalEvidenceSha256=proof['evidenceSha256'],identityObservation=identity,
   nativeCanvas=[1254,1254],feet=m['footMeasurements'],sourceAnchorTopLeft=point,anchorTopLeft=padded,sourceOffset=[45,45],sourceScale=1,
   rootBasis='Boot/log-foot-only bottom6px x-proxies and exclusive sole-ground y; exclude blade point, sheath, tassels and robe.',
   actualNativeMasterViewed=True,actualNativeFootGridViewed=True,formalMasterPixelComparedToNative=True,formalMasterActuallyViewed=False,
   nativeGrid=m['grid'],nativeGridSha256=m['gridSha256'],wholeImageTransformsForbidden=True,newImageCalls=0,newAcceptances=0,userReviewConfirmed=False,unityValidation='not_started')
  queue(regpath,reg);regsha=hashlib.sha256(outputs[regpath]).hexdigest()
  for (action_id,(phases,durations,loop)),motion in zip(TIMING.items(),motions):
   cid=f'anim-{eid}-portrait-{action_id}';action=actions[cid];spec=action['designSpecification'];events=deepcopy(spec['events'])
   assert len(phases)==spec['targetFrames'] and sum(durations)==spec['targetDurationMs']
   assert not action.get('candidatePackage') and not action.get('acceptanceStatus','').startswith('passed_')
   frames=[]
   for index,(phase,duration) in enumerate(zip(phases,durations),1):
    prompt=f'prompts/continuation-20261127/{actor}-{action_id}/native-frame-{index:02d}-{phase}-v1.txt';source=f'animations/{eid}/front3q/{action_id}/source/frame-{index:02d}-v1.png'
    text=f'''Use case: identity-preserve
Asset: original Daoist Q-version card game Lingfu Duiyi, {name}/{action_id}, ONE independently drawn complete transparent keyframe.
Recommended actual image input1: {native['absolutePath']} — human-approved SAME character identity, DaoistQ soft hand-painted style, proportion, camera, species, age, costume and props. Before EACH real call actually open this exact selected image and attach it with referenced_image_paths. This future plan does not claim any image was submitted yet.
Identity locks: {identity}
Whole action: {motion}
Output phase: frame{index}/{len(phases)}, {phase}, duration{duration}ms, start{sum(durations[:index-1])}ms. Draw a distinct posture within the complete action, with faithful anatomy and clear action intent. Never substitute another phase or duplicate/reverse an image.
Request native1254x1254 genuine transparent RGBA. Preserve approved body height, front3q camera, ivory/jade/gold/wood/silk painted materials and complete silhouette. All blossom/branch/prop/hair/ribbon/tassel/feet tips stay inside frame, ideally24px outer safety. Do not shrink the whole character for a huge swing.
Own frozen root native{point}, uniform45padding gives1344 root{padded}; metadata only, never permission for pixel shift, fit, scale, warp, trim, mirror, sole snapping or procedural animation. Ground is the two boots or log feet, never sword/sheath point, ribbon or robe. Intentional joint motion must recover coherently.
No added character, duplicate weapon, scenery, floor plane, shadow disc, detached petals/trail/FX, labels, text, logo, watermark, border or checkerboard. No Three Kingdoms11 material. One image only, no atlas/grid. Save native bytes with receipt/generation/actual-reference record before display. Actual model/quality remain undisclosed null.
'''
    outputs[prompt]=text.encode();frames.append(dict(frame=index,phase=phase,durationMs=duration,startMs=sum(durations[:index-1]),prompt=prompt,promptSha256=hashlib.sha256(outputs[prompt]).hexdigest(),source=source,referenceInputRecord=f'{REC}/{actor}-{action_id}-native-frame-{index:02d}-reference-inputs.json'))
   planpath=f'{REC}/{actor}-{action_id}-native-plan.json'
   queue(planpath,dict(entityId=eid,entityName=name,actionId=action_id,contractActionId=cid,recordedAt=now,tool='image_gen.imagegen',route='builtin_image_gen',actualModel=None,actualQuality=None,approvedMaster=native,formalApprovedMaster=formal,sharedRootRegistration=regpath,sharedRootRegistrationSha256=regsha,sourceNativeCanvas=[1254,1254],deliveryCanvas=[1344,1344],sourceOffset=[45,45],sourceScale=1,sourceAnchorTopLeft=point,anchorTopLeft=padded,perFrameTransformsForbidden=True,uniformAlphaCleanupThresholdInclusive=8,frames=frames,durationsMs=durations,totalDurationMs=sum(durations),loop=loop,events=events,maxAttemptsPerFrame=2,statusAtPlanCreation='prompt_plan_only_no_generation_or_runtime_package',generationCallsAtPlanCreation=0,actualImageInputsAtPlanCreation=[],recommendedReferenceImages=[dict(**native,purpose='Same human-approved identity and DaoistQ style; fresh actual view/attachment mandatory per call.')],userReviewConfirmed=False,unityValidation='not_started'))
   entries.append(dict(entityId=eid,actor=actor,actionId=action_id,plan=planpath,frameCount=len(frames),newImageCalls=0))
 for path in outputs:assert not (ROOT/path).exists(),path
 for path,raw in outputs.items():(ROOT/path).parent.mkdir(parents=True,exist_ok=True);(ROOT/path).write_bytes(raw)
 queue(REC+'/sword-followup-future-action-plans-v1.json',dict(recordedAt=now,entries=entries,promptFiles=sum(e['frameCount'] for e in entries),newImageCalls=0,newProducedActions=0,newAcceptances=0))
 (ROOT/(REC+'/sword-followup-future-action-plans-v1.json')).write_bytes(outputs[REC+'/sword-followup-future-action-plans-v1.json'])
 print(json.dumps(dict(plannedActions=len(entries),prompts=sum(e['frameCount'] for e in entries),newImageCalls=0,newAcceptances=0)))

if __name__=='__main__':main()
