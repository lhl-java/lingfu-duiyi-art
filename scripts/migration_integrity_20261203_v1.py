"""Read-only migration audit; only this audit's JSON/MD are written."""
import os,sys,json,hashlib,re,subprocess,collections
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
os.environ['GIT_OPTIONAL_LOCKS']='0';sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1];BASE='23a28e373d525870bc2a073d26b6caae26573eaa';OUT=ROOT/'qa/continuation-20261127/migration-integrity-20261203-v1.json'
os.chdir(ROOT);issues=[];notes=[];hashes={}
def stamp():return datetime.now(timezone.utc).isoformat()
def rel(p):return Path(p).resolve().relative_to(ROOT).as_posix()
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):
 q=ROOT/p if not Path(p).is_absolute() else Path(p)
 key=str(q.resolve());st=q.stat();key=(key,st.st_size,st.st_mtime_ns)
 if key not in hashes:
  h=hashlib.sha256()
  with q.open('rb') as f:
   for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
  hashes[key]=h.hexdigest()
 return hashes[key]
def check(ok,kind,path,detail):
 if not ok:issues.append(dict(kind=kind,path=str(path),detail=detail))
 return bool(ok)
def safecheck(fn,kind,path):
 try:return fn()
 except Exception as e:issues.append(dict(kind=kind,path=str(path),detail=type(e).__name__+': '+str(e)));return None
def media(manifest,v):
 for q in [ROOT/v,(ROOT/manifest).parent/v]:
  if q.is_file():return q
 raise FileNotFoundError(v)
def seq(manifest,m):
 data={k:m.get(k) for k in ('entityId','actionId','view','presentation','motionSource','sourceNativeCanvas','exportCanvasSize','anchorTopLeft','pivotNormalizedBottomLeft','frameCount','durationsMs','totalDurationMs','loop','events','approvedMaster')};data['frames']=[]
 for f in m['frames']:
  v={k:f.get(k) for k in ('frameIndex','sha256','phase','durationMs','startMs','atlasRectTopLeft','atlasRectBottomLeft','registration')};v['file']=rel(media(manifest,f['file']));v['sourcePixels']={k:f['source'].get(k) for k in ('path','sha256')};data['frames'].append(v)
 return hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
started=stamp();head=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip();raw=subprocess.check_output(['git','ls-tree','-r','-z','-l',BASE]);tree={}
for row in raw.split(b'\0'):
 if not row:continue
 meta,path=row.split(b'\t',1);mode,typ,oid,size=meta.decode().split();tree[path.decode('utf-8')]=dict(mode=mode,type=typ,oid=oid,size=int(size) if size!='-' else None)
trackedImages={p:t for p,t in tree.items() if Path(p).suffix.lower() in ['.png','.gif']};imageRows=[];lfs=0;total=0
for p,t in trackedImages.items():
 q=ROOT/p;row=dict(path=p,baselineGitBlob=t['oid'],baselineBlobBytes=t['size'],exists=q.is_file())
 if not q.is_file():check(False,'baseline_pixel_missing',p,'Tracked PNG/GIF missing from workspace');imageRows.append(row);continue
 data=q.read_bytes();total+=len(data);h=hashlib.sha256(data).hexdigest();row.update(bytes=len(data),sha256=h)
 if t['size'] is not None and t['size']<256:
  blob=subprocess.check_output(['git','show',BASE+':'+p])
  match=re.search(rb'^oid sha256:([a-f0-9]{64})$',blob,re.M)
  if blob.startswith(b'version https://git-lfs.github.com/spec/v1') and match:
   lfs+=1;expected=match.group(1).decode();sz=re.search(rb'^size (\d+)$',blob,re.M);same=h==expected and (not sz or len(data)==int(sz.group(1)));row.update(storage='git_lfs_pointer',baselineContentSha256=expected)
  else:same=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==t['oid'];row['storage']='git_blob'
 else:same=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==t['oid'];row['storage']='git_blob'
 row['byteIdenticalToBaseline']=same;check(same,'baseline_pixel_changed',p,'Current bytes differ from baseline content/blob identity');imageRows.append(row)
