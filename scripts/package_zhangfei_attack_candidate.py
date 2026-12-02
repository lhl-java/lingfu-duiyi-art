"""Inspect/package six real native ZhangFei attack drawings. Never grants art acceptance."""
import argparse, hashlib, html, json, os, re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, unquote
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
EID='classic-sanguo-zhangfei'
MASTER='classic-expansion-20261129/zhangfei-master-v1/source.png'
FORMAL='classic-expansion-20261129/zhangfei-master-v1/master.png'
PROCESSING='records/continuation-20261127/classic-master-bridges/classic-sanguo-zhangfei-processing.json'
GENLINK='records/continuation-20261127/classic-master-bridges/classic-sanguo-zhangfei-source-link.json'
PLAN='records/continuation-20261127/zhangfei-attack-selected-plan-v3.json'
SOURCE=f'animations/{EID}/front3q/attack/source'
OUTPUT=f'delivery/animations/{EID}/front3q/attack'
PREFIX='qa/continuation-20261127/zhangfei-attack'
MEASURE=PREFIX+'-native-measurements.json'
OBS=PREFIX+'-manual-observation.json'
REG=PREFIX+'-registration.json'
QA=PREFIX+'-candidate.json'
REFJSON='records/continuation-20261127/zhangfei-attack-reference-list.json'
REFMD='records/continuation-20261127/zhangfei-attack-reference-list.md'
REVIEW='records/continuation-20261127/review-zhangfei-attack-items.json'
OWNED='records/continuation-20261127/zhangfei-attack-owned-files.json'
STATUS='candidate_pending_user_review'
NATIVE=(1254,1254);CANVAS=(1344,1344);ATLAS=(4080,2720);OFFSET=(45,45);ANCHOR=[706,1232]
DURATIONS=[100,140,70,90,100,140];PHASES=['ready','windup','strike','followthrough','retract','recover'];EVENTS=[dict(name='hit',atMs=240)]
def stamp():return datetime.now(timezone.utc).isoformat()
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def rel(p):return p.resolve().relative_to(ROOT).as_posix()
def write(p,d):
    path=ROOT/p;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def font(size):return ImageFont.truetype(str(ROOT/'delivery/fonts/NotoSansSC-Variable.ttf'),size)
