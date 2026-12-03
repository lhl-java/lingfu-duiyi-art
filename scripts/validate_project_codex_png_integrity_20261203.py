"""Correct the initial byte-only audit with actual PNG signature and full decode evidence."""
from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor,as_completed
import json,hashlib,shutil
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];AUD=ROOT/'migration-recovery-20261203/codex-cache-audit';HIST=AUD/'history-before-png-validation';CORRUPT=ROOT/'migration-recovery-20261203/corrupt-codex-cache-evidence';JP=AUD/'project-codex-cache-audit.json';MD=AUD/'project-codex-cache-audit.md';OP=AUD/'project-codex-cache-audit-owned-files.json'
def stamp():return datetime.now(timezone.utc).isoformat()
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  while True:
   q=f.read(1024*1024)
   if not q:break
   h.update(q)
 return h.hexdigest()
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def exact(a,b):
 if a.stat().st_size!=b.stat().st_size:return False
 with a.open('rb') as f,b.open('rb') as g:
  while True:
   x=f.read(1024*1024);y=g.read(1024*1024)
   if x!=y:return False
   if not x:return True
def png_integrity(path):
 p=Path(path);v=dict(file=str(p),exists=p.is_file(),signatureValid=False,verifyPassed=False,decodePassed=False,validDecodedPNG=False,actualDecodeFailed=None,corruptCache=None)
 if not p.is_file():v['error']='File missing';return v
 with p.open('rb') as f:header=f.read(20)
 v.update(bytes=p.stat().st_size,first20BytesHex=header.hex(),signatureValid=header[:8]==b'\x89PNG\r\n\x1a\n')
 try:
  with Image.open(p) as im:v['format']=im.format;im.verify();v['verifyPassed']=True
  with Image.open(p) as im:im.load();v.update(decodePassed=True,width=im.width,height=im.height,mode=im.mode)
 except Exception as ex:v['error']=type(ex).__name__+': '+str(ex)
 v['validDecodedPNG']=v['signatureValid'] and v.get('format')=='PNG' and v['verifyPassed'] and v['decodePassed'];v['actualDecodeFailed']=not v['decodePassed'];v['corruptCache']=not v['validDecodedPNG']
 if not v['validDecodedPNG'] and not any(header):
  zero=True
  with p.open('rb') as f:
   while True:
    b=f.read(1024*1024)
    if not b:break
    if b.strip(b'\0'):zero=False;break
  v['entireFileZeroBytes']=zero
 else:v['entireFileZeroBytes']=False
 return v
def archive_initial(d):
 assert not HIST.exists(),'Before-validation history must never be overwritten';HIST.mkdir(parents=True);rows=[]
 originals=[JP,MD,OP,ROOT/'scripts/audit_project_codex_cache_migration_20261203.py',ROOT/'scripts/verify_project_codex_migration_bytes_20261203.py']
 for x in d['files']:
  if x.get('recoveredCopy'):
   f=Path(x['recoveredCopy']);q=f.with_suffix(f.suffix+'.origin.json')
   if q.is_file():originals.append(q)
 for src in originals:
  dest=HIST/(src.stem+'.before-png-validation'+src.suffix);assert not dest.exists();shutil.copy2(src,dest);assert sha(src)==sha(dest);rows.append(dict(originalAbsolutePath=str(src),historicalSnapshotAbsolutePath=str(dest),bytes=src.stat().st_size,sha256=sha(src),snapshotIsHistoricalNotCurrent=True))
 write(HIST/'history-snapshot-manifest.json',dict(recordedAt=stamp(),reason='Initial audit falsely treated byte-identical cache bytes as an effective PNG original recovery without checking signature/decode.',initialOwnedSHA256=sha(OP),initialErroneousClaim=dict(validOriginalRecoveredCount=1,bytes=1103695,sha256='4d91c0c6fba2f8fb1799facbb6555f38fbaf9038bd3e6b04c6efee161b2fb710'),snapshots=rows,corruptPayloadRetainedAsBinInCurrentEvidence=True))
 (HIST/'README.md').write_text('# 初版审计历史：尚未校验PNG有效性\n\n此目录是PNG验证前报告、owned、脚本与原origin的逐字节快照。初版将SHA/字节一致误作有效原图恢复，曾错误声称找回1份原图；该断言已被当前签名和Pillow verify/load结果推翻。该缓存全文件为0，无法解码，不是有效PNG，也不是成功找回的原图。\n\n历史文件保留原文以便追溯，均已被同级current审计报告取代，不能据此认定图像有效或批准清理。全零负载保留为migration-recovery-20261203/corrupt-codex-cache-evidence下.bin损坏缓存证据；C文件未删除，听风当前有效源/选帧未改。\n',encoding='utf-8')
