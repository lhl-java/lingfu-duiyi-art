"""Audit exact project-proven Codex output files only. Never read credentials/chats or enumerate Codex folders."""
from pathlib import Path, PureWindowsPath
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import Counter
import argparse, json, hashlib, shutil, subprocess, re, threading
ROOT=Path(__file__).resolve().parents[1]
BASE=Path(r'C:\Users\luyua\.codex')
OUT=ROOT/'migration-recovery-20261203/codex-cache-audit'
RECOVERED=ROOT/'migration-recovery-20261203/recovered-codex-originals'
PREFIX=str(BASE).replace('/','\\').lower()+'\\'
ALLOW={'generated_images','generated_files','artifacts','visualizations','exports','output','outputs'}
MEDIA={'.png','.jpg','.jpeg','.webp','.gif','.apng','.svg','.pdf','.pptx','.xlsx','.html','.zip','.mp4','.webm','.wav','.mp3'}
ORIGIN={'nativecachefile','returnednativepath','originalgeneratedfile','sourceoriginaltooloutput','hostcachepath','builtinoutputpath','nativereturnedcache','historicalnativecachefile','hostoutputpath','exactreturnedcachepath','cachepath'}
SENSITIVE={'auth','credentials','sessions','session','browser','browsers','chrome','edge','cookies','secrets','tokens','config','memories','memory'}
from validate_project_codex_png_integrity_20261203 import png_integrity
CORRUPT=ROOT/'migration-recovery-20261203/corrupt-codex-cache-evidence'
copy_lock=threading.Lock();hash_cache={};hash_lock=threading.Lock()
def stamp():return datetime.now(timezone.utc).isoformat()
def sha_file(path):
 p=Path(path);key=str(p.resolve()).lower()
 with hash_lock:
  if key in hash_cache:return hash_cache[key]
 h=hashlib.sha256()
 with p.open('rb') as f:
  while True:
   b=f.read(1024*1024)
   if not b:break
   h.update(b)
 value=h.hexdigest()
 with hash_lock:hash_cache[key]=value
 return value
def key_norm(k):return re.sub('[^a-z0-9]','',k.lower())
def project_rel(p):return Path(p).resolve().relative_to(ROOT).as_posix()
def write_json(path,data):
 path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def rg_files(*args):
 p=subprocess.run(['rg','--files',*args],cwd=ROOT,capture_output=True,text=True,encoding='utf-8');assert p.returncode in (0,1),p.stderr
 return [ROOT/Path(x) for x in p.stdout.splitlines() if x and not x.replace('\\','/').startswith('migration-recovery-20261203/')]
def as_project_file(v):
 if not isinstance(v,str) or '\n' in v or '\r' in v or '\x00' in v:return None
 try:
  q=Path(v)
  if not q.is_absolute():q=ROOT/q
  q=q.resolve()
  if q.is_relative_to(ROOT) and q.suffix.lower() in MEDIA and q.is_file():return q
 except (OSError,ValueError):pass
 return None
def codex_file(v):
 if not isinstance(v,str):return None
 v=v.strip().strip('"\'`').replace('/','\\')
 if not v.lower().startswith(PREFIX):return None
 rest=v[len(PREFIX):]
 if not rest or any(x in rest for x in '<>:"|?*\n\r\x00'):return None
 parts=PureWindowsPath(rest).parts
 if any(p in {'.','..'} for p in parts) or any(p.lower() in SENSITIVE for p in parts) or parts[0].lower() not in ALLOW:return None
 p=Path(v)
 if p.suffix.lower() not in MEDIA:return None
 try:
  if not str(p.resolve()).lower().startswith(PREFIX):return None
 except (OSError,ValueError):return None
 return str(p)
