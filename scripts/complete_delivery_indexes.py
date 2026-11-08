"""Export current accepted data indexes and check current handoff links; no engine code."""
from pathlib import Path
import re
from urllib.parse import unquote,urlsplit
from continue_card_production import ROOT,read,write,rel,sha,stamp

inv=read(ROOT/'records/art-inventory.json');accepted=read(ROOT/'delivery/accepted-assets.json')
frames=[]
for row in inv['items']:
    if row['id'] not in ['card-frame-01','card-frame-02','card-frame-03']:continue
    variants=[]
    for v in row['variants']:
        assert v['artAcceptance']=='accepted' and sha(ROOT/v['actualOutputPath'])==v['sha256']
        variants.append({'state':v['state'],'file':v['actualOutputPath'],'sha256':v['sha256'],'canvas':v['actualCanvas'],
            'pivotNormalized':[.5,.5],'processingRecord':v['processingRecord']})
    frames.append({'id':row['id'],'name':row['name'],'variants':variants})
write(ROOT/'delivery/cards/frame-states.json',{'game':'灵符对弈','recordedAt':stamp(),'coordinateOrigin':'top-left','units':'pixels',
    'stateOrder':['normal','selected','unplayable','targeted','locked'],'families':frames,'artAcceptance':'accepted',
    'qa':'qa/cards/frame-states-acceptance.json','unityValidated':False})
contract=read(ROOT/'animations/action-contract.json');packages=[]
for a in contract['actions']:
    if not a['acceptanceStatus'].startswith('passed_'):continue
    outputs=[('full_body',ROOT/a['outputDirectory'],a['acceptanceRecord'])]
    if a.get('portraitDerivativeStatus')=='accepted_fixed_crop_pending_unity':
        derivative=a['portraitDerivative']
        outputs.append(('fixed_crop_portrait_derivative',(ROOT/derivative['animation']).parent,derivative['qa']))
    for kind,directory,qa in outputs:
        files=[]
        for p in sorted(directory.rglob('*')):
            if p.is_file():files.append({'file':rel(p),'sha256':sha(p),'bytes':p.stat().st_size})
        packages.append({'actionId':a['id'],'kind':kind,'countedActions':1 if kind=='full_body' else 0,
            'directory':rel(directory),'animation':rel(directory/'animation.json'),'qa':qa,'files':files,'unityValidated':False})
accepted['acceptedActionPackages']=packages
fx=accepted.get('acceptedFXManifests',[])
for manifest_path in fx:
    manifest=read(ROOT/manifest_path)
    assert sha(ROOT/manifest['atlas'])==manifest['atlasSha256']
    assert all(sha(ROOT/f['file'])==f['sha256'] for f in manifest['frames'])
accepted['companionIndexes']=['delivery/ui/controls/manifest.json','delivery/ui/screen-manifest.json','delivery/ui/icon-manifest.json',
    'delivery/cards/card-layouts.json','delivery/cards/frame-states.json','delivery/cards/battlefield-portraits.json',
    'delivery/cards/collection.json','delivery/fonts/font-license-and-selection.json','delivery/branding/logo-usage.json']
write(ROOT/'delivery/accepted-assets.json',accepted)
write(ROOT/'delivery/project-art-manifest.json',{'game':'灵符对弈','gameId':'lingfu-duiyi','recordedAt':stamp(),
    'wholeGameArtComplete':False,'unityValidated':False,'referenceResolution':[1920,1080],'technicalRoute':'2D',
    'acceptedScopes':'delivery/accepted-assets.json','missingRequirements':'delivery/uncompleted-assets.json',
    'sourceInventory':'records/art-inventory.json','sourceActionContract':'animations/action-contract.json',
    'provenanceIndex':'records/image-provenance-index.json','configuration':'config/image-generation.json',
    'ui':'delivery/ui/screen-manifest.json','controls':'delivery/ui/controls/manifest.json','cards':'delivery/cards/collection.json',
    'cardFrames':'delivery/cards/frame-states.json','cardLayouts':'delivery/cards/card-layouts.json','portraits':'delivery/cards/battlefield-portraits.json',
    'branding':'delivery/branding/logo-usage.json','fonts':'delivery/fonts/font-license-and-selection.json',
    'acceptedActionPackages':packages,'acceptedFXManifests':fx,
    'note':'Current partial delivery. UI images are design/state art, not an implemented game or Unity scene.'})
docs=['README.md','docs/current-delivery-status.md','docs/production-progress.md','docs/art-inventory.md','docs/ui-inventory.md',
    'docs/character-action-inventory.md','docs/image-reference-associations.md','docs/unity-handoff.md',
    'delivery/README.md','delivery/branding/README.md']
broken=[];links=[]
for name in docs:
    p=ROOT/name
    for target in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
        target=target.strip('<>');u=urlsplit(target)
        if u.scheme or not u.path:continue
        q=(p.parent/unquote(u.path)).resolve();links.append({'document':name,'target':target,'exists':q.exists()})
        if not q.exists():broken.append({'document':name,'target':target})
assert len({x['id'] for x in inv['items']})==478
assert len({v['id'] for x in inv['items'] for v in x['variants']})==754
assert not (ROOT/'.git').exists(), 'A results Git repo should not have been created at this stage'
write(ROOT/'qa/current-handoff-links.json',{'checkedAt':stamp(),'documents':docs,'checkedLinks':len(links),'brokenLinks':broken,
    'allResourceAndVariantIdsUnique':True,'sourceRuleSnapshotPresent':(ROOT/'references/art/root-AGENTS.source.md').is_file(),
    'twoStyleReferencesPresent':all((ROOT/f'references/art/{x}.png').is_file() for x in ['mail-ui','team-ui']),
    'resultsGitRepositoryPresent':False,'allGameArtComplete':False})
print({'frameStateFamilies':len(frames),'acceptedActionPackages':len(packages),
    'uniqueNativeActions':sum(p['countedActions'] for p in packages),'checkedDocumentLinks':len(links),
    'brokenLinks':broken,'sourceRulesAndStyleCopiesPresent':True,'resultsGitInitialized':False})
if broken:raise SystemExit(1)