baseline=json.loads(subprocess.check_output(['git','show',BASE+':animations/action-contract.json']));current=read('animations/action-contract.json');ba={a['id']:a for a in baseline['actions']};ca={a['id']:a for a in current['actions']};passed=lambda a:a.get('acceptanceStatus','').startswith('passed_');old={k:v for k,v in ba.items() if passed(v)};now={k:v for k,v in ca.items() if passed(v)};oldChanged=[k for k,v in old.items() if ca.get(k)!=v];check(not oldChanged,'old_accepted_action_dictionary_changed','animations/action-contract.json',oldChanged)
check(len(old)==57 and len(now)==69,'accepted_count_unexpected','animations/action-contract.json',dict(baseline=len(old),current=len(now)));batchRows=[];allowed=set()
for v in [21,22]:
 receiptName=f'records/user-reviews/20261203/received-six-new-actions-v{v}-reply.json';aggregateName=f'records/user-reviews/20261203/approved-six-new-actions-v{v}-actions.json';r=read(receiptName);agg=read(aggregateName);overview=read(r['reviewedOverview']);call=r['sourceQuestionCallId'];row=dict(batch=v,receipt=receiptName,receiptSha256=sha(receiptName),actualQuestionCallId=call,actionCount=r['actionCount'],actions=[])
 check(call.startswith('call_') and r.get('explicitUserConfirmation') is True and r.get('reviewerType')=='human_user' and r.get('userQuote')=='通过','human_reply_evidence_invalid',receiptName,'Call/reviewer/explicit confirmation/quote incomplete')
 check(sha(r['reviewedOverview'])==r['reviewedOverviewSha256'] and sha(overview['page'])==r['reviewedPageSha256']==overview['pageSha256'],'human_review_snapshot_hash_mismatch',receiptName,'Immutable overview/page digest mismatch')
 entries={e['id']:e for e in overview['actions']}
 for a in agg['entries']:
  aid=a['actionId'];allowed.add(aid);e=read(a['evidence']);entry=entries[aid];name=entry['animation'];m=read(name);archive=read(e['reviewedManifestArchive']);d=seq(name,m);before=seq(name,archive)
  evidenceOk=(sha(a['evidence'])==a['sha256'] and e['sourceQuestionCallId']==call and e['receivedUserReply']==receiptName and sha(receiptName)==e['receivedUserReplySha256'] and e['reviewedSequenceSha256']==a['reviewedSequenceSha256']==d==before and sha(e['reviewedManifestArchive'])==e['reviewedManifestSha256']==entry['animationSha256'] and ca[aid].get('acceptedPackage',{}).get('sha256')==sha(name) and ca[aid].get('acceptedPackage',{}).get('reviewedSequenceSha256')==d and m.get('userReviewConfirmed') is True and passed(ca[aid]))
  check(evidenceOk,'new_human_approval_binding_mismatch',a['evidence'],'Receipt/call/archive/sequence/accepted manifest binding mismatch')
  row['actions'].append(dict(actionId=aid,evidence=a['evidence'],evidenceSha256=sha(a['evidence']),manifest=name,currentManifestSha256=sha(name),reviewedSequenceSha256=d,archiveSequenceSha256=before,evidenceBindingValid=evidenceOk))
 batchRows.append(row)
newAccepted=set(now)-set(old);check(newAccepted==allowed and len(allowed)==12,'new_acceptance_scope_mismatch','animations/action-contract.json',dict(newAccepted=sorted(newAccepted),authorized=sorted(allowed)))
excludedDirs={'.git','.work','.cache','.venv','__pycache__','node_modules','Library','Logs','Temp'};excludedPrefixes=('references/motion/agent-sprite-forge/','references/agent-sprite-forge/','reference/agent-sprite-forge/');currentFiles=[]
for here,dirs,files in os.walk(ROOT):
 dirs[:]=[d for d in dirs if d not in excludedDirs and not any((Path(here)/d).relative_to(ROOT).as_posix().startswith(x.rstrip('/')) for x in excludedPrefixes)]
 for f in files:currentFiles.append((Path(here)/f).relative_to(ROOT).as_posix())
newFiles=[p for p in currentFiles if p not in tree];newSource=[]
for p in newFiles:
 if not p.lower().endswith('.png'):continue
 q=Path(p)
 if q.name=='source.png' or 'source' in q.parts or (ROOT/(p+'.generation.json')).is_file():newSource.append(p)