def collect():
 json_files=rg_files('-g','*.json');entries={};prepared=[];parse_errors=[];directories=[];record_count=0;other_codex=Counter()
 for path in json_files:
  rel=project_rel(path)
  if rel.startswith('migration-recovery-20261203/'):continue
  raw=path.read_bytes()
  is_production=rel.endswith('.generation.json') or rel.endswith('.processing.json') or any(t in path.name.lower() for t in ['receipt','invocation','tool-return','tool_return'])
  is_call=bool(re.search(r'(?:call\d|invocation)',path.name,re.I))
  if b'.codex' not in raw and not is_call:continue
  try:d=json.loads(raw.decode('utf-8-sig'))
  except Exception as ex:parse_errors.append(dict(path=rel,error=type(ex).__name__));continue
  record_count+=1;record_sha=hashlib.sha256(raw).hexdigest();found=[];candidates=[];expected=[]
  purpose={k:d[k] for k in ['entityId','entityName','actionId','frame','phase','assetId','assetName','target','file','operation'] if isinstance(d,dict) and isinstance(d.get(k),(str,int,float)) and len(str(d[k]))<=300}
  if isinstance(d,dict) and isinstance(d.get('sha256'),str) and re.fullmatch('[a-fA-F0-9]{64}',d['sha256']):expected.append(d['sha256'].lower())
  if rel.endswith('.generation.json'):
   q=Path(str(path)[:-len('.generation.json')])
   if q.is_file() and q.suffix.lower() in MEDIA:candidates.append(q)
  def walk(o,pointer='$'):
   if isinstance(o,dict):
    for k,v in o.items():
     field=pointer+'.'+k;kn=key_norm(k)
     if isinstance(v,str):
      cp=as_project_file(v)
      if cp:candidates.append(cp)
      if kn in ORIGIN or (is_production and kn in {'source','sourcepath'}):
       c=codex_file(v)
       if c:found.append((c,field,'explicit_project_output_path'))
      if 'outputhint' in kn:
       # Extract only the exact returned file, never the generated_images directory.
       for m in re.finditer(r' as (C:[^\r\n]+?\.(?:png|jpg|jpeg|webp|gif|pdf|html|zip|pptx|xlsx)) by default',v,re.I):
        c=codex_file(m.group(1))
        if c:found.append((c,field,'exact_tool_output_hint_file'))
      q=v.replace('/','\\').strip()
      if q.lower().startswith(PREFIX):
       rest=q[len(PREFIX):];first=rest.split('\\')[0].lower()
       if not codex_file(q):
        if kn=='sameagentknowngenerateddirectory':directories.append(dict(path=q,record=rel,field=field,scope='directory_mentioned_only_not_scanned_or_claimed_owned'))
        elif first not in ALLOW:other_codex[first]+=1
     walk(v,field)
   elif isinstance(o,list):
    for i,v in enumerate(o):walk(v,f'{pointer}[{i}]')
  walk(d)
  if isinstance(d,dict) and is_call and (str(d.get('status','')).startswith('prepared') or d.get('imagegenActuallyCalled') is False):
   prepared.append(dict(record=rel,recordSHA256=record_sha,status=d.get('status'),imagegenActuallyCalled=d.get('imagegenActuallyCalled'),knownNotCalled=d.get('imagegenActuallyCalled') is False,receiptClaimed=d.get('receipt'),note='No native result inferred from prepared status. Explicit not-called state preserved; unknown historical results remain unknown.'))
  per_path={}
  for c,field,why in found:
   row=per_path.setdefault(c,dict(fields=[],proofTypes=[]));row['fields'].append(field);row['proofTypes'].append(why)
  for c,meta in per_path.items():
   key=c.lower();row=entries.setdefault(key,dict(cPath=c,candidates=set(),expectedSHA256=set(),evidence=[],purposes=[]));row['candidates'].update(str(q) for q in candidates);row['expectedSHA256'].update(expected)
   row['evidence'].append(dict(projectRecord=rel,projectRecordSHA256=record_sha,fields=sorted(set(meta['fields'])),proofTypes=sorted(set(meta['proofTypes']))))
   if purpose and purpose not in row['purposes']:row['purposes'].append(purpose)
 media_files=rg_files(*sum((['-g','*'+ext] for ext in sorted(MEDIA)),[]));by_size={}
 for p in media_files:
  try:by_size.setdefault(p.stat().st_size,[]).append(p)
  except OSError:pass
 return entries,by_size,dict(projectJSONFilesConsidered=len(json_files),projectRecordsInspected=record_count,parseErrors=parse_errors,preparedOrExplicitNotCalledRecords=prepared,directoryMentionsNotScanned=directories,otherCodexPathClassesExcludedWithoutReading=dict(other_codex),projectMediaFileCount=len(media_files))
