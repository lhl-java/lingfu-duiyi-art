"""Recoverable exact actor-only source, production helper, QA and prompt snapshot; no Git."""
from pathlib import Path
import json,hashlib
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];REC='records/continuation-20261127';OUT=f'{REC}/shuangmeijianshi-production-owned-files-20261203.json';EID='collectible-f01-minion-07'
files=set()
for folder,pattern in [('scripts','*shuangmeijianshi*.py'),(REC,'shuangmeijianshi-*'),(REC,'review-shuangmeijianshi-*'),('qa/continuation-20261127','shuangmeijianshi-*')]:
 for f in (ROOT/folder).glob(pattern):
  if f.is_file() and f.relative_to(ROOT).as_posix()!=OUT:files.add(f.relative_to(ROOT).as_posix())
for action in ['idle','hurt','enter','attack','exit']:
 for folder in [f'animations/{EID}/front3q/{action}/source',f'delivery/animations/{EID}/front3q/{action}',f'prompts/continuation-20261127/shuangmeijianshi-{action}']:
  files.update(f.relative_to(ROOT).as_posix() for f in (ROOT/folder).rglob('*') if f.is_file())
rows=[]
for f in sorted(files):
 p=ROOT/f;rows.append(dict(path=f,absolutePath=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size))
actions=[]
for action in ['idle','hurt','enter','attack','exit']:
 manifest=ROOT/f'delivery/animations/{EID}/front3q/{action}/animation.json';plans=list((ROOT/REC).glob(f'shuangmeijianshi-{action}-runtime-plan-v*.json'));selected=max(plans,key=lambda p:int(p.stem.rsplit('-v',1)[1]));plan=json.loads(selected.read_text(encoding='utf-8'))
 actions.append(dict(action=action,status='candidate_pending_user_review' if manifest.exists() else 'incomplete_recoverable_work_in_progress',selectedPlan=selected.relative_to(ROOT).as_posix(),sourceCount=sum((ROOT/f['source']).is_file() for f in plan['frames']),persistedSourcePNGCount=len(list((ROOT/f'animations/{EID}/front3q/{action}/source').glob('*.png'))),missingSelectedFrames=[f['frame'] for f in plan['frames'] if not (ROOT/f['source']).is_file()],targetFrames=len(plan['frames']),completeCandidatePackage=manifest.exists()))
d=dict(entityId=EID,recordedAt=datetime.now(timezone.utc).isoformat(),scope='Only ShuangMeiJianShi dedicated helpers, exact records, own source/delivery/QA and all future prompt plans. Excludes shared inventories, Git, accepted other actors and caches.',fileCount=len(rows),files=rows,actions=actions,newAcceptedActions=0,userReviewConfirmed=False,unityValidation='not_started',releaseReady=False,selfExcludedBecause='SHA reported separately.')
p=ROOT/OUT;p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(file=OUT,fileCount=len(rows),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),actions=actions),ensure_ascii=False))
