"""Independent non-Git evidence and pixel audit of the owned Songwen attack candidate."""
import argparse,hashlib,html,json,re
from pathlib import Path
from urllib.parse import unquote
from datetime import datetime,timezone
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
REC='records/continuation-20261127';PFX='qa/continuation-20261127/minion03-attack'
OUT='delivery/animations/collectible-f01-minion-03/front3q/attack';PLAN=REC+'/minion03-attack-native-plan.json'
AUDIT=REC+'/minion03-attack-final-audit.json';OWNED=REC+'/minion03-attack-owned-files.json'
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def audit():
 p=read(PLAN);a=read(OUT+'/animation.json');q=read(PFX+'-candidate.json');obs=read(PFX+'-manual-observation.json');m=read(PFX+'-native-measurements.json');r=read(REC+'/minion03-attack-reference-list.json');review=read(REC+'/review-minion03-attack-items.json')
 assert a['frameCount']==6 and a['durationsMs']==[100,140,70,90,100,140] and a['totalDurationMs']==640 and a['events']==[dict(name='hit',atMs=240)] and a['loop'] is False
 assert a['anchorTopLeft']==[665,1261] and p['sourceAnchorTopLeft']==[620,1216]
 assert len(a['frames'])==len(p['frames'])==len(r['frames'])==6
 assert sha(p['approvedMaster']['path'])==p['approvedMaster']['sha256']=='0e065e7bb4c0ab46db07f181fee3bcfd28c8afb5cd13141a18239c2c6aac59f1'
 assert sha(p['formalApprovedMaster']['path'])==p['formalApprovedMaster']['sha256']=='d9a46566ac1cd6ce8f0b69cecede87fcf40533feeea49aa7b10b1cef3ab04331'
 for d in [a,q,obs,review,review['actions'][0]]:assert d['userReviewConfirmed'] is False and d['unityValidation']=='not_started'
 assert a['status']==q['status']==review['actions'][0]['status']=='candidate_pending_user_review'
 assert obs['actuallyInspectedNativeContactAndBootGrid'] and obs['packagedContactInspection']['subjectivePlaybackAcceptance'] is False
 for protected in m['protectedSourceHashes']:assert sha(protected['path'])==protected['sha256']
 hashes=[];proof=[];atlas=Image.open(ROOT/OUT/'atlas.png');slices=read(OUT+'/atlas.json');assert atlas.size==(4096,2736)
 for n,(f,e,ref) in enumerate(zip(p['frames'],a['frames'],r['frames']),1):
  source=f['source'];g=read(source+'.generation.json');native=Image.open(ROOT/source);native.load();fr=Image.open(ROOT/OUT/e['file']);fr.load()
  assert native.size==(1254,1254) and native.mode=='RGBA' and fr.size==(1344,1344) and fr.mode=='RGBA'
  assert g['sha256']==sha(source)==ref['outputSourceSha256'];hashes.append(sha(source))
  assert g['actualModel'] is None and g['actualQuality'] is None and g['promptSha256']==sha(f['prompt']) and g['actualPrompt']==(ROOT/f['prompt']).read_text(encoding='utf-8')
  refs=g['references'];assert len(refs)==1 and refs[0]['sha256']==sha(p['approvedMaster']['path']) and refs[0]['actuallyAttached'] and refs[0]['actuallyViewedBeforeCall']
  assert refs[0]['path']==p['approvedMaster']['path'] and Path(refs[0]['absolutePath']).is_absolute() and g['submittedParameters']['referenced_image_paths']==[refs[0]['absolutePath']]
  assert g['references']==read(f['referenceInputRecord'])['referenceImages']==ref['references']
  receipt=read(g['evidence']['receipt']);cache=Path(receipt['nativeCacheFile']);assert hashlib.sha256(cache.read_bytes()).hexdigest()==sha(source) and receipt['captureSameExec'] is True
  call=read(f'{REC}/minion03-attack-native-frame-{n:02d}-call01.json');assert call['status']=='success_native_copied' and call['sha256']==sha(source)
  crop=fr.crop((45,45,1299,1299));assert crop.convert('RGB').tobytes()==native.convert('RGB').tobytes()
  alpha=native.getchannel('A').point(lambda v:0 if v<=8 else v);assert crop.getchannel('A').tobytes()==alpha.tobytes()
  for box in [(0,0,1344,45),(0,1299,1344,1344),(0,45,45,1299),(1299,45,1344,1299)]:assert fr.crop(box).getchannel('A').getbbox() is None
  x,y,w,h=e['atlasRectTopLeft'];assert atlas.crop((x,y,x+w,y+h)).tobytes()==fr.tobytes()
  assert slices['frames'][n-1]['rect']==e['atlasRectTopLeft'] and e['registration']['anchorTopLeft']==[665,1261] and e['registration']['perFrameTranslation']==[0,0] and e['registration']['sourceScale']==1
  proof.append(dict(frame=n,source=source,sha256=sha(source),nativeCanvas=list(native.size),delivery=OUT+'/'+e['file'],deliverySha256=sha(OUT+'/'+e['file']),nativeRGBUnchanged=True,alphaExactLe8Rule=True,uniformPaddingOnly=True,atlasSlicePixelExact=True,actualRefAbsolutePath=refs[0]['absolutePath']))
 assert len(set(hashes))==6
 gifproof=[]
 for theme in ['light','dark']:
  for size in [512,128]:
   path=OUT+f'/previews/attack-{theme}-{size}.gif';im=Image.open(ROOT/path);assert im.n_frames==6 and im.size==(size,size);dur=[]
   for i in range(6):im.seek(i);dur.append(im.info['duration'])
   assert dur==[100,140,70,90,100,140];gifproof.append(dict(file=path,frameCount=im.n_frames,durationsMs=dur,totalDurationMs=sum(dur),sha256=sha(path)))
 for file,sz in [('contact-light-dark.png',(3072,1100)),('contact-128-light-dark.png',(768,320))]:assert Image.open(ROOT/OUT/'previews'/file).size==sz
 page=ROOT/OUT/'previews/index.html';doc=page.read_text(encoding='utf-8');links=re.findall(r'(?:href|src)=[\"\x27]([^\"\x27]+)[\"\x27]',doc)
 assert all((page.parent/unquote(html.unescape(t))).is_file() for t in links)
 for fragment in ['const durations=[100,140,70,90,100,140]','length:6','t>=240','t<640','[665,1261]']:assert fragment in doc
 assert q['warnings']==a['warnings']==review['actions'][0]['warnings'] and len(q['warnings'])==17
 data=dict(entityId=p['entityId'],actionId='attack',recordedAt=datetime.now(timezone.utc).isoformat(),status='candidate_pending_user_review',artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started',scope='Only this owned six-frame Songwen attack candidate; no Git/index/shared inventory writes.',artSource='host_image',route='builtin_image_gen',actualModel=None,actualQuality=None,animation=OUT+'/animation.json',animationSha256=sha(OUT+'/animation.json'),qa=PFX+'-candidate.json',referenceList=REC+'/minion03-attack-reference-list.md',sourceCount=6,frameCount=6,durationsMs=a['durationsMs'],totalDurationMs=640,events=a['events'],anchorTopLeft=a['anchorTopLeft'],technicalChecks=dict(sixDistinctNative1254RGBA=True,sourceAndCacheHashesMatch=True,everyReferenceActuallyViewedAndAttached=True,allPromptAndReferenceHashesMatch=True,nativeRGBUnchanged=True,onlyAlphaLe8And45pxPadding=True,noPerFrameFitTranslationScale=True,fixedRootForEveryFrame=True,atlasExactSlices=True,fourGifsExactTiming=True,HTMLSingleShotLinksAndTiming=True,actualNativeAndDeliveryContactInspectionRecorded=True,allProtectedSourceHashesUnchanged=True),perFrameProof=proof,gifProof=gifproof,htmlStaticLinkCount=len(links),warningCount=len(q['warnings']),warnings=q['warnings'],realTimeSubjectivePlaybackAcceptance=False,allGameArtComplete=False,remaining=['User original-speed complete-action acceptance','Any source redraw corrections determined by human review','Unity import and actual runtime validation'],gitOperationsPerformed=False,globalFilesMutated=False)
 (ROOT/AUDIT).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(audit=AUDIT,sha256=sha(AUDIT),technicalAuditComplete=True,warningCount=17,artAcceptance=data['artAcceptance']),ensure_ascii=False))
def owned():
 d=read(OWNED);assert d['fileCount']==len(d['files']);assert all(sha(f['path'])==f['sha256'] for f in d['files']);assert all(sha(f['path'])==f['sha256'] for f in d['dependencies']);assert any(f['path']==AUDIT for f in d['files']);assert any(f['path']==REC+'/minion03-attack-handoff.md' for f in d['files']);print(json.dumps(dict(owned=OWNED,fileCount=d['fileCount'],sha256=sha(OWNED),allOwnedHashesVerified=True),ensure_ascii=False))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['audit','owned']);a=p.parse_args();audit() if a.mode=='audit' else owned()