def meta(p,op,derived,**extra):write(p+'.processing.json',dict(file=p,sha256=sha(p),operation=op,derivedFrom=derived,actualModel=None,actualQuality=None,artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started',**extra))
def clean(im):
    im=im.copy();a=im.getchannel('A');im.putalpha(a.point(lambda v:0 if v<=8 else v));return im
def composite(im,color,size):
    bg=Image.new('RGBA',im.size,color);bg.alpha_composite(im);return bg.convert('RGB').resize((size,size),Image.Resampling.LANCZOS)
def protected():
    p=read(PLAN);files=[p['sharedRootRegistration'],PLAN,p['sourceCapturePlanForCorrectedFrame'],p['originalSixFramePlan'],'scripts/prepare_zhangfei_attack_native.py','scripts/capture_zhangfei_attack_native.py','scripts/capture_zhangfei_attack_correction.py']
    for f in p['frames']:
        g=read(f['source']+'.generation.json');files += [f['source'],f['source']+'.generation.json',f['prompt'],f['referenceInputRecord'],g['evidence']['receipt']]
    files += [rel(x) for x in (ROOT/'records/continuation-20261127').glob('zhangfei-attack-native-frame-*.json') if x.is_file()]
    files += ['animations/classic-sanguo-zhangfei/front3q/attack/source/frame-04-v1.png','animations/classic-sanguo-zhangfei/front3q/attack/source/frame-04-v1.png.generation.json']
    return [dict(path=f,sha256=sha(f)) for f in sorted(set(files))]

def inspect():
    if (ROOT/MEASURE).exists():assert read(MEASURE)['protectedSourceHashes']==protected(),'Inspection update may never change its native inputs'
    p=read(PLAN);paths=[MASTER]+[f['source'] for f in p['frames']];rows=[]
    contact=Image.new('RGB',(2240,720));grid=Image.new('RGB',(900,2170),'#eee6d4')
    for i,path in enumerate(paths):
        im=Image.open(ROOT/path);im.load();assert im.size==NATIVE and im.mode=='RGBA'
        a=im.getchannel('A');h=a.histogram();mask=a.point(lambda v:255 if v>8 else 0);b=mask.getbbox();assert b
        feet=[]
        for side,box in [('viewer-left-boot-excluding-pole',(300,1080,600,1240)),('viewer-right-boot',(700,1080,1080,1240))]:
            f=mask.crop(box).getbbox();assert f;bottom=f[3]+box[1];band=mask.crop((box[0],bottom-7,box[2],bottom)).getbbox();assert band
            feet.append(dict(side=side,region=list(box),soleBottomYExclusive=bottom,bottom7pxSupportXProxy=box[0]+(band[0]+band[2])/2))
        rows.append(dict(file=path,sha256=sha(path),canvas=list(im.size),mode=im.mode,visibleAlphaAbove8BBox=list(b),visibleMarginsLTRBPx=[b[0],b[1],1254-b[2],1254-b[3]],rawNonzeroAlphaBBox=list(a.getbbox()),alpha1To8Pixels=sum(h[1:9]),alphaExtrema=list(a.getextrema()),fullyTransparentPixels=h[0],fullyOpaquePixels=h[255],colorEncodingTagged=bool(im.info.get('icc_profile') or 'srgb' in im.info),feet=feet))
        fixed=clean(im)
        for ti,(color,ink) in enumerate([('#eee6d4','#123c36'),('#123c36','#eee6d4')]):
            top=ti*360;contact.paste(color,(i*320,top,(i+1)*320,top+360));contact.paste(composite(fixed,color,320),(i*320,top))
            ImageDraw.Draw(contact).text((i*320+8,top+328),'MASTER' if i==0 else f'{i} {PHASES[i-1]} {DURATIONS[i-1]}ms',font=font(15),fill=ink)
        top=i*310;d=ImageDraw.Draw(grid);d.text((8,top+3),'MASTER | native coordinates' if i==0 else f'FRAME{i} {PHASES[i-1]} | native coordinates',font=font(15),fill='#123c36')
        crop=composite(fixed,'#eee6d4',1254).crop((250,980,1150,1254));grid.paste(crop,(0,top+26))
        d=ImageDraw.Draw(grid)
        for gx in range(250,1151,20):
            x=gx-250;d.line((x,top+26,x,top+299),fill='#9ab2a3',width=1)
            if gx%100==0:d.text((x+2,top+300),str(gx),font=font(10),fill='#123c36')
        for gy in range(980,1255,20):
            y=top+26+gy-980;d.line((0,y,899,y),fill='#9ab2a3',width=1);d.text((2,y+1),str(gy),font=font(10),fill='#123c36')
        for yy,color in [(1187,'#c24938'),(1180,'#7964ad')]:
            y=top+26+yy-980;d.line((0,y,899,y),fill=color,width=2)
        for f in feet:
            x=f['bottom7pxSupportXProxy']-250;y=top+26+f['soleBottomYExclusive']-981
            d.line((x-8,y,x+8,y),fill='#d82f21',width=3);d.line((x,y-7,x,y+6),fill='#d82f21',width=3)
    cp=PREFIX+'-native-contact.png';gp=PREFIX+'-native-boot-grid.png';contact.save(ROOT/cp);grid.save(ROOT/gp)
    derived=[dict(path=r['file'],sha256=r['sha256']) for r in rows]
    for file in [cp,gp]:meta(file,'technical_native_alpha8_composite_or_same1to1_boot_crop_grid_only_no_source_mutation',derived,notDeliveryArt=True,newAiCalls=0)
    write(MEASURE,dict(entityId=EID,actionId='attack',recordedAt=stamp(),frames=rows,method='alpha>8 silhouette and bottom7px boot support proxies in fixed native regions. Proxy position is observational, not a whole-foot translation verdict.',contact=cp,bootGrid=gp,sourceAnchorTopLeft=[661,1187],anchorTopLeft=ANCHOR,sourceToOutputOffset=[45,45],sourceScale=1,perFrameTranslation=[0,0],uniformAlphaCleanupThresholdInclusive=8,protectedSourceHashes=protected(),technicalMeasurementsOnly=True,footProxyCaveat='Fixed action-wide lower-boot ROIs300,1080,600,1240 and700,1080,1080,1240 measure bottom7px contour proxies only, excluding spear tail when above boots. Native master root6611187 from independently frozen boot ROIs40011405651210/73011409301210 remains7061232 after45padding; action proxies never derive a new root or fit/move pixels.',userReviewConfirmed=False))
    print(json.dumps(dict(measurement=MEASURE,contact=cp,bootGrid=gp,sourceCount=6),ensure_ascii=False))
def owned():
    files=[PLAN,MEASURE,OBS,REG,QA,REFJSON,REFMD,REVIEW,PREFIX+'-host-cache-followup.json','scripts/prepare_zhangfei_attack_native.py','scripts/capture_zhangfei_attack_native.py','scripts/package_zhangfei_attack_candidate.py','scripts/capture_zhangfei_attack_correction.py','records/continuation-20261127/zhangfei-attack-native-plan.json']
    files += [read(PLAN)['sourceCapturePlanForCorrectedFrame']]
    files += [rel(p) for p in (ROOT/'records/continuation-20261127/zhangfei-attack-selection-metadata-history').glob('*.json')]
    files += [rel(p) for folder in [SOURCE,OUTPUT,'prompts/continuation-20261127/zhangfei-attack'] for p in (ROOT/folder).rglob('*') if p.is_file()]
    files += [rel(p) for p in (ROOT/'records/continuation-20261127').glob('zhangfei-attack-native-frame-*') if p.is_file()]
    files += [PREFIX+'-native-contact.png',PREFIX+'-native-contact.png.processing.json',PREFIX+'-native-boot-grid.png',PREFIX+'-native-boot-grid.png.processing.json']
    files += [f for f in [PREFIX+'-final-verification.json',PREFIX+'-post-package-visual-observation.json','scripts/verify_zhangfei_attack_candidate.py','scripts/record_zhangfei_attack_observation.py','records/continuation-20261127/zhangfei-attack-handoff.md'] if (ROOT/f).is_file()]
    files=sorted(set(files));assert all((ROOT/f).is_file() for f in files)
    deps=[MASTER,MASTER+'.generation.json',FORMAL,PROCESSING,'delivery/fonts/NotoSansSC-Variable.ttf',GENLINK,'classic-expansion-20261129/zhangfei-master-v1/master.png.processing.json','classic-expansion-20261129/zhangfei-master-v1/package-manifest.json','records/user-reviews/classic-master-adoption/c9f07cd4d3a42e8b/classic-sanguo-zhangfei.json','records/continuation-20261127/zhangfei-registration-plan.json','qa/continuation-20261127/zhangfei-master-foot-grid.png']
    write(OWNED,dict(entityId=EID,actionId='attack',recordedAt=stamp(),scope='Only this independent ZhangFei attack complete action candidate. No idle, other actors, shared inventory or Git operations.',status=STATUS,fileCount=len(files),files=[dict(path=f,absolutePath=str(ROOT/f),sha256=sha(f),bytes=(ROOT/f).stat().st_size) for f in files],dependencies=[dict(path=f,absolutePath=str(ROOT/f),sha256=sha(f)) for f in deps],selfExcludedBecause='Final manifest SHA is reported separately.',userReviewConfirmed=False,unityValidation='not_started'))
    return len(files)
def package():
    assert not (ROOT/OUTPUT).exists() and not (ROOT/QA).exists() and not (ROOT/REVIEW).exists()
    p=read(PLAN);m=read(MEASURE);obs=read(OBS)
    assert obs['actuallyInspectedNativeContactAndBootGrid'] is True and obs['anchorTopLeft']==ANCHOR
    assert protected()==m['protectedSourceHashes'],'Native/provenance file changed'
    c=next(x for x in read('animations/action-contract.json')['actions'] if x['id']==f'anim-{EID}-portrait-attack')
    assert c['designSpecification']['kind']=='oneshot' and c['designSpecification']['targetFrames']==6 and c['designSpecification']['targetDurationMs']==640 and c['designSpecification']['events']==EVENTS
    inv=next(x for x in read('records/art-inventory.json')['items'] if x['id']==f'master-{EID}');assert inv['artAcceptance']=='accepted' and inv['userReview']['status']=='confirmed' and inv['userReview']['candidate']['sha256']==sha(FORMAL)
    assert c['approvedMaster']['file']==FORMAL and c['approvedMaster']['sha256']==sha(FORMAL) and p['approvedMaster']['sha256']==sha(MASTER)
    warnings=list(obs['warnings']);frames=[];sources=[];refs=[];cache_evidence=[]
    for f,measurement in zip(p['frames'],m['frames'][1:]):
        src=f['source'];g=read(src+'.generation.json');ri=read(f['referenceInputRecord'])
        assert g['entityId']==EID and g['actionId']=='attack' and g['frame']==f['frame'] and g['phase']==f['phase']
        assert g['sha256']==sha(src)==measurement['sha256'] and g['actualModel'] is None and g['actualQuality'] is None
        assert g['actualPrompt']==(ROOT/f['prompt']).read_text(encoding='utf-8') and g['promptSha256']==sha(f['prompt'])
        assert g['references']==ri['referenceImages'] and len(g['references'])==(2 if f['frame']==4 else 1)
        r=g['references'][0];assert r['path']==MASTER and r['sha256']==sha(MASTER) and r['actuallyViewedBeforeCall'] and r['actuallyAttached'] and Path(r['absolutePath']).is_absolute()
        assert r['sourceApproval']=='accepted_master_identity'
        for actual_ref in g['references']:
            assert sha(actual_ref['path'])==actual_ref['sha256']
            assert actual_ref['actuallyViewedBeforeCall'] and actual_ref['actuallyAttached']
        assert g['submittedParameters']==dict(transparent_background=True,
            referenced_image_paths=[actual_ref['absolutePath'] for actual_ref in g['references']])
        receipt=g['evidence']['receipt'];assert (ROOT/receipt).is_file();rc=read(receipt);assert rc['captureSameExec'] is True and rc['frame']==f['frame'] and rc['target']==src and rc['nativeCacheFile']==g['evidence']['nativeCacheFile'] and rc['actualModel'] is None and rc['actualQuality'] is None
        # Host caches may change after the successful same-exec verified copy.
        # The hash-bound project original must remain exact; never replace or
        # regenerate it merely because a later cache probe differs.
        cache=Path(g['evidence']['nativeCacheFile'])
        current_cache_sha=hashlib.sha256(cache.read_bytes()).hexdigest() if cache.is_file() else None
        cache_row=dict(frame=f['frame'],hostCachePath=str(cache),projectSource=src,
            expectedCapturedSourceSha256=g['sha256'],projectSourceStillMatches=sha(src)==g['sha256'],
            currentHostCacheExists=cache.is_file(),currentHostCacheSha256=current_cache_sha,
            currentHostCacheBytes=cache.stat().st_size if cache.is_file() else None,
            currentHostCacheMatchesCapturedSource=current_cache_sha==g['sha256'],
            captureEvidence='Successful same-exec capture helper asserted source/cache byte SHA equality before writing generation record and returning success.')
        if not cache_row['currentHostCacheMatchesCapturedSource']:
            try:
                with Image.open(cache) as cache_image:cache_image.verify()
                cache_row['currentHostCachePNGReadable']=True
            except (OSError,ValueError) as error:
                cache_row.update(currentHostCachePNGReadable=False,currentHostCacheReadErrorType=type(error).__name__)
            warnings.append(dict(id='host_cache_changed_after_verified_project_capture',frame=f['frame'],
                value=cache_row,threshold='Project raw source and sidecar must retain the exact successfully captured SHA; no cache-based replacement, regeneration or claim that all host caches remain equal.',files=[src,src+'.generation.json',receipt]))
        cache_evidence.append(cache_row)
        im=Image.open(ROOT/src);im.load();assert im.size==NATIVE and im.mode=='RGBA' and im.format=='PNG'
        assert min(measurement['visibleMarginsLTRBPx'])>=4 and measurement['fullyTransparentPixels']>0 and measurement['fullyOpaquePixels']>0
        if not measurement['colorEncodingTagged']:warnings.append(dict(id='source_color_encoding_unverified',frame=f['frame'],value='No ICC profile or sRGB tag in native PNG.',threshold='Color encoding should be documented; no sRGB verification claimed.',files=[src]))
        raw=measurement['rawNonzeroAlphaBBox']
        if min(raw[0],raw[1],1254-raw[2],1254-raw[3])==0:warnings.append(dict(id='faint_native_alpha_edge',frame=f['frame'],value=dict(rawNonzeroAlphaBBox=raw,visibleMargins=measurement['visibleMarginsLTRBPx'],alpha1To8Pixels=measurement['alpha1To8Pixels']),threshold='Visible alpha>8 stays at least4px inside; only alpha<=8 is cleared uniformly in delivery. Raw native retained.',files=[src]))
        fixed=clean(im);frame=Image.new('RGBA',CANVAS);frame.paste(fixed,OFFSET);assert frame.crop((45,45,1299,1299)).tobytes()==fixed.tobytes();frames.append(frame)
        s=dict(path=src,sha256=sha(src),generationRecord=src+'.generation.json',generationRecordSha256=sha(src+'.generation.json'),nativeCanvas=list(NATIVE),nativePixelHash=hashlib.sha256(im.tobytes()).hexdigest(),phase=f['phase'],measurement=measurement,alphaCleanupChangedPixelCount=measurement['alpha1To8Pixels']);sources.append(s)
        refs.append(dict(frame=f['frame'],phase=f['phase'],deliveryFrame=OUTPUT+f'/frames/frame-{f["frame"]-1:02d}.png',deliveryFrameAbsolutePath=str(ROOT/OUTPUT/f'frames/frame-{f["frame"]-1:02d}.png'),outputSource=src,outputSourceAbsolutePath=str(ROOT/src),outputSourceSha256=sha(src),actualPrompt=f['prompt'],actualPromptAbsolutePath=str(ROOT/f['prompt']),promptSha256=sha(f['prompt']),references=g['references'],submittedParameters=g['submittedParameters'],generationRecord=src+'.generation.json',generationRecordSha256=sha(src+'.generation.json'),referenceInputRecord=f['referenceInputRecord'],receipt=receipt,receiptSha256=sha(receipt),referenceComposite=None))
    assert len({read(s['generationRecord'])['evidence']['nativeCacheFile'] for s in sources})==6
    assert len({s['sha256'] for s in sources})==6 and len({s['nativePixelHash'] for s in sources})==6 and len({hashlib.sha256(f.tobytes()).hexdigest() for f in frames})==6
    write(PREFIX+'-host-cache-followup.json',dict(recordedAt=stamp(),scope='Later host-cache probes after six successful same-exec byte-verified project source captures.',frames=cache_evidence,allProjectSourcesMatchCapturedHashes=all(r['projectSourceStillMatches'] for r in cache_evidence),currentHostCachesMatchingCapturedSource=sum(r['currentHostCacheMatchesCapturedSource'] for r in cache_evidence),noCacheOrNativeProjectSourceModified=True,noRegeneration=True))
    output=ROOT/OUTPUT;(output/'frames').mkdir(parents=True);atlas=Image.new('RGBA',ATLAS);entries=[];pivot=[ANCHOR[0]/1344,1-ANCHOR[1]/1344]
    for i,(frame,s,duration) in enumerate(zip(frames,sources,DURATIONS)):
        file=OUTPUT+f'/frames/frame-{i:02d}.png';frame.save(ROOT/file);x,y=8+i%3*1360,8+i//3*1360;atlas.paste(frame,(x,y))
        e=dict(frameIndex=i,file=f'frames/frame-{i:02d}.png',sha256=sha(file),phase=PHASES[i],durationMs=duration,startMs=sum(DURATIONS[:i]),atlasRectTopLeft=[x,y,1344,1344],atlasRectBottomLeft=[x,2720-y-1344,1344,1344],source=s,registration=dict(sourceOffset=[45,45],sourceScale=1,perFrameTranslation=[0,0],perFrameTrim=False,alphaCleanupThresholdInclusive=8,anchorTopLeft=ANCHOR,pivotNormalizedBottomLeft=pivot));entries.append(e)
        meta(file,'uniform_alpha_le8_cleanup_then45px_transparent_padding_only_no_fit_shift_scale',[s],canvas=list(CANVAS),sourceOffset=[45,45],sourceScale=1,upscaled=False,alphaCleanupChangedPixelCount=s['alphaCleanupChangedPixelCount'])
    atlasfile=OUTPUT+'/atlas.png';atlas.save(ROOT/atlasfile)
    with Image.open(ROOT/atlasfile) as checked:
        for frame,e in zip(frames,entries):x,y,w,h=e['atlasRectTopLeft'];assert checked.crop((x,y,x+w,y+h)).tobytes()==frame.tobytes()
    derived=[dict(path=OUTPUT+'/'+e['file'],sha256=e['sha256']) for e in entries]
    meta(atlasfile,'3x2_fixed_canvas_atlas_no_trim_no_rotate_no_scale',derived)
    write(OUTPUT+'/atlas.json',dict(file='atlas.png',sha256=sha(atlasfile),canvas=list(ATLAS),coordinateOrigin='top-left',units='pixels',rotation=False,trim=False,outerPaddingPixels=8,innerGapPixels=16,extrusionPixels=0,frames=[dict(frameIndex=e['frameIndex'],rect=e['atlasRectTopLeft'],unityRectBottomLeft=e['atlasRectBottomLeft'],pivotNormalizedBottomLeft=pivot) for e in entries]))
    warnings.append(dict(id='atlas_filtering_unverified',value='4080x2720 untrimmed3x2 atlas,8px outer padding,16px gaps,no extrusion.',threshold='Unity filtering/compression and runtime import remain not_started.',files=[atlasfile]))
    (output/'previews').mkdir();gifs=[];contact=Image.new('RGB',(3072,1100));small=Image.new('RGB',(768,320))
    for ti,(theme,color,ink) in enumerate([('light','#eee6d4','#123c36'),('dark','#123c36','#eee6d4')]):
        top=ti*550;contact.paste(color,(0,top,3072,top+550));small.paste(color,(0,ti*160,768,(ti+1)*160))
        for size in [512,128]:
            shown=[composite(f,color,size) for f in frames];file=OUTPUT+f'/previews/attack-{theme}-{size}.gif'
            shown[0].save(ROOT/file,save_all=True,append_images=shown[1:],duration=DURATIONS,loop=0,disposal=2,optimize=False)
            with Image.open(ROOT/file) as check:
                assert check.n_frames==6 and check.size==(size,size);actual=[]
                for i in range(6):check.seek(i);actual.append(check.info['duration'])
            assert actual==DURATIONS;record=dict(file=file,sha256=sha(file),canvas=[size,size],frameCount=6,durationsMs=actual,totalDurationMs=640,previewRepeats=True,clipLoop=False);gifs.append(record)
            meta(file,'actual_speed_light_dark_composite_downsample_preview_only',derived,**{k:v for k,v in record.items() if k not in ['file','sha256']})
            for i,img in enumerate(shown):
                if size==512:
                    contact.paste(img,(i*512,top));label=f'{i+1} {PHASES[i]} {DURATIONS[i]}ms | pending';d=ImageDraw.Draw(contact);assert d.textlength(label,font=font(16))<496;d.text((i*512+8,top+518),label,font=font(16),fill=ink)
                else:
                    small.paste(img,(i*128,ti*160));label=f'{i+1} {PHASES[i]} {DURATIONS[i]}ms';d=ImageDraw.Draw(small);assert d.textlength(label,font=font(11))<120;d.text((i*128+4,ti*160+132),label,font=font(11),fill=ink)
    for name,im in [('contact-light-dark.png',contact),('contact-128-light-dark.png',small)]:file=OUTPUT+'/previews/'+name;im.save(ROOT/file);meta(file,'light_dark_fixedcell_contact_preview_only',derived)
    write(REFJSON,dict(entityId=EID,actionId='attack',recordedAt=stamp(),route='builtin_image_gen',actualModel=None,actualQuality=None,referenceCompositesUsed=False,primaryAcceptedNativeMaster=dict(path=MASTER,absolutePath=str(ROOT/MASTER),sha256=sha(MASTER)),formalApprovedMaster=dict(path=FORMAL,sha256=sha(FORMAL),processingRecord=PROCESSING),frames=refs))
    lines=['# 张飞attack候选：逐图实际参考图','','本批六个原始姿态每次生成前均actual tools.view_image打开已验收张飞原生母图并实际传绝对路径。04v1出现灰白雾底，不纳入交付；04v2一次真图纠错实际附母图PRIMARY和04v1姿态target SECONDARY两图。最终选用其它五原姿态+04v2。每次sameexec原样保存源图/gen/receipt再展示；原v1六帧计划不改，selection-v2独立，未用拼图。模型/质量未披露。','',f'正式已验收母图：`{ROOT/FORMAL}`；其源链为`{ROOT/MASTER}`。']
    for f in refs:
        lines+=['',f'## 成图{f["frame"]} · {f["phase"]}','',f'- 原生成图：`{f["outputSourceAbsolutePath"]}`',f'- 交付帧：`{f["deliveryFrameAbsolutePath"]}`（仅alpha≤8清理与45px透明pad；沿用同一真实生成参考）。',f'- SHA-256：`{f["outputSourceSha256"]}`',f'- 实际提示词：`{f["actualPromptAbsolutePath"]}`',f'- 原始工具回执：`{ROOT/f["receipt"]}`']
        for r in f['references']:lines += [f'- 参考图：`{r["absolutePath"]}`',f'- 用途：{r["role"]}',f'- SHA-256：`{r["sha256"]}`；审核归属：`{r["sourceApproval"]}`。']
        lines += ['- 拼图：未使用。']
    (ROOT/REFMD).write_text('\n'.join(lines)+'\n',encoding='utf-8')
    write(REG,dict(entityId=EID,actionId='attack',recordedAt=stamp(),nativeMaster=MASTER,nativeMasterSha256=sha(MASTER),formalMaster=FORMAL,formalMasterSha256=sha(FORMAL),sourceAnchorTopLeft=[661,1187],anchorTopLeft=ANCHOR,anchorBasis='Own accepted ZhangFei native boot supportx464/858, sole1187/1180 -> midpoint661, lowerboot1187; spear ferrule excluded. Frozen shared registration independently checked,45px padding gives7061232. Perspective soles retained; metadata never moves/fits artwork.',sourceToOutputOffset=[45,45],sourceScale=1,perFrameTranslation=[0,0],measurement=MEASURE,manualObservation=OBS,artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started'))
    manifest=dict(entityId=EID,entityName='张飞',actionId='attack',contractActionId=f'anim-{EID}-portrait-attack',view='front3q',presentation='full_body_direct_2d_keyframe_candidate',motionSource='direct_ai_drawn_2d_keyframes',sourceNativeCanvas=list(NATIVE),exportCanvasSize=list(CANVAS),frameCount=6,durationsMs=DURATIONS,totalDurationMs=640,loop=False,timingMode='variable_integer_frame_durations',events=EVENTS,eventNote='hit at240ms, exactly start of frame3 spear hit pose; art cue only, runtime event unverified.',anchorTopLeft=ANCHOR,pivotNormalizedBottomLeft=pivot,registrationObservation=REG,frames=entries,atlas='atlas.png',sliceMap='atlas.json',approvedMaster=dict(file=FORMAL,sha256=sha(FORMAL)),actualNativeMaster=dict(file=MASTER,sha256=sha(MASTER)),generationPlan=PLAN,generationPlanSha256=sha(PLAN),referenceList=REFJSON,referenceListMarkdown=REFMD,actualModel=None,actualQuality=None,status=STATUS,artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started',warnings=warnings,qaRecord=QA)
    write(OUTPUT+'/animation.json',manifest)
    write(OUTPUT+'/timing.json',dict(entityId=EID,actionId='attack',frameCount=6,durationsMs=DURATIONS,frameStartsMs=[sum(DURATIONS[:i]) for i in range(6)],totalDurationMs=640,loop=False,status=STATUS,userReviewConfirmed=False,unityValidation='not_started'))
    write(OUTPUT+'/events.json',dict(entityId=EID,actionId='attack',events=EVENTS,eventAtFrameIndex=2,eventPurpose='visual hit cue only; runtime event wiring unverified',status=STATUS,userReviewConfirmed=False,unityValidation='not_started'))
    page=output/'previews/index.html';refhtml=[]
    for f in refs:
        for r in f['references']:
            href=quote(os.path.relpath(ROOT/r['path'],page.parent).replace('\\','/'),safe='/');refhtml.append(f'<li>成图{f["frame"]} · {f["phase"]}<br><a href="{href}">{html.escape(r["absolutePath"])}</a><br>{html.escape(r["role"])}；无拼图。</li>')
    doc='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>张飞攻击候选</title><style>body{margin:24px;font:17px system-ui;background:#eee6d4;color:#123c36;line-height:1.6}img{max-width:100%}.row{display:flex;gap:16px;flex-wrap:wrap}.row img,#single{width:min(512px,90vw)}#single{background:#123c36}li{overflow-wrap:anywhere;margin:12px 0}button{font:inherit;padding:8px;margin:8px}</style><h1>张飞 · 攻击候选</h1><p>六张独立原生姿势：就绪、蓄力、命中、随势、收矛、恢复。单次640ms；100/140/70/90/100/140ms。hit在240ms、第三帧开始触发。待用户整段验收，Unity未验证。</p><p>请检查脚点、头身体积、屏左持矛右手、屏右腰边空左手、完整蛇矛尖与杆尾连续性及攻击收势节奏。GIF仅原速重复展示。</p><div class="row"><img src="attack-light-512.gif" alt="浅底512原速"><img src="attack-dark-512.gif" alt="深底512原速"></div><p>128实际显示：</p><img src="attack-light-128.gif" width="128" alt="浅底128"><img src="attack-dark-128.gif" width="128" alt="深底128"><p><button id="play">单次播放640ms</button><button id="stop">回第一帧</button><span id="readout"></span> · <span id="event">未播放</span></p><img id="single" src="../frames/frame-00.png" alt="单轮PNG播放器"><p>原生1254RGBA统一清理alpha≤8并加45px透明边至1344。固定逻辑根[706,1232]，无逐帧平移/缩放/脚吸附。</p><img src="contact-light-dark.png" alt="512明暗联系表"><img src="contact-128-light-dark.png" alt="128明暗联系表"><h2>逐图实际参考图</h2><ul>REFS</ul><script>const durations=[100,140,70,90,100,140],paths=Array.from({length:6},(_,i)=>'../frames/frame-0'+i+'.png');paths.forEach(p=>{const i=new Image();i.src=p});let token=0;document.querySelector('#play').onclick=()=>{const id=++token,start=performance.now();function tick(now){if(id!==token)return;const t=now-start;let sum=0,index=5;for(let i=0;i<6;i++){sum+=durations[i];if(t<sum){index=i;break}}document.querySelector('#single').src=paths[index];document.querySelector('#readout').textContent='帧'+(index+1)+' · '+Math.min(640,Math.round(t))+'ms';document.querySelector('#event').textContent=t>=240?'hit @240ms':'无';if(t<640)requestAnimationFrame(tick)}requestAnimationFrame(tick)};document.querySelector('#stop').onclick=()=>{token++;document.querySelector('#single').src=paths[0];document.querySelector('#readout').textContent='已暂停';document.querySelector('#event').textContent='未播放'};</script></html>'''.replace('REFS',''.join(refhtml))
    page.write_text(doc,encoding='utf-8');targets=re.findall(r'(?:href|src)=[\"\x27]([^\"\x27]+)[\"\x27]',doc);assert all((page.parent/unquote(html.unescape(t))).is_file() for t in targets)
    previews=[g['file'] for g in gifs]+[OUTPUT+'/previews/contact-light-dark.png',OUTPUT+'/previews/contact-128-light-dark.png',rel(page)]
    report=dict(id=manifest['contractActionId'],entityId=EID,entityName='张飞',actionId='attack',recordedAt=stamp(),animation=OUTPUT+'/animation.json',animationSha256=sha(OUTPUT+'/animation.json'),sourceCount=6,frameCount=6,durationsMs=DURATIONS,totalDurationMs=640,events=EVENTS,loop=False,status=STATUS,artAcceptance=STATUS,userReviewConfirmed=False,internalChecksOnly=True,unityValidation='not_started',contactSheet=OUTPUT+'/previews/contact-light-dark.png',playbackPreview=gifs[0]['file'],previews=previews,gifTechnicalChecks=gifs,manualObservation=OBS,registration=REG,measurements=MEASURE,referenceList=REFJSON,referenceListMarkdown=REFMD,perFrameActualReferences=refs,actualModel=None,actualQuality=None,htmlLinkCount=len(targets),technicalChecks=dict(sixRealDistinctNativeGenerations=True,allActualPromptReferenceHashesVerified=True,sameExecCaptureAndCurrentProjectSourceHashesVerified=True,currentHostCachesMatchingCapturedSource=sum(r['currentHostCacheMatchesCapturedSource'] for r in cache_evidence),allCurrentHostCacheHashesVerified=all(r['currentHostCacheMatchesCapturedSource'] for r in cache_evidence),native1254RGBAOutput1344RGBA=True,onlyUniformAlpha8And45pxPadding=True,noPerFrameFitTranslationScaling=True,logicalRootIdenticalForAllFrames=True,atlasSlicesPixelExact=True,fourGifsExactIntegerTiming=True,event240ExactlyFrame3Start=True,allHTMLStaticLinksExist=True,allProtectedSourceHashesUnchanged=True),warnings=warnings,visualReview='Actual static master, native contact and native1:1 boot-grid inspection recorded. Original-speed whole-action user approval is still pending; no GUI/browser automation or Unity verification performed.',sharedInventoryModified=False,actionContractModified=False,allGameArtComplete=False,remaining=['User complete-action original-speed visual approval','Potential true AI corrections for continuity after review','Unity import/runtime verification'])
    write(QA,report)
    item=dict(id=manifest['contractActionId'],entityId=EID,entityName='张飞',actionId='attack',name='张飞攻击',category='character-action',manifest=OUTPUT+'/animation.json',animation=OUTPUT+'/animation.json',animationSha256=sha(OUTPUT+'/animation.json'),file=atlasfile,sha256=sha(atlasfile),qaRecord=QA,contactSheet=report['contactSheet'],playbackPreview=report['playbackPreview'],previews=previews,referenceList=REFJSON,referenceListMarkdown=REFMD,status=STATUS,artAcceptance=STATUS,userReviewConfirmed=False,frameCount=6,durationsMs=DURATIONS,totalDurationMs=640,events=EVENTS,loop=False,exportCanvasSize=list(CANVAS),actualModel=None,actualQuality=None,unityValidation='not_started',warnings=warnings)
    write(REVIEW,dict(recordedAt=stamp(),scope='Exactly one independent ZhangFei attack complete candidate. No acceptance or shared index mutation.',actions=[item],newAcceptedActions=0,allGameArtComplete=False,userReviewConfirmed=False,unityValidation='not_started'))
    count=owned();print(json.dumps(dict(animation=OUTPUT+'/animation.json',reviewItems=REVIEW,qa=QA,referenceList=REFMD,ownedFiles=OWNED,ownedFileCount=count,ownedManifestSha256=sha(OWNED),frameCount=6,totalDurationMs=640,warningCount=len(warnings),status=STATUS),ensure_ascii=False,indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('mode',choices=['inspect','package','owned']);mode=a.parse_args().mode
    if mode=='inspect':inspect()
    elif mode=='package':package()
    else:print(json.dumps(dict(ownedFileCount=owned(),ownedManifestSha256=sha(OWNED))))
