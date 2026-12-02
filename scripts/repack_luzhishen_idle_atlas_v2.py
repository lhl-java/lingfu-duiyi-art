"""Archive idle packaging v1 byte-exact, change atlas arrangement only to2x2."""
import hashlib,json,shutil
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];P='delivery/animations/classic-shuihu-luzhishen/front3q/idle';Q='qa/continuation-20261127/luzhishen-idle';R='records/continuation-20261127';H=R+'/luzhishen-idle-packaging-history-v1'
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def write(p,d):(ROOT/p).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert not (ROOT/H).exists();(ROOT/H).mkdir()
files=[P+'/atlas.png',P+'/atlas.png.processing.json',P+'/atlas.json',P+'/animation.json',Q+'-candidate.json',Q+'-manual-observation.json',Q+'-final-verification.json',R+'/luzhishen-idle-owned-files.json',R+'/luzhishen-idle-handoff.md']
archive=[]
for p in files:
 dest=H+'/'+Path(p).name;assert not (ROOT/dest).exists();shutil.copy2(ROOT/p,ROOT/dest);assert sha(dest)==sha(p);archive.append(dict(originalPath=p,archivePath=dest,sha256=sha(p)))
locked=[f.relative_to(ROOT).as_posix() for folder in [ROOT/P/'frames',ROOT/P/'previews',ROOT/'animations/classic-shuihu-luzhishen/front3q/idle/source'] for f in folder.rglob('*') if f.is_file()];before={p:sha(p) for p in locked}
m=read(P+'/animation.json');assert m['frameCount']==4;atlas=Image.new('RGBA',(2720,2720));rects=[]
for i,e in enumerate(m['frames']):
 x,y=8+(i%2)*1360,8+(i//2)*1360;im=Image.open(ROOT/P/e['file']);atlas.paste(im,(x,y));e['atlasRectTopLeft']=[x,y,1344,1344];e['atlasRectBottomLeft']=[x,2720-y-1344,1344,1344];rects.append(dict(frameIndex=i,rect=e['atlasRectTopLeft'],unityRectBottomLeft=e['atlasRectBottomLeft'],pivotNormalizedBottomLeft=e['registration']['pivotNormalizedBottomLeft']))
atlas.save(ROOT/P/'atlas.png');am=read(P+'/atlas.json');am.update(canvas=[2720,2720],sha256=sha(P+'/atlas.png'),frames=rects,columns=2,rows=2);write(P+'/atlas.json',am)
pm=read(P+'/atlas.png.processing.json');pm.update(sha256=sha(P+'/atlas.png'),operation='2x2_fixed_canvas_atlas_no_trim_no_rotate_no_scale',packagingRevision=2);write(P+'/atlas.png.processing.json',pm)
new=dict(id='unity_atlas_runtime_unverified',severity='review_required',value='Fixed2x2 2720x2720 atlas has four used1344 cells,8px outer padding/16px gaps,no extrusion. Unity import/filter/compression and1600ms cycle not_started.')
def warnings(d):d['warnings']=[new if w['id']=='unity_sparse_atlas_runtime_unverified' else w for w in d['warnings']]
warnings(m);m.update(packagingRevision=2,packagingHistory=H+'/packaging-history.json',atlasLayout=[2,2],atlasCanvas=[2720,2720]);write(P+'/animation.json',m)
o=read(Q+'-manual-observation.json');warnings(o);write(Q+'-manual-observation.json',o)
q=read(Q+'-candidate.json');warnings(q);q.update(animationSha256=sha(P+'/animation.json'),packagingRevision=2,packagingHistory=H+'/packaging-history.json');write(Q+'-candidate.json',q)
assert all(sha(p)==v for p,v in before.items())
write(H+'/packaging-history.json',dict(recordedAt=datetime.now(timezone.utc).isoformat(),scope='Historical prior packaging snapshot only, not second active candidate or additional artwork/action.',archivedFiles=archive,change='3x2 4080x2720 atlas to2x2 2720x2720 only; no source or delivery-frame/GIF/timing/art change.',lockedUnchangedFiles=[dict(path=p,sha256=v) for p,v in before.items()],sourceCount=4,newImageCalls=0,artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started'))
print(json.dumps(dict(archive=H,atlas=[2720,2720],allLockedSourceFrameAndPreviewHashesUnchanged=True)))
