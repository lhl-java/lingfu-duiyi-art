"""Verify selected ZhuBaJie native/provenance/pixels/timing after actual contact viewing."""
import argparse,hashlib,json,re
from pathlib import Path
from urllib.parse import unquote
from PIL import Image
from package_zhubajie_candidate import ROOT,SPECS,paths,protected,read,write,sha,clean
p=argparse.ArgumentParser();p.add_argument('action',choices=list(SPECS));p.add_argument('--post-contacts-viewed',action='store_true',required=True);a=p.parse_args();action=a.action
spec=SPECS[action];ps=paths(action);m=read(ps['measure']);plan=read(ps['plan']);n=len(plan['frames']);anim=read(ps['output']+'/animation.json');refs=read(ps['refs']);reg='records/continuation-20261127/zhubajie-registration-plan.json';regsha='960d6046c61349cc71ec7425df24c487c8a6e9bb4d225cf7f6ae51e09a84f775'
assert sha(reg)==regsha and protected(action)==m['protectedSourceHashes'] and plan['sharedRootRegistrationSha256']==regsha
assert anim['durationsMs']==spec['durations'] and anim['totalDurationMs']==sum(spec['durations']) and anim['events']==spec['events'] and anim['loop']==spec['loop']
assert anim['anchorTopLeft']==[658,1244] and anim['frameCount']==n and anim['userReviewConfirmed'] is False and anim['releaseReady'] is False and anim['unityValidation']=='not_started'
native=[];pixels=[];cols=2 if n==4 else 3
with Image.open(ROOT/ps['output']/'atlas.png') as atlas:
 assert atlas.size==(cols*1360,2720) and atlas.mode=='RGBA'
 for f,e,mm,rr in zip(plan['frames'],anim['frames'],m['frames'][1:],refs['frames']):
  g=read(f['source']+'.generation.json');rc=read(g['evidence']['receipt']);ri=read(f['referenceInputRecord'])
  assert sha(f['source'])==g['sha256']==e['source']['sha256']==mm['sha256'] and sha(f['source']+'.generation.json')==e['source']['generationRecordSha256']
  assert g['references']==ri['referenceImages']==rr['references'] and len(g['references']) in [1,2]
  for r in g['references']:assert r['actuallyViewedBeforeCall'] and r['actuallyAttached'] and sha(r['path'])==r['sha256'] and Path(r['absolutePath']).is_absolute()
  assert g['references'][0]['path']=='classic-expansion-20261129/zhubajie-master-v1/source.png'
  assert g['actualPrompt']==(ROOT/f['prompt']).read_text(encoding='utf-8') and sha(f['prompt'])==g['promptSha256']
  assert g['submittedParameters']==dict(transparent_background=True,referenced_image_paths=[r['absolutePath'] for r in g['references']])
  assert sha(g['generationPlan'])==g['generationPlanSha256'] and rc['target']==f['source'] and rc['captureSameExec'] is True and g['actualModel'] is None and g['actualQuality'] is None
  if len(g['references'])==2:assert g['editTarget']==g['references'][1] and g['references'][1]['path']==f'animations/classic-xiyou-zhubajie/front3q/{action}/source/frame-{f["frame"]:02d}-v1.png'
  with Image.open(ROOT/f['source']) as src,Image.open(ROOT/ps['output']/e['file']) as out:
   assert src.size==(1254,1254) and src.mode=='RGBA' and out.size==(1344,1344) and out.mode=='RGBA'
   assert out.crop((45,45,1299,1299)).tobytes()==clean(src).tobytes()
   for b in [(0,0,1344,45),(0,1299,1344,1344),(0,45,45,1299),(1299,45,1344,1299)]:assert out.crop(b).getchannel('A').getbbox() is None
   x,y,w,h=e['atlasRectTopLeft'];assert atlas.crop((x,y,x+w,y+h)).tobytes()==out.tobytes();native.append(sha(f['source']));pixels.append(hashlib.sha256(src.tobytes()).hexdigest())
  assert Path(rr['outputSourceAbsolutePath']).is_absolute() and Path(rr['deliveryFrameAbsolutePath']).is_absolute() and rr['referenceComposite'] is None
assert len(set(native))==len(set(pixels))==n
for theme in ['light','dark']:
 for size in [512,128]:
  with Image.open(ROOT/ps['output']/f'previews/{action}-{theme}-{size}.gif') as gif:
   assert gif.n_frames==n and gif.size==(size,size);dur=[]
   for i in range(n):gif.seek(i);dur.append(gif.info['duration'])
   assert dur==spec['durations']
if spec['events']:assert sum(spec['durations'][:spec['eventFrame']])==spec['events'][0]['atMs']
page=ROOT/ps['output']/'previews/index.html';doc=page.read_text(encoding='utf-8');links=re.findall(r'(?:href|src)=[\"\x27]([^\"\x27]+)[\"\x27]',doc);assert all((page.parent/unquote(t)).is_file() for t in links)
for old in ['林冲','linchong','诸葛亮','zhugeliang','关羽','guanyu','660.5','615.5','羽扇','持枪']:assert old not in json.dumps(anim,ensure_ascii=False) and old not in doc
exceptions=[dict(frame=i,margins=x['visibleMarginsLTRBPx']) for i,x in enumerate(m['frames'][1:],1) if not x['requested24pxMarginSatisfied']]
edge=[i for i,x in enumerate(m['frames'][1:],1) if x['visibleEdgeContact']]
write(ps['prefix']+'-final-verification.json',dict(entityId='classic-xiyou-zhubajie',actionId=action,technicalPixelReferenceAndTimingChecksPassed=True,sourceCount=n,nativeSourceSHA256=native,sourceAndProvenanceUnchanged=True,sharedRegistrationSHA256=regsha,uniformAlphaLE8And45PaddingPixelExact=True,atlasSlicesPixelExact=True,fourGIFsTimingVerified=True,correctLoopAndEventVerified=True,allHTMLStaticLinksExist=True,margin24pxExceptions=exceptions,nativeVisibleEdgeContactFrames=edge,postPackageContactsActuallyViewed=True,postPackageContactViewTool='tools.view_image',postPackageInspectedFiles=[ps['output']+'/previews/contact-light-dark.png',ps['output']+'/previews/contact-128-light-dark.png'],postPackageObservation='Actually opened static512/128 light/dark contacts before this command. Full-action original-speed human review and Unity runtime remain pending; actual findings and blockers retained in manual-observation and candidate QA.',status='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started',releaseReady=False))
print(json.dumps(dict(action=action,pixelReferenceAndTimingChecksPassed=True,sourceCount=n,margin24pxExceptions=exceptions,visibleEdgeContactFrames=edge)))
