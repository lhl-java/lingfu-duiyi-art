"""Independent source/pack/receipt checks and an exact exit-only file handoff."""
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import unquote
import ast, hashlib, json, re
from collections import Counter
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
BASE = 'records/continuation-20261127/'
ENTITY = 'collectible-f01-minion-02'
OUT = f'delivery/animations/{ENTITY}/front3q/exit'
def sha(p): return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def read(p): return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def write(p,d):
    f=ROOT/p
    assert not f.exists(), f'Refuse overwrite: {p}'
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

manifest_path=OUT+'/animation.json'
manifest=read(manifest_path)
assert manifest['entityId']==ENTITY and manifest['actionId']=='exit'
assert manifest['durationsMs']==[80,80,80,80,80,160]
assert manifest['totalDurationMs']==560 and manifest['events']==[{'name':'custom:leave','atMs':400}]
assert manifest['loop'] is False and manifest['userReviewConfirmed'] is False
assert manifest['status']==manifest['artAcceptance']=='candidate_pending_user_review'
assert manifest['sourceNativeCanvas']==[1254,1254] and manifest['exportCanvasSize']==[1344,1344]
assert manifest['anchorTopLeft']==[687,1256]
assert manifest['generationPlanSha256']==sha(manifest['generationPlan'])
plan=read(manifest['generationPlan'])['actions']['exit']['frames']
source_checks=[]
output_paths=[]
for i,entry in enumerate(manifest['frames']):
    src=entry['source']; gen=read(src['generationRecord'])
    assert src['sha256']==sha(src['path'])==gen['sha256']
    assert src['generationRecordSha256']==sha(src['generationRecord'])
    assert gen['sourceOriginalToolOutputSha256']==src['sha256']
    original=Path(gen['sourceOriginalToolOutput'])
    if original.is_file(): assert hashlib.sha256(original.read_bytes()).hexdigest()==src['sha256']
    assert gen['prompt']==plan[i]['prompt'] and gen['promptSha256']==sha(gen['prompt'])
    assert gen['submittedParameters']['prompt'].strip()==(ROOT/gen['prompt']).read_text(encoding='utf-8-sig').strip()
    assert gen['submittedParameters']['referenced_image_paths']==[r['absolutePath'] for r in gen['references']]
    assert gen['submittedParameters']['transparent_background'] is True
    for ref in gen['references']:
        assert ref['sha256']==sha(ref['path']) and ref['actuallyViewedBeforeCall'] and ref['actuallyAttached']
        assert Path(ref['absolutePath']).resolve()==(ROOT/ref['path']).resolve()
    srcim=Image.open(ROOT/src['path']); srcim.load()
    assert srcim.mode=='RGBA' and srcim.size==(1254,1254)
    assert hashlib.sha256(srcim.tobytes()).hexdigest()==gen['sourcePixelSha256']
    clean=srcim.copy();clean.putalpha(srcim.getchannel('A').point(lambda v:0 if v<=8 else v))
    padded=Image.new('RGBA',(1344,1344));padded.paste(clean,(45,45))
    output=OUT+'/'+entry['file'];output_paths.append(output)
    actual=Image.open(ROOT/output);actual.load()
    assert actual.tobytes()==padded.tobytes() and entry['sha256']==sha(output)
    processing=read(output+'.processing.json')
    assert processing['sha256']==sha(output) and processing['sourceScale']==1
    assert processing['sourceOffset']==[45,45] and processing['upscaled'] is False
    assert entry['registration']['perFrameTranslation']==[0,0]
    assert entry['registration']['anchorTopLeft']==[687,1256]
    source_checks.append({'frame':i+1,'source':src['path'],'sourceSHA256':sha(src['path']),
         'output':output,'outputSHA256':sha(output),'selectedAttempt':gen['networkAttempt'],
         'actualReferenceCount':len(gen['references']),'sourcePixelAndOnlyDeclaredFinishingVerified':True})
