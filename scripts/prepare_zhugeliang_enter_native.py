"""Prepare new six-frame ZhugeLiang enter only; frozen registration read-only."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REC='records/continuation-20261127';EID='classic-sanguo-zhugeliang'
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def main():
 out=f'{REC}/zhugeliang-enter-native-plan.json';assert not (ROOT/out).exists(),'Never overwrite plan'
 regpath=f'{REC}/zhugeliang-registration-plan.json';reg=read(regpath);assert sha(regpath)=='ca1a812396c3476e8e8bda985401afd19195897ba7c476e3b78989614099ec66' and reg['sourceAnchorTopLeft']==[586,1216] and reg['anchorTopLeft']==[631,1261]
 inv=next(x for x in read('records/art-inventory.json')['items'] if x['id']=='master-'+EID);c=next(x for x in read('animations/action-contract.json')['actions'] if x['id']==f'anim-{EID}-portrait-enter')
 assert inv['sourceDesignPath']==reg['nativeMaster']['path'] and inv['formalOutputPath']==reg['formalApprovedMaster']['path'] and inv['artAcceptance']=='accepted' and c['approvedMaster']['userReview']['status']=='confirmed'
 assert sha(reg['nativeMaster']['path'])==reg['nativeMaster']['sha256'] and sha(reg['formalApprovedMaster']['path'])==reg['formalApprovedMaster']['sha256']
 ds=c['designSpecification'];dur=[80,80,80,120,100,100];events=[dict(name='custom:reveal',atMs=240)];assert ds['targetFrames']==6 and ds['targetDurationMs']==560 and ds['events']==events
 prior=read(f'{REC}/zhugeliang-idle-native-plan.json');base=(ROOT/prior['frames'][0]['prompt']).read_text(encoding='utf-8').split('Action idle, frame1/4')[0]
 # These are new entry poses. Frozen idle/hurt plans/sources remain read-only.
 base=base.replace('Both soles remain grounded in approximately their accepted footprints.','During this small entry gesture, one explicitly requested shoe may lift only slightly through actual knee/ankle articulation; return both soles to own accepted footprints. Logical root remains metadata, never a movement/fit command.')
 phases=['gather','step','present','reveal','recover','ready']
 details=[
  'GATHER. A fresh gentle preparation pose for a courteous scholar entrance. Eyes glance slightly down, shoulders soften and knees gather subtly beneath robe. Right hand viewer-left holds the same complete feather fan upright beside cheek; right elbow flexes a little inward. Empty left hand viewer-right loosens from waist into a small open palm near belt. Both complete shoes still planted, no camera/body translation.',
  'STEP. One tiny elegant in-place entry step through joints: lift only the viewer-right shoe about8native pixels with slight knee/ankle flexion; viewer-left shoe remains planted at accepted support. No marching stride or whole-body shift. Right wrist viewer-left tips complete fan outward about6degrees, empty left palm viewer-right rises slightly for balance. Accepted head/cap/fan/body scale remains constant and entire robe/shoes stay inside24px margins.',
  'PRESENT. Viewer-right shoe returns gently toward its own original footprint, both shoes visible. Chest opens slightly through shoulder articulation; right elbow moves fan a little outward beside cheek and turns its feather surface toward viewer. Empty left palm viewer-right rises toward lower chest in a modest welcome. Calm open brown eyes and gentle smile. No glow, scene or whole-body move.',
  'REVEAL at240ms. Courteous bright entrance highlight: friendly open eyes and a slightly warmer closed-mouth smile, head a tiny joint-driven nod. Right hand viewer-left presents the ONE complete blue-white feather fan beside shoulder at about10degree outward wrist angle. Empty left hand viewer-right opens a small welcoming palm near chest, fingers naturally connected. Both shoes planted at own supports, scholar cap/feathers/robe complete. No beam, cloud or FX.',
  'RECOVER. Lower empty left palm viewer-right halfway toward belt, shoulders release after welcome, right elbow draws the complete fan nearer to accepted cheek-side position. Tiny cap-tail and sleeve settling, eyes composed. Both separate gold-rim shoes remain grounded and visible; preserve head/body/fan size. Fresh joint pose, never reverse reveal or duplicate another action.',
  'READY. Complete the entry in poised gentle scholar readiness. Empty left hand viewer-right curls softly beside waist with slightly separated fingers; right hand viewer-left holds full feather fan upright beside cheek with small distinct wrist angle. Open brown eyes, subtle friendly smile, short moustache and pointed short goatee. Both shoes stable below robe. A fresh sixth drawing, not copied idle/rest/master or transform-only variation.'
 ]
 frames=[]
 for i,(phase,detail) in enumerate(zip(phases,details),1):
  prompt=f'prompts/continuation-20261127/zhugeliang-enter/native-frame-{i:02d}-{phase}-v1.txt';q=ROOT/prompt;q.parent.mkdir(parents=True,exist_ok=True);assert not q.exists()
  q.write_text(base+f'Action enter, frame{i}/6,start{sum(dur[:i-1])}ms,duration{dur[i-1]}ms. '+detail+'\nRender this single fresh complete anatomical drawing preserving the approved ZhugeLiang identity and ONE complete feather fan; do not duplicate/reverse any action frame.\n',encoding='utf-8')
  frames.append(dict(frame=i,phase=phase,durationMs=dur[i-1],startMs=sum(dur[:i-1]),prompt=prompt,promptSha256=sha(prompt),source=f'animations/{EID}/front3q/enter/source/frame-{i:02d}-v1.png',referenceInputRecord=f'{REC}/zhugeliang-enter-native-frame-{i:02d}-reference-inputs.json'))
 plan=dict(entityId=EID,entityName='诸葛亮',actionId='enter',contractActionId=c['id'],recordedAt=datetime.now(timezone.utc).isoformat(),tool='image_gen.imagegen',route='builtin_image_gen',actualModel=None,actualQuality=None,approvedMaster=reg['nativeMaster'],formalApprovedMaster=reg['formalApprovedMaster'],sharedRootRegistration=regpath,sharedRootRegistrationSha256=sha(regpath),sourceNativeCanvas=[1254,1254],deliveryCanvas=[1344,1344],sourceOffset=[45,45],sourceScale=1,sourceAnchorTopLeft=[586,1216],anchorTopLeft=[631,1261],anchorBasis=reg['anchorBasis'],perFrameTransformsForbidden=True,uniformAlphaCleanupThresholdInclusive=8,frames=frames,durationsMs=dur,totalDurationMs=560,loop=False,events=events,maxAttemptsPerFrame=2,status='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started')
 (ROOT/out).write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 capture=ROOT/'scripts/capture_zhugeliang_enter_native.py';assert not capture.exists()
 text=(ROOT/'scripts/capture_zhugeliang_native.py').read_text(encoding='utf-8').replace('choices=[\'idle\',\'hurt\']','choices=[\'enter\']').replace('1<=args.frame<=4','1<=args.frame<=6')
 capture.write_text(text,encoding='utf-8');print(json.dumps(dict(plan=out,sha256=sha(out),frameCount=6,capture=str(capture),sharedRootRegistration=regpath,sharedRootRegistrationSha256=sha(regpath))))
if __name__=='__main__':main()
