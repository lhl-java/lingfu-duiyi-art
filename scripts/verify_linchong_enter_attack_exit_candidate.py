"""Verify native captures, uniform pad, atlas, timing and source bindings; no visual pass."""
import argparse,hashlib,json,re
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import unquote
from PIL import Image
from package_linchong_enter_attack_exit_candidate import ROOT,SPECS,paths,protected,read,write,sha,clean
p=argparse.ArgumentParser();p.add_argument('action',choices=list(SPECS));args=p.parse_args();action=args.action;spec=SPECS[action];ps=paths(action);m=read(ps['measure']);a=read(ps['output']+'/animation.json');plan=read(ps['plan']);refs=read(ps['refs'])
reg='records/continuation-20261127/linchong-registration-plan.json';regsha='558e9423a68d0726553cdb600d59265bc9cba81f011a970f4bdbb6ca6dce8c0e'
assert sha(reg)==regsha and protected(action)==m['protectedSourceHashes'] and plan['sharedRootRegistrationSha256']==regsha
assert a['durationsMs']==spec['durations'] and a['events']==spec['events'] and a['totalDurationMs']==sum(spec['durations']) and not a['loop']
assert a['anchorTopLeft']==[660.5,1240] and a['frameCount']==6 and a['userReviewConfirmed'] is False and a['releaseReady'] is False and a['unityValidation']=='not_started'
nativeHashes=[];pixels=[]
with Image.open(ROOT/ps['output']/'atlas.png') as atlas:
 assert atlas.size==(4080,2720) and atlas.mode=='RGBA'
 for f,e,mm,rr in zip(plan['frames'],a['frames'],m['frames'][1:],refs['frames']):
  g=read(f['source']+'.generation.json');rc=read(g['evidence']['receipt']);ri=read(f['referenceInputRecord']);ref=g['references'][0]
  assert sha(f['source'])==g['sha256']==e['source']['sha256']==mm['sha256'] and sha(f['source']+'.generation.json')==e['source']['generationRecordSha256']
  assert g['references']==ri['referenceImages']==rr['references'] and len(g['references']) in [1,2]
  for ref in g['references']:assert ref['actuallyViewedBeforeCall'] and ref['actuallyAttached'] and sha(ref['path'])==ref['sha256'] and Path(ref['absolutePath']).is_absolute()
  text=(ROOT/f['prompt']).read_text(encoding='utf-8');assert g['actualPrompt']==(text.strip() if g.get('submittedPromptWhitespaceTrimmed') else text) and sha(f['prompt'])==g['promptSha256'] and g['generationPlanSha256']==sha(g['generationPlan'])
  if len(g['references'])==2:assert action in ['attack','exit'] and f['frame']==5 and g['editTarget']==g['references'][1]
  assert g['submittedParameters']==dict(transparent_background=True,referenced_image_paths=[r['absolutePath'] for r in g['references']]) and rc['target']==f['source'] and rc['captureSameExec'] is True and g['actualModel'] is None and g['actualQuality'] is None
  with Image.open(ROOT/f['source']) as src,Image.open(ROOT/ps['output']/e['file']) as out:
   assert src.size==(1254,1254) and src.mode=='RGBA' and out.size==(1344,1344) and out.mode=='RGBA'
   assert out.crop((45,45,1299,1299)).tobytes()==clean(src).tobytes()
   for b in [(0,0,1344,45),(0,1299,1344,1344),(0,45,45,1299),(1299,45,1344,1299)]:assert out.crop(b).getchannel('A').getbbox() is None
   x,y,w,h=e['atlasRectTopLeft'];assert atlas.crop((x,y,x+w,y+h)).tobytes()==out.tobytes()
   nativeHashes.append(sha(f['source']));pixels.append(hashlib.sha256(src.tobytes()).hexdigest())
assert len(set(nativeHashes))==len(set(pixels))==6
for theme in ['light','dark']:
 for size in [512,128]:
  with Image.open(ROOT/ps['output']/f'previews/{action}-{theme}-{size}.gif') as gif:
   assert gif.n_frames==6 and gif.size==(size,size);dur=[]
   for i in range(6):gif.seek(i);dur.append(gif.info['duration'])
   assert dur==spec['durations']
assert sum(spec['durations'][:spec['eventFrame']])==spec['event']['atMs']
page=ROOT/ps['output']/'previews/index.html';doc=page.read_text(encoding='utf-8');links=re.findall(r'(?:href|src)=["\x27]([^"\x27]+)["\x27]',doc);assert all((page.parent/unquote(t)).is_file() for t in links)
obs=read(ps['obs']);thin=[dict(frame=f['frame'],margins=mm['visibleMarginsLTRBPx'],requestedMinimumPx=24,visibleEdgeContact=mm['visibleEdgeContact']) for f,mm in zip(plan['frames'],m['frames'][1:]) if not mm['requested24pxMarginSatisfied']]
write(ps['prefix']+'-final-verification.json',dict(entityId='classic-shuihu-linchong',actionId=action,recordedAt=datetime.now(timezone.utc).isoformat(),technicalPixelProvenanceAndTimingChecksPassed=True,sourceCount=6,nativeSourceSHA256=nativeHashes,sharedFrozenRegistrationSHA256=regsha,nativeInputsUnchanged=True,allPromptReferenceAndBirthPlanHashesVerified=True,uniformAlphaLE8And45PaddingPixelExact=True,atlasSlicesPixelExact=True,fourGIFsIntegerTimingVerified=True,eventAtCorrectFrameStart=True,allHTMLStaticLinksExist=True,native24pxMarginExceptions=thin,originalSpeedPlaybackActuallyViewed=False,postPackageContactsActuallyViewed=obs.get('postPackageContactsActuallyViewed',False),warnings=a['warnings'],status='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started',releaseReady=False))
print(json.dumps(dict(action=action,sourceCount=6,technicalPixelProvenanceAndTimingChecksPassed=True,marginExceptions=thin,warningCount=len(a['warnings']))))