assert len({s['sourceSHA256'] for s in source_checks})==6
atlas=Image.open(ROOT/(OUT+'/atlas.png'));atlas.load();slices=read(OUT+'/atlas.json')
assert slices['sha256']==sha(OUT+'/atlas.png')
for frame,sl in zip(manifest['frames'],slices['frames']):
    x,y,w,h=sl['rect'];png=Image.open(ROOT/(OUT+'/'+frame['file']))
    assert atlas.crop((x,y,x+w,y+h)).tobytes()==png.tobytes()
gif_checks=[]
for theme in ['light','dark']:
    for size in [512,128]:
        path=f'{OUT}/previews/exit-{theme}-{size}.gif'
        gif=Image.open(ROOT/path);assert gif.n_frames==6 and gif.size==(size,size)
        durations=[]
        for i in range(6):gif.seek(i);durations.append(gif.info['duration'])
        assert durations==manifest['durationsMs']
        gif_checks.append({'file':path,'sha256':sha(path),'durationsMs':durations,'totalMs':sum(durations)})
page=ROOT/(OUT+'/previews/index.html')
links=re.findall(r'(?:href|src)="([^"]+)"',page.read_text(encoding='utf-8'))
assert all((page.parent/unquote(link)).is_file() for link in links)
qa_path='qa/continuation-20261127/qingzhu-exit-candidate.json'
qa=read(qa_path);review_path=BASE+'review-qingzhu-exit-items.json';review=read(review_path)['actions']
assert len(review)==1 and review[0]['animationSha256']==qa['animationSha256']==sha(manifest_path)
refs=read(manifest['referenceList']);assert len(refs['frames'])==6
assert [r['sourceSHA256'] for r in source_checks]==[f['sha256'] for f in refs['frames']]
calls=[read(c['file']) for c in refs['actualCallReceipts']]
for c in refs['actualCallReceipts']:assert c['sha256']==sha(c['file'])
accounting=dict(Counter(c['status'] for c in calls))
assert accounting=={'success_saved':6,'failed':1,'in_flight_result_unconfirmed':1}
recovery=read(BASE+'qingzhu-exit-frame06-runtime-recovery-v1.json')
assert recovery['originalAttemptReceiptSHA256']==sha(recovery['originalAttemptReceipt'])
assert read(recovery['originalAttemptReceipt'])['status']=='in_flight_result_unconfirmed'

# Native-size128 review contact. This is only a preview of the six packaged frames.
preview=Image.new('RGB',(768,304),'#eee6d4');draw=ImageDraw.Draw(preview)
for row,(theme,color,text) in enumerate([('light','#eee6d4','#123c36'),('dark','#123c36','#eee6d4')]):
    preview.paste(color,(0,row*152,768,(row+1)*152))
    for i,p in enumerate(output_paths):
        im=Image.new('RGBA',(1344,1344),color);im.alpha_composite(Image.open(ROOT/p))
        preview.paste(im.convert('RGB').resize((128,128),Image.Resampling.LANCZOS),(i*128,row*152))
        draw.text((i*128+3,row*152+131),f'{i+1} {manifest["durationsMs"][i]}ms',fill=text)
preview_path=OUT+'/previews/contact-light-dark-128.png'
assert not (ROOT/preview_path).exists();preview.save(ROOT/preview_path)
write(preview_path+'.processing.json',{'file':preview_path,'sha256':sha(preview_path),
 'operation':'six_pose_light_dark_128_contact_preview_only_no_runtime_change',
 'derivedFrom':[{'path':p,'sha256':sha(p)} for p in output_paths],
 'actualModel':None,'actualQuality':None,'artAcceptance':'candidate_pending_user_review','userReviewConfirmed':False})

