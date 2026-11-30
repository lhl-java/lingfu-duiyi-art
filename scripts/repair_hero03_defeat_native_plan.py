"""Write a separate non-overwriting source plan for terminal-pose continuity."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def main():
    old='records/continuation-20261127/hero03-defeat-native-plan.json'
    new='records/continuation-20261127/hero03-defeat-native-plan-v2.json'
    assert not (ROOT/new).exists()
    plan=json.loads((ROOT/old).read_text(encoding='utf-8'))
    plan['revisionOf']=dict(path=old,sha256=sha(old));plan['recordedAt']=datetime.now(timezone.utc).isoformat()
    for number in [5,6]:
        frame=plan['frames'][number-1]
        version=2 if number==5 else 1
        path=f"prompts/continuation-20261127/hero-03-defeat/native-frame-{number:02d}-{frame['phase']}-continuity-v{version}.txt"
        prompt=(ROOT/frame['prompt']).read_text(encoding='utf-8')
        prompt += '''
ADDITIONAL ACTUAL IMAGE INPUT 2: the immediately preceding low-crouch frame4 from this candidate action, a NOT-YET-APPROVED pose-continuity reference. Image1 remains the accepted identity/style authority. Image2 locks the low squat, horizontal boot positions, head/hair size, hand positions and all equipment positions. Keep its low-crouch silhouette and use it as the direct pose target. In image2 the bun top is around y145, right-hand gourd hangs down at viewer-left knee with stopper around y840, censer is beside viewer-right lap. Do NOT raise the head, shoulders, torso, gourd or censer upward toward the standing master. In particular do not lift the gourd to chest height. Keep the head top around y145 to165; same head diameter and boot sole y1208. Do not enlarge the entire character to fill empty canvas. There must be a visibly empty transparent band above the lowered head. This is an edit/repaint of the low crouch, not a new standing pose.
'''
        if number==5:
            prompt+='Frame5 specific change from image2: close the eyes gently, close the small mouth into a regretful curve, bow the head only a little farther and relax shoulders about10px. Keep both hands and both objects at the same low positions. Preserve hair, beard, robe, head volume and boot scale. No upward bounce.\n'
            plan.setdefault('supersededAttempts',[]).append(dict(frame=5,source=frame['source'],prompt=frame['prompt'],referenceInputRecord=frame['referenceInputRecord'],reason='Actual visual inspection: frame5v1 bounces upward from frame4 and raises gourd to chest; retained unmodified, replaced by one true AI repair.',status='superseded_not_approved',networkAttempt=1))
        else:
            prompt+='Frame6 specific change from image2: eyes gently closed and tiny regretful closed mouth, shoulders fully relaxed, right wrist lets the gourd tilt outward only five degrees while still hanging beside knee. Final quiet hold, head top145to165, no upward bounce and no rise to standing.\n'
        (ROOT/path).write_text(prompt,encoding='utf-8')
        frame['prompt']=path;frame['promptSha256']=sha(path)
        frame['source']=f'animations/hero-03/front3q/defeat/source/frame-{number:02d}-native-v{version}.png'
        frame['referenceInputRecord']=f'records/continuation-20261127/hero-03-defeat-native-frame-{number:02d}-continuity-v{version}-reference-inputs.json'
        frame['references']=[dict(path=plan['approvedMaster']['path'],role='accepted Hu Baicao full-body native identity, head/body volume, equipment ownership, robe, Daoist chibi 2D finish, fixed camera and scale',sourceApproval='accepted_master_identity'),dict(path='animations/hero-03/front3q/defeat/source/frame-04-native-v1.png',role='unapproved candidate low-crouch frame4 pose continuity only: head volume and lowered height, boot registration, drooping gourd and lap censer positions; never identity acceptance',sourceApproval='candidate_pending_user_review')]
        frame['networkAttempt']=2 if number==5 else 1
    (ROOT/new).write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(plan=new,repairFrame=5,preservedOldAttempt=True),ensure_ascii=False))
if __name__=='__main__':main()
