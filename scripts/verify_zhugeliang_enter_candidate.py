"""Independently verify the six new native ZhugeLiang enter sources/package."""
import hashlib,json,re
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import unquote
from PIL import Image
from package_zhugeliang_enter_candidate import ROOT,SPECS,paths,protected,read,write,sha,clean
action='enter';spec=SPECS[action];ps=paths(action);m=read(ps['measure']);a=read(ps['output']+'/animation.json');plan=read(ps['plan']);refs=read(ps['refs'])
reg='records/continuation-20261127/zhugeliang-registration-plan.json';regsha='ca1a812396c3476e8e8bda985401afd19195897ba7c476e3b78989614099ec66'
assert sha(reg)==regsha and protected(action)==m['protectedSourceHashes'] and plan['sharedRootRegistrationSha256']==regsha
assert a['durationsMs']==[80,80,80,120,100,100] and a['totalDurationMs']==560 and a['events']==[dict(name='custom:reveal',atMs=240)] and a['loop'] is False
assert a['sharedRootRegistrationSha256']==regsha and a['anchorTopLeft']==[631,1261] and a['frameCount']==6
assert a['userReviewConfirmed'] is False and a['releaseReady'] is False and a['unityValidation']=='not_started'
nativeHashes=[];pixelHashes=[]
with Image.open(ROOT/ps['output']/'atlas.png') as atlas:
 assert atlas.size==(4080,2720) and atlas.mode=='RGBA'
 for f,e,mm,rr in zip(plan['frames'],a['frames'],m['frames'][1:],refs['frames']):
  g=read(f['source']+'.generation.json');rc=read(g['evidence']['receipt']);ri=read(f['referenceInputRecord'])
  assert sha(f['source'])==g['sha256']==e['source']['sha256']==mm['sha256'] and sha(f['source']+'.generation.json')==e['source']['generationRecordSha256']
  assert not mm['visibleEdgeContact'] and min(mm['visibleMarginsLTRBPx'])>=22
  assert g['references']==ri['referenceImages']==rr['references'] and len(g['references'])==1
  ref=g['references'][0];assert ref['actuallyViewedBeforeCall'] and ref['actuallyAttached'] and sha(ref['path'])==ref['sha256'] and Path(ref['absolutePath']).is_absolute()
  assert g['actualPrompt']==(ROOT/f['prompt']).read_text(encoding='utf-8') and sha(f['prompt'])==g['promptSha256']
  assert g['submittedParameters']==dict(transparent_background=True,referenced_image_paths=[ref['absolutePath']])
  assert rc['target']==f['source'] and rc['captureSameExec'] is True and g['actualModel'] is None and g['actualQuality'] is None
  with Image.open(ROOT/f['source']) as src,Image.open(ROOT/ps['output']/e['file']) as out:
   assert src.size==(1254,1254) and src.mode=='RGBA' and out.size==(1344,1344) and out.mode=='RGBA'
   assert out.crop((45,45,1299,1299)).tobytes()==clean(src).tobytes()
   for box in [(0,0,1344,45),(0,1299,1344,1344),(0,45,45,1299),(1299,45,1344,1299)]:assert out.crop(box).getchannel('A').getbbox() is None
   x,y,w,h=e['atlasRectTopLeft'];assert atlas.crop((x,y,x+w,y+h)).tobytes()==out.tobytes()
   nativeHashes.append(sha(f['source']));pixelHashes.append(hashlib.sha256(src.tobytes()).hexdigest())
  assert Path(rr['outputSourceAbsolutePath']).is_absolute() and Path(rr['deliveryFrameAbsolutePath']).is_absolute() and rr['referenceComposite'] is None
assert len(set(nativeHashes))==len(set(pixelHashes))==6
oldHashes=[sha(f['source']) for act in ['idle','hurt'] for f in read(f'records/continuation-20261127/zhugeliang-{act}-native-plan.json')['frames']]
assert not set(nativeHashes)&set(oldHashes),'No copied prior action sources'
for theme in ['light','dark']:
 for size in [512,128]:
  with Image.open(ROOT/ps['output']/f'previews/enter-{theme}-{size}.gif') as gif:
   assert gif.n_frames==6 and gif.size==(size,size);dur=[]
   for i in range(6):gif.seek(i);dur.append(gif.info['duration'])
   assert dur==spec['durations']
assert sum(spec['durations'][:3])==240
page=ROOT/ps['output']/'previews/index.html';doc=page.read_text(encoding='utf-8');links=re.findall(r'(?:href|src)=[\"\x27]([^\"\x27]+)[\"\x27]',doc);assert all((page.parent/unquote(t)).is_file() for t in links)
for forbidden in ['guanyu','GuanYu','关羽','guandao','657,1270','612,1225','青龙','长须']:
 assert forbidden not in json.dumps(a,ensure_ascii=False) and forbidden not in doc
thin=[f['frame'] for f,mm in zip(plan['frames'],m['frames'][1:]) if not mm['requested24pxMarginSatisfied']];assert thin==[1]
report=dict(entityId='classic-sanguo-zhugeliang',actionId=action,recordedAt=datetime.now(timezone.utc).isoformat(),technicalPixelProvenanceAndTimingChecksPassed=True,sourceCount=6,nativeSourceSHA256=nativeHashes,allSixSourceDistinctFromPriorEightActions=True,sharedFrozenRegistrationSHA256=regsha,nativeInputsUnchanged=True,verifiedCurrentGenerationSidecarBytes=True,allReferencesAndPromptsHashVerified=True,allNativeAlphaAbove8MarginsAtLeast24=False,native24pxMarginExceptions=[dict(frame=1,actualTopMarginPx=22,requestedMarginPx=24)],uniformAlphaLE8And45PaddingPixelExact=True,atlasSlicesPixelExact=True,fourGIFsIntegerTimingVerified=True,eventAtCorrectFrameStart=True,allHTMLStaticLinksExist=True,htmlStaticLinkCount=len(links),postPackageContactsActuallyViewed=True,postPackageContactViewTool='tools.view_image',postPackageInspectedFiles=[ps['output']+'/previews/contact-light-dark.png',ps['output']+'/previews/contact-128-light-dark.png'],postPackageObservation='Six complete static silhouettes and labels fit at512 and128 contact sizes. Short-goatee scholar, cap/fan/robe/two shoes retained. Actual step lifts viewer-left shoe instead of requested viewer-right and more than8px; source01 native top margin22px. These remain review exceptions, not passed requirements. Original-speed whole-action and Unity runtime review incomplete.',status='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started',releaseReady=False)
write(ps['prefix']+'-final-verification.json',report);print(json.dumps(dict(action=action,pixelProvenanceAndTimingChecksPassed=True,verification=ps['prefix']+'-final-verification.json',sourceCount=6,margin24pxExceptions=thin)))
