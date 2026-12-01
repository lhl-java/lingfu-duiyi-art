"""Scoped recovery and begin-call journal for Songwen idle/hurt; no services or Git."""
import argparse, hashlib, json
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
REC=ROOT/'records/continuation-20261127'
JOURNAL=REC/'minion03-idle-hurt-resume.json'
EID='collectible-f01-minion-03'
def stamp(): return datetime.now(timezone.utc).isoformat()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(d): JOURNAL.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def verify():
    plans={a:read(REC/f'minion03-{a}-native-plan.json') for a in ['idle','hurt']}
    rows=[]
    for action,p in plans.items():
        assert sha(ROOT/p['approvedMaster']['path'])==p['approvedMaster']['sha256']
        for f in p['frames']:
            source=ROOT/f['source']; receipt=REC/f'minion03-{action}-native-frame-{f["frame"]:02d}-imagegen-receipt.json'
            r=dict(action=action,frame=f['frame'],source=f['source'],sourceExists=source.exists(),receiptExists=receipt.exists())
            if source.exists():
                g=read(Path(str(source)+'.generation.json')); h=read(receipt)
                assert sha(source)==g['sha256']==sha(Path(h['nativeCacheFile']))
                assert g['references']==read(ROOT/f['referenceInputRecord'])['referenceImages']
                with Image.open(source) as im: r.update(nativeSize=list(im.size),mode=im.mode)
                r.update(sha256=sha(source),confirmedSuccess=True)
            rows.append(r)
    d=read(JOURNAL) if JOURNAL.exists() else dict(entityId=EID,scope='Only idle/hurt files; no Git, global inventory, accepted master, enter or attack mutation.',attempts=[])
    d.update(lastVerifiedAt=stamp(),verifiedFrames=rows,recoveryEvidence='Only four native image files existed in the previous worker generated-images directory; all four match idle receipts. No hurt raw/receipt/reference-input/begin record was present at takeover. No earlier hurt result exists to recover from local evidence; no network failure or success claimed.',status='resumed_work_in_progress',userReviewConfirmed=False,unityValidation='not_started')
    save(d);print(json.dumps(d,ensure_ascii=False))
def begin(action,frame):
    d=read(JOURNAL);p=read(REC/f'minion03-{action}-native-plan.json');f=p['frames'][frame-1]
    assert not (ROOT/f['source']).exists()
    existing=[a for a in d['attempts'] if a['action']==action and a['frame']==frame]
    assert len(existing)<2
    assert not any(a['state']=='started_unconfirmed' for a in existing),'Recover pending result before another attempt'
    d['attempts'].append(dict(action=action,frame=frame,attempt=len(existing)+1,state='started_unconfirmed',startedAt=stamp(),prompt=f['prompt'],promptSha256=sha(ROOT/f['prompt']),referenceInputRecord=f['referenceInputRecord'],referenceAbsolutePaths=[p['approvedMaster']['absolutePath']],route='builtin_image_gen',actualModel=None,actualQuality=None))
    save(d);print(json.dumps(dict(action=action,frame=frame,attempt=len(existing)+1,state='started_unconfirmed')))
def finish(action,frame):
    d=read(JOURNAL);a=next(a for a in reversed(d['attempts']) if a['action']==action and a['frame']==frame and a['state']=='started_unconfirmed')
    p=read(REC/f'minion03-{action}-native-plan.json');f=p['frames'][frame-1];source=ROOT/f['source'];g=read(Path(str(source)+'.generation.json'))
    assert sha(source)==g['sha256']
    a.update(state='confirmed_success',finishedAt=stamp(),source=f['source'],sha256=sha(source),receipt=g['evidence']['receipt']);save(d)
    print(json.dumps(a,ensure_ascii=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['verify','begin','finish']);p.add_argument('--action',choices=['idle','hurt']);p.add_argument('--frame',type=int);a=p.parse_args()
    if a.mode=='verify':verify()
    elif a.mode=='begin':begin(a.action,a.frame)
    else:finish(a.action,a.frame)
