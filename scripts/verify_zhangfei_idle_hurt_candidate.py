"""Independent provenance/pixel/timing/link verification; writes own QA only."""
import hashlib,html,json,re
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import unquote
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];REC='records/continuation-20261127';EID='classic-sanguo-zhangfei';QA='qa/continuation-20261127'
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def write(p,d):(ROOT/p).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def stamp():return datetime.now(timezone.utc).isoformat()
def main():
 root=read(f'{REC}/zhangfei-registration-plan.json');assert root['sourceAnchorTopLeft']==[661,1187] and root['anchorTopLeft']==[706,1232] and root['actualBootGridViewed']
 assert sha(f'{REC}/zhangfei-registration-plan.json')=='0200758671baa32b42515096f31f6ef6c5cf0bb1c3d7f5a7ad8748473c772783'
 native=root['nativeMaster']['path'];formal=root['formalApprovedMaster']['path'];assert sha(native)==root['nativeMaster']['sha256'] and sha(formal)==root['formalApprovedMaster']['sha256']
 all_caches=[];all_native_pixels=[];reports=[]
 for action,durations,loop,events in [('idle',[500,420,180,500],True,[]),('hurt',[70,90,100,140],False,[dict(name='custom:recoil',atMs=160)])]:
  base=f'delivery/animations/{EID}/front3q/{action}';prefix=f'{QA}/zhangfei-{action}';plan=read(f'{REC}/zhangfei-{action}-native-plan.json');anim=read(base+'/animation.json');amap=read(base+'/atlas.json');timing=read(base+'/timing.json');ev=read(base+'/events.json');measure=read(prefix+'-native-measurements.json');refs=read(f'{REC}/zhangfei-{action}-reference-list.json');obs=read(prefix+'-manual-observation.json')
  assert obs['actuallyInspectedNativeContactAndBootGrid'] and obs['sourceAnchorTopLeft']==[661,1187]
  assert anim['frameCount']==4 and anim['durationsMs']==durations and anim['totalDurationMs']==sum(durations) and anim['loop'] is loop and anim['events']==events and anim['anchorTopLeft']==[706,1232]
  assert not anim['userReviewConfirmed'] and anim['unityValidation']=='not_started' and anim['status']=='candidate_pending_user_review'
  assert timing['durationsMs']==durations and timing['frameStartsMs']==[sum(durations[:i]) for i in range(4)] and timing['totalDurationMs']==sum(durations) and timing['loop'] is loop and ev['events']==events and ev['eventAtFrameIndex']==(2 if events else None)
  assert sha(plan['registrationPlan'])==plan['registrationPlanSha256'] and sha(native)==plan['approvedMaster']['sha256'] and sha(formal)==anim['approvedMaster']['sha256']
  for p in measure['protectedSourceHashes']:assert sha(p['path'])==p['sha256']
  atlas=Image.open(ROOT/base/'atlas.png');atlas.load();assert atlas.mode=='RGBA' and atlas.size==(2720,2720) and sha(base+'/atlas.png')==amap['sha256'];rows=[];captures=[]
  for i,(a,p,r) in enumerate(zip(anim['frames'],plan['frames'],refs['frames'])):
   source=p['source'];g=read(source+'.generation.json');receipt=read(g['evidence']['receipt']);ri=read(p['referenceInputRecord']);cache=Path(receipt['nativeCacheFile']);file=base+'/'+a['file']
   assert sha(source)==g['sha256']==a['source']['sha256']==hashlib.sha256(cache.read_bytes()).hexdigest()
   assert g['actualPrompt']==(ROOT/p['prompt']).read_text(encoding='utf-8') and sha(p['prompt'])==g['promptSha256']==p['promptSha256']
   assert len(g['references'])==1 and g['references']==ri['referenceImages']==r['references'];ref=g['references'][0]
   assert ref['path']==native and ref['sha256']==sha(native) and ref['actuallyViewedBeforeCall'] and ref['actuallyAttached'] and ref['absolutePath']==str(ROOT/native)
   assert g['submittedParameters']==dict(transparent_background=True,referenced_image_paths=[str(ROOT/native)]) and receipt['actualArguments']==g['submittedParameters']|dict(prompt=g['actualPrompt'])
   assert receipt['target']==source and receipt['nativeCacheFile']==g['evidence']['nativeCacheFile'] and receipt['frame']==i+1
   if action=='idle' and i==0:assert receipt['captureSameExec'] is False and receipt['captureRecoveryNote'] and g['evidence']['captureSameExec'] is False
   else:assert receipt['captureSameExec'] is True
   assert g['actualModel'] is None and g['actualQuality'] is None
   src=Image.open(ROOT/source);src.load();fr=Image.open(ROOT/file);fr.load();assert src.size==(1254,1254) and src.mode=='RGBA' and fr.size==(1344,1344) and fr.mode=='RGBA' and sha(file)==a['sha256']
   core=fr.crop((45,45,1299,1299));assert core.convert('RGB').tobytes()==src.convert('RGB').tobytes();assert core.getchannel('A').tobytes()==src.getchannel('A').point(lambda v:0 if v<=8 else v).tobytes()
   for box in [(0,0,1344,45),(0,1299,1344,1344),(0,45,45,1299),(1299,45,1344,1299)]:
    pad=fr.crop(box);assert pad.tobytes()==bytes(pad.width*pad.height*4)
   x,y,w,h=amap['frames'][i]['rect'];assert amap['frames'][i]['rect']==a['atlasRectTopLeft'] and w==h==1344 and atlas.crop((x,y,x+w,y+h)).tobytes()==fr.tobytes()
   assert a['registration']['sourceOffset']==[45,45] and a['registration']['sourceScale']==1 and a['registration']['perFrameTranslation']==[0,0] and a['registration']['anchorTopLeft']==[706,1232]
   all_caches.append(str(cache));all_native_pixels.append(hashlib.sha256(src.tobytes()).hexdigest());captures.append(dict(frame=i+1,captureSameExec=receipt['captureSameExec'],receipt=g['evidence']['receipt'],sameReturnedNativeCacheSHA256Verified=True))
   rows.append(dict(frame=i+1,source=source,nativeSha256=sha(source),delivery=file,deliverySha256=sha(file),nativeRGBUnchanged=True,alphaOnlyLe8Cleared=True,zeroRGBA45PaddingOnly=True,atlasSlicePixelExact=True))
  gifs=[]
  for theme in ['light','dark']:
   for size in [512,128]:
    f=base+f'/previews/{action}-{theme}-{size}.gif'
    with Image.open(ROOT/f) as im:
     assert im.n_frames==4 and im.size==(size,size);actual=[]
     for i in range(4):im.seek(i);actual.append(im.info['duration'])
     assert actual==durations and im.info['loop']==0
    gifs.append(dict(path=f,sha256=sha(f),durationsMs=actual,previewRepeats=True,clipLoop=loop))
  page=ROOT/base/'previews/index.html';doc=page.read_text(encoding='utf-8');links=re.findall(r'(?:href|src)=[\"\x27]([^\"\x27]+)[\"\x27]',doc);assert all((page.parent/unquote(html.unescape(t))).is_file() for t in links)
  assert 'requestAnimationFrame' in doc and 'const durations='+json.dumps(durations) in doc and 'total='+str(sum(durations)) in doc
  viewed=[base+'/previews/contact-light-dark.png',base+'/previews/contact-128-light-dark.png']
  notes=['Actually tools.view_image opened exported512and128light/dark contacts after packaging. Full body, silver snake-spear tip, bun, headband tails, jade ferrule and both boots remain visible. Same Daoist Q original purple/ivory/gold/jade identity and right-hand viewer-left spear ownership retained.','128px contact preserves stocky silhouette, distinctive tall wavy blade, moustache/beard and purple headband; tiny gold cloud motifs and jade/bead details naturally merge at display size.','No obvious opaque rectangular background or cut-off extremity observed on either light/dark exported contact. Source alpha1..8 remains untouched in native; delivery clears only those faint pixels.','Actual review was static contact and native boot grid. GIF dimensions, all frame durations and loop encoding were inspected as file data. No original-speed playback, browser, GUI or Unity run claimed.']
  if action=='idle':notes+=['Inhale shoulder/chest change is small; blink closes both eyelids. Exhale/forward4to1seam and painted headband/prop/detail continuity need original-speed whole-action user review.']
  else:notes+=['Impact hunch and closed-eye recoil are distinct; frame3 partially reopens eyes/relaxes hand and frame4 smiles. True backward torso articulation and head/body/weapon consistency need original-speed whole-action user review.']
  observation=prefix+'-delivery-observation.json';write(observation,dict(entityId=EID,actionId=action,recordedAt=stamp(),actuallyViewed=True,outputContactsActuallyViewed=True,viewTool='tools.view_image',actualViewedFiles=[dict(path=f,sha256=sha(f)) for f in viewed],notes=notes,userReviewConfirmed=False,unityValidation='not_started',originalSpeedPlaybackActuallyExecuted=False))
  report=dict(entityId=EID,actionId=action,animation=base+'/animation.json',animationSha256=sha(base+'/animation.json'),sourceCount=4,rows=rows,captureEvidence=captures,gifs=gifs,htmlStaticLinksVerified=len(links),singleShotHTMLRuntimeActuallyExecuted=False,postPackageVisualObservation=observation,warningCount=len(anim['warnings']),warnings=anim['warnings'],userReviewConfirmed=False,unityValidation='not_started',newAcceptedActions=0)
  reports.append(report)
  q=read(prefix+'-candidate.json');q.update(finalTechnicalVerification=f'{REC}/zhangfei-idle-hurt-final-audit.json',postPackageVisualObservation=observation);q['technicalChecks'].update(nativeRGBUnchanged=True,zeroTransparentPaddingVerified=True,separateTimingAndEventsFilesVerified=True);write(prefix+'-candidate.json',q)
  rpath=f'{REC}/review-zhangfei-{action}-items.json';r=read(rpath);r['actions'][0].update(finalTechnicalVerification=f'{REC}/zhangfei-idle-hurt-final-audit.json',postPackageVisualObservation=observation);write(rpath,r)
 assert len(set(all_caches))==len(set(all_native_pixels))==8
 audit=dict(entityId=EID,recordedAt=stamp(),actions=reports,sourceCount=8,distinctNativeCachePaths=8,distinctNativePixelHashes=8,sourceCaptures=dict(strictSameExecCount=7,recoveredSameNativeResultCount=1,recoveredFrame='idle01',regeneratedFrames=0),transformations='Only uniform alpha<=8to0 with nativeRGB unchanged, then45pxzeroRGBApadding. No per-frame fit, translation, scale, mirror, rotation or warp.',registration=f'{REC}/zhangfei-registration-plan.json',registrationSha256=sha(f'{REC}/zhangfei-registration-plan.json'),sourceAnchorTopLeft=[661,1187],anchorTopLeft=[706,1232],packagingGenerationCalls=0,sharedInventoryModified=False,actionContractModified=False,originalClassicPackageModified=False,gitTouched=False,status='candidate_pending_user_review',newAcceptedActions=0,allGameArtComplete=False,userReviewConfirmed=False,unityValidation='not_started',originalSpeedMotionAcceptance=False)
 write(f'{REC}/zhangfei-idle-hurt-final-audit.json',audit)
 lines=['# 张飞待机/受击候选：完整WARN记录','','以下为发布QA中的原文 id、value、threshold、files。候选未获用户整段验收，Unity未开始。']
 for r in reports:
  lines+=['',f'## {r["actionId"]} · {r["warningCount"]} WARN','']
  for w in r['warnings']:lines+=['```json',json.dumps(w,ensure_ascii=False,indent=2),'```','']
 (ROOT/f'{REC}/zhangfei-idle-hurt-warnings.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 print(json.dumps(dict(audit=f'{REC}/zhangfei-idle-hurt-final-audit.json',sha256=sha(f'{REC}/zhangfei-idle-hurt-final-audit.json'),sourceCount=8,distinctNativeCachePaths=8,warnings=[r['warningCount'] for r in reports],newAcceptedActions=0,userReviewConfirmed=False,unityValidation='not_started'),ensure_ascii=False))
if __name__=='__main__':main()