def audit_one(row,by_size):
 path=Path(row['cPath']);out=dict(cPath=row['cPath'],purposes=row['purposes'],ownershipEvidence=row['evidence'],exists=False,bytes=None,sha256=None,eCopies=[],recordExpectedSHA256=sorted(row['expectedSHA256']),cOnlyBeforeAudit=False,recoveredCopy=None,pendingCleanupReview=False,cleanupAllowedNow=False,deletedFromC=False)
 try:
  exists=path.is_file();out['exists']=exists
  if exists:
   size=path.stat().st_size;sha=sha_file(path);out.update(bytes=size,sha256=sha)
   validity=png_integrity(path);out.update(pngValidation=validity,validDecodedPNG=validity['validDecodedPNG'],actualDecodeFailed=validity['actualDecodeFailed'],corruptCache=validity['corruptCache'])
   if not validity['validDecodedPNG']:
    target=CORRUPT/(sha[:16]+'-'+path.stem+'.bin');assert target.resolve().is_relative_to(ROOT) and target.resolve().is_relative_to(CORRUPT.resolve())
    with copy_lock:
     target.parent.mkdir(parents=True,exist_ok=True)
     if not target.exists():shutil.copy2(path,target)
     assert target.stat().st_size==size and sha_file(target)==sha
     origin=target.with_suffix('.bin.origin.json');write_json(origin,dict(sourceCAbsolutePath=str(path),corruptCacheEvidenceEAbsolutePath=str(target),bytes=size,sha256=sha,actualDecodeFailed=validity['actualDecodeFailed'],corruptCache=True,notValidOriginalRecovery=True,pngValidation=validity,operation='byte_identical_corrupt_cache_evidence_only_not_an_image_recovery',CFileDeleted=False))
    out.update(corruptCacheEvidenceCopy=str(target.resolve()),notValidOriginalRecovery=True,eCopies=[dict(absolutePath=str(target.resolve()),projectPath=project_rel(target),bytes=size,sha256=sha,comparison='byte_identical_corrupt_cache_evidence_not_valid_PNG',validDecodedPNG=False)],comparison='corrupt_cache_not_a_valid_original',pendingCleanupReview=True,cleanupCategory='corrupt_cache_evidence_not_a_valid_original',cleanupState='corrupt_cache_review_only_after_evidence_backup; not_a_valid_PNG')
    return out
   out.update(notValidOriginalRecovery=False,cleanupCategory='valid_decoded_project_PNG_duplicate')
   cands=[Path(q) for q in sorted(row['candidates']) if Path(q).is_file() and Path(q).stat().st_size==size]
   matches=[]
   for q in cands:
    if sha_file(q)==sha:matches.append(q)
   if not matches:
    for q in by_size.get(size,[]):
     if q not in cands and sha_file(q)==sha:matches.append(q)
   out['cOnlyBeforeAudit']=not bool(matches)
   if not matches:
    target=RECOVERED/(sha[:16]+'-'+path.name);assert target.resolve().is_relative_to(RECOVERED.resolve()) and target.resolve().is_relative_to(ROOT)
    with copy_lock:
     target.parent.mkdir(parents=True,exist_ok=True)
     if target.exists():assert target.stat().st_size==size and sha_file(target)==sha
     else:shutil.copy2(path,target)
     assert target.stat().st_size==size and sha_file(target)==sha
     sidecar=target.with_suffix(target.suffix+'.origin.json')
     write_json(sidecar,dict(project='E:/work/lingfu-duiyi-art',sourceCAbsolutePath=str(path),recoveredEAbsolutePath=str(target.resolve()),bytes=size,sha256=sha,operation='byte_identical_copy_only_no_image_edit',reason='No exact E project copy found before this audit',copiedAt=stamp(),projectOwnershipEvidence=row['evidence'],purposes=row['purposes']))
    matches=[target];out['recoveredCopy']=str(target.resolve())
   out['eCopies']=[dict(absolutePath=str(q.resolve()),projectPath=project_rel(q),bytes=size,sha256=sha,comparison='byte_identical_sha256_and_size') for q in sorted(set(matches))]
   out.update(comparison='byte_identical_E_copy_verified',pendingCleanupReview=True,cleanupState='C_cleanup_candidate_only_after_root_verifies_private_migration_backup; no_delete_authorized_by_this_audit')
  else:
   # Absence is not a failed generation. Preserve only verifiable E/record evidence.
   for q in sorted(row['candidates']):
    p=Path(q)
    if p.is_file():
     s=sha_file(p)
     if s in row['expectedSHA256']:out['eCopies'].append(dict(absolutePath=str(p.resolve()),projectPath=project_rel(p),bytes=p.stat().st_size,sha256=s,comparison='matches_project_record_SHA256_C_original_missing'))
   out.update(comparison='C_path_missing_no_direct_byte_comparison_possible',cleanupState='no_existing_C_file_to_clean')
 except Exception as ex:out.update(error=type(ex).__name__+': '+str(ex),comparison='audit_error_requires_review',cleanupState='not_a_cleanup_candidate',pendingCleanupReview=False)
 return out
