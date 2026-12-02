"""Independent filesystem/pixel/timing checks for the two GuanYu candidate packages."""
import hashlib,json,re
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import unquote
from PIL import Image
from package_guanyu_attack_exit_candidate import ROOT,SPECS,paths,protected,read,write,sha,clean

for action,spec in SPECS.items():
 ps=paths(action);m=read(ps['measure']);a=read(ps['output']+'/animation.json');qa=read(ps['qa']);plan=read(ps['plan'])
 assert protected(action)==m['protectedSourceHashes']
 assert a['durationsMs']==spec['durations'] and a['totalDurationMs']==sum(spec['durations']) and a['events']==[spec['event']] and a['loop'] is False
 assert not a['releaseReady'] and not a['userReviewConfirmed'] and a['unityValidation']=='not_started'
 assert a['anchorTopLeft']==[657,1270] and a['frameCount']==6 and len(a['frames'])==6
 nativehashes=[];pixelhashes=[]
 with Image.open(ROOT/ps['output']/'atlas.png') as atlas:
  assert atlas.size==(4080,2720) and atlas.mode=='RGBA'
  for f,e in zip(plan['frames'],a['frames']):
   src=ROOT/f['source'];g=read(f['source']+'.generation.json');assert sha(f['source'])==g['sha256']==e['source']['sha256']
   assert sha(f['source']+'.generation.json')==e['source']['generationRecordSha256']
   assert g['references'][0]['actuallyViewedBeforeCall'] and g['references'][0]['actuallyAttached']
   assert g['references'][0]['sha256']==sha(g['references'][0]['path'])
   assert g['promptSha256']==sha(f['prompt']) and g['actualPrompt']==(ROOT/f['prompt']).read_text(encoding='utf-8')
   rc=read(g['evidence']['receipt']);assert rc['target']==f['source'] and rc['captureSameExec'] is True
   with Image.open(src) as native,Image.open(ROOT/ps['output']/e['file']) as out:
    assert native.size==(1254,1254) and native.mode=='RGBA' and out.size==(1344,1344) and out.mode=='RGBA'
    assert out.crop((45,45,1299,1299)).tobytes()==clean(native).tobytes()
    for box in [(0,0,1344,45),(0,1299,1344,1344),(0,45,45,1299),(1299,45,1344,1299)]:assert out.crop(box).getchannel('A').getbbox() is None
    x,y,w,h=e['atlasRectTopLeft'];assert atlas.crop((x,y,x+w,y+h)).tobytes()==out.tobytes()
    nativehashes.append(sha(f['source']));pixelhashes.append(hashlib.sha256(native.tobytes()).hexdigest())
 assert len(set(nativehashes))==len(set(pixelhashes))==6
 for theme in ['light','dark']:
  for size in [512,128]:
   with Image.open(ROOT/ps['output']/f'previews/{action}-{theme}-{size}.gif') as gif:
    assert gif.n_frames==6 and gif.size==(size,size);dur=[]
    for i in range(6):gif.seek(i);dur.append(gif.info['duration'])
    assert dur==spec['durations']
 assert sum(spec['durations'][:spec['eventFrame']])==spec['event']['atMs']
 ref=read(ps['refs']);assert len(ref['frames'])==6
 for frame in ref['frames']:
  assert Path(frame['outputSourceAbsolutePath']).is_absolute() and Path(frame['deliveryFrameAbsolutePath']).is_absolute()
  assert len(frame['references'])==1 and Path(frame['references'][0]['absolutePath']).is_absolute() and frame['referenceComposite'] is None
 page=ROOT/ps['output']/'previews/index.html';doc=page.read_text(encoding='utf-8');links=re.findall(r'(?:href|src)=[\"\x27]([^\"\x27]+)[\"\x27]',doc)
 assert all((page.parent/unquote(t)).is_file() for t in links)
 report=dict(entityId='classic-sanguo-guanyu',actionId=action,recordedAt=datetime.now(timezone.utc).isoformat(),technicalChecksPassed=True,sourceCount=6,nativeSourceSHA256=nativehashes,verifiedCurrentGenerationSidecarBytes=True,nativeInputsUnchanged=True,allReferencesAndPromptsHashVerified=True,uniformAlphaLE8And45PaddingPixelExact=True,atlasSlicesPixelExact=True,fourGIFsIntegerTimingVerified=True,eventAtCorrectFrameStart=True,htmlStaticLinkCount=len(links),allHTMLStaticLinksExist=True,postPackageContactsActuallyViewed=True,postPackageContactViewTool='tools.view_image',postPackageInspectedFiles=[ps['output']+'/previews/contact-light-dark.png',ps['output']+'/previews/contact-128-light-dark.png'],postPackageObservation='At512 and128 static contact sizes, all six full silhouettes and their labels fit within fixed cells. Blade and pole remain present, right hand viewer-left, empty left hand viewer-right. Actual-speed playback and Unity runtime were not visually verified.',status='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started',releaseReady=False)
 write(ps['prefix']+'-final-verification.json',report)
 print(json.dumps(dict(action=action,checksPassed=True,verification=ps['prefix']+'-final-verification.json',sourceCount=6)))

for n,key,box in [(2,'blade-tip',[35,0,295,430]),(3,'left-blade',[0,270,300,680])]:
 crop=f'qa/continuation-20261127/guanyu-attack-frame-{n:02d}-{key}-native1to1-crop.png';src=f'animations/classic-sanguo-guanyu/front3q/attack/source/frame-{n:02d}-v1.png'
 with Image.open(ROOT/src) as native,Image.open(ROOT/crop) as diag:assert diag.tobytes()==native.crop(box).tobytes()
 write(crop+'.processing.json',dict(file=crop,sha256=sha(crop),operation='native1to1_diagnostic_crop_only',source=src,sourceSha256=sha(src),nativeCropBox=box,sourceModified=False,notDeliveryArt=True,actuallyViewed=True,viewTool='tools.view_image'))
