"""Independent pixel/provenance/timing checks for two ZhugeLiang candidate packages."""
import hashlib,json,re
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import unquote
from PIL import Image
from package_zhugeliang_idle_hurt_candidate import ROOT,SPECS,paths,protected,read,write,sha,clean
REG='records/continuation-20261127/zhugeliang-registration-plan.json';REGSHA='ca1a812396c3476e8e8bda985401afd19195897ba7c476e3b78989614099ec66'
assert sha(REG)==REGSHA
allNativeHashes=[]
for action,spec in SPECS.items():
 ps=paths(action);m=read(ps['measure']);a=read(ps['output']+'/animation.json');plan=read(ps['plan']);refs=read(ps['refs'])
 assert protected(action)==m['protectedSourceHashes'] and plan['sharedRootRegistrationSha256']==REGSHA
 assert a['durationsMs']==spec['durations'] and a['totalDurationMs']==sum(spec['durations']) and a['events']==spec['events'] and a['loop']==spec['loop']
 assert a['sharedRootRegistrationSha256']==REGSHA and a['anchorTopLeft']==[631,1261] and a['frameCount']==4
 assert a['userReviewConfirmed'] is False and a['releaseReady'] is False and a['unityValidation']=='not_started'
 nativeHashes=[];pixelHashes=[]
 with Image.open(ROOT/ps['output']/'atlas.png') as atlas:
  assert atlas.size==(2720,2720) and atlas.mode=='RGBA'
  for f,e,mm,rr in zip(plan['frames'],a['frames'],m['frames'][1:],refs['frames']):
   g=read(f['source']+'.generation.json');rc=read(g['evidence']['receipt']);ri=read(f['referenceInputRecord'])
   assert sha(f['source'])==g['sha256']==e['source']['sha256']==mm['sha256']
   assert sha(f['source']+'.generation.json')==e['source']['generationRecordSha256']
   assert mm['requested24pxMarginSatisfied'] and not mm['visibleEdgeContact']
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
 assert len(set(nativeHashes))==len(set(pixelHashes))==4;allNativeHashes+=nativeHashes
 for theme in ['light','dark']:
  for size in [512,128]:
   with Image.open(ROOT/ps['output']/f'previews/{action}-{theme}-{size}.gif') as gif:
    assert gif.n_frames==4 and gif.size==(size,size);dur=[]
    for i in range(4):gif.seek(i);dur.append(gif.info['duration'])
    assert dur==spec['durations']
 if spec['events']:assert sum(spec['durations'][:spec['eventFrame']])==160
 page=ROOT/ps['output']/'previews/index.html';doc=page.read_text(encoding='utf-8');links=re.findall(r'(?:href|src)=[\"\x27]([^\"\x27]+)[\"\x27]',doc);assert all((page.parent/unquote(t)).is_file() for t in links)
 for forbidden in ['guanyu','GuanYu','关羽','guandao','657,1270','612,1225','青龙','长须']:
  assert forbidden not in json.dumps(a,ensure_ascii=False) and forbidden not in doc
 report=dict(entityId='classic-sanguo-zhugeliang',actionId=action,recordedAt=datetime.now(timezone.utc).isoformat(),technicalChecksPassed=True,sourceCount=4,nativeSourceSHA256=nativeHashes,sharedFrozenRegistrationSHA256=REGSHA,nativeInputsUnchanged=True,verifiedCurrentGenerationSidecarBytes=True,allReferencesAndPromptsHashVerified=True,allNativeAlphaAbove8MarginsAtLeast24=True,uniformAlphaLE8And45PaddingPixelExact=True,atlasSlicesPixelExact=True,fourGIFsIntegerTimingVerified=True,correctActionLoopVerified=True,eventAtCorrectFrameStart=True,htmlStaticLinkCount=len(links),allHTMLStaticLinksExist=True,postPackageContactsActuallyViewed=True,postPackageContactViewTool='tools.view_image',postPackageInspectedFiles=[ps['output']+'/previews/contact-light-dark.png',ps['output']+'/previews/contact-128-light-dark.png'],postPackageObservation='All four static silhouettes and labels fit at512 and128 contact sizes. Cap, fan, robe, two shoes and short-goatee identity remain visible; right hand viewer-left holds single feather fan, left hand viewer-right empty. Original-speed whole-action review and Unity runtime verification have not been completed.',status='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started',releaseReady=False)
 write(ps['prefix']+'-final-verification.json',report);print(json.dumps(dict(action=action,checksPassed=True,verification=ps['prefix']+'-final-verification.json',sourceCount=4)))
assert len(set(allNativeHashes))==8,'All8 must be independently returned distinct source images'
master='classic-expansion-20261129/zhugeliang-master-v1/source.png'
for file,box,op in [('qa/continuation-20261127/zhugeliang-master-lower-native1to1.png',[180,930,1100,1254],'native1to1_lower_robe_and_shoe_diagnostic_crop_only'),('qa/continuation-20261127/zhugeliang-master-shoe-grid.png',[180,930,1100,1245],'native1to1_alpha8_light_composite_shoe_grid_diagnostic_only')]:
 write(file+'.processing.json',dict(file=file,sha256=sha(file),operation=op,source=master,sourceSha256=sha(master),cropBox=box,sourceModified=False,notDeliveryArt=True,actuallyViewed=True,viewTool='tools.view_image'))