def purpose(x):
 vals=[]
 for p in x.get('purposes',[]):
  t=' / '.join(str(p[k]) for k in ['entityName','entityId','actionId','frame','phase'] if k in p) or str(p.get('file',p.get('target','项目输出')))
  if t not in vals:vals.append(t)
 return '; '.join(vals[:4]).replace('|','/')
def main():
 d=json.loads(JP.read_text(encoding='utf-8'));assert not d.get('pngValidationCorrection');archive_initial(d);existing=[x for x in d['files'] if x['exists']];results={}
 with ThreadPoolExecutor(max_workers=2) as pool:
  futures={pool.submit(png_integrity,x['cPath']):x for x in existing}
  for f in as_completed(futures):
   x=futures[f];v=f.result();assert Path(x['cPath']).stat().st_size==x['bytes'] and sha(x['cPath'])==x['sha256'];results[x['cPath']]=v
   if len(results)%100==0:print(json.dumps(dict(stage='png_signature_and_decode',checked=len(results),total=len(existing))),flush=True)
 invalid=[]
 for x in d['files']:
  if not x['exists']:x.update(validDecodedPNG=None,pngValidation=dict(status='C_path_missing_cannot_validate'),cleanupCategory='missing_C_path');continue
  v=results[x['cPath']];x.update(pngValidation=v,validDecodedPNG=v['validDecodedPNG'],actualDecodeFailed=v['actualDecodeFailed'],corruptCache=v['corruptCache'])
  if v['validDecodedPNG']:
   x.update(notValidOriginalRecovery=False,cleanupCategory='valid_decoded_project_PNG_duplicate',cleanupState='valid_PNG_duplicate_candidate_only_after_root_verifies_private_backup; no_delete_performed')
   continue
  invalid.append(x);CORRUPT.mkdir(parents=True,exist_ok=True);target=CORRUPT/(x['sha256'][:16]+'-'+Path(x['cPath']).stem+'.bin');assert target.resolve().is_relative_to(CORRUPT.resolve()) and target.resolve().is_relative_to(ROOT)
  old=x.get('recoveredCopy');old_origin=None
  if old:
   src=Path(old);assert src.resolve().is_relative_to((ROOT/'migration-recovery-20261203/recovered-codex-originals').resolve());assert sha(src)==x['sha256'];assert not target.exists();src.rename(target);old_origin=src.with_suffix(src.suffix+'.origin.json')
  elif not target.exists():shutil.copy2(x['cPath'],target)
  assert exact(Path(x['cPath']),target) and sha(target)==x['sha256'];origin=target.with_suffix('.bin.origin.json')
  if old_origin and old_origin.exists():
   assert not origin.exists();old_origin.rename(origin)
  write(origin,dict(projectDirectory=str(ROOT),sourceCAbsolutePath=x['cPath'],corruptCacheEvidenceEAbsolutePath=str(target),bytes=x['bytes'],sha256=x['sha256'],operation='byte_identical_corrupt_cache_evidence_only_not_valid_image_recovery',actualDecodeFailed=v['actualDecodeFailed'],corruptCache=True,validDecodedPNG=False,notValidOriginalRecovery=True,entireFileZeroBytes=v['entireFileZeroBytes'],pngValidation=v,previousErroneousRecoveryPath=old,previousOriginSnapshot=str(HIST/'4d91c0c6fba2f8fb-exec-28c78c17-f533-49c8-b6af-e3368d262ccf.png.origin.before-png-validation.json') if old else None,purposes=x['purposes'],projectOwnershipEvidence=x['ownershipEvidence'],correctedAt=stamp(),CFileDeleted=False,currentValidProjectSourcesModified=False))
  x.update(previousErroneousRecoveryClaim=dict(recoveredCopy=old,claimWasInvalid=True,reason='Byte equality did not establish PNG signature/decode validity.'),recoveredCopy=None,notValidOriginalRecovery=True,corruptCacheEvidenceCopy=str(target),corruptCacheEvidenceOrigin=str(origin),eCopies=[dict(absolutePath=str(target),projectPath=target.relative_to(ROOT).as_posix(),bytes=x['bytes'],sha256=x['sha256'],comparison='byte_identical_corrupt_cache_evidence_not_valid_PNG',directByteComparisonVerified=True,validDecodedPNG=False)],comparison='corrupt_C_cache_bytes_preserved_as_bin_not_an_original_image',cleanupCategory='corrupt_cache_evidence_not_a_valid_original',cleanupState='corrupt_cache_cleanup_review_only_after_bin_evidence_and_current_valid_E_source_backup_verified; not_a_valid_PNG',pendingCleanupReview=True,cleanupAllowedNow=False)
 valid_count=sum(x['validDecodedPNG'] is True for x in d['files']);summary=d['summary'];summary.update(existingCOutputFiles=len(existing),validDecodedCFiles=valid_count,corruptCFiles=len(invalid),validCFilesWithVerifiedExactECopy=sum(x.get('validDecodedPNG') is True and bool(x['eCopies']) for x in d['files']),uniqueCOriginalsRecoveredToE=sum(bool(x.get('recoveredCopy')) and x.get('validDecodedPNG') is True for x in d['files']),recoveredBytes=sum(x['bytes'] for x in d['files'] if x.get('recoveredCopy') and x.get('validDecodedPNG') is True),corruptCacheEvidenceFiles=len(invalid),corruptCacheEvidenceBytes=sum(x['bytes'] for x in invalid),initialErroneouslyReportedOriginalRecoveries=1,pendingValidPNGDuplicateCleanupReview=valid_count,pendingCorruptCacheCleanupReview=len(invalid))
 d.update(reportStatus='current_corrected_after_PNG_signature_verify_and_decode',pngValidationCorrection=dict(correctedAt=stamp(),initialReportHistory=str(HIST),errorAcknowledged='Initial audit falsely called a byte-identical all-zero cache an effective original image recovery. No PNG signature/decode validation had been performed.',currentValidOriginalsRecovered=summary['uniqueCOriginalsRecoveredToE'],validPNGFiles=valid_count,corruptCacheFiles=len(invalid),noCDeletion=True,noCurrentGameAssetChanges=True),pngValidityMethod='Exact first8-byte PNG signature + Pillow Image.verify + reopen and full Image.load; invalid zero-header files also scanned for entirely zero bytes.',limitations=d['limitations']+['Byte comparison proves identical bytes, not a decodable or valid PNG. Corrupt cache evidence is a .bin file and is not a recovered image.'])
 # Confirm the current actual source involved in the erroneous recovery remains a valid PNG.
 q=ROOT/'animations/collectible-f01-minion-01/front3q/enter/source/frame-02-v1.png';v=png_integrity(q);assert v['validDecodedPNG'];d['currentTingfengEnter02SourceUnchanged']=dict(path=str(q),sha256=sha(q),pngValidation=v,modifiedByAudit=False)
 vp=AUD/'project-codex-png-validity.json';write(vp,dict(projectDirectory=str(ROOT),recordedAt=stamp(),source='Only the448 exact existing C output paths from the initial project-proven audit; no directory enumeration.',method=d['pngValidityMethod'],summary=dict(existingCOutputFiles=len(existing),validDecodedPNGFiles=valid_count,corruptFiles=len(invalid)),files=[dict(cPath=x['cPath'],sha256=x['sha256'],bytes=x['bytes'],validation=x['pngValidation'],corruptEvidenceCopy=x.get('corruptCacheEvidenceCopy')) for x in existing],noCDeletion=True))
 d['pngValidityReport']=str(vp);write(JP,d)
 lines=['# Codex缓存迁移审计 · 当前PNG有效性纠正版','','初版仅验证SHA/字节相等，错误将一份全零缓存称为找回有效原图。现已逐一检查448个C输出的PNG签名、Pillow verify与完整load；初版原文和原脚本已逐字节保留在history-before-png-validation，错误断言不再适用于当前结论。','',f'现存C输出448个：有效且可完整解码PNG {valid_count}个，损坏缓存{len(invalid)}个。有效原图恢复数为{summary["uniqueCOriginalsRecoveredToE"]}；损坏负载只保存为.bin证据，不是有效原图恢复。', '',f'现存C输出总672,542,719字节。有效PNG已有项目内逐字节副本；全零缓存{sum(x["bytes"] for x in invalid):,}字节保留作损坏证据。未删除C文件，未修改当前游戏源/选帧，未操作Git。','', '旧C缺失路径391条：389条有E副本匹配制作记录SHA；另2条是历史未采用/被替换的UI源，原图没有恢复。仅据记录哈希的副本不冒称已核C解码。','','## 损坏缓存与初版误判','','当前有效听风enter02项目源仍存在且可解码：`'+str(q)+'`，SHA-256=`'+sha(q)+'`。没有用损坏缓存替换它，也没有修改选中交付帧。','']
 for x in invalid:lines += [f'- C损坏缓存：`{x["cPath"]}`',f'- 字节：{x["bytes"]}；SHA-256：`{x["sha256"]}`。',f'- PNG签名有效={x["pngValidation"]["signatureValid"]}；verify={x["pngValidation"]["verifyPassed"]}；decode={x["pngValidation"]["decodePassed"]}；全文件0字节={x["pngValidation"]["entireFileZeroBytes"]}。',f'- 前20字节hex：`{x["pngValidation"]["first20BytesHex"]}`。',f'- `.bin`证据：`{x["corruptCacheEvidenceCopy"]}`；origin：`{x["corruptCacheEvidenceOrigin"]}`。','- actualDecodeFailed=true、corruptCache=true、notValidOriginalRecovery=true。','']
 lines+=['## 839条具体路径与清理分类','','待清理只是未来核验私有迁移备份后的分类候选，当前均cleanupAllowedNow=false。有效PNG与损坏缓存严格分列。','','| C绝对路径 | 字节 | SHA-256 | 有效性 | 用途 | E副本/证据 | 待清理分类 |','|---|---:|---|---|---|---|---|']
 for x in d['files']:
  state='有效PNG，签名/verify/load通过' if x.get('validDecodedPNG') is True else ('损坏缓存，非有效原图' if x.get('corruptCache') else 'C缺失，不能验证解码');ep='<br>'.join('`'+z['absolutePath']+'`' for z in x['eCopies']) or '无可核验原图副本';lines.append(f'| `{x["cPath"]}` | {x["bytes"] if x["bytes"] is not None else "缺失"} | `{x["sha256"] or "C不可读/缺失"}` | {state} | {purpose(x)} | {ep} | {x["cleanupCategory"]}；未授权删除 |')
 lines+=['','## Prepared / 未调用记录','','prepared不表示已有结果；明确imagegenActuallyCalled=false才称未调用，不把未知历史结果伪造成失败或成功。','']
 for x in d['scopeEvidence']['preparedOrExplicitNotCalledRecords']:lines.append(f'- `{x["record"]}`：{x["status"]}；imagegenActuallyCalled={x["imagegenActuallyCalled"]}。')
 lines+=['','## 历史原文与范围','','`history-before-png-validation/history-snapshot-manifest.json`列原报告、owned、脚本及原origin的SHA；历史README明确初版误判。目录提及不代表本项目独占，未扫描共享generated_images整目录、凭据、浏览器或原始聊天正文；只验证制作记录明确归属的具体文件。', '', '此current报告取代初版的“找回1份原图”断言；实际有效原图恢复0，另保留1份全零损坏缓存证据。']
 MD.write_text('\n'.join(lines)+'\n',encoding='utf-8')
 files=[ROOT/'scripts/audit_project_codex_cache_migration_20261203.py',ROOT/'scripts/verify_project_codex_migration_bytes_20261203.py',Path(__file__).resolve(),JP,MD,vp];files += [f for f in HIST.rglob('*') if f.is_file()]
 for x in invalid:files += [Path(x['corruptCacheEvidenceCopy']),Path(x['corruptCacheEvidenceOrigin'])]
 for x in d['files']:
  if x.get('recoveredCopy'):f=Path(x['recoveredCopy']);files += [f,f.with_suffix(f.suffix+'.origin.json')]
 rows=[dict(path=f.relative_to(ROOT).as_posix(),absolutePath=str(f),bytes=f.stat().st_size,sha256=sha(f)) for f in sorted(set(files))];write(OP,dict(projectDirectory=str(ROOT),recordedAt=stamp(),scope='Corrected PNG-validity audit plus explicit before-validation history and .bin corrupt-cache evidence; no credentials/browser/chat or complete shared cache directories.',fileCount=len(rows),files=rows,summary=summary,pngSignatureVerifyLoadCompleted=True,validOriginalsRecovered=0,initialMisclassificationPreserved=True,noCDeletion=True,selfExcludedBecause='SHA reported separately.',gitOrRemoteOperationsPerformed=False))
 print(json.dumps(dict(stage='png_validation_corrected',summary=summary,currentOwned=str(OP),ownedFileCount=len(rows),ownedSHA256=sha(OP)),ensure_ascii=False),flush=True)
if __name__=='__main__':main()
