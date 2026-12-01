"""Independent read-only Tingfeng exit verification; output stays candidate."""
import hashlib, html, json, re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
OUT='delivery/animations/collectible-f01-minion-01/front3q/exit'
PLAN='records/continuation-20261127/tingfeng-exit-native-plan.json'
QA='qa/continuation-20261127/tingfeng-exit-candidate.json'
FINAL='qa/continuation-20261127/tingfeng-exit-final-verification.json'
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=read(PLAN);a=read(OUT+'/animation.json');q=read(QA);measure=read(q['measurements']);review=read('records/continuation-20261127/review-tingfeng-exit-items.json')
 assert a['frameCount']==6 and a['durationsMs']==[80,80,80,80,80,160] and a['totalDurationMs']==sum(a['durationsMs'])==560
 assert a['events']==[dict(name='custom:leave',atMs=400)] and a['frames'][5]['startMs']==400 and a['loop'] is False
 assert a['anchorTopLeft']==[556,1217] and a['exportCanvasSize']==[1344,1344] and a['sourceNativeCanvas']==[1254,1254]
 master=ROOT/p['approvedMaster']['path'];formal=ROOT/p['formalApprovedMaster']['path']
 assert sha(master)==p['approvedMaster']['sha256']=='cd4b12cd9807f0d21f671e70bef58f611cde825f7e32467a72c90a0d6088be11'
 assert sha(formal)==p['formalApprovedMaster']['sha256']=='67ae7ba6c1a9e79c6f079386de38c683af9da61923f00241ffb726b5b54ba7a8'
 hashes=[];pixels=[];frames=[];actual_refs=[];changed=[]
 for planned,e in zip(p['frames'],a['frames']):
  src=ROOT/planned['source'];g=read(planned['source']+'.generation.json');ri=read(planned['referenceInputRecord']);receipt=read(g['evidence']['receipt']);call=read(f'records/continuation-20261127/tingfeng-exit-native-frame-{planned["frame"]:02d}-call01.json')
  assert sha(src)==g['sha256']==e['source']['sha256']==sha(Path(receipt['nativeCacheFile']))
  assert receipt['captureSameExec'] and call['success'] and call['status']=='success'
  assert g['actualModel'] is None and g['actualQuality'] is None and g['actualPrompt']==(ROOT/planned['prompt']).read_text(encoding='utf-8')
  assert sha(ROOT/planned['prompt'])==planned['promptSha256']==g['promptSha256']
  assert len(g['references'])==1 and g['references']==ri['referenceImages']
  ref=g['references'][0];assert ref['sha256']==sha(master) and ref['path']==p['approvedMaster']['path'] and ref['actuallyViewedBeforeCall'] and ref['actuallyAttached'] and Path(ref['absolutePath']).is_absolute()
  assert g['submittedParameters']==dict(transparent_background=True,referenced_image_paths=[str(master)])
  im=Image.open(src);im.load();assert im.mode=='RGBA' and im.size==(1254,1254);hashes.append(sha(src));pixels.append(hashlib.sha256(im.tobytes()).hexdigest())
  expected=im.copy();alpha=im.getchannel('A');count=sum(alpha.histogram()[1:9]);expected.putalpha(alpha.point(lambda v:0 if v<=8 else v))
  padded=Image.new('RGBA',(1344,1344));padded.paste(expected,(45,45));delivered=Image.open(ROOT/OUT/e['file']);delivered.load();assert delivered.mode=='RGBA' and delivered.size==(1344,1344) and delivered.tobytes()==padded.tobytes()
  assert e['registration']['sourceScale']==1 and e['registration']['sourceOffset']==[45,45] and e['registration']['perFrameTranslation']==[0,0] and e['registration']['perFrameTrim'] is False
  assert sha(ROOT/OUT/e['file'])==e['sha256'];frames.append(delivered);changed.append(count);actual_refs.append(dict(frame=planned['frame'],absolutePath=ref['absolutePath'],sha256=ref['sha256'],purpose=ref['role']))
 assert len(set(hashes))==len(set(pixels))==6
 atlas=Image.open(ROOT/OUT/'atlas.png');assert atlas.mode=='RGBA' and atlas.size==(4080,2720);mp=read(OUT+'/atlas.json');assert mp['rotation'] is False and mp['trim'] is False
 for frame,e,m in zip(frames,a['frames'],mp['frames']):
  x,y,w,h=e['atlasRectTopLeft'];assert m['rect']==[x,y,w,h] and atlas.crop((x,y,x+w,y+h)).tobytes()==frame.tobytes()
 gifs=[]
 for theme in ['light','dark']:
  for size in [512,128]:
   path=f'{OUT}/previews/exit-{theme}-{size}.gif';gif=Image.open(ROOT/path);assert gif.n_frames==6 and gif.size==(size,size);timings=[]
   for i in range(6):gif.seek(i);timings.append(gif.info['duration'])
   assert timings==a['durationsMs'];gifs.append(dict(file=path,frameCount=6,durationsMs=timings,totalDurationMs=sum(timings),sha256=sha(ROOT/path)))
 page=ROOT/OUT/'previews/index.html';doc=page.read_text(encoding='utf-8');links=re.findall(r'(?:href|src)=[\"\x27]([^\"\x27]+)[\"\x27]',doc)
 assert all((page.parent/unquote(html.unescape(link))).is_file() for link in links)
 assert 'length:6' in doc and 'if(t<560)' in doc and 't>=400' in doc and 'index=5' in doc
 assert all(x['userReviewConfirmed'] is False and x['unityValidation']=='not_started' for x in [a,q,review,*review['actions']])
 for e in measure['protectedSourceHashes']:assert sha(ROOT/e['path'])==e['sha256']
 result=dict(entityId=a['entityId'],actionId='exit',verifiedAt=datetime.now(timezone.utc).isoformat(),scope='Independent read-only verification of six direct-AI source drawings, provenance and complete candidate package. No Git or acceptance changes.',status='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started',checks=dict(sixDistinctNative1254RGBASourceFiles=True,allNativeCacheCopiesByteIdentical=True,allReferencePromptReceiptHashesVerified=True,allSourceGenerationsCapturedSameExec=True,sixSuccessfulRealAttemptsNoRetries=True,acceptedNativeMasterPrimaryActuallyViewedAttachedEveryFrame=True,modelAndQualityUndisclosedNull=True,delivery1344OnlyUniformAlphaLE8And45pxPadding=True,sourceRGBAndAlphaAbove8Preserved=True,noPerFrameTranslationScaleFitRotationMirroring=True,fixedLogicalRoot556x1217=True,atlas4080x2720AllSlicesPixelIdentical=True,fourGifsSixFramesExact560ms=True,event400IsFrame6Start=True,clipLoopFalse=True,allHTMLStaticLinksExist=True,protectedNativeProvenanceHashesUnchanged=True),sourceSHA256=hashes,alphaCleanupChangedPixelCounts=changed,actualReferenceImagesByFrame=actual_refs,gifChecks=gifs,verifiedStaticHTMLLinks=len(links),visualAcceptance=False,visualLimits='Actual static source/contact/grid/512+128 light-dark inspection recorded; subjective original-speed user playback, anatomy/volume/contact/weapon continuity, ICC/sRGB verification and Unity integration remain pending.',warnings=q['warnings'],allGameArtComplete=False)
 path=ROOT/FINAL;path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(report=FINAL,frameCount=6,sourceCount=6,totalDurationMs=560,events=a['events'],warnings=len(q['warnings']),checks=len(result['checks']),status=result['status']),ensure_ascii=False))
if __name__=='__main__':main()