def short_purpose(row):
 vals=[]
 for d in row['purposes']:
  v=' / '.join(str(d[k]) for k in ['entityName','entityId','actionId','frame','phase'] if k in d)
  if not v:v=str(d.get('target',d.get('file',d.get('operation','项目原始输出'))))
  if v and v not in vals:vals.append(v)
 return '; '.join(vals[:4]) or '项目生成/调用/处理记录追溯的原始输出'
def main():
 p=argparse.ArgumentParser();p.add_argument('--discover-only',action='store_true');a=p.parse_args();entries,by_size,scope=collect();print(json.dumps(dict(stage='discovered_exact_record_paths',paths=len(entries),projectRecords=scope['projectRecordsInspected'],preparedRecords=len(scope['preparedOrExplicitNotCalledRecords'])),ensure_ascii=False),flush=True)
 if a.discover_only:return
 assert not (OUT/'project-codex-cache-audit.json').exists(), 'Historical audit already saved; use verify_project_codex_migration_bytes_20261203.py instead of overwriting initial recovery evidence.'
 OUT.mkdir(parents=True,exist_ok=True);start=stamp();results=[]
 with ThreadPoolExecutor(max_workers=2) as pool:
  futures=[pool.submit(audit_one,row,by_size) for row in entries.values()]
  for future in as_completed(futures):
   results.append(future.result())
   if len(results)%50==0:print(json.dumps(dict(stage='hashing_and_verifying',checked=len(results),total=len(entries),recovered=sum(bool(x['recoveredCopy']) for x in results),errors=sum(bool(x.get('error')) for x in results))),flush=True)
 results.sort(key=lambda x:x['cPath'].lower());counts=dict(exactProjectProvenCPaths=len(results),existingCFiles=sum(x['exists'] for x in results),missingCPaths=sum(not x['exists'] for x in results),existingCBytes=sum(x['bytes'] or 0 for x in results),existingCFilesWithVerifiedExactECopy=sum(x['exists'] and bool(x['eCopies']) for x in results),uniqueCOriginalsRecoveredToE=sum(bool(x['recoveredCopy']) for x in results),recoveredBytes=sum(x['bytes'] or 0 for x in results if x['recoveredCopy']),auditErrors=sum(bool(x.get('error')) for x in results),pendingCleanupReview=sum(x['pendingCleanupReview'] for x in results),cFilesDeleted=0)
 counts.update(validDecodedCFiles=sum(x.get('validDecodedPNG') is True for x in results),corruptCFiles=sum(x.get('corruptCache') is True for x in results),corruptCacheEvidenceFiles=sum(bool(x.get('corruptCacheEvidenceCopy')) for x in results),validCFilesWithVerifiedExactECopy=sum(x.get('validDecodedPNG') is True and bool(x['eCopies']) for x in results))
 report=dict(projectDirectory=str(ROOT),auditStartedAt=start,auditCompletedAt=stamp(),scope='Exact output-file paths proven by this E project generation/receipt/invocation/processing or equivalent origin metadata only. Shared Codex directories never enumerated or claimed exclusive.',privateMigrationRemoteProvidedByRoot='https://github.com/luyuan-cpp/lingfu-duiyi-art-backup',gitOrRemoteOperationsPerformed=False,sourceCFilesDeleted=False,credentialsBrowsersOrChatBodiesRead=False,scopeEvidence=scope,summary=counts,files=results,limitations=['Only record-proven paths are audited; unreferenced shared generated_images content is deliberately neither read nor owned.','No C deletion is performed or authorized; root must separately verify the private migration checkpoint before considering cleanup.','Prepared/not-called records do not imply successful or failed images. Missing C paths cannot be byte-compared directly.'])
 jp=OUT/'project-codex-cache-audit.json';write_json(jp,report)
 lines=['# 本项目 Codex 原图换机迁移审计','',f'项目：`{ROOT}`。仅从 E 项目结构化制作记录追溯精确 C 输出文件；未扫描共享generated_images目录，未读取凭据、浏览器配置或聊天正文，未删除任何C文件，未操作Git。','',f"核到{counts['exactProjectProvenCPaths']}条唯一C文件路径，其中实际存在{counts['existingCFiles']}份、C路径已缺失{counts['missingCPaths']}份。实际C文件均逐项按SHA-256/字节数及PNG签名、verify/load分类核对E副本；发现C唯一原图{counts['uniqueCOriginalsRecoveredToE']}份已逐字节复制至migration-recovery-20261203/recovered-codex-originals。审计错误{counts['auditErrors']}条。",'',f"现存C输出文件共{counts['existingCBytes']:,}字节；新增恢复{counts['recoveredBytes']:,}字节。待清理字段只表示未来迁移备份核验后的候选，当前没有清理授权或删除动作。目标私有迁移远端由根窗口给定：{report['privateMigrationRemoteProvidedByRoot']}，本审计未访问或Push。",'','## 每个C文件、E副本与用途','','完整追溯字段及记录SHA见同目录JSON。C缺失时仅标记E副本是否匹配项目原生成记录SHA，不冒称对C完成逐字节比对。','','| C绝对路径 | 字节 | SHA-256 | 用途 | E副本绝对路径 | 待清理 |','|---|---:|---|---|---|---|']
 for x in results:
  ep='<br>'.join('`'+q['absolutePath']+'`' for q in x['eCopies']) or '未找到可核验E副本'
  purpose=short_purpose(x).replace('|','/').replace('\n',' ')+(" [CORRUPT CACHE: not valid PNG/original]" if x.get('corruptCache') else " [signature/verify/load passed]" if x.get('validDecodedPNG') else " [C unavailable]")
  if x['recoveredCopy']:ep+='（本次从C恢复）'
  state='仅候选，须根窗口核验私有备份后另行决定' if x['pendingCleanupReview'] else ('C路径已缺失，无C文件可清理' if not x['exists'] else '审计异常，不能清理')
  lines.append(f"| `{x['cPath']}` | {x['bytes'] if x['bytes'] is not None else '缺失'} | `{x['sha256'] or 'C不可读/缺失'}` | {purpose} | {ep} | {state} |")
 lines+=['','## Prepared / 明确未调用记录','','这些记录不被当作任何新成图。状态prepared且结果未知的历史记录仍保持未知；imagegenActuallyCalled=false才可明确称未调用。','']
 for x in scope['preparedOrExplicitNotCalledRecords']:lines.append(f"- `{x['record']}`：status={x['status']}；imagegenActuallyCalled={x['imagegenActuallyCalled']}；明确未调用={x['knownNotCalled']}。")
 lines+=['','## 未认领的共享目录与其他输出','','只发现结构化证据中的精确文件；目录提及不使其所有文件成为本项目资产。','']
 for x in scope['directoryMentionsNotScanned']:lines.append(f"- `{x['path']}`，来自`{x['record']}`：未枚举、未复制整目录。")
 classes=Counter(PureWindowsPath(x['cPath']).relative_to(PureWindowsPath(str(BASE))).parts[0] for x in results);lines+=['',f'有精确文件证据的Codex输出类别：{dict(classes)}。其他输出目录没有记录级证据时不扩展审计；共享工具与可重建缓存不纳入迁移Git范围。','',f'恢复文件及其origin.json侧车逐项列入owned清单；所有C文件保留原位。']
 md=OUT/'project-codex-cache-audit.md';md.write_text('\n'.join(lines)+'\n',encoding='utf-8')
 files=[ROOT/'scripts/audit_project_codex_cache_migration_20261203.py',jp,md]
 for x in results:
  if x['recoveredCopy']:
   f=Path(x['recoveredCopy']);files.extend([f,f.with_suffix(f.suffix+'.origin.json')])
  if x.get('corruptCacheEvidenceCopy'):
   f=Path(x['corruptCacheEvidenceCopy']);files.extend([f,f.with_suffix('.bin.origin.json')])
 owned=OUT/'project-codex-cache-audit-owned-files.json';rows=[dict(path=project_rel(f),absolutePath=str(f.resolve()),bytes=f.stat().st_size,sha256=sha_file(f)) for f in sorted(set(files))]
 write_json(owned,dict(projectDirectory=str(ROOT),recordedAt=stamp(),scope='Only this Codex output audit, dedicated audit script and exact C-only originals recovered into E. No whole Codex directory, credential, browser, raw chat or rebuildable tool cache.',fileCount=len(rows),files=rows,summary=counts,selfExcludedBecause='SHA reported separately.',gitOrRemoteOperationsPerformed=False,cFilesDeleted=0))
 print(json.dumps(dict(stage='complete',summary=counts,report=str(jp),markdown=str(md),owned=str(owned),ownedFileCount=len(rows),ownedSHA256=sha_file(owned)),ensure_ascii=False),flush=True)
if __name__=='__main__':main()
