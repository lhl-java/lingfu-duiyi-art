"""Archive untouched candidate metadata then mark the verified prop-count release blocker."""
import hashlib,json,shutil
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REC=ROOT/'records/continuation-20261127'
REV=REC/'prop-count-revisions/zhubajie-ten-vs-nine-v1'
assert not REV.exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.relative_to(ROOT).as_posix()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,o):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def stamp():return datetime.now(timezone.utc).isoformat()
audit=REC/'zhubajie-rake-tip-count-audit.json'
block=dict(id='verified_ten_tines_vs_required_nine',severity='release_blocker',requiredTines=9,verifiedApprovedMotherTines=10,allActionFramesNineTinesVerified=False,evidence=rel(audit),evidenceSha256=sha(audit),value='Root actually viewed the native1:1 annotated rake audit and confirmed TEN independent downward tips including both outer tips. Required classic prop is exactly NINE. This action was produced from that ten-tip mother and has no verified nine-tip correction. Exclude from current human approval batch; revise after the separate nine-tine mother candidate is reviewed. Original images/GIF/timing/source generation records remain untouched.')
before=[];protected=[];actions={}
for action in ['idle','hurt']:
 out=ROOT/f'delivery/animations/classic-xiyou-zhubajie/front3q/{action}'
 native=ROOT/f'animations/classic-xiyou-zhubajie/front3q/{action}/source'
 manifest=out/'animation.json';qa=ROOT/f'qa/continuation-20261127/zhubajie-{action}-candidate.json';review=REC/f'review-zhubajie-{action}-items.json'
 for p in [manifest,qa]:assert read(p)['userReviewConfirmed'] is False and read(p)['releaseReady'] is False
 for row in read(review)['actions']:assert row['userReviewConfirmed'] is False
 files=[p for folder in [out,native] for p in folder.rglob('*') if p.is_file() and p.suffix.lower() in ['.json','.md','.html','.txt']]
 files += [p for p in (ROOT/'qa/continuation-20261127').glob(f'zhubajie-{action}-*') if p.is_file() and p.suffix.lower() in ['.json','.md','.html','.txt']]
 files += [p for p in REC.glob(f'zhubajie-{action}-*') if p.is_file() and p.suffix.lower() in ['.json','.md','.html','.txt']]
 files += [review]
 for p in sorted(set(files)):
  dst=REV/'before'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst);assert sha(dst)==sha(p)
  before.append(dict(path=rel(p),sha256=sha(p),archivePath=rel(dst),archiveSha256=sha(dst),bytes=p.stat().st_size))
 for folder in [out,native,ROOT/'qa/continuation-20261127']:
  for p in folder.rglob('*') if folder!=ROOT/'qa/continuation-20261127' else folder.glob(f'zhubajie-{action}-*'):
   if p.is_file() and (p.suffix.lower() in ['.png','.gif'] or p.name in ['timing.json','events.json'] or p.name.endswith('.generation.json')):
    protected.append(dict(path=rel(p),sha256=sha(p),bytes=p.stat().st_size))
 actions[action]=dict(output=out,manifest=manifest,qa=qa,review=review)
