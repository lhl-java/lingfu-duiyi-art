"""Archive exact old enter v2 render/records before activating the sole v3 candidate."""
import hashlib,json,shutil
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'records/continuation-20261127';BASE=ROOT/'delivery/animations/classic-xiyou-sunwukong/front3q/enter';NEW=BASE/'runtime-v3';ARCH=REC/'sunwukong-enter-v2-history-snapshot';INDEX=REC/'sunwukong-enter-v2-history-index.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.resolve().relative_to(ROOT).as_posix()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert BASE.resolve().is_relative_to(ROOT) and NEW.resolve().is_relative_to(BASE) and ARCH.resolve().is_relative_to(REC)
assert not INDEX.exists() and (BASE/'animation.json').is_file() and (NEW/'animation.json').is_file()
old_art=[p for p in BASE.rglob('*') if p.is_file() and not p.resolve().is_relative_to(NEW)]
records=[REC/n for n in ['sunwukong-enter-runtime-plan-v2.json','sunwukong-enter-native-plan.json','sunwukong-enter-reference-list.json','sunwukong-enter-reference-list.md','sunwukong-enter-owned-files.json','sunwukong-enter-handoff.md','review-sunwukong-enter-items.json','review-sunwukong-enter-v3-items.json']]
records += [p for p in (ROOT/'qa/continuation-20261127').glob('sunwukong-enter-*') if p.is_file() and '-runtime-v3-' not in p.name]
plan=read(REC/'sunwukong-enter-runtime-plan-v2.json')
for f in plan['frames']:
 src=ROOT/f['source'];g=read(Path(str(src)+'.generation.json'))
 records += [src,Path(str(src)+'.generation.json'),ROOT/f['prompt'],ROOT/f['referenceInputRecord'],ROOT/g['evidence']['receipt']]
 records += list(REC.glob(f'sunwukong-enter-native-frame-{f["frame"]:02d}-call*.json'))
for f in plan.get('supersededSources',[]):records += [ROOT/f['path'],ROOT/f['generationRecord']]
files=sorted(set(old_art+records));assert all(p.is_file() and p.resolve().is_relative_to(ROOT) for p in files)
rows=[]
for p in files:
 r=rel(p);ar=r.replace('.processing.json','.processing-before.json').replace('.generation.json','.generation-before.json');q=ARCH/ar;q.parent.mkdir(parents=True,exist_ok=True);assert not q.exists();shutil.copy2(p,q);assert sha(p)==sha(q)
 rows.append(dict(originalPath=r,originalAbsolutePath=str(p),archivePath=rel(q),archiveAbsolutePath=str(q),sha256=sha(p),bytes=p.stat().st_size))
write(INDEX,dict(entityId='classic-xiyou-sunwukong',actionId='enter',historicalVersion='runtime-v2',status='historical_superseded_do_not_discover_as_pending',archivedAt=datetime.now(timezone.utc).isoformat(),allFilesCopiedByteIdentically=True,fileCount=len(rows),files=rows,metadataArchiveNaming='Historical .processing/.generation sidecars copied byte-identically as ordinary *-before.json names.',currentActiveManifest=rel(NEW/'animation.json'),rawHistoryUnmodified=True))
for p in old_art:
 assert p.resolve().is_relative_to(BASE) and not p.resolve().is_relative_to(NEW)
 assert any(r['originalPath']==rel(p) and sha(p)==r['sha256'] for r in rows)
 p.unlink()
current=read(REC/'review-sunwukong-enter-v3-items.json');current.update(activeCandidate=True,activeSelection=rel(BASE/'active-selection.json'),supersedesHistoricalArchive=rel(INDEX));write(REC/'review-sunwukong-enter-items.json',current)
write(REC/'review-sunwukong-enter-v3-items.json',dict(scope='Alias only; canonical review-items holds the single active enter candidate.',actions=[],activeReviewItems=rel(REC/'review-sunwukong-enter-items.json'),activeManifest=rel(NEW/'animation.json'),historicalOriginalInArchiveIndex=rel(INDEX),newAcceptedActions=0))
oldqa=ROOT/'qa/continuation-20261127/sunwukong-enter-runtime-v2-candidate.json';q=read(oldqa);q.update(status='historical_superseded',artAcceptance='historical_superseded',activeCandidate=False,supersededBy=rel(NEW/'animation.json'),historicalOriginalInArchive=next(r['archivePath'] for r in rows if r['originalPath']==rel(oldqa)));write(oldqa,q)
for name in ['sunwukong-enter-reference-list.json']:
 p=REC/name;d=read(p);d.update(status='historical_superseded',activeCandidate=False,supersededBy=rel(REC/'sunwukong-enter-v3-reference-list.json'),historicalArchiveIndex=rel(INDEX));write(p,d)
for name in ['sunwukong-enter-reference-list.md','sunwukong-enter-handoff.md']:
 p=REC/name;p.write_text('> 历史 runtime-v2，已被 runtime-v3 替代；原始逐字节版本及渲染文件见 sunwukong-enter-v2-history-index.json。当前候选以规范 enter/active-selection.json 为准。\n\n'+p.read_text(encoding='utf-8'),encoding='utf-8')
manifest=NEW/'animation.json';review=REC/'review-sunwukong-enter-items.json';write(BASE/'active-selection.json',dict(entityId='classic-xiyou-sunwukong',actionId='enter',activeVersion='runtime-v3',activeManifest=rel(manifest),activeManifestSha256=sha(manifest),activeReviewItems=rel(review),activeReviewItemsSha256=sha(review),historicalArchiveIndex=rel(INDEX),historicalArchiveIndexSha256=sha(INDEX),soleActiveCandidate=True,userReviewConfirmed=False,unityValidation='not_started',releaseReady=False))
assert [p for p in BASE.rglob('animation.json')]==[manifest]
assert len(read(review)['actions'])==1 and read(REC/'review-sunwukong-enter-v3-items.json')['actions']==[]
print(json.dumps(dict(archiveIndex=rel(INDEX),archiveIndexSha256=sha(INDEX),archivedFiles=len(rows),activeSelection=rel(BASE/'active-selection.json'),activeManifest=rel(manifest),soleActiveEnterManifest=True)))
