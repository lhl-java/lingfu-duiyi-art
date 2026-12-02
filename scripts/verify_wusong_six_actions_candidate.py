"""Clone-recoverable source/ref/alpha-padding/atlas/timing checks; no acceptance."""
import argparse,hashlib,json,re
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import unquote
from PIL import Image
from package_wusong_six_actions_candidate import ROOT,SPECS,paths,protected,read,write,sha,clean,ANCHOR,MASTER,FORMAL
REG='records/continuation-20261127/wusong-registration-plan.json';REGSHA='aa09a183cc83524077792e8a80b5335c5a95c224d3cb2cfb8b5fe702bdd3f13a'
p=argparse.ArgumentParser();p.add_argument('action',choices=['enter','attack','exit']);args=p.parse_args();action=args.action;spec=SPECS[action];ps=paths(action)
assert sha(REG)==REGSHA
m=read(ps['measure']);a=read(ps['output']+'/animation.json');plan=read(ps['plan']);refs=read(ps['refs']);view=read(ps['prefix']+'-preview-view-observation.json')
assert view['actuallyViewedContacts'] and not view['originalSpeedPlaybackActuallyViewed']
assert protected(action)==m['protectedSourceHashes'] and plan['sharedRootRegistrationSha256']==REGSHA
assert a['entityId']=='classic-shuihu-wusong' and a['durationsMs']==spec['durations'] and a['totalDurationMs']==sum(spec['durations']) and a['events']==spec['events'] and a['loop']==spec['loop']
assert a['sharedRootRegistrationSha256']==REGSHA and a['anchorTopLeft']==ANCHOR and a['frameCount']==6
assert a['userReviewConfirmed'] is False and a['releaseReady'] is False and a['unityValidation']=='not_started'
assert sha(MASTER)=='a4170ec838d07c51404961a875c64c5b5af7c0f7be1b4bcc6a293bf9d9c33b3f' and sha(FORMAL)=='bbdaf45487e90c26dbf2650168796f02a3397c31e17cb73f656c22acef1dd091'
hashes=[];pixels=[]
with Image.open(ROOT/ps['output']/'atlas.png') as atlas:
 assert atlas.size==(4080,2720) and atlas.mode=='RGBA'
 for f,e,mm,rr in zip(plan['frames'],a['frames'],m['frames'][1:],refs['frames']):
  g=read(f['source']+'.generation.json');rc=read(g['evidence']['receipt']);ri=read(f['referenceInputRecord']);call=read(f'records/continuation-20261127/wusong-{action}-native-frame-{f["frame"]:02d}-call01.json')
  assert sha(f['source'])==g['sha256']==e['source']['sha256']==mm['sha256']==rc['sourceSha256']==call['sourceSha256']
  assert sha(f['source']+'.generation.json')==e['source']['generationRecordSha256']
  assert g['references']==ri['referenceImages']==rr['references'] and len(g['references'])==1
  ref=g['references'][0];assert ref['path']==MASTER and ref['actuallyViewedBeforeCall'] and ref['actuallyAttached'] and sha(ref['path'])==ref['sha256'] and Path(ref['absolutePath']).is_absolute()
  assert g['actualPrompt']==(ROOT/f['prompt']).read_text(encoding='utf-8') and sha(f['prompt'])==g['promptSha256']==f['promptSha256']
  assert sha(ps['plan'])==g['generationPlanSha256']
  assert g['submittedParameters']==dict(transparent_background=True,referenced_image_paths=[ref['absolutePath']])
  assert rc['target']==f['source'] and rc['captureSameExec'] is True and g['actualModel'] is None and g['actualQuality'] is None and call['status']=='success'
  with Image.open(ROOT/f['source']) as src,Image.open(ROOT/ps['output']/e['file']) as out:
   assert src.size==(1254,1254) and src.mode=='RGBA' and out.size==(1344,1344) and out.mode=='RGBA'
   assert out.crop((45,45,1299,1299)).tobytes()==clean(src).tobytes()
   for box in [(0,0,1344,45),(0,1299,1344,1344),(0,45,45,1299),(1299,45,1344,1299)]:assert out.crop(box).getchannel('A').getbbox() is None
   x,y,w,h=e['atlasRectTopLeft'];assert atlas.crop((x,y,x+w,y+h)).tobytes()==out.tobytes()
   hashes.append(sha(f['source']));pixels.append(hashlib.sha256(src.tobytes()).hexdigest())
  assert Path(rr['outputSourceAbsolutePath']).is_absolute() and Path(rr['deliveryFrameAbsolutePath']).is_absolute() and rr['referenceComposite'] is None
assert len(set(hashes))==len(set(pixels))==6
otherhash=[]
for otheraction in ['idle','hurt','enter','attack','exit']:
 if otheraction!=action:
  for q in (ROOT/f'animations/classic-shuihu-wusong/front3q/{otheraction}/source').glob('*.png'):otherhash.append(hashlib.sha256(q.read_bytes()).hexdigest())
assert not set(hashes)&set(otherhash)
prior=read('records/continuation-20261127/wusong-six-prior-owned-frozen-baseline.json')
for old in prior['priorOwned']:
 assert sha(old['path'])==old['sha256']
 for row in read(old['path'])['files']:assert sha(row['path'])==row['sha256']
for theme in ['light','dark']:
 for size in [512,128]:
  with Image.open(ROOT/ps['output']/f'previews/{action}-{theme}-{size}.gif') as gif:
   assert gif.n_frames==6 and gif.size==(size,size);dur=[]
   for i in range(6):gif.seek(i);dur.append(gif.info['duration'])
   assert dur==spec['durations']
if spec['events']:assert sum(spec['durations'][:spec['eventFrame']])==spec['event']['atMs']
page=ROOT/ps['output']/'previews/index.html';doc=page.read_text(encoding='utf-8');links=re.findall(r'(?:href|src)=[\"\x27]([^\"\x27]+)[\"\x27]',doc);assert all((page.parent/unquote(t)).is_file() for t in links)
for bad in ['zhugeliang','ZhugeLiang','诸葛亮','羽扇','[631,1261]','[586,1216]','关羽','张飞']:
 assert bad not in json.dumps(a,ensure_ascii=False) and bad not in doc
report=dict(entityId='classic-shuihu-wusong',actionId=action,recordedAt=datetime.now(timezone.utc).isoformat(),technicalChecksPassed=True,sourceCount=6,nativeSourceSHA256=hashes,sharedFrozenRegistrationSHA256=REGSHA,nativeInputsUnchanged=True,sourceGenReceiptCallAndPromptHashesVerified=True,hostCacheRequiredForCloneRecovery=False,allReferencesActuallyViewedAttachedAndHashVerified=True,allNativeAlphaAbove8MarginsAtLeast24=all(x['requested24pxMarginSatisfied'] for x in m['frames'][1:]),uniformAlphaLE8And45PaddingPixelExact=True,atlasSlicesPixelExact=True,allEarlierIdleHurtOwnedHashesUnchanged=True,fourGIFsIntegerTimingVerified=True,correctActionLoopVerified=True,eventAtCorrectFrameStart=True,allHTMLStaticLinksExist=True,postPackageContactsActuallyViewed=True,originalSpeedPlaybackActuallyViewed=False,warningsRetainedFromCandidate=a['warnings'],status='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started',releaseReady=False)
write(ps['prefix']+'-final-verification.json',report);print(json.dumps(dict(action=action,checksPassed=True,sourceCount=6,verification=ps['prefix']+'-final-verification.json',warnings=len(a['warnings']),releaseBlockerCount=a['releaseBlockerCount'])))