write(REV/'before-index.json',dict(recordedAt=stamp(),scope='Complete before-copy of both actions own text metadata, including source generation records copied for recovery but never edited.',files=before,protectedImageTimingSourceGenerationHashes=protected))
changed=[]
for action,ps in actions.items():
 manifest=read(ps['manifest']);qa=read(ps['qa']);review=read(ps['review'])
 for obj in [manifest,qa]:
  assert not any(w['id']==block['id'] for w in obj['warnings'])
  obj['warnings'].append(dict(block));obj['releaseBlockerCount']=sum(w.get('severity')=='release_blocker' for w in obj['warnings']);obj['releaseReady']=False;obj['userReviewConfirmed']=False
  obj['reviewEligible']=False;obj['propRevisionStatus']='blocked_required_nine_tines';obj['propCountRevisionRecord']=rel(REV/'revision.json')
 write(ps['manifest'],manifest);manifestSha=sha(ps['manifest'])
 qa['animationSha256']=manifestSha;write(ps['qa'],qa)
 for row in review['actions']:
  row.update(manifestSha256=manifestSha,animationSha256=manifestSha,qaRecordSha256=sha(ps['qa']),releaseBlockerCount=qa['releaseBlockerCount'],releaseBlockers=[block['id']],reviewEligible=False,propRevisionStatus='blocked_required_nine_tines',releaseReady=False,userReviewConfirmed=False)
 review.update(newAcceptedActions=0,allGameArtComplete=False,reviewEligible=False,propCountRevisionRecord=rel(REV/'revision.json'));write(ps['review'],review)
 changed += [ps['manifest'],ps['qa'],ps['review']]
 for name in ['manual-observation','final-verification']:
  p=ROOT/f'qa/continuation-20261127/zhubajie-{action}-{name}.json';o=read(p)
  o['propCountReleaseBlocker']=dict(block);o['reviewEligible']=False;o['propRevisionStatus']='blocked_required_nine_tines';o['releaseReady']=False;o['userReviewConfirmed']=False
  if name=='manual-observation':o['warnings'].append(dict(block))
  o['currentAnimationSha256']=manifestSha;write(p,o);changed.append(p)
 p=ps['output']/'previews/index.html';doc=p.read_text(encoding='utf-8')
 banner='<aside style="padding:16px;border:3px solid #b84030;background:#f7dfcf"><strong>发布阻塞：现有金耙实查十齿，要求九齿。</strong> 本动作从十齿母图制作，九齿尚未纠正，已排除当前人工验收批次。保留原图与原速预览作返修证据，等待独立九齿母图候选复审。userReviewConfirmed=false；releaseReady=false。</aside>'
 assert doc.count('</h1>')==1;p.write_text(doc.replace('</h1>','</h1>'+banner,1),encoding='utf-8');changed.append(p)
 for suffix in ['reference-list.md','handoff.md']:
  p=REC/f'zhubajie-{action}-{suffix}';old=p.read_text(encoding='utf-8')
  note='# 当前发布阻塞：实查十齿，不符合九齿要求\n\n`verified_ten_tines_vs_required_nine` · release_blocker。原图、GIF、时序和源generation未改；本动作未获人审，现排除人工审核批次。旧元数据已完整逐字节归档于 `records/continuation-20261127/prop-count-revisions/zhubajie-ten-vs-nine-v1/before/`。下文保留生产时技术与参考历史；不代表当前发布结论。当前manifest/QA/review已绑定新SHA，0新增approval。\n\n---\n\n'
  p.write_text(note+old,encoding='utf-8');changed.append(p)
for f in protected:
 p=ROOT/f['path'];assert sha(p)==f['sha256'] and p.stat().st_size==f['bytes'],f['path']
after=[dict(path=rel(p),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(set(changed))]
for action,ps in actions.items():
 assert read(ps['qa'])['animationSha256']==sha(ps['manifest'])
 for row in read(ps['review'])['actions']:assert row['manifestSha256']==sha(ps['manifest']) and row['qaRecordSha256']==sha(ps['qa']) and row['userReviewConfirmed'] is False
write(REV/'revision.json',dict(entityId='classic-xiyou-zhubajie',recordedAt=stamp(),reason='Root independently confirmed ten independent physical rake tips; classic required count is nine. Never alter wording to excuse the prop error.',actions=['idle','hurt'],blocker=block,beforeIndex=rel(REV/'before-index.json'),beforeIndexSha256=sha(REV/'before-index.json'),changedMetadata=after,protectedImageTimingSourceGenerationHashes=protected,allProtectedHashesUnchanged=True,oldOwnedManifestsPreservedAsHistoricalSnapshots=True,zeroNewApprovals=True,userReviewConfirmed=False,noGlobalInventoryContractRegistrationPlanMutation=True,noGitOperation=True))
owned=REV/'owned-files.json';files=[p for p in REV.rglob('*') if p.is_file() and p!=owned]+list(set(changed))+[Path(__file__).resolve(),audit,ROOT/'qa/continuation-20261127/zhubajie-master-rake-tip-count-audit.png',ROOT/'qa/continuation-20261127/zhubajie-master-rake-tip-count-audit.png.processing.json']
write(owned,dict(scope='Only archived/current ZhuBaJie idle/hurt prop-count blocker metadata and exact audit evidence; historical owned snapshots unchanged.',fileCount=len(set(files)),files=[dict(path=rel(p),absolutePath=str(p),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(set(files))],selfExcludedBecause='SHA reported separately.',noImageOrGifOrTimingOrSourceGenerationModification=True,noGitOperation=True,zeroNewApprovals=True))
print(json.dumps(dict(revision=rel(REV/'revision.json'),revisionSha256=sha(REV/'revision.json'),owned=rel(owned),ownedSha256=sha(owned),protectedFilesVerified=len(protected),archivedMetadataFiles=len(before),changedMetadataFiles=len(after))))
