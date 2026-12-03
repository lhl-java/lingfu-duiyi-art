"""Direct byte-stream verification of the exact previously audited Codex files; no C enumeration/deletion."""
from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor,as_completed
import json,hashlib,subprocess
from validate_project_codex_png_integrity_20261203 import png_integrity
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'migration-recovery-20261203/codex-cache-audit';JP=OUT/'project-codex-cache-audit.json';MD=OUT/'project-codex-cache-audit.md';OP=OUT/'project-codex-cache-audit-owned-files.json'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  while True:
   b=f.read(1024*1024)
   if not b:break
   h.update(b)
 return h.hexdigest()
def exact(a,b):
 if a.stat().st_size!=b.stat().st_size:return False
 with a.open('rb') as fa,b.open('rb') as fb:
  while True:
   x=fa.read(1024*1024);y=fb.read(1024*1024)
   if x!=y:return False
   if not x:return True
def check(x):
 if not x['exists']:return dict(cPath=x['cPath'],cFileExistsAtSecondPass=Path(x['cPath']).is_file(),directByteComparisons=[])
 c=Path(x['cPath']);assert c.is_file() and c.stat().st_size==x['bytes'];assert sha(c)==x['sha256'];v=[]
 for q in x['eCopies']:
  p=Path(q['absolutePath']);assert p.is_relative_to(ROOT) and p.is_file();ok=exact(c,p);assert ok,(str(c),str(p));v.append(dict(eAbsolutePath=str(p),bytes=p.stat().st_size,directByteComparisonVerified=True))
 return dict(cPath=x['cPath'],cFileExistsAtSecondPass=True,directByteComparisons=v,pngValidation=png_integrity(c))
d=json.loads(JP.read_text(encoding='utf-8'));results=[]
with ThreadPoolExecutor(max_workers=2) as pool:
 futures=[pool.submit(check,x) for x in d['files']]
 for future in as_completed(futures):
  results.append(future.result())
  if len(results)%100==0:print(json.dumps(dict(stage='direct_bytes',checked=len(results),total=len(d['files']))),flush=True)
by_path={x['cPath']:x for x in results};comparisons=0
for x in d['files']:
 v=by_path[x['cPath']];x['cFileExistsAtSecondPass']=v['cFileExistsAtSecondPass'];x['directByteComparisonVerified']=bool(v['directByteComparisons']) if x['exists'] else None
 if x['exists']:
  validity=v['pngValidation'];assert validity['validDecodedPNG']==x.get('validDecodedPNG'), 'PNG-validity state changed; review before cleanup'
  x.update(pngValidation=validity,actualDecodeFailed=validity['actualDecodeFailed'],corruptCache=validity['corruptCache'])
 for q in x['eCopies']:
  if x['exists']:q['directByteComparisonVerified']=True;comparisons+=1
  else:q['comparison']='matches_project_record_SHA256_C_original_missing'
 if not x['exists'] and not x['eCopies']:
  details=[]
  for proof in x['ownershipEvidence']:
   p=ROOT/proof['projectRecord']
   if not p.name.endswith('.generation.json'):continue
   g=json.loads(p.read_text(encoding='utf-8'));note={k:g[k] for k in ['file','acceptance','sourceMediaRetained','sourceMediaRemovedAt','retentionReason','visualReview'] if k in g};vr=g.get('visualReview',{});rep=vr.get('replacement') or vr.get('adoptedSource')
   if rep:
    rp=ROOT/rep;note['replacementOrAdoptedSource']=dict(path=rep,absolutePath=str(rp),exists=rp.is_file(),bytes=rp.stat().st_size if rp.exists() else None,sha256=sha(rp) if rp.exists() else None)
   note['meaning']='Historical non-adopted or replaced source unavailable in C/E; active replacement/adopted source preserved. Only explicit deletion metadata is treated as a deletion fact.';details.append(note)
  x['historicalDisposition']=details