report='qa/continuation-20261127/qingzhu-exit-final-verification.json'
write(report,{'schema':'lingfu-duiyi.independent-action-package-verification.v1',
 'recordedAt':datetime.now(timezone.utc).isoformat(),'entityId':ENTITY,'actionId':'exit',
 'manifest':manifest_path,'manifestSHA256':sha(manifest_path),'qaRecord':qa_path,
 'reviewItem':review_path,'sourceAndOutputChecks':source_checks,
 'all6Native1254RGBAAnd6UniqueSources':True,'onlyAlphaLE8CleanupAndUniform45Padding':True,
 'all6AtlasCellsByteExact':True,'all4GIFsExact6FrameTiming':True,'gifChecks':gif_checks,
 'HTMLLinkCount':len(links),'HTMLMissingLinks':0,'actualCallStatusCounts':accounting,
 'callStatusNote':'Six confirmed returned sources, one moderation_blocked failure, one aborted/unconfirmed original attempt; the last is not classified as a network failure or a success.',
 'warnings':qa['warnings'],'warningCount':len(qa['warnings']),
 'visualInspection':'Actual full6pose light/dark512 contact and labelled native boot grid opened with tools.view_image; native128 light/dark contact will also be opened before handoff. No GUI/browser or client playback validation.',
 'artAcceptance':'candidate_pending_user_review','userReviewConfirmed':False,'unityValidation':'not_started',
 'acceptedEnterWrites':False,'sharedInventoryWrites':False,'actionContractWrites':False,'gitOrIndexWrites':False})

owned=set()
for folder in [f'animations/{ENTITY}/front3q/exit',OUT,'prompts/continuation-20261127/qingzhu-exit']:
    owned.update(p.relative_to(ROOT).as_posix() for p in (ROOT/folder).rglob('*') if p.is_file())
for pattern in ['qingzhu-exit*.json','qingzhu-exit*.md']:
    owned.update(p.relative_to(ROOT).as_posix() for p in (ROOT/BASE).glob(pattern) if p.is_file())
owned.add(review_path)
owned.update(p.relative_to(ROOT).as_posix() for p in (ROOT/'qa/continuation-20261127').glob('qingzhu-exit*') if p.is_file())
owned.update(['scripts/observe_qingzhu_exit_registration.py','scripts/package_qingzhu_exit_candidate.py','scripts/verify_qingzhu_exit_candidate.py'])
owned_path=BASE+'qingzhu-exit-owned-files.json';owned.discard(owned_path)
for p in owned:
    assert 'front3q/enter' not in p and '/.work/' not in p and not p.endswith('.tmp')
    if p.endswith('.json'):read(p)
    if p.endswith('.py'):ast.parse((ROOT/p).read_text(encoding='utf-8-sig'))
files=[{'path':p,'absolutePath':str(ROOT/p),'sha256':sha(p),'bytes':(ROOT/p).stat().st_size} for p in sorted(owned)]
write(owned_path,{'entityId':ENTITY,'actionId':'exit','recordedAt':datetime.now(timezone.utc).isoformat(),
 'scope':'Exit-only exact recoverable source/candidate/provenance/script files. No enter or global inventory/Git mutation.',
 'status':'candidate_pending_user_review','fileCount':len(files),'files':files,
 'dependencies':[{'path':p,'sha256':sha(p)} for p in [
  'scripts/qingzhu_enter_exit_source_tools.py',
  f'art/characters/{ENTITY}-master-v1.png',
  f'animations/{ENTITY}/front3q/attack/source/frame-06-v1.png',
  'qa/continuation-20261127/collectible-f01-minion-02-idle-registration.json']],
 'selfExcludedBecause':'Self hash cannot be included recursively; stage this manifest alongside its exact files.',
 'finalVerification':report,'userReviewConfirmed':False,'unityValidation':'not_started'})
print(json.dumps({'manifest':manifest_path,'manifestSHA256':sha(manifest_path),
 'ownedManifest':owned_path,'ownedManifestSHA256':sha(owned_path),'files':len(files),
 'warningCount':len(qa['warnings']),'sourceCalls':accounting,'technicalErrors':0},ensure_ascii=False))
