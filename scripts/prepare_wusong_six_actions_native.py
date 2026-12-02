"""Freeze new WuSong enter/attack/exit birth plans without modifying prior packages."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];REC='records/continuation-20261127';EID='classic-shuihu-wusong'
REG=REC+'/wusong-registration-plan.json';REGSHA='aa09a183cc83524077792e8a80b5335c5a95c224d3cb2cfb8b5fe702bdd3f13a'
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def write(p,d):
 q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True);assert not q.exists();q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
 reg=read(REG);assert sha(REG)==REGSHA;contract=read('animations/action-contract.json')
 old=[]
 for a in ['idle','hurt']:
  p=f'{REC}/wusong-{a}-owned-files.json';m=read(p)
  for x in m['files']:assert sha(x['path'])==x['sha256']
  old.append(dict(path=p,sha256=sha(p),fileCount=m['fileCount']))
 write(f'{REC}/wusong-six-prior-owned-frozen-baseline.json',dict(recordedAt=datetime.now(timezone.utc).isoformat(),priorOwned=old,allPriorOwnedHashesVerified=True,scope='Read-only earlier idle/hurt packages; never modify them.'))
 idle=read(f'{REC}/wusong-idle-native-plan.json');common=(ROOT/idle['frames'][0]['prompt']).read_text(encoding='utf-8').split('\nActionidle,')[0]
 assert 'Actionidle' not in common
 specs={
 'enter':([80,80,80,120,100,100],['gather','prepare','open','reveal','settle','guard'],dict(name='custom:reveal',atMs=240),[
 'GATHER. Full character already present and opaque. Slight knee flex and relaxed lowered shoulders, alert calm face. Bend both elbows slightly inward, keep each full sabre pointing down-outward on original side. A fresh compact ready-to-enter stance; no fading, shrinking or teleport effect.',
 'PREPARE. Raise gaze toward camera with a small upright head articulation. Chest starts opening and shoulders lift slightly; both wrists rotate just a few degrees while gripping their own complete sabres. Both boots support the body near accepted footprints, no whole-body translation.',
 'OPEN. Straighten knees gently and open chest into heroic confidence. Both elbows lift a little without extending arms horizontally; one sabre angle slightly steeper than the other, both complete blades still down-diagonal at their original sides and clear of face/legs. Beads and two headband tails respond softly.',
 'REVEAL at240ms. Clear compact heroic introduction pose: confident open brown eyes and small smile, chest lifted, shoulders proud, both forearms visibly articulated. Both separate complete ring-pommel sabres displayed down-diagonal, each still owned by its original hand; slightly staggered hilt heights, no broad horizontal flourish/crossing or added FX. Keep camera and accepted body/weapon scale.',
 'SETTLE. Release the reveal pose slightly through knees and shoulders; both elbows ease inward/down, sabres return a little toward original resting angles, two complete separate blades remain visible. Neck beads/scarf and green-gold tails settle with a small lag. No sudden foot collection.',
 'GUARD. Finish in steady ready guard close to accepted relaxed stance, eyes confident, wrists gently settled and both sabres downward-outward on original sides. Both boot soles planted. Fresh full drawing, not copied from idle/rest or prior frame; ready to join the separately packaged idle.']),
 'attack':([100,140,70,90,100,140],['ready','windup','strike','followthrough','retract','recover'],dict(name='hit',atMs=240),[
 'READY. Compact dual-sabre guard, focused open eyes, slight knee flex and shoulder tension. Both sabres remain fully present: anatomical RIGHT/viewer-left is the attacking sword; anatomical LEFT/viewer-right is the defensive sword. Keep the same accepted body volume and both boots grounded.',
 'WINDUP. Bend attacking RIGHT elbow at viewer-left and lift that hilt toward the left side of torso; angle its complete silver blade diagonally UP-LEFT in the empty space beside upper arm, below/clear of hair and face. Keep sword length unchanged and entire blade inside canvas. Defensive LEFT hand viewer-right retains the second complete sabre angled DOWN-RIGHT close to own side. Torso coils slightly, both boots stay grounded. No horizontal wide-arm spread or blade crossing.',
 'STRIKE / hit240ms. Compact articulated diagonal down-forward cut with anatomical RIGHT hand viewer-left, through shoulder/elbow/wrist and a small torso/knee drive; attacking blade points diagonally down-left beside body, not across face. Anatomical LEFT hand viewer-right still firmly holds its complete second sabre in a close defensive down-right guard. TWO blades and BOTH hilts/pommels visible, no hand swaps/empty hand/merged X blade. No slash FX or external target.',
 'FOLLOW THROUGH. Attacking right elbow stays bent as the full sword finishes low on viewer-left, its tip safely inside and above bottom margin, avoiding overwide extension. Defensive left sabre remains on viewer-right in close guard. Torso turns only slightly and knees absorb force; maintain head/body size and visible boots. New joint pose, no entire-image rotation or horizontal double-sabre spread.',
 'RETRACT. Pull attacking right forearm back toward its original lowered guard, rotating wrist naturally rather than reversing a prior drawing. Defensive left arm settles outward slightly while keeping its own full blade down-right. Both knees recover through hips, gaze refocuses calmly. Keep separate hands, handles, guards and gold ring pommels fully readable.',
 'RECOVER. Regain the confident balanced dual-sabre ready stance, both blades complete down-outward at original sides, shoulders nearly level. Beads/scarf/tails settle after the action. Both boots support body near their own baseline. Fresh independent pose, not duplicated idle or a reversed windup.']),
 'exit':([80,80,80,80,80,160],['collect','turn','withdrawprep','shortstep','transfer','leavehold'],dict(name='custom:leave',atMs=400),[
 'COLLECT. Begin compact withdrawal by relaxing shoulders and bending both elbows inward slightly, both original sabres held firmly down-diagonal beside body. Shift weight gently through hips and knees, full face/body/blades remain visible and opaque. No shrinking/fade/ground FX.',
 'TURN. Small hip and shoulder turn about8degrees toward viewer-left, while face remains readable front3q. Both original hands remain on the same viewer sides and retain their own full sabres. Bend elbows rather than extending blades; no mirroring, hand swaps or back-view costume invention. Two boots maintain a natural supporting stance.',
 'WITHDRAW PREP. Slight knee flex and weight transfer prepares a very short side-back step. Keep left/right boot spacing close to accepted broad support, not suddenly pulling one boot far beneath torso. Both sabres complete with tips away from boots, grips and ring pommels clear. Headband tails and beads lag softly.',
 'SHORT STEP. One very short anatomically drawn side-back adjustment through the knees/ankles, followed by body weight settling; this is joint motion, never whole-sprite translation. Keep both complete boots visible and a stable broad stance with no large abrupt inward collection. Both hands retain both full sabres near their own original sides. No blade crosses body or vanishes.',
 'TRANSFER. Continue the same small retreat weight transfer without suddenly reopening an over-collected foot or snapping to master stance. Shoulders lower, both elbows hold full sabres in compact down-diagonal guard. Face calm and alert, full body stays present with consistent camera/head/body/sabre scale. All props and boots safely inside frame.',
 'LEAVE HOLD / leave400ms. Settle in a balanced compact withdrawal stance consistent with the preceding short step, both boots visible and supported, both hands still holding their own two complete sabres. Subtle shoulder/headband-tail/bead settling gives a fresh sixth pose. Character stays complete and fully opaque; later Unity owns disappearance/trigger timing. No fade, dissolve, smoke, shrinking or crop.'])}
 for action,(dur,phases,event,details) in specs.items():
  c=next(x for x in contract['actions'] if x['id']==f'anim-{EID}-portrait-{action}');ds=c['designSpecification'];assert ds['targetFrames']==6 and ds['targetDurationMs']==sum(dur) and ds['events']==[event]
  frames=[]
  for i,(phase,detail) in enumerate(zip(phases,details),1):
   prompt=f'prompts/continuation-20261127/wusong-{action}/native-frame-{i:02d}-{phase}-v1.txt';q=ROOT/prompt;q.parent.mkdir(parents=True,exist_ok=True);assert not q.exists()
   q.write_text(common+f'\nAction{action},frame{i}/6,start{sum(dur[:i-1])}ms,duration{dur[i-1]}ms. '+detail+'\nRender ONE fresh full anatomical drawing; both complete sabres and full body remain present, no duplicate/reversed/transform-only frame.\n',encoding='utf-8')
   frames.append(dict(frame=i,phase=phase,durationMs=dur[i-1],startMs=sum(dur[:i-1]),prompt=prompt,promptSha256=sha(prompt),source=f'animations/{EID}/front3q/{action}/source/frame-{i:02d}-v1.png',referenceInputRecord=f'{REC}/wusong-{action}-native-frame-{i:02d}-reference-inputs.json'))
  write(f'{REC}/wusong-{action}-native-plan.json',dict(entityId=EID,entityName='武松',actionId=action,contractActionId=c['id'],recordedAt=datetime.now(timezone.utc).isoformat(),tool='image_gen.imagegen',route='builtin_image_gen',actualModel=None,actualQuality=None,approvedMaster=reg['nativeMaster'],formalApprovedMaster=reg['formalApprovedMaster'],sharedRootRegistration=REG,sharedRootRegistrationSha256=REGSHA,sourceNativeCanvas=[1254,1254],deliveryCanvas=[1344,1344],sourceOffset=[45,45],sourceScale=1,sourceAnchorTopLeft=reg['sourceAnchorTopLeft'],anchorTopLeft=reg['anchorTopLeft'],anchorBasis=reg['anchorBasis'],perFrameTransformsForbidden=True,uniformAlphaCleanupThresholdInclusive=8,frames=frames,durationsMs=dur,totalDurationMs=sum(dur),loop=False,events=[event],maxAttemptsPerFrame=2,status='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started'))
 print(json.dumps(dict(actions=list(specs),registrationSha256=REGSHA,priorOwnedUnchanged=True)))
if __name__=='__main__':main()