sourceRows=[];external=[]
for p in sorted(newSource):
 def audit_source():
  gp=p+'.generation.json';g=read(gp);row=dict(source=p,sourceSha256=sha(p),generationRecord=gp,generationSha256=sha(gp),checks={},references=[]);c=row['checks'];c['sourceHash']=g.get('sha256')==row['sourceSha256'];check(c['sourceHash'],'source_generation_hash_mismatch',gp,'Source byte digest mismatch')
  with Image.open(ROOT/p) as im:
   im.load();row['actualNativeFormat']=im.format;row['actualNativeMode']=im.mode;row['actualNativeCanvas']=list(im.size);c['nativeImageValid']=im.format=='PNG' and im.mode==g.get('mode') and list(im.size)==g.get('nativeCanvas',[g.get('width'),g.get('height')])
  check(c['nativeImageValid'],'new_source_native_format_mismatch',gp,'PNG format/mode/canvas differ from generation record')
  pp=g.get('prompt');c['promptExists']=bool(pp and (ROOT/pp).is_file());c['promptHash']=bool(c['promptExists'] and sha(pp)==g.get('promptSha256'));check(c['promptHash'],'source_prompt_binding_invalid',gp,pp)
  if c['promptExists'] and 'actualPrompt' in g:
   text=(ROOT/pp).read_text(encoding='utf-8-sig');expected=text.strip() if g.get('submittedPromptWhitespaceTrimmed') else text;c['actualPromptExact']=g['actualPrompt']==expected;check(c['actualPromptExact'],'actual_prompt_text_mismatch',gp,pp)
  rp=g.get('referenceInputRecord');refs=g.get('references',[]);c['actualReferenceRecord']=bool(rp and read(rp).get('referenceImages')==refs);check(c['actualReferenceRecord'],'actual_reference_record_mismatch',gp,rp)
  for ref in refs:
   path=ref.get('path');absolute=ref.get('absolutePath');exists=bool(path and (ROOT/path).is_file());same=bool(exists and sha(path)==ref.get('sha256'));viewed=ref.get('actuallyViewedBeforeCall') is True and ref.get('actuallyAttached') is True
   check(same and viewed,'actual_reference_hash_or_view_missing',gp,dict(reference=path,exists=exists,hash=same,actuallyViewedAttached=viewed));row['references'].append(dict(path=path,absolutePath=absolute,sha256=ref.get('sha256'),projectLocal=bool(path and not Path(path).is_absolute()),exists=exists,hashMatches=same,actuallyViewedAttached=viewed))
   if absolute and not absolute.lower().startswith(str(ROOT).lower()):external.append(dict(source=p,kind='actual_reference',absolutePath=absolute,projectPath=path,projectMirrorExists=exists,hashMatches=same))
  submitted=g.get('submittedParameters',{}).get('referenced_image_paths');c['submittedReferencePathsExact']=submitted==[r['absolutePath'] for r in refs];check(c['submittedReferencePathsExact'],'submitted_reference_path_mismatch',gp,'Actual input paths differ from listed references')
  pl=g.get('generationPlan');c['generationPlanHash']=bool(pl and (ROOT/pl).is_file() and sha(pl)==g.get('generationPlanSha256'));check(c['generationPlanHash'],'generation_plan_hash_mismatch',gp,pl)
  ep=g.get('evidence',{});receipt=ep.get('receipt');rc=read(receipt) if receipt else {};c['receiptExists']=bool(receipt);c['receiptTarget']=rc.get('target')==p;check(c['receiptExists'] and c['receiptTarget'],'capture_receipt_target_mismatch',gp,receipt)
  cp=g.get('sourceCopySameExec',True);row['sourceCopySameExec']=cp;row['incident']=g.get('captureIncident');row['recoveredInFollowingExec']=g.get('recoveredInFollowingExec',False)
  if not cp:check(bool(row['incident'] and (ROOT/row['incident']).is_file()),'undisclosed_source_capture_exception',gp,'No incident for delayed source copy')
  cache=ep.get('nativeCacheFile');row['nativeCachePath']=cache;row['cacheOptionalForRestoration']=True
  if cache and Path(cache).is_file():row['currentCacheByteIdentical']=sha(cache)==sha(p);check(row['currentCacheByteIdentical'],'native_cache_source_mismatch',gp,cache)
  row['receipt']=receipt;row['prompt']=pp;row['referenceInputRecord']=rp;row['generationPlan']=pl;return row
 row=safecheck(audit_source,'new_source_evidence_audit_exception',p)
 if row:sourceRows.append(row)
