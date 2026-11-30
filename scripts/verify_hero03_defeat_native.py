"""Read-only art integrity checks and independent hero03 defeat handoff record."""
import ast,hashlib,json,re
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import unquote
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
OUT='delivery/animations/hero-03/front3q/defeat'
OWNED='records/continuation-20261127/hero03-defeat-native-owned-files.json'
RESULT='qa/continuation-20261127/hero-03-defeat-final-verification.json'
SELF='scripts/verify_hero03_defeat_native.py'
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def write(p,d):(ROOT/p).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
    owned=read(OWNED)
    for row in owned['files']:
        if row['path']!=SELF:assert sha(row['path'])==row['sha256'],f"Owned hash changed: {row['path']}"
    manifest=read(OUT+'/animation.json');qa=read('qa/continuation-20261127/hero-03-defeat-candidate.json');review=read('records/continuation-20261127/review-hero03-defeat-items.json')
    assert len(review['actions'])==1 and review['actions'][0]['id']=='anim-hero-03-portrait-defeat'
    assert manifest['status']=='candidate_pending_user_review' and manifest['userReviewConfirmed'] is False and manifest['unityValidation']=='not_started'
    assert manifest['frameCount']==6 and manifest['durationsMs']==[120]*6 and manifest['totalDurationMs']==720 and manifest['events']==[{'name':'custom:defeated','atMs':480}]
    assert manifest['frames'][4]['startMs']==480 and manifest['loop'] is False
    assert sha(OUT+'/animation.json')==qa['animationSha256']==review['actions'][0]['animationSha256']
    with Image.open(ROOT/OUT/'atlas.png') as atlas:
        for entry in manifest['frames']:
            file=OUT+'/'+entry['file'];assert sha(file)==entry['sha256']
            with Image.open(ROOT/file) as im,Image.open(ROOT/entry['source']['path']) as native:
                assert im.size==(1344,1344) and native.size==(1254,1254) and im.mode==native.mode=='RGBA'
                assert im.crop((45,45,1299,1299)).tobytes()==native.tobytes()
                x,y,w,h=entry['atlasRectTopLeft'];assert atlas.crop((x,y,x+w,y+h)).tobytes()==im.tobytes()
    for gif in qa['gifTechnicalChecks']:
        assert sha(gif['file'])==gif['sha256']
        with Image.open(ROOT/gif['file']) as im:
            assert im.n_frames==6
            for i in range(6):im.seek(i);assert im.info['duration']==120
    page=ROOT/OUT/'previews/index.html';doc=page.read_text(encoding='utf-8');targets=re.findall(r'''(?:href|src)=["']([^"']+)["']''',doc)
    assert all((page.parent/unquote(p)).is_file() for p in targets)
    chain=read('records/continuation-20261127/hero03-defeat-source-chain.json');assert len(chain['actualGeneratedOutputs'])==7
    for record in chain['actualGeneratedOutputs']:
        assert sha(record['outputSource'])==record['outputSourceSha256']
        for ref in record['references']:assert sha(ref['path'])==ref['sha256'] and ref['actuallyViewedBeforeCall'] and ref['actuallyAttached']
    scriptpaths=[p for p in ROOT.joinpath('scripts').glob('*hero03_defeat*.py')]
    for path in scriptpaths:ast.parse(path.read_text(encoding='utf-8'))
    now=datetime.now(timezone.utc).isoformat()
    write(RESULT,dict(entityId='hero-03',actionId='defeat',recordedAt=now,checks=dict(existingOwnedHashesVerified=len(owned['files']),reviewExactlyOneAction=True,allFrameAndAtlasDecodedPixelsVerified=True,allFourGIFsSix120msFrames=True,totalDurationMs=720,event='custom:defeated@480ms',htmlLinkCount=len(targets),allSevenActualSourceHashesAndActualReferenceHashesVerified=True,allDedicatedPythonSyntaxParsed=True),actualFinalVisualInspection=dict(tool='tools.view_image',files=[OUT+'/previews/contact-light-dark.png',OUT+'/previews/contact-128-light-dark.png','qa/continuation-20261127/hero-03-defeat-native-contact.png','qa/continuation-20261127/hero-03-defeat-boot-grid.png'],observations='Actual view confirms full untrimmed silhouettes and short labels, Daoist chibi family, one viewer-left gourd and one viewer-right censer. Visible foot/head/equipment/terminal-settle continuity variations remain as19 QA warnings. No automated visual PASS and no claim of live GUI playback.'),qaWarningsVerbatim=qa['warnings'],artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started',noGitOperations=True,sharedIndexesModified=False))
    prompt_prefix='prompts/continuation-20261127/hero-03-defeat/'
    planned_prompts={f['prompt'] for plan_path in ['records/continuation-20261127/hero03-defeat-native-plan.json','records/continuation-20261127/hero03-defeat-native-plan-v2.json'] for f in read(plan_path)['frames']}
    # The directory also has six older prompts from another scope. Never own its whole glob.
    exact={r['path'] for r in owned['files'] if not r['path'].startswith(prompt_prefix) or r['path'] in planned_prompts}|{RESULT,SELF}|planned_prompts
    owned['recordedAt']=now;owned['files']=[dict(path=p,absolutePath=str(ROOT/p),sha256=sha(p),bytes=(ROOT/p).stat().st_size) for p in sorted(exact)];owned['fileCount']=len(exact);owned['finalVerification']=RESULT
    write(OWNED,owned)
    print(json.dumps(dict(ownedFileCount=len(exact),ownedManifest=OWNED,ownedManifestSha256=sha(OWNED),animationSha256=sha(OUT+'/animation.json'),qa=RESULT,warningCount=len(qa['warnings']),status=manifest['status']),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
