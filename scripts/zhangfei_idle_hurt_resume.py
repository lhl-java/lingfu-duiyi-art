"""Read only actual eight native returns; save own resumable source journal."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];REC='records/continuation-20261127'
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 rows=[]
 for action in ['idle','hurt']:
  p=read(f'{REC}/zhangfei-{action}-native-plan.json')
  for f in p['frames']:
   g=read(f['source']+'.generation.json');r=read(g['evidence']['receipt']);ri=read(f['referenceInputRecord']);s=ROOT/f['source'];cache=Path(r['nativeCacheFile'])
   assert sha(s)==g['sha256']==sha(cache) and g['references']==ri['referenceImages']
   assert g['promptSha256']==sha(ROOT/f['prompt']) and r['actualArguments']==g['submittedParameters']|dict(prompt=g['actualPrompt'])
   if action=='idle' and f['frame']==1:assert r['captureSameExec'] is False and r['captureRecoveryNote']
   else:assert r['captureSameExec'] is True
   with Image.open(s) as im:assert im.mode=='RGBA' and im.size==(1254,1254)
   rows.append(dict(action=action,frame=f['frame'],source=f['source'],sha256=sha(s),cachePath=str(cache),receipt=g['evidence']['receipt'],beginRecord=f'{REC}/zhangfei-{action}-native-frame-{f["frame"]:02d}-call01.json',confirmedSuccess=True,captureSameExec=r['captureSameExec']))
 report=dict(entityId='classic-sanguo-zhangfei',recordedAt=datetime.now(timezone.utc).isoformat(),verifiedFrames=rows,confirmedSourceCount=8,status='all_native_sources_saved_candidate_packaging',tool='image_gen.imagegen',route='builtin',sourceRecovery='Idle01 retained complete tool result in functions.store, output_hint literal-parenthesis parsing mismatch, same returned cache recovered next exec before display without regeneration. Receipt is captureSameExec:false; remaining7strictsameexec.',successfulSourceNeverRegenerated=True,userReviewConfirmed=False,unityValidation='not_started',sharedInventoryModified=False,actionContractModified=False,gitTouched=False)
 q=ROOT/f'{REC}/zhangfei-idle-hurt-resume.json';q.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(journal=str(q),confirmedSourceCount=8),ensure_ascii=False))
if __name__=='__main__':main()