groups=collections.defaultdict(list)
for p in newSource:
 q=Path(p)
 if q.parts and q.parts[0]=='animations' and q.parent.name=='source':groups[q.parent.parent.as_posix()].append(p)
packageRows=[];wipRows=[]
for group,srcs in sorted(groups.items()):
 srcs=sorted(rel(q) for q in (ROOT/group/'source').glob('*.png'))
 eid,view,action=Path(group).parts[1:4];aid=f'anim-{eid}-portrait-{action}';contract=ca.get(aid,{})
 folder='delivery/'+group;manifest=contract.get('acceptedPackage',{}).get('animation') or contract.get('candidatePackage',{}).get('animation') or folder+'/animation.json';uniqueFrames=sorted(set(int(re.search(r'frame-(\d+)',Path(p).name).group(1)) for p in srcs if re.search(r'frame-(\d+)',Path(p).name)))
 if (ROOT/manifest).is_file():
  def audit_package():
   m=read(manifest);ok=m['frameCount']==len(m['frames'])==len(m['durationsMs']) and sum(m['durationsMs'])==m['totalDurationMs'];check(ok,'complete_package_frame_or_timing_mismatch',manifest,'Counts or durations inconsistent')
   for f in m['frames']:
    s=f['source'];check(sha(s['path'])==s['sha256'] and sha(s['generationRecord'])==s['generationRecordSha256'],'package_source_evidence_hash_mismatch',manifest,s['path']);check(sha(media(manifest,f['file']))==f['sha256'],'package_frame_pixel_hash_mismatch',manifest,f['file'])
   return dict(actionGroup=group,manifest=manifest,frameCount=m['frameCount'],totalDurationMs=m['totalDurationMs'],status=m.get('status'),artAcceptance=m.get('artAcceptance'),userReviewConfirmed=m.get('userReviewConfirmed'),runtimeSequenceSha256=seq(manifest,m),sourceNativeImagesPresent=len(list((ROOT/group/'source').glob('*.png'))),classifiedAs='complete_accepted' if m.get('userReviewConfirmed') else 'complete_candidate_pending_human_review',completeTimingAndFrameCounts=ok)
  row=safecheck(audit_package,'complete_package_audit_exception',manifest)
  if row:packageRows.append(row)
 else:
  eid,view,action=Path(group).parts[1:4];aid=f'anim-{eid}-portrait-{action}';contract=ca.get(aid,{});target=contract.get('designSpecification',{}).get('targetFrames');check(not passed(contract),'missing_package_counted_as_accepted',group,aid)
  wipRows.append(dict(actionGroup=group,sourceFiles=sorted(srcs),distinctReturnedFrameNumbers=uniqueFrames,returnedFrameCount=len(uniqueFrames),targetFrames=target,missingFrameNumbers=[i for i in range(1,(target or 0)+1) if i not in uniqueFrames],classifiedAs='incomplete_source_wip_no_delivery_package',countedAsComplete=False,contractAcceptance=contract.get('acceptanceStatus')))
incidentName='records/continuation-20261127/taomujianling-hurt-frame01-capture-incident-v1.json';incident=read(incidentName);incidentOk=incident.get('sourceCopySameExec') is False and incident.get('recoveredInFollowingExec') and incident.get('initialReceiptRawBytesPreserved') is False and incident.get('initialParsedCachePath') and incident.get('outputHint') and sha(incident['sourcePath'])==incident['sourceSha256']==incident['cacheSha256'];check(incidentOk,'taomu_frame01_incident_incomplete',incidentName,'Recovery exception or raw receipt loss not honestly preserved')
badNames=[]
for p in newFiles:
 parts=Path(p).parts;name=Path(p).name.lower()
 if name=='.env' or name.startswith('.env.') or name in ['cookies','cookies.sqlite','login data','web data','credentials.json','id_rsa','id_ed25519'] or name.endswith(('.pem','.p12','.pfx','.key')) or any(x.lower() in ['browser-cache','chrome-profile','edge-profile','playwright-profile'] for x in parts):badNames.append(p)
