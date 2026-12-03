"""Hurt-only runtime verification derivative; shared verifier SHA256 d97f1d4a54e20fc61e10af03433d96c7ed0ce9d28a40bb12a61e8582606620d8 unchanged."""
"""Independent pixel/reference/timing verification of one LinChong four-frame package."""
import argparse,hashlib,json,re
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import unquote
from PIL import Image
from package_linchong_hurt_candidate import ROOT,SPECS,paths,protected,read,write,sha,clean
p=argparse.ArgumentParser();p.add_argument('action',choices=['hurt']);action=p.parse_args().action;spec=SPECS[action];ps=paths(action);m=read(ps['measure']);a=read(ps['output']+'/animation.json');plan=read(ps['plan']);refs=read(ps['refs']);reg='records/continuation-20261127/linchong-registration-plan.json';regsha='558e9423a68d0726553cdb600d59265bc9cba81f011a970f4bdbb6ca6dce8c0e'
assert sha(reg)==regsha and protected(action)==m['protectedSourceHashes'] and plan['sharedRootRegistrationSha256']==regsha
assert a['durationsMs']==spec['durations'] and a['totalDurationMs']==sum(spec['durations']) and a['events']==spec['events'] and a['loop']==spec['loop']
assert a['anchorTopLeft']==[660.5,1240] and a['frameCount']==4 and a['userReviewConfirmed'] is False and a['releaseReady'] is False and a['unityValidation']=='not_started'
native=[];pixels=[]
with Image.open(ROOT/ps['output']/'atlas.png') as atlas:
 assert atlas.size==(2720,2720) and atlas.mode=='RGBA'
 for f,e,mm,rr in zip(plan['frames'],a['frames'],m['frames'][1:],refs['frames']):
  g=read(f['source']+'.generation.json');rc=read(g['evidence']['receipt']);ri=read(f['referenceInputRecord']);assert sha(f['source'])==g['sha256']==e['source']['sha256']==mm['sha256'] and sha(f['source']+'.generation.json')==e['source']['generationRecordSha256']
  assert not mm['visibleEdgeContact'];ref=g['references'][0];assert g['references']==ri['referenceImages']==rr['references'] and len(g['references']) in [1,2] and ref['actuallyViewedBeforeCall'] and ref['actuallyAttached'] and sha(ref['path'])==ref['sha256'] and Path(ref['absolutePath']).is_absolute()
  assert g['actualPrompt']==(ROOT/f['prompt']).read_text(encoding='utf-8') and sha(f['prompt'])==g['promptSha256'] and g['submittedParameters']==dict(transparent_background=True,referenced_image_paths=[r['absolutePath'] for r in g['references']])
  assert all(r['actuallyViewedBeforeCall'] and r['actuallyAttached'] and sha(r['path'])==r['sha256'] and Path(r['absolutePath']).is_absolute() for r in g['references'])
  assert sha(g['generationPlan'])==g['generationPlanSha256']
  if len(g['references'])==2:assert f['frame']==1 and g['editTarget']==g['references'][1] and g['references'][1]['path']==f'animations/classic-shuihu-linchong/front3q/hurt/source/frame-01-v1.png'
  else:assert f['frame'] in [2,3,4]
  assert rc['target']==f['source'] and rc['captureSameExec'] is True and g['actualModel'] is None and g['actualQuality'] is None
  with Image.open(ROOT/f['source']) as src,Image.open(ROOT/ps['output']/e['file']) as out:
   assert src.size==(1254,1254) and src.mode=='RGBA' and out.size==(1344,1344) and out.mode=='RGBA' and out.crop((45,45,1299,1299)).tobytes()==clean(src).tobytes()
   for b in [(0,0,1344,45),(0,1299,1344,1344),(0,45,45,1299),(1299,45,1344,1299)]:assert out.crop(b).getchannel('A').getbbox() is None
   x,y,w,h=e['atlasRectTopLeft'];assert atlas.crop((x,y,x+w,y+h)).tobytes()==out.tobytes();native.append(sha(f['source']));pixels.append(hashlib.sha256(src.tobytes()).hexdigest())
  assert Path(rr['outputSourceAbsolutePath']).is_absolute() and Path(rr['deliveryFrameAbsolutePath']).is_absolute() and rr['referenceComposite'] is None
assert len(set(native))==len(set(pixels))==4
if action=='idle':assert native[:2]==['67eee97f6036c806e7c464af43aa6f0543ad50beec9facf1df536c0d1e135176','156190503baa74b6fb3207759c974d75bd16fc5be3e14e9569ef70e7f3368b84']
for theme in ['light','dark']:
 for size in [512,128]:
  with Image.open(ROOT/ps['output']/f'previews/{action}-{theme}-{size}.gif') as gif:
   assert gif.n_frames==4 and gif.size==(size,size);dur=[]
   for i in range(4):gif.seek(i);dur.append(gif.info['duration'])
   assert dur==spec['durations']
if spec['events']:assert sum(spec['durations'][:spec['eventFrame']])==160
page=ROOT/ps['output']/'previews/index.html';doc=page.read_text(encoding='utf-8');links=re.findall(r'(?:href|src)=[\"\x27]([^\"\x27]+)[\"\x27]',doc);assert all((page.parent/unquote(t)).is_file() for t in links)
for old in ['诸葛亮','zhugeliang','关羽','guanyu','羽扇','631,1261','586,1216']:assert old not in json.dumps(a,ensure_ascii=False) and old not in doc
exceptions=[dict(frame=i,margins=x['visibleMarginsLTRBPx']) for i,x in enumerate(m['frames'][1:],1) if not x['requested24pxMarginSatisfied']]
write(ps['prefix']+'-final-verification.json',dict(entityId='classic-shuihu-linchong',actionId=action,recordedAt=datetime.now(timezone.utc).isoformat(),technicalPixelReferenceAndTimingChecksPassed=True,sourceCount=4,nativeSourceSHA256=native,sourceAndProvenanceUnchanged=True,sharedRegistrationSHA256=regsha,uniformAlphaLE8And45PaddingPixelExact=True,atlasSlicesPixelExact=True,fourGIFsTimingVerified=True,correctLoopAndEventVerified=True,allHTMLStaticLinksExist=True,margin24pxExceptions=exceptions,postPackageContactsActuallyViewed=True,postPackageContactViewTool='tools.view_image',postPackageInspectedFiles=[ps['output']+'/previews/contact-light-dark.png',ps['output']+'/previews/contact-128-light-dark.png'],postPackageObservation='Static512/128 light/dark contacts inspected: four complete character/spear/cape/boot silhouettes and labels fit. Original-speed whole-action user approval and Unity runtime verification remain pending.',status='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started',releaseReady=False))
print(json.dumps(dict(action=action,pixelReferenceAndTimingChecksPassed=True,sourceCount=4,margin24pxExceptions=exceptions)))
