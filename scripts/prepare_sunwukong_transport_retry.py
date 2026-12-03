"""Record root's explicit one transport-only third-call authorization without changing birth max2."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];R='records/continuation-20261127';auth=f'{R}/sunwukong-attack-frame04-technical-retry-authorization.json'
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
rows=[]
for n in [1,2]:
 p=f'{R}/sunwukong-attack-native-frame-04-call{n:02d}.json';d=json.loads((ROOT/p).read_text(encoding='utf-8'));assert d['status']=='failed_no_result_returned' and d['success'] is False;rows.append(dict(path=p,sha256=sha(p),failure=d['failure']))
assert not (ROOT/'animations/classic-xiyou-sunwukong/front3q/attack/source/frame-04-v1.png').exists() and not (ROOT/auth).exists()
quote='允许attack04在其它独立帧成功返回后再做一次额外技术重试：前两call都是连接失败无图，不计成成功原画。新建explicit technical-retry-authorization记录，保留birthplan max2不改；本帧transport-only thirdcall、0prior successful images。图像质量纠正两次上限不变。'
d=dict(entityId='classic-xiyou-sunwukong',actionId='attack',frame=4,recordedAt=datetime.now(timezone.utc).isoformat(),authorizedBy='root delegated task coordinator',authorizationQuote=quote,scope='One additional builtin transport-only third call after another independent frame succeeds; no API fallback.',priorSuccessfulImages=0,failedCalls=rows,birthPlan=f'{R}/sunwukong-attack-native-plan.json',birthPlanSha256=sha(f'{R}/sunwukong-attack-native-plan.json'),birthMaxAttemptsUnchanged=2,allowedTransportAttempt=3,imageQualityCorrectionLimitUnchanged=True,status='authorized_not_called')
(ROOT/auth).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
s=(ROOT/'scripts/capture_sunwukong_compact_native.py').read_text(encoding='utf-8').replace('1<=args.attempt<=2','1<=args.attempt<=3')
needle="planpath=f'{REC}/sunwukong-{args.action}-runtime-plan-v2.json'"
check="""\n if args.attempt==3:
  authorization=read('records/continuation-20261127/sunwukong-attack-frame04-technical-retry-authorization.json');assert args.action=='attack' and args.frame==4 and authorization['allowedTransportAttempt']==3 and authorization['priorSuccessfulImages']==0
  for row in authorization['failedCalls']:assert sha(ROOT/row['path'])==row['sha256'] and read(row['path'])['status']=='failed_no_result_returned'
 """
s=s.replace(needle,check+needle)
p=ROOT/'scripts/capture_sunwukong_transport_retry.py';assert not p.exists();p.write_text(s,encoding='utf-8');print(auth)