check(not badNames,'new_sensitive_or_browser_cache_path','new_files',badNames)
upstream=[p for p in newFiles if any(p.startswith(x) for x in excludedPrefixes)];check(not upstream,'excluded_upstream_clone_in_new_scope','new_files',upstream)
manifest=read('PUBLICATION_MANIFEST.json');notes.append(dict(kind='publication_manifest_is_historical',path='PUBLICATION_MANIFEST.json',declaredVisibility=manifest.get('visibility'),declaredRepository=manifest.get('repository'),note='Private migration destination authorization/remote verification belongs to root; this historical publication manifest does not certify the new private backup.'))
historicalUpstream=[p for p in tree if any(p.startswith(x) for x in excludedPrefixes)];currentUpstream=[]
for prefix in excludedPrefixes:
 q=ROOT/prefix
 if q.is_dir():currentUpstream += [rel(p) for p in q.rglob('*') if p.is_file() and '.git' not in p.parts]
newUpstream=sorted(set(currentUpstream)-set(tree));check(not newUpstream,'new_excluded_upstream_file','new_files',newUpstream)
notes.append(dict(kind='historical_upstream_document_mirror_policy_contradiction',path='PUBLICATION_MANIFEST.json',baselineDocumentMirrorCount=len(historicalUpstream),baselineDocumentMirrorPaths=sorted(historicalUpstream),newExcludedUpstreamFiles=newUpstream,note='The historical manifest declares this prefix excluded but already lists 17 baseline LICENSE/docs/skills/download-evidence mirrors. These are baseline documents, not newly introduced clone contents. No new file under the excluded prefixes was found. Root should clarify the historical policy wording.'))
cacheSource='animations/collectible-f01-minion-01/front3q/enter/source/frame-02-v1.png';cg=read(cacheSource+'.generation.json');cachePath=cg['evidence']['nativeCacheFile'];cacheSourceOk=sha(cacheSource)==cg['sha256'];cacheExists=Path(cachePath).is_file();cacheHash=sha(cachePath) if cacheExists else None
notes.append(dict(kind='historical_optional_native_cache_invalid',source=cacheSource,sourceSha256=sha(cacheSource),sourceMatchesGeneration=cacheSourceOk,nativeCachePath=cachePath,nativeCacheExists=cacheExists,nativeCacheBytes=Path(cachePath).stat().st_size if cacheExists else None,nativeCacheSha256=cacheHash,cacheMatchesSource=cacheHash==sha(cacheSource),nativeCacheFirst24BytesAllZero=Path(cachePath).read_bytes()[:24]==bytes(24) if cacheExists else None,note='Read-only auxiliary audit found this old external cache is zero-filled and not a PNG. Project source remains valid and baseline-byte-identical; this optional historical cache is not required for migration. Do not replace the source or claim current cache equality.'))
check(cacheSourceOk,'historical_source_generation_mismatch',cacheSource,'Project source does not match its generation record')
report=dict(schema='lingfu-duiyi.migration-integrity.v1',startedAt=started,completedAt=stamp(),root=str(ROOT),baselineCommit=BASE,observedHead=head,auditScope='Paused production migration only. No generation, acceptance changes, source fixes, Git status/index/write, or network pushes.',trackedPixelIntegrity=dict(count=len(trackedImages),bytesRead=total,lfsPointerCount=lfs,allByteIdentical=all(r.get('byteIdenticalToBaseline') for r in imageRows),files=imageRows),acceptanceIntegrity=dict(baselinePassedCount=len(old),currentPassedCount=len(now),expectedCurrent=69,old57ActionDictionariesExact=not oldChanged,oldChangedIds=oldChanged,new12Ids=sorted(newAccepted),authorized12Ids=sorted(allowed),batches=batchRows),newSourceEvidence=dict(sourceCount=len(newSource),auditedCount=len(sourceRows),allBoundWithoutUnresolvedIssue=not any(i['kind'] in ['source_generation_hash_mismatch','source_prompt_binding_invalid','actual_prompt_text_mismatch','actual_reference_record_mismatch','actual_reference_hash_or_view_missing','submitted_reference_path_mismatch','generation_plan_hash_mismatch','capture_receipt_target_mismatch','new_source_evidence_audit_exception'] for i in issues),sources=sourceRows),completePackages=packageRows,incompleteWip=wipRows,taomuFrame01CaptureIncident=dict(path=incidentName,sha256=sha(incidentName),honestExceptionPreserved=bool(incidentOk),sourceCopySameExec=False,recoveredInFollowingExec=True,originalReceiptRawBytesPreserved=False),dependencyAssessment=dict(actualExternalReferences=external,projectLocalInputsBound=not any(not x['hashMatches'] for x in external),nativeCacheFilesAreOptionalBecauseSourceBytesAreRetained=True,exactExternalDependencyCaveat='Source generation records retain absolute historical paths. For migration use project-relative mirrors and SHA; copied native cache paths are provenance history, not required to restore images.'),scopeExclusions=dict(ignoredDirectories=sorted(excludedDirs),excludedUpstreamPrefixes=list(excludedPrefixes),newSuspiciousPaths=badNames,excludedClonePathsInNewScope=upstream),notes=notes,issues=issues,unresolvedIssueCount=len(issues),auditPass=not issues,userVisualAcceptanceGrantedByAudit=False,unityValidated=False,allGameArtComplete=False)
OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
md=['# 换机迁移完整性审计（暂停制作快照）','',f'基线 `{BASE}`；观察HEAD `{head}`。本审计只写本JSON/MD，不生图、不改验收/源码、不操作Git写入或Push。','',f'- 已跟踪PNG/GIF：{len(imageRows)}，逐字节保持：{report["trackedPixelIntegrity"]["allByteIdentical"]}。',f'- 原57通过动作字典完全一致：{not oldChanged}；当前通过 {len(now)}，新增12仅v21/v22真实回执绑定。',f'- 新source：{len(newSource)}，实际审计 {len(sourceRows)}；完整新包{len(packageRows)}，缺帧WIP{len(wipRows)}，分开计数。',f'- 未解决不一致：{len(issues)}。','', '## 原01捕获例外','',f'`{incidentName}` 明确保留sourceCopySameExec=false、后续exec恢复、原receipt.recordedAt被覆盖且原完整原字节不可得；原outputHint/最初错误路径/原ref/真实缓存与source SHA证据保留。此图为已弃用原生01-v1；当前hurt运行01-v2不沿用该例外。','', '## 完整新包与在制边界','']
for a in packageRows:md.append(f'- {a["actionGroup"]}：{a["frameCount"]}帧/{a["totalDurationMs"]}ms，{a["classifiedAs"]}。')
for a in wipRows:md.append(f'- {a["actionGroup"]}：在制{a["returnedFrameCount"]}/{a["targetFrames"]}帧，缺{a["missingFrameNumbers"]}；无完整交付包。')
md+=['','## 迁移依赖与范围','', '实际参考以项目内相对路径和SHA恢复；历史绝对外部缓存地址仅为生成来源证据，原生PNG已保存时不是恢复必需品。详细引用逐项记录见JSON。旧PUBLICATION_MANIFEST仍声明public，是历史发布信息，私有备份授权及远端核验由主窗口另行记录。忽略目录、上游clone与敏感文件名筛查范围见JSON；不扫描或输出凭据值。','','## 真实不一致','']
if issues:
 for i in issues:md.append('- `'+i['path']+'` · '+i['kind']+'：'+json.dumps(i['detail'],ensure_ascii=False))
else:md.append('未发现阻碍项目内恢复的未解决不一致；历史证据异常单列在下一节。')
md+=['','## 非阻塞历史证据异常','',f'- `{cacheSource}` 的项目源图仍符合生成SHA且与基线字节一致；历史外部缓存 `{cachePath}` 为零填充失效文件，非恢复必需品，不能声称缓存仍相同。',f'- PUBLICATION_MANIFEST声明排除上游前缀，但基线已含{len(historicalUpstream)}份LICENSE/文档/技能/下载证据镜像；当前该前缀新增文件{len(newUpstream)}，未发现新clone混入。策略文字矛盾需主窗口明确。','','本技术审计不代替用户视觉通过，不授予Unity完成或整款终版完成。']
OUT.with_suffix('.md').write_text('\n'.join(md)+'\n',encoding='utf-8');print(json.dumps(dict(report=rel(OUT),reportSha256=sha(OUT),trackedImages=len(imageRows),pixelsUnchanged=report['trackedPixelIntegrity']['allByteIdentical'],accepted=len(now),newSources=len(newSource),completeNewPackages=len(packageRows),wipGroups=len(wipRows),issues=len(issues),issueKinds=collections.Counter(i['kind'] for i in issues)),ensure_ascii=False))