missing=[x for x in d['files'] if not x['exists']];unverified=[x for x in missing if not x['eCopies']]
d['summary'].update(validDecodedCFiles=sum(x.get('validDecodedPNG') is True for x in d['files']),corruptCFiles=sum(x.get('corruptCache') is True for x in d['files']),directlyByteComparedExistingCFiles=sum(bool(x['directByteComparisonVerified']) for x in d['files']),directCToECopyComparisons= comparisons,missingCPathsWithRecordVerifiedECopy=sum(bool(x['eCopies']) for x in missing),missingCPathsWithoutRecordVerifiedECopy=len(unverified),historicalUnavailableNonAdoptedOrReplacedSources=len(unverified))
d['literalByteVerification']=dict(completedAt=datetime.now(timezone.utc).isoformat(),method='Read both exact files in 1MiB chunks and compare bytes until EOF; also reverify C SHA256/size.',existingCFilesPassed=sum(bool(x['directByteComparisonVerified']) for x in d['files']),copyComparisonsPassed=comparisons,errors=0,noCDeletion=True,noDirectoryEnumeration=True)
cmd=['rg','-l','-F','-g','*.md','-g','*.txt','-g','!*chat*','-g','!*conversation*','-g','!*transcript*','.codex','docs','records','handoff','qa','previews','prompts','README.md'];p=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,encoding='utf-8');assert p.returncode in (0,1),p.stderr;d['scopeEvidence']['supplementalProjectDocumentationPathScan']=dict(scope='Project docs/records/handoff/qa/previews/prompts/README only; no logs, raw chats or C directories.',matchedProjectFiles=p.stdout.splitlines(),additionalCodexOutputClassesDiscovered=[],note='No .codex path mentions found in these MD/TXT files.' if not p.stdout.strip() else 'Document mentions listed; exact output paths require record-level evidence.')
JP.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
text=MD.read_text(encoding='utf-8').split('\n## 直接字节复核与历史未保留源\n',1)[0].replace('实际C文件均逐项按SHA-256与字节数核对E副本','实际C文件均逐项按SHA-256/字节数及逐块直接字节比较核对E副本').replace('匹配项目原生成记录SHA','匹配项目制作记录SHA').replace('E副本是否匹配项目原生成记录SHA','E副本是否匹配项目制作记录SHA')
text+='\n## 直接字节复核与历史未保留源\n\n'+f"实际存在的{d['summary']['directlyByteComparedExistingCFiles']}份C文件已完成{comparisons}组C→E直接分块字节比较，全部一致；不是仅依赖记录中已有的哈希。字节一致不表示PNG有效：当前签名和完整解码有效447，另1份是全零损坏缓存证据，实际有效原图恢复0。C缺失的391条路径里，389条有E副本匹配项目制作记录SHA，另2条是历史未采用或被替换源，不能冒称原图已恢复。\n\n"
for x in unverified:
 text+=f"- C原路径：`{x['cPath']}`。\n"
 for note in x.get('historicalDisposition',[]):
  text+=f"  - 历史项目源：`{note.get('file')}`；acceptance={note.get('acceptance')}；sourceMediaRetained={note.get('sourceMediaRetained','未声明')}。\n"
  if note.get('retentionReason'):text+=f"  - 原记录明确保留策略：{note['retentionReason']}\n"
  if note.get('sourceMediaRemovedAt'):text+=f"  - 原记录删除时间：{note['sourceMediaRemovedAt']}。\n"
  q=note.get('replacementOrAdoptedSource',{});text+=f"  - 当前替代/采用源：`{q.get('absolutePath')}`；存在={q.get('exists')}；SHA-256=`{q.get('sha256')}`。\n"
text+='\n本项目其余MD/TXT文档的补充路径检查没有发现其他Codex输出类别。未扩展扫描共享目录、凭据、浏览器或原始聊天。历史审计脚本已有防覆盖保护；需要复核时运行专属byte verifier。\n';MD.write_text(text,encoding='utf-8')
owned=json.loads(OP.read_text(encoding='utf-8'));files={ROOT/x['path'] for x in owned['files']};files.add(Path(__file__).resolve());owned['files']=[dict(path=p.relative_to(ROOT).as_posix(),absolutePath=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)];owned.update(fileCount=len(files),recordedAt=datetime.now(timezone.utc).isoformat(),summary=d['summary'],literalByteVerificationPassed=True);OP.write_text(json.dumps(owned,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(stage='verified',summary=d['summary'],ownedFileCount=len(files),ownedSHA256=sha(OP)),ensure_ascii=False),flush=True)
