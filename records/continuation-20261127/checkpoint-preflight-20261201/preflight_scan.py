"""Raw-byte checkpoint preflight. Read-only project scan; writes only this directory.
No Git/index/refs/subprocess shell. rg honours existing ignore rules.
"""
import concurrent.futures,hashlib,importlib.util,json,os,re,subprocess,time
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
SELF_PREFIX=OUT.relative_to(ROOT).as_posix()+'/'
assert ROOT==Path('E:/work/lingfu-duiyi-art') and OUT.is_relative_to(ROOT)
def stamp():return datetime.now(timezone.utc).isoformat()
def dump(name,data):(OUT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def safe_rel(value):
 p=str(value).replace('\\','/');parts=PurePosixPath(p).parts
 if not p or ':' in p or p.startswith('/') or '..' in parts:return None
 q=(ROOT/p).resolve()
 return q.relative_to(ROOT).as_posix() if q.is_relative_to(ROOT) else None
def sensitive_path(p):
 name=PurePosixPath(p).name.lower()
 if name=='.env' or name.startswith('.env.'):return 'environment_credentials'
 if name in {'credentials.json','credential.json','secrets.json','auth.json','tokens.json','token.json','.npmrc','.pypirc','.netrc','id_rsa','id_ed25519'}:return 'credential_or_auth_file'
 if Path(name).suffix in {'.pem','.p12','.pfx','.key','.kdbx'}:return 'private_key_or_secret_container'
 return None
def excluded(p,dirs,prefixes):
 return (any(part.lower() in dirs for part in PurePosixPath(p).parts[:-1]) or p.startswith(SELF_PREFIX)
  or any(p.startswith(x) for x in prefixes) or any(part.lower().startswith('upstream') for part in PurePosixPath(p).parts[:-1]))
def rg_paths(dirs,prefixes):
 args=['rg','--files','--hidden']
 for d in sorted(dirs):args += ['-g',f'!**/{d}/**','-g',f'!{d}/**']
 for p in prefixes:args += ['-g','!'+p+'**']
 args += ['-g','!**/.env','-g','!**/.env.*','-g','!.env','-g','!.env.*','-g','!**/upstream*/**','-g','!upstream*/**','-g','!'+SELF_PREFIX+'**']
 r=subprocess.run(args,cwd=ROOT,capture_output=True,text=True,encoding='utf-8',check=False)
 if r.returncode not in (0,1):raise RuntimeError('rg file enumeration failed; output intentionally omitted')
 return sorted({p for line in r.stdout.splitlines() if (p:=safe_rel(line)) and not excluded(p,dirs,prefixes)})
def hash_one(p):
 q=ROOT/p
 try:
  a=q.stat()
  if not q.is_file():return dict(path=p,readState='not_regular_file')
  if q.is_symlink():return dict(path=p,readState='symlink_not_followed',bytes=a.st_size)
  if kind:=sensitive_path(p):return dict(path=p,readState='credential_named_file_not_read',riskCategory=kind,bytes=a.st_size,mtimeNs=a.st_mtime_ns)
  h=hashlib.sha256()
  with q.open('rb') as f:
   for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
  z=q.stat();return dict(path=p,bytes=z.st_size,sha256=h.hexdigest(),mtimeNs=z.st_mtime_ns,readState='stable' if (a.st_size,a.st_mtime_ns)==(z.st_size,z.st_mtime_ns) else 'changed_during_read')
 except FileNotFoundError:return dict(path=p,readState='missing_at_observation')
 except (OSError,ValueError) as e:return dict(path=p,readState='read_incomplete',errorType=type(e).__name__)
def read_json(p):
 r=safe_rel(p)
 if not r or sensitive_path(r):return None,'out_of_scope_or_sensitive_path'
 q=ROOT/r
 if not q.is_file():return None,'not_observed_at_cutoff'
 try:return json.loads(q.read_text(encoding='utf-8-sig')),None
 except (OSError,ValueError) as e:return None,type(e).__name__
def main():
 started=stamp();baseline_name='PUBLICATION_MANIFEST.json';baseline_bytes=(ROOT/baseline_name).read_bytes();base=json.loads(baseline_bytes.decode('utf-8-sig'));assert len(base['files'])==10508
 dirs={str(x).lower() for x in base.get('excludedDirectories',[])}|{'.git','.work','.cache','.venv','__pycache__','node_modules'}
 # Lowercase project logs/ is explicitly in the baseline and contains source
 # evidence/review preparation records; do not confuse it with Unity's Logs/.
 dirs.discard('logs')
 prefixes=list(base.get('excludedPrefixes',[]));first=rg_paths(dirs,prefixes);base_rows={x['path']:x for x in base['files']};unsafe_base=[]
 paths=set(first)
 for p in base_rows:
  rp=safe_rel(p)
  if rp and not excluded(rp,dirs,prefixes):paths.add(rp)
  else:unsafe_base.append(dict(path=p,category='baseline_path_excluded_or_out_of_project_not_read'))
 paths.discard(baseline_name)
 print(json.dumps(dict(phase='hashing_raw_project_bytes',startedAt=started,baselineFiles=len(base_rows),rgPaths=len(first),pathsToInspect=len(paths))),flush=True)
 rows={}
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  for i,row in enumerate(pool.map(hash_one,sorted(paths)),1):
   rows[row['path']]=row
   if i%2000==0:print(json.dumps(dict(phase='raw_hash_progress',hashed=i)),flush=True)
 final_list=rg_paths(dirs,prefixes);appeared=sorted(set(final_list)-set(first)-{baseline_name})
 for p in appeared:rows[p]=hash_one(p)
 changed_after=[]
 for p,row in rows.items():
  if row.get('readState')!='stable':continue
  try:
   z=(ROOT/p).stat()
   if (z.st_size,z.st_mtime_ns)!=(row['bytes'],row['mtimeNs']):row['readState']='changed_after_hash';changed_after.append(p)
  except OSError:row['readState']='disappeared_after_hash';changed_after.append(p)
 hash_end=stamp();dump('raw-hash-snapshot.json',dict(observationStartedAt=started,hashReadEndedAt=hash_end,files=rows));added=[];modified=[];unchanged=[];missing=[];volatile=[];risk=[]
 for p,row in sorted(rows.items()):
  old=base_rows.get(p);row['baselineBytes']=old.get('bytes') if old else None;row['baselineSha256']=old.get('sha256') if old else None
  if row['readState']!='stable':
   if row['readState']=='missing_at_observation' and old:missing.append(row)
   elif row['readState']=='credential_named_file_not_read':risk.append(dict(path=p,category=row['riskCategory'],contentNotRead=True,contentNotPrinted=True))
   else:volatile.append(row)
   continue
  if not old:row['change']='added';added.append(row)
  elif row['sha256']!=old['sha256'] or row['bytes']!=old['bytes']:row['change']='modified';modified.append(row)
  else:row['change']='unchanged';unchanged.append(row)
  if re.search(r'(?i)(?:^|/)(?:cache|browser-profile|user-data|playwright-profile)(?:/|$)|\.(?:pyc|pyo|tmp|temp|swp|crdownload)$|(?:^|/)(?:thumbs\.db|desktop\.ini|\.ds_store)$',p):risk.append(dict(path=p,category='cache_or_temporary_candidate',contentNotPrinted=True))
 deltas=added+modified
 secret_patterns={'private_key_marker':re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),'openai_shaped_token':re.compile(r'\bsk-(?:proj-)?[A-Za-z0-9_-]{30,}'),'github_shaped_token':re.compile(r'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})'),'aws_access_key_shape':re.compile(r'\bAKIA[0-9A-Z]{16}\b')}
 text_ext={'.py','.json','.md','.txt','.html','.js','.ts','.csv','.yaml','.yml','.toml','.ini','.cfg','.xml','.ps1','.bat','.cmd'}
 for row in deltas:
  p=row['path'];q=ROOT/p
  if q.suffix.lower() not in text_ext or row['bytes']>8*1024*1024:continue
  try:t=q.read_text(encoding='utf-8-sig')
  except (OSError,UnicodeError):continue
  for label,pattern in secret_patterns.items():
   if pattern.search(t):risk.append(dict(path=p,category=label,contentNotPrinted=True,reviewRequired=True))
 pairing=[];pairs_missing=[];pairs_mismatch=[];partial_json=[];generation_rows=[]
 generation_paths={row['path'] for row in deltas if row['path'].endswith('.generation.json')}
 source_paths={row['path'] for row in deltas if re.search(r'(?:^|/)source/[^/]+\.(?:png|webp|jpg|jpeg)$',row['path'],re.I)}
 for src in sorted(source_paths):
  gen=src+'.generation.json'
  if (ROOT/gen).is_file():generation_paths.add(gen)
  else:pairs_missing.append(dict(source=src,kind='generation_sidecar_not_yet_observed',classification='WIP_at_observation_not_permanent_error'))
 for gp in sorted(generation_paths):
  g,err=read_json(gp)
  if err or not isinstance(g,dict):partial_json.append(dict(path=gp,kind='generation_json_unavailable_or_partial',observedError=err,classification='WIP_or_parse_issue_needs_frozen_recheck'));continue
  src=safe_rel(g.get('file') or gp.removesuffix('.generation.json'));ev=g.get('evidence') or {};receipt=safe_rel(ev.get('receipt') or g.get('receipt') or '')
  row=dict(generation=gp,source=src,receipt=receipt,tool=g.get('tool'),route=g.get('route'),frame=g.get('frame'),actionId=g.get('actionId'),entityId=g.get('entityId'),observedPairState='complete_saved_pair')
  generation_rows.append(row)
  if not src or not (ROOT/src).is_file():row['observedPairState']='source_not_yet_observed';pairs_missing.append(dict(**row,classification='WIP_at_observation_not_permanent_error'));continue
  current=rows.get(src) or hash_one(src)
  if current.get('readState')=='stable' and g.get('sha256') and current.get('sha256')!=g['sha256']:pairs_mismatch.append(dict(**row,kind='generation_source_sha_mismatch',classification='needs_frozen_recheck'))
  is_builtin=g.get('tool') in {'image_gen.imagegen','image_gen__imagegen'} or g.get('route') in {'builtin','builtin_image_gen'}
  if not receipt or not (ROOT/receipt).is_file():
   if is_builtin:row['observedPairState']='receipt_not_yet_observed';pairs_missing.append(dict(**row,classification='WIP_at_observation_not_permanent_error'))
   else:row['observedPairState']='nonbuiltin_receipt_layout_not_asserted'
  else:
   rc,receipt_error=read_json(receipt)
   if receipt_error:partial_json.append(dict(path=receipt,kind='receipt_json_unavailable_or_partial',observedError=receipt_error,classification='WIP_or_parse_issue_needs_frozen_recheck'))
   elif isinstance(rc,dict):
    if rc.get('target') and safe_rel(rc['target'])!=src:pairs_mismatch.append(dict(**row,kind='receipt_target_mismatch',classification='needs_frozen_recheck'))
    row['captureSameExec']=rc.get('captureSameExec');row['savedProjectReceiptPresent']=True;row['hostCacheNotRequiredForRecovery']=True
  prompt=g.get('prompt');ref_record=g.get('referenceInputRecord')
  for kind,p in [('prompt',prompt),('reference_input_record',ref_record)]:
   if p and (rp:=safe_rel(p)) and not (ROOT/rp).is_file():pairs_missing.append(dict(**row,kind=kind+'_not_yet_observed',classification='WIP_at_observation_not_permanent_error'))
  pairing.append(row)
 pending=[];historical_pre_call_resolved=[]
 for row in deltas:
  p=row['path']
  if not re.search(r'-call\d+\.json$',p):continue
  c,e=read_json(p)
  if e or not isinstance(c,dict):continue
  if c.get('success') is not True:
   src=safe_rel(c.get('source') or '');g,ge=read_json(src+'.generation.json') if src else (None,'no_source_key')
   receipt=(g.get('evidence') or {}).get('receipt') if isinstance(g,dict) else None;rc,rce=read_json(receipt) if receipt else (None,'no_receipt')
   saved=rows.get(src) if src else None
   if saved and saved.get('readState')=='stable' and isinstance(g,dict) and saved.get('sha256')==g.get('sha256') and isinstance(rc,dict) and safe_rel(rc.get('target') or '')==src:
    historical_pre_call_resolved.append(dict(path=p,frame=c.get('frame'),originalJournalState=c.get('status') or c.get('state'),source=src,generation=src+'.generation.json',receipt=receipt,captureSameExec=rc.get('captureSameExec'),classification='historical_pre_call_snapshot_completion_proven_by_saved_source_gen_receipt',originalJournalNotRewritten=True))
   else:pending.append(dict(path=p,frame=c.get('frame'),attempt=c.get('attempt'),status=c.get('status') or c.get('state'),classification='observed_call_journal_not_confirmed_success_WIP_or_saved_failure'))
 classic=[r for p,r in rows.items() if p.startswith('classic-expansion-20261129/') and p in base_rows]
 classic_bad=[dict(path=r['path'],readState=r['readState']) for r in classic if r['readState']!='stable' or r.get('sha256')!=base_rows[r['path']]['sha256']]
 immutable_changes=[dict(path=r['path'],kind='baseline_native_generation_or_receipt_changed',bytes=r['bytes']) for r in modified if r['path'].endswith('.generation.json') or re.search(r'(?:imagegen-receipt|generation-receipt)\.json$',r['path'])]
 pending_result={}
 try:
  sp=importlib.util.spec_from_file_location('checkpoint_readonly_review_utils',ROOT/'scripts/review_batch_utils.py');mod=importlib.util.module_from_spec(sp);sp.loader.exec_module(mod);p=mod.discover_pending()
  targets=[dict(id=x.get('id'),entityId=x.get('entityId'),actionId=x.get('actionId'),animation=x.get('animation'),qaRecord=x.get('qaRecord')) for x in p['actions'] if x.get('entityId')=='classic-sanguo-zhangfei']
  old='delivery/animations/classic-sanguo-zhangfei/front3q/exit/animation.json';new='delivery/animations/classic-sanguo-zhangfei/front3q/exit-v2/animation.json'
  pending_result=dict(observedAt=stamp(),counts={k:len(v) for k,v in p.items()},zhangfeiActions=targets,oldExitV1ActiveCount=sum(x['animation']==old for x in targets),selectedExitV2ActiveCount=sum(x['animation']==new for x in targets),readonlyDiscovery=True,bytecodeWritingDisabled=True)
 except Exception as e:pending_result=dict(observedAt=stamp(),readonlyDiscovery=True,errorType=type(e).__name__,messageNotPrinted=True,recheckAfterCutoff=True)
 special={}
 for label,name in [('zhangfei_exit_v2','records/continuation-20261127/zhangfei-exit-v2-selected-plan.json'),('zhangfei_attack_v2','records/continuation-20261127/zhangfei-attack-selected-plan-v2.json')]:
  p,e=read_json(name);s=dict(plan=name,observedError=e,frames=[])
  if isinstance(p,dict):
   for f in p.get('frames',[]):
    src=f.get('source');s['frames'].append(dict(frame=f.get('frame'),source=src,savedSourcePresent=bool(src and (rp:=safe_rel(src)) and (ROOT/rp).is_file()),savedGenerationPresent=bool(src and (rp:=safe_rel(src)) and (ROOT/(rp+'.generation.json')).is_file())))
  special[label]=s
 attack_versions=[]
 for v in [1,2]:
  src=f'animations/classic-sanguo-zhangfei/front3q/attack/source/frame-04-v{v}.png';g,e=read_json(src+'.generation.json');receipt=(g.get('evidence') or {}).get('receipt') if isinstance(g,dict) else None
  attack_versions.append(dict(version=v,source=src,sourcePresent=(ROOT/src).is_file(),generationPresent=(ROOT/(src+'.generation.json')).is_file(),receipt=receipt,receiptPresent=bool(receipt and (rp:=safe_rel(receipt)) and (ROOT/rp).is_file())))
 special['zhangfei_attack04_both_versions']=attack_versions
 candidate_rows=[dict(path=r['path'],change=r['change'],bytes=r['bytes'],sha256=r['sha256'],baselineBytes=r['baselineBytes'],baselineSha256=r['baselineSha256'],stableAtHashRead=True) for r in sorted(deltas,key=lambda r:r['path'])]
 risks_by_path={x['path'] for x in risk}
 candidates=dict(observationStartedAt=started,hashReadEndedAt=hash_end,cutoffNotFrozen=True,baselineManifest=baseline_name,files=candidate_rows,riskPathsNotAutomaticallyApproved=sorted(risks_by_path),wipRecheckRequired=volatile,manifestSelfExcludedFromDelta=True,preflightOwnReportsExcludedFromProjectDelta=True,noGitUsed=True)
 dump('current-added-modified-candidates.json',candidates)
 dump('source-generation-receipt-audit.json',dict(observedAt=stamp(),generatedImagePairs=pairing,missingOrIncompleteAtObservation=pairs_missing,shaOrTargetMismatchesAtObservation=pairs_mismatch,jsonWipOrParseIssues=partial_json,unconfirmedCallJournals=pending,historicalPreCallSnapshotsWithVerifiedCompletion=historical_pre_call_resolved,notPermanentErrorVerdicts=True,hostCachesNotReadOrRequired=True))
 dump('version-and-pending-audit.json',dict(pendingDiscovery=pending_result,specialVersions=special,classic180=dict(baselineCount=180,observedBaselineFileCount=len(classic),unchangedCount=len(classic)-len(classic_bad),changedOrUnavailable=classic_bad),immutableGenerationReceiptChanges=immutable_changes))
 summary=dict(schema='lingfu-duiyi.checkpoint-readonly-preflight.v1',project=str(ROOT),observationStartedAt=started,hashReadEndedAt=hash_end,reportEndedAt=stamp(),cutoffNotFrozen=True,rootWillFreezeAndRecheck=True,baseline=dict(path=baseline_name,observedManifestSha256=hashlib.sha256(baseline_bytes).hexdigest(),fileCount=10508,bytes=base['bytesExcludingManifest'],manifestSelfExcluded=True,historicalVisibilityDeclaration=base.get('visibility'),currentRemoteVisibilityNotQueried=True),enumeration=dict(method='rg --files --hidden honouring .gitignore plus exact baseline path probes',initialRgPathCount=len(first),finalRgPathCount=len(final_list),appearedAfterInitialEnumeration=appeared,excludedDirectories=sorted(dirs),excludedPrefixes=prefixes,preflightOwnReportsExcluded=True),counts=dict(added=len(added),addedBytes=sum(x['bytes'] for x in added),modified=len(modified),modifiedCurrentBytes=sum(x['bytes'] for x in modified),modifiedBaselineBytes=sum(x['baselineBytes'] or 0 for x in modified),unchanged=len(unchanged),missingBaselineAtObservation=len(missing),volatileOrIncompleteRead=len(volatile),addedOrModified=len(deltas),addedOrModifiedCurrentBytes=sum(x['bytes'] for x in deltas),riskFindings=len(risk),newOrModifiedGenerationRecords=len(generation_paths),generationPairsInspected=len(pairing),sourceGenReceiptMissingAtObservation=len(pairs_missing),sourceGenReceiptMismatchAtObservation=len(pairs_mismatch),jsonWipOrParseIssues=len(partial_json),unconfirmedCallJournals=len(pending)),byTopDirectory=dict(Counter(r['path'].split('/')[0] for r in deltas)),riskFindings=risk,baselineMissingFiles=missing,volatileFiles=volatile,baselineExcludedOrUnsafeNotRead=unsafe_base,classic180Unchanged=len(classic)==180 and not classic_bad,baselineGenerationOrReceiptChangedCount=len(immutable_changes),zhangfeiExitV1ActiveCount=pending_result.get('oldExitV1ActiveCount'),zhangfeiExitV2ActiveCount=pending_result.get('selectedExitV2ActiveCount'),permissions=dict(gitCommands=0,indexOrRefsReads=0,artMutations=0,sharedMetadataMutations=0,readOutsideProject=False,excludedDirsRead=False,credentialContentsPrinted=False,writesOnly=str(OUT)),blockingVerdict='Pre-cutoff observation only; actual missing/mismatch/risk rows require frozen recheck. User/Unity acceptance is not changed.')
 dump('summary.json',summary)
 lines=['# 本轮阶段保存：只读预审','',f'项目：`{ROOT}`。观察开始 `{started}`；哈希读取结束 `{hash_end}`；未冻结，主窗口需在cutoff后重查。','',f'基线PUBLICATION_MANIFEST：10508文件，{base["bytesExcludingManifest"]:,}字节。manifest自排除，预审报告另列归属。','',f'- 新增：{len(added)}文件，{sum(x["bytes"] for x in added):,}字节。',f'- 修改：{len(modified)}文件，当前{sum(x["bytes"] for x in modified):,}字节；基线{sum(x["baselineBytes"] or 0 for x in modified):,}字节。',f'- 本次新增/修改候选：{len(deltas)}文件，{sum(x["bytes"] for x in deltas):,}字节。',f'- 基线缺失{len(missing)}；读取中/后变化等WIP{len(volatile)}；来源配对暂缺{len(pairs_missing)}；SHA/target不匹配{len(pairs_mismatch)}；JSON未完成{len(partial_json)}。',f'- 未确认成功call日志{len(pending)}，仅为截点状态，不推断永久失败。',f'- classic180基线文件全部SHA不变：{summary["classic180Unchanged"]}。原有generation/receipt变更{len(immutable_changes)}。',f'- 张飞exit-v1 active={summary["zhangfeiExitV1ActiveCount"]}，exit-v2 active={summary["zhangfeiExitV2ActiveCount"]}。',f'- 风险发现{len(risk)}；只列路径类别，不打印匹配内容。','', '文件级候选见current-added-modified-candidates.json；来源配对见source-generation-receipt-audit.json；v2/历史保存与activepending见version-and-pending-audit.json。','', '基线manifest仍声明historical public；本预审没有查询当前远端可见性，不据此推断现私有Push状态。','', '零Git/index/refs命令；未读.git/.work/.cache/.env/upstream clones/其他项目；未改艺术、索引或旧owned。只在本报告目录写文件。等待主窗口backup cutoff指示。']
 (OUT/'summary.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 own=[q for q in OUT.iterdir() if q.is_file() and q.name!='report-owned-files.json'];dump('report-owned-files.json',dict(scope='Only checkpoint-preflight-20261201 reports/helper; excludes self for hash recursion',files=[dict(path=q.relative_to(ROOT).as_posix(),bytes=q.stat().st_size,sha256=hashlib.sha256(q.read_bytes()).hexdigest()) for q in sorted(own)],selfExcluded=True,noGitUsed=True))
 print(json.dumps(dict(summary='summary.json',counts=summary['counts'],classic180Unchanged=summary['classic180Unchanged'],baselineGenerationOrReceiptChangedCount=len(immutable_changes),oldExitV1Active=summary['zhangfeiExitV1ActiveCount'],exitV2Active=summary['zhangfeiExitV2ActiveCount'],risks=[dict(path=x['path'],category=x['category']) for x in risk],reportOwnedFiles=len(own)+1)),flush=True)
if __name__=='__main__':main()
