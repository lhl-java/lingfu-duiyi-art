"""Verify saved festive layer packages from independent file reads; no acceptance mutation."""
import hashlib,json,re
from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import unquote
from PIL import Image,ImageChops

ROOT=Path(__file__).resolve().parents[1]
REC='records/continuation-20261127/spring-ui-all-states-v1'
PRE='previews/continuation-20261127/spring-ui-all-states-v1'
QA='qa/continuation-20261127/spring-ui-all-states'
def read(n):return json.loads((ROOT/n).read_text(encoding='utf-8-sig'))
def sha(n):return hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
def main():
 index=read(REC+'/index-v1.json');assert len(index['states'])==248 and len(index['systems'])==53
 checks=[];accepted=0;inputs={};preview_hashes={}
 def check(n,d):
  actual=sha(n);assert actual==d,(n,actual,d);inputs[n]=actual
 for snapshot in index['sourceSnapshots'].values():check(snapshot['file'],snapshot['sha256'])
 chain=read(REC+'/ornament-input-chain-v1.json')
 for e in chain['entries']:
  check(e['file'],e['sha256'])
  for key in ['processingRecord','generationRecord']:
   if key in e:check(e[key],e[key+'Sha256'])
 for s in index['states']:
  check(s['layerManifest'],s['layerManifestSha256']);m=read(s['layerManifest']);assert m['id']==s['id']
  check(m['base']['file'],m['base']['sha256']);check(m['base']['layout'],m['base']['layoutSha256'])
  for snap in m['sourceStateSnapshots'].values():check(snap['file'],snap['sha256'])
  o=m['ornament'];check(o['file'],o['sha256']);check(o['processingRecord'],o['processingRecordSha256']);check(o['provenanceChain'],o['provenanceChainSha256'])
  for r in o['actualAIReferences']:check(r['file'],r['sha256'])
  with Image.open(ROOT/m['base']['file']) as im:base=im.convert('RGBA')
  with Image.open(ROOT/o['file']) as im:deco=im.convert('RGBA')
  if m['maskAppliedToOrnamentRGB']:
   check(m['mask']['file'],m['mask']['sha256']);a=deco.getchannel('A');deco.putalpha(255)
   with Image.open(ROOT/m['mask']['file']) as mm:mask=mm.convert('RGBA').resize(deco.size,Image.Resampling.NEAREST)
   deco=Image.alpha_composite(deco,mask);deco.putalpha(a)
  full=base.copy();full.alpha_composite(deco,tuple(m['slotXYWH'][:2]))
  digest=hashlib.sha256(full.tobytes()).hexdigest();assert digest==m['compositeRGBAPixelSha256']==s['compositeRGBAPixelSha256']
  expected=full.convert('RGB').resize((960,540),Image.Resampling.LANCZOS)
  check(s['preview'],s['previewSha256']);preview_hashes[s['preview']]=s['previewSha256']
  with Image.open(ROOT/s['preview']) as saved:assert saved.size==(960,540) and saved.convert('RGB').tobytes()==expected.tobytes()
  process=read(s['preview']+'.processing.json');assert process['sha256']==s['previewSha256'] and process['layerManifestSha256']==s['layerManifestSha256']
  for parent in process['derivedFrom']:check(parent['path'],parent['sha256'])
  layout=read(m['base']['layout']);alpha=deco.getchannel('A');x,y,_,_=m['slotXYWH'];support=Image.new('L',(1920,1080));support.paste(alpha,(x,y))
  protections=0
  for group in ['textLayers','actions']:
   for p in layout[group]:
    xx,yy,w,h=p['rect'];import math
    assert support.crop((math.floor(xx),math.floor(yy),math.ceil(xx+w),math.ceil(yy+h))).getbbox() is None,(s['id'],group,p)
    protections+=1
  proof=m['inheritedHumanApproval']
  if proof:
   assert s['themeArtAcceptance']=='accepted_festive_composition_art' and m['themePending'] is False
   check(proof['file'],proof['sha256']);check(proof['evidence'],proof['evidenceSha256'])
   with Image.open(ROOT/proof['file']) as reviewed:assert full.tobytes()==reviewed.convert('RGBA').tobytes()
   accepted+=1
  else:assert s['themeArtAcceptance']=='candidate_pending_user_review' and m['themePending'] is True
  assert m['baseArtAcceptance']==s['baseArtAcceptance'] and not m['newImageGeneration']
  checks.append(dict(id=s['id'],layerManifestSha256=s['layerManifestSha256'],previewSha256=s['previewSha256'],
   compositeRGBAPixelSha256=digest,pixelReconstructionMatches=True,protectedTextAndActionRects=protections,
   baseArtAcceptance=s['baseArtAcceptance'],themeArtAcceptance=s['themeArtAcceptance']))
 covered=[]
 for c in index['contacts']:
  check(c['file'],c['sha256']);covered+=c['stateIds'];p=read(c['file']+'.processing.json')
  for parent in p['derivedFrom']:check(parent['path'],parent['sha256'])
 assert len(covered)==248 and set(covered)=={s['id'] for s in index['states']} and len(set(covered))==248
 page=ROOT/PRE/'index.html';html=page.read_text(encoding='utf-8');payload=re.search(r'<script type="application/json" id="data">(.*?)</script>',html,re.S).group(1);data=json.loads(payload)
 assert len(data['systems'])==53 and sum(len(g['states']) for g in data['systems'])==248
 assert [s['id'] for g in data['systems'] for s in g['states']]==[s['id'] for g in index['systems'] for s in g['states']]
 for target in re.findall(r'href="([^"]+)"',html):
  if target.startswith(('http:','https:','#')):continue
  assert (page.parent/unquote(target)).resolve().is_file(),target
 # Dynamic state URLs use the same explicit project paths verified above.
 for s in index['states']:
  assert (page.parent/'../../..'/s['preview']).resolve()==(ROOT/s['preview']).resolve()
  assert (page.parent/'../../..'/s['layerManifest']).resolve()==(ROOT/s['layerManifest']).resolve()
 assert accepted==8
 for n,d in inputs.items():assert sha(n)==d,'Changed during verification: '+n
 output=ROOT/QA/'verification-v1.json';assert not output.exists(),'Preserve verification snapshot'
 report=dict(schema='lingfu-duiyi.spring-ui-all-states-verification.v1',checkedAt=datetime.now(timezone.utc).isoformat(),
  counts=index['counts'],statesReconstructed=248,previewPixelsCompared=248,exactInheritedHumanApprovals=8,
  staticLocalLinksChecked=True,dynamicStatePathsChecked=248,contactsCoverageChecked=248,
  inputsChecked=len(inputs),checks=checks,sourceInputs=[dict(path=n,sha256=d) for n,d in sorted(inputs.items())],
  errors=[],noNewHumanApprovals=True,noGUI=True,noGitOperations=True,allGameArtComplete=False,
  limitations=['HTML syntax is checked separately; no browser or engine execution.', 'Human visual approval remains8/248.','Original base dependencies remain separate and67bases are unaccepted.'])
 output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(dict(report=str(output),statesReconstructed=248,exactInherited=8,inputsChecked=len(inputs),errors=0),ensure_ascii=False))
if __name__=='__main__':main()
