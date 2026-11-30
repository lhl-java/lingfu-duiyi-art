"""Package only real hero03 defeat sources; never approve art or mutate Git/shared indexes."""
import hashlib,html,json,os,re
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import quote,unquote
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
PLAN='records/continuation-20261127/hero03-defeat-native-plan-v2.json'
FIRST_PLAN='records/continuation-20261127/hero03-defeat-native-plan.json'
MEASURE='qa/continuation-20261127/hero-03-defeat-observed-measurements.json'
OBS='qa/continuation-20261127/hero-03-defeat-manual-observation.json'
OUT='delivery/animations/hero-03/front3q/defeat'
QA='qa/continuation-20261127/hero-03-defeat-candidate.json'
REVIEW='records/continuation-20261127/review-hero03-defeat-items.json'
REFJSON='records/continuation-20261127/hero-03-defeat-native-reference-list.json'
REFMD='records/continuation-20261127/hero-03-defeat-native-reference-list.md'
CHAIN='records/continuation-20261127/hero03-defeat-source-chain.json'
OWNED='records/continuation-20261127/hero03-defeat-native-owned-files.json'
STATUS='candidate_pending_user_review'
NATIVE=(1254,1254);CANVAS=(1344,1344);ATLAS=(4096,2736);OFFSET=(45,45)

def stamp():return datetime.now(timezone.utc).isoformat()
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def rel(p):return Path(p).resolve().relative_to(ROOT).as_posix()
def write(p,d):
    q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def need(test,message):
    if not test:raise RuntimeError(message)
def meta(path,operation,derived,**extra):write(path+'.processing.json',dict(file=path,sha256=sha(path),operation=operation,derivedFrom=derived,actualModel=None,actualQuality=None,artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started',**extra))
def comp(im,color,size):
    bg=Image.new('RGBA',CANVAS,color);bg.alpha_composite(im)
    return bg.convert('RGB').resize((size,size),Image.Resampling.LANCZOS)

def source_record(f,selected=True):
    source=f['source'];g=read(source+'.generation.json');ri=read(g['referenceInputRecord'])
    need(g['entityId']=='hero-03' and g['actionId']=='defeat' and g['frame']==f['frame'],'Wrong source identity/action')
    need(g['sha256']==sha(source),'Stale source hash')
    need(g['actualModel'] is None and g['actualQuality'] is None,'Undisclosed actual parameters must remain null')
    need(g['actualPrompt']==(ROOT/g['prompt']).read_text(encoding='utf-8') and g['promptSha256']==sha(g['prompt']),'Prompt mismatch')
    need(g['generationPlanSha256']==sha(g['generationPlan']),'Historical plan bytes changed')
    need(g['references']==ri['referenceImages'] and len(g['references']) in [1,2],'Actual reference record mismatch')
    for i,r in enumerate(g['references'],1):
        need(Path(r['absolutePath']).resolve()==(ROOT/r['path']).resolve(),'Reference absolute path mismatch')
        need(r['sha256']==sha(r['path']) and r['actuallyViewedBeforeCall'] and r['actuallyAttached'] and r['inputImageIndex']==i,'Reference evidence/hash mismatch')
    need(g['references'][0]['path']=='delivery/characters/hero-03/master.png','Accepted identity master must be first input')
    need(g['submittedParameters']==dict(transparent_background=True,referenced_image_paths=[r['absolutePath'] for r in g['references']]),'Actual submitted parameters mismatch')
    receipt=read(g['evidence']['receipt']);need(receipt['target']==source,'Receipt target mismatch')
    need(receipt['networkAttempt']<=2,'More than two attempts')
    with Image.open(ROOT/source) as im:
        im.load();need(im.mode=='RGBA' and im.size==NATIVE and im.format=='PNG','Native source must be1254 RGBA PNG')
        hist=im.getchannel('A').histogram();need(hist[0]>0 and hist[255]>0,'Missing true transparency')
    return dict(frame=f['frame'],phase=g['phase'],selectedForCandidate=selected,outputSource=source,outputSourceAbsolutePath=str(ROOT/source),outputSourceSha256=sha(source),actualPrompt=g['prompt'],actualPromptAbsolutePath=str(ROOT/g['prompt']),promptSha256=sha(g['prompt']),references=g['references'],submittedParameters=g['submittedParameters'],generationRecord=source+'.generation.json',generationRecordSha256=sha(source+'.generation.json'),receipt=g['evidence']['receipt'],receiptSha256=sha(g['evidence']['receipt']),networkAttempt=receipt['networkAttempt'],nativeCacheFile=g['evidence']['nativeCacheFile'],generationPlan=g['generationPlan'],generationPlanSha256=g['generationPlanSha256'],referenceComposite=None)

def observed_record():
    m=read(MEASURE);sources=[r['path'] for r in m['rows'][1:]]
    warnings=[]
    for boot_index,label in [(0,'viewer_left'),(1,'viewer_right')]:
        master=m['rows'][0]['bootRegions'][boot_index]
        rows=[r['bootRegions'][boot_index] for r in m['rows'][1:]]
        xs=[r['bottom8RowSupportXProxy'] for r in rows];ys=[r['bottomMostOpaqueRow'] for r in rows]
        warnings.append(dict(id=label+'_boot_support_drift',value=dict(supportXProxyRangeNativePx=[min(xs),max(xs)],xSpanNativePx=max(xs)-min(xs),soleBottomRowRangeNativePx=[min(ys),max(ys)],ySpanNativePx=max(ys)-min(ys),largestAbsXDeltaFromMasterNativePx=max(abs(x-master['bottom8RowSupportXProxy']) for x in xs),largestAbsYDeltaFromMasterNativePx=max(abs(y-master['bottomMostOpaqueRow']) for y in ys)),threshold='Intended planted boots have0px drift. Pixel support proxies are advisory; actual grid inspection shows toe/angle variation. No per-frame correction applied.',files=sources))
    warnings += [
        dict(id='head_body_volume_and_lateral_continuity_pending',value='Source contact visibly shows frame3 head toward viewer-right, broader hair/head in crouch frames, and different bow depth between frame5v2 and frame6; authentic redraws preserve broad Daoist chibi identity but exact head/body volume continuity remains unaccepted.',threshold='Fixed camera, projection scale, head/body volume intended; whole-action original-speed user acceptance required.',files=sources),
        dict(id='equipment_size_detail_and_wrist_continuity_pending',value='One viewer-left green gourd and one viewer-right bronze censer observed throughout. Apparent object size, cloud motifs, wrist angles, tassel/robe patterns vary; terminal frame6 gourd tilts and frame5v2 censer is slightly lower.',threshold='Same object ownership/count and stable apparent volume/detail intended; do not claim visual pass from hashes.',files=sources),
        dict(id='facial_expression_and_terminal_settle_review_pending',value='First worried open-eye pose changes to downcast/closed eyes; source frame3 sad mouth is open and frame5v2 is more deeply bowed than frame6. Final return of bow depth may read as a slight settling rise.',threshold='Friendly, bloodless low-crouch terminal defeat with continuous original-speed read; requires user review.',files=sources),
        dict(id='first_frame_top_margin_below_prompt_target',value=dict(frame=1,alphaGT8TopMarginNativePx=15),threshold='Prompt requested20px; technical minimum4px is met. Full visible hair bun remains inside canvas.',files=[sources[0]])
    ]
    data=dict(entityId='hero-03',entityName='胡百草',actionId='defeat',recordedAt=stamp(),reviewer='Codex actual tools.view_image source/contact/native boot-grid inspection; not user approval',actuallyInspectedContactAndFootGrid=True,inspectionTool='tools.view_image',inspectedImages=['delivery/characters/hero-03/master.png','art/characters/hero-03-master-v1.png','qa/continuation-20261127/hero-03-defeat-native-contact.png','qa/continuation-20261127/hero-03-defeat-boot-grid.png'],masterSha256=sha('delivery/characters/hero-03/master.png'),sourceAnchorTopLeft=[603,1217],anchorTopLeft=[648,1262],anchorBasis='Actual native boot grid inspected. Fixed project Hu Baicao master foot-support observation [603,1217] retained across the entire action; uniform45px padding adds45. The source low-alpha fringe reaches y1216, opaque support proxies y1214/1213. Root is an observational proposal, not a per-frame sole snap or Unity-verified anchor.',sourceToOutputOffset=[45,45],sourceScale=1,perFrameTranslation=[0,0],observations=['Actual contact shows the same elderly white-haired Daoist alchemist: jade/gold bun ornament and pin, white brows/moustache/tied beard, jade/ivory cloud-trim robe, belt ornaments and boots.','All selected sources are separately AI-drawn absolute poses. First reaction lowers gourd; shoulders droop; knees bend; low squat; defeated bow; terminal settling. No source is a reverse or uniform transform of another.','Same viewer-left hand holds one jade gourd, viewer-right palm supports one upright lidded bronze censer. No extra weapons/limbs, visible blood, smoke, dissolve or attack projectile observed.','Frame5v1 upward bounce and raised gourd was rejected internally, retained unchanged; one true AI repair frame5v2 selected. Frame4 was actually viewed and attached as unapproved pose continuity input for5v2 and6.','Boot grid shows real horizontal foot drift and shoe-angle/size changes. No artwork frame was moved, fit, scaled, faded or foot-snapped to hide this.','Original-speed GIF timing will be mechanically checked; no claim that a GUI playback or Unity runtime review has happened. User original-speed whole-action visual acceptance remains pending.'],warnings=warnings,artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started')
    write(OBS,data);return data

def package():
    p=read(PLAN);m=read(MEASURE);need(p['entityId']=='hero-03' and p['actionId']=='defeat','Wrong plan')
    need(not (ROOT/OUT).exists(),'Refuse to replace existing package')
    contract=read('animations/action-contract.json');c=next(a for a in contract['actions'] if a['id']=='anim-hero-03-portrait-defeat')
    durations=p['durationsMs'];events=p['events'];need(durations==[120]*6 and sum(durations)==720,'Wrong timing')
    need(events==[dict(name='custom:defeated',atMs=480)] and c['designSpecification']['targetDurationMs']==720 and c['designSpecification']['targetFrames']==6 and c['designSpecification']['events']==events,'Action contract mismatch')
    master=p['approvedMaster']['path'];need(c['approvedMaster']['sha256']==sha(master)==sha(p['approvedMaster']['originalNativeSource']),'Master hash mismatch')
    obs=observed_record();warnings=list(obs['warnings']);anchor=obs['anchorTopLeft'];pivot=[anchor[0]/1344,1-anchor[1]/1344]
    refs=[source_record(f) for f in p['frames']]
    old=source_record(p['supersededAttempts'][0],False);all_refs=refs+[old]
    need(len(set(r['outputSourceSha256'] for r in refs))==6,'Duplicate source bytes')
    frames=[];sources=[];pixels=[]
    for f,r,measure in zip(p['frames'],refs,m['rows'][1:]):
        need(measure['path']==f['source'] and measure['sha256']==r['outputSourceSha256'],'Measurements stale')
        need(min(measure['visibleMarginsLTRBPx'])>=4,'Visible clipping requires source repaint')
        with Image.open(ROOT/f['source']) as native:
            native.load();im=Image.new('RGBA',CANVAS);im.paste(native,OFFSET)
            need(im.crop((45,45,1299,1299)).tobytes()==native.tobytes(),'Native pixels changed')
            ph=hashlib.sha256(native.tobytes()).hexdigest();pixels.append(ph)
        frames.append(im);sources.append(dict(path=f['source'],sha256=r['outputSourceSha256'],generationRecord=r['generationRecord'],generationRecordSha256=r['generationRecordSha256'],receipt=r['receipt'],receiptSha256=r['receiptSha256'],phase=f['phase'],nativeCanvas=[1254,1254],nativePixelHash=ph,measurement=measure,alphaCleanupChangedPixelCount=0))
        if not measure['colorEncodingTagged']:warnings.append(dict(id='color_encoding_unverified',frame=f['frame'],value='Native PNG has no sRGB chunk or ICC profile',threshold='Document source encoding; Unity color import remains unverified.',files=[f['source']]))
        rb=measure['rawNonzeroAlphaBBox']
        if min(rb[0],rb[1],1254-rb[2],1254-rb[3])==0:warnings.append(dict(id='low_alpha_edge_pixels_retained',frame=f['frame'],value=dict(nonzeroAlphaBBox=rb,alpha1To8Pixels=measure['alpha1To8Pixels'],visibleMargins=measure['visibleMarginsLTRBPx']),threshold='All original native alpha retained; visible alpha>8 must stay at least4px inside source edge.',files=[f['source']]))
    need(len(set(pixels))==6,'Duplicate decoded native poses')
    output=ROOT/OUT;(output/'frames').mkdir(parents=True);(output/'previews').mkdir()
    atlas=Image.new('RGBA',ATLAS);entries=[]
    for i,(im,s,duration) in enumerate(zip(frames,sources,durations)):
        file=f'{OUT}/frames/frame-{i:02d}.png';im.save(ROOT/file)
        need(Image.open(ROOT/file).crop((45,45,1299,1299)).tobytes()==Image.open(ROOT/s['path']).tobytes(),'Saved pixels changed')
        x=8+i%3*1360;y=8+i//3*1360;atlas.paste(im,(x,y))
        entries.append(dict(frameIndex=i,file=f'frames/frame-{i:02d}.png',sha256=sha(file),phase=s['phase'],durationMs=duration,startMs=i*120,atlasRectTopLeft=[x,y,1344,1344],atlasRectBottomLeft=[x,2736-y-1344,1344,1344],source=s,registration=dict(sourceOffset=[45,45],sourceScale=1,perFrameTranslation=[0,0],perFrameTrim=False,alphaCleanup=False,anchorTopLeft=anchor,pivotNormalizedBottomLeft=pivot)))
        meta(file,'uniform45px_transparent_padding_only_no_native_pixel_change',[s],sourceOffset=[45,45],sourceScale=1,canvas=[1344,1344],alphaCleanupChangedPixelCount=0,upscaled=False)
    af=OUT+'/atlas.png';atlas.save(ROOT/af)
    with Image.open(ROOT/af) as check:
        for im,e in zip(frames,entries):
            x,y,w,h=e['atlasRectTopLeft'];need(check.crop((x,y,x+w,y+h)).tobytes()==im.tobytes(),'Atlas rect mismatch')
    derived=[dict(path=f"{OUT}/{e['file']}",sha256=e['sha256']) for e in entries]
    meta(af,'3x2_fixed_untrimmed_atlas_no_rotation_no_scale',derived)
    write(OUT+'/atlas.json',dict(file='atlas.png',sha256=sha(af),canvas=list(ATLAS),coordinateOrigin='top-left',rotation=False,trim=False,minimumOuterPaddingPixels=8,innerGapPixels=16,extrusionPixels=0,frames=[dict(frameIndex=e['frameIndex'],rect=e['atlasRectTopLeft'],unityRectBottomLeft=e['atlasRectBottomLeft'],pivotNormalizedBottomLeft=pivot) for e in entries]))
    warnings.append(dict(id='atlas_filtering_runtime_unverified',value='16px gaps, minimum8px outer margin, no extrusion; Unity not run.',threshold='Unity import/filter/compression/runtime verification required.',files=[af]))
    gifs=[];contact=Image.new('RGB',(1536,2192));small=Image.new('RGB',(768,320))
    for theme,color,ti in [('light','#eee6d4',0),('dark','#123c36',1)]:
        top=ti*1096;contact.paste(color,(0,top,1536,top+1096));small.paste(color,(0,ti*160,768,(ti+1)*160))
        for size in [512,128]:
            shown=[comp(im,color,size) for im in frames];file=f'{OUT}/previews/defeat-{theme}-{size}.gif'
            shown[0].save(ROOT/file,save_all=True,append_images=shown[1:],duration=durations,loop=0,disposal=2,optimize=False)
            actual=[]
            with Image.open(ROOT/file) as check:
                need(check.n_frames==6 and check.size==(size,size),'GIF framecount/size mismatch')
                for i in range(6):check.seek(i);actual.append(check.info['duration'])
            need(actual==durations,'GIF duration mismatch')
            gr=dict(file=file,sha256=sha(file),canvas=[size,size],frameCount=6,durationsMs=actual,totalDurationMs=720,previewRepeats=True,clipLoop=False);gifs.append(gr)
            meta(file,'original_speed_opaque_background_composite_and_downsample_preview_only',derived,**{k:v for k,v in gr.items() if k not in ['file','sha256']})
            for i,img in enumerate(shown):
                if size==512:
                    x=i%3*512;y=top+i//3*548;contact.paste(img,(x,y));ImageDraw.Draw(contact).text((x+7,y+518),f"{i+1} {p['frames'][i]['phase']} 120ms / pending review",fill='#eee6d4' if ti else '#123c36')
                else:
                    small.paste(img,(i*128,ti*160));ImageDraw.Draw(small).text((i*128+4,ti*160+132),f'{i+1} 120ms',fill='#eee6d4' if ti else '#123c36')
    for name,im in [('contact-light-dark.png',contact),('contact-128-light-dark.png',small)]:
        file=f'{OUT}/previews/{name}';im.save(ROOT/file);meta(file,'untrimmed_light_dark_contact_review_only',derived)
    write(REFJSON,dict(entityId='hero-03',actionId='defeat',recordedAt=stamp(),route='builtin_image_gen',actualModel=None,actualQuality=None,referenceCompositesUsed=False,frames=refs,supersededGenerations=[old]))
    md=['# 胡百草落败候选 · 逐图实际参考图','','所有七次成图都实际打开并输入本项目已验收母图。第5帧v2和第6帧另实际打开并输入第4帧（未验收候选，作用仅为低蹲姿势连续性）。未使用参考拼图或外部现代游戏图。','','母图及其1254原生源均已实际打开，二者同SHA。实际模型、质量未由宿主披露，均记录null。']
    for r in all_refs:
        md += ['',f"## 成图 {r['frame']} · {r['phase']} · {'选入候选' if r['selectedForCandidate'] else '保留旧稿未选入'}",'',f"- 成图：`{r['outputSourceAbsolutePath']}`",f"- 成图SHA-256：`{r['outputSourceSha256']}`",f"- 实际提示词：`{r['actualPromptAbsolutePath']}`",f"- 网络尝试序号：{r['networkAttempt']}"]
        for ref in r['references']:md += [f"- 参考图：`{ref['absolutePath']}`",f"- 用途：{ref['role']}",f"- 参考SHA-256：`{ref['sha256']}`",f"- 参考验收状态：`{ref['sourceApproval']}`；生成前实际查看并通过referenced_image_paths输入。"]
        md += ['- 拼图：未使用。']
    md += ['',f"母图原生源：`{ROOT/'art/characters/hero-03-master-v1.png'}`；母图源链：`{ROOT/'art/characters/hero-03-master-v1.png.generation.json'}`。"]
    (ROOT/REFMD).write_text('\n'.join(md)+'\n',encoding='utf-8')
    write(CHAIN,dict(entityId='hero-03',actionId='defeat',recordedAt=stamp(),approvedMaster=dict(path=master,absolutePath=str(ROOT/master),sha256=sha(master),generationRecord=master+'.generation.json',generationRecordSha256=sha(master+'.generation.json'),originalNativeSource=p['approvedMaster']['originalNativeSource'],originalNativeSha256=sha(p['approvedMaster']['originalNativeSource']),originalGenerationRecord=p['approvedMaster']['originalNativeSource']+'.generation.json',originalGenerationRecordSha256=sha(p['approvedMaster']['originalNativeSource']+'.generation.json')),actualGeneratedOutputs=all_refs,selectedSourceHashes=[r['outputSourceSha256'] for r in refs],sourceCount=7,selectedFrameCount=6,preservedSupersededCount=1,originalNativePixelsRetained=True,sourceOffset=[45,45],sourceScale=1,noPerFrameTransform=True,actualModel=None,actualQuality=None,artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started'))
    manifest=dict(entityId='hero-03',entityName='胡百草',actionId='defeat',contractActionId='anim-hero-03-portrait-defeat',view='front3q',presentation='full_body_direct_2d_keyframe_candidate',motionSource='direct_ai_drawn_2d_keyframes',sourceNativeCanvas=[1254,1254],exportCanvasSize=[1344,1344],frameCount=6,durationsMs=durations,totalDurationMs=720,loop=False,timingMode='integer_frame_durations',events=events,eventNote='Planned custom:defeated at480ms, exactly start of frame5. Game event execution unverified; smoke/dissolve FX separate.',anchorTopLeft=anchor,pivotNormalizedBottomLeft=pivot,registrationObservation=OBS,frames=entries,atlas='atlas.png',sliceMap='atlas.json',approvedMaster=dict(file=master,sha256=sha(master)),generationPlan=PLAN,generationPlanSha256=sha(PLAN),sourceChain=CHAIN,referenceList=REFJSON,actualModel=None,actualQuality=None,artAcceptance=STATUS,status=STATUS,userReviewConfirmed=False,unityValidation='not_started',qaRecord=QA,warnings=warnings)
    write(OUT+'/animation.json',manifest)
    page=output/'previews/index.html';link=lambda p:quote(os.path.relpath(ROOT/p,page.parent).replace('\\','/'),safe='/:')
    refs_html=''.join(f"<li>成图{r['frame']} {html.escape(r['phase'])} {'选入' if r['selectedForCandidate'] else '保留旧稿'}：<a href='{link(r['outputSource'])}'>原生图</a>，<a href='{link(r['actualPrompt'])}'>实际提示词</a><ul>"+''.join(f"<li><a href='{link(v['path'])}'>参考图{v['inputImageIndex']}</a>：{html.escape(v['absolutePath'])}<br>{html.escape(v['role'])}；状态{html.escape(v['sourceApproval'])}</li>" for v in r['references'])+'</ul></li>' for r in all_refs)
    doc='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>胡百草 · 落败候选</title><style>body{margin:24px;font:17px system-ui;background:#eee6d4;color:#123c36;line-height:1.6}img{max-width:100%}.row{display:flex;gap:16px;flex-wrap:wrap}.row img,#single{width:min(512px,90vw)}#single{background:#123c36}button{font:inherit;padding:8px;margin:8px}li{margin:10px 0;overflow-wrap:anywhere}</style><h1>胡百草 · 落败候选</h1><p>六张独立原生姿势：失落反应、肩臂下垂、屈膝下沉、低蹲、落败、收定。每帧120ms，单次720ms；custom:defeated事件480ms，恰为第5帧开始。尚待整段视觉验收，Unity未验证。</p><p>需留意脚位漂移、头身体积和左右摇移、双法器尺寸与细节变化、第5到6帧低头深度变化。第5帧旧版保留，当前选用一次真实AI修帧后的v2。所有源图保留原生像素，仅统一透明补边；烟云消散另交付。</p><div class="row"><img src="defeat-light-512.gif" alt="浅底512原速"><img src="defeat-dark-512.gif" alt="深底512原速"></div><p>128实际显示：</p><img src="defeat-light-128.gif" width="128" alt="浅底128原速"><img src="defeat-dark-128.gif" width="128" alt="深底128原速"><p><button id="play">播放单次720ms</button><button id="stop">回到第一帧</button><span id="readout"></span><br>事件：<span id="events">未播放</span></p><img id="single" src="../frames/frame-00.png" alt="单次PNG播放器"><p>1254原生RGBA统一(45,45)透明补边为1344；没有逐帧移动、缩放、脚吸附或alpha清理。</p><img src="contact-light-dark.png" alt="六帧明暗联系表"><img src="contact-128-light-dark.png" alt="128明暗联系表"><h2>逐图实际参考图</h2><ul>REFS</ul><script>const clip={durations:[120,120,120,120,120,120],total:720,events:[{name:'custom:defeated',atMs:480}],paths:Array.from({length:6},(_,i)=>'../frames/frame-'+String(i).padStart(2,'0')+'.png')};clip.paths.forEach(p=>{const i=new Image();i.src=p});let token=0;document.querySelector('#play').onclick=()=>{const id=++token,start=performance.now();function tick(now){if(id!==token)return;const elapsed=now-start,index=Math.min(5,Math.floor(elapsed/120));document.querySelector('#single').src=clip.paths[index];document.querySelector('#readout').textContent='帧'+(index+1)+' · '+Math.min(720,Math.round(elapsed))+'ms';document.querySelector('#events').textContent=elapsed>=480?'custom:defeated @480ms':'无';if(elapsed<720)requestAnimationFrame(tick)}requestAnimationFrame(tick)};document.querySelector('#stop').onclick=()=>{token++;document.querySelector('#single').src=clip.paths[0];document.querySelector('#readout').textContent='已暂停';document.querySelector('#events').textContent='未播放'};</script></html>'''.replace('REFS',refs_html)
    page.write_text(doc,encoding='utf-8');targets=re.findall(r'''(?:href|src)=["']([^"']+)["']''',doc);need(all((page.parent/unquote(t)).is_file() for t in targets),'Broken HTML link')
    previews=[r['file'] for r in gifs]+[OUT+'/previews/contact-light-dark.png',OUT+'/previews/contact-128-light-dark.png',rel(page)]
    report=dict(id=manifest['contractActionId'],entityId='hero-03',entityName='胡百草',actionId='defeat',recordedAt=stamp(),animation=OUT+'/animation.json',animationSha256=sha(OUT+'/animation.json'),artAcceptance=STATUS,status=STATUS,userReviewConfirmed=False,internalChecksOnly=True,sourceCount=7,selectedSourceCount=6,preservedSupersededCount=1,frameCount=6,durationsMs=durations,totalDurationMs=720,events=events,loop=False,contactSheet=OUT+'/previews/contact-light-dark.png',playbackPreview=OUT+'/previews/defeat-light-512.gif',previews=previews,gifTechnicalChecks=gifs,bootMeasurement=MEASURE,manualObservation=OBS,sourceChain=CHAIN,perFrameActualReferences=refs,referenceList=REFJSON,technicalChecks=dict(sixDistinctNativeGenerations=True,allSevenRealSourcesPreserved=True,promptsActualInputsAndHistoricalPlansHashVerified=True,source1254RGBAOutput1344RGBA=True,sourcePixelsByteIdenticalInsidePadding=True,uniformPadding45Only=True,noSourceScalingTranslationOrFit=True,noAlphaCleanup=True,atlasSlicesByteIdentical=True,allFourGIFsExact120msFrames=True,eventAtStartOfFifthFrame=True,minimumVisibleSourceMarginAtLeast4px=True,allHTMLLinksExist=True),htmlLinkCount=len(targets),warnings=warnings,visualReview='Actual master/source/contact/native boot-grid inspection only; original-speed GUI playback, user whole-action acceptance and Unity runtime review have not happened. No automatic visual PASS.',actualModel=None,actualQuality=None,unityValidation='not_started',sharedInventoryModified=False,actionContractModified=False,allGameArtComplete=False,remaining=['User whole-action original-speed visual review','Potential true AI fixes for foot/head/volume/equipment/terminal continuity after review','Unity import/runtime verification'])
    write(QA,report)
    item=dict(id=manifest['contractActionId'],entityId='hero-03',entityName='胡百草',actionId='defeat',name='胡百草落败',category='character-action',manifest=OUT+'/animation.json',animation=OUT+'/animation.json',animationSha256=sha(OUT+'/animation.json'),file=af,sha256=sha(af),qaRecord=QA,contactSheet=report['contactSheet'],playbackPreview=report['playbackPreview'],previews=previews,referenceList=REFJSON,referenceListMarkdown=REFMD,sourceChain=CHAIN,status=STATUS,artAcceptance=STATUS,userReviewConfirmed=False,frameCount=6,durationsMs=durations,totalDurationMs=720,events=events,loop=False,exportCanvasSize=[1344,1344],unityValidation='not_started',warnings=warnings)
    write(REVIEW,dict(recordedAt=stamp(),scope='Exactly one independent hero03 defeat candidate; no shared review or acceptance mutation',actions=[item],newAcceptedActions=0,allGameArtComplete=False,unityValidation='not_started'))
    exact=[PLAN,FIRST_PLAN,MEASURE,OBS,QA,REVIEW,REFJSON,REFMD,CHAIN,'scripts/prepare_hero03_defeat_native.py','scripts/capture_hero03_defeat_native.py','scripts/repair_hero03_defeat_native_plan.py','scripts/inspect_hero03_defeat_native.py','scripts/package_hero03_defeat_native.py','qa/continuation-20261127/hero-03-defeat-native-contact.png','qa/continuation-20261127/hero-03-defeat-native-contact.png.processing.json','qa/continuation-20261127/hero-03-defeat-boot-grid.png','qa/continuation-20261127/hero-03-defeat-boot-grid.png.processing.json']
    for r in all_refs:exact += [r['outputSource'],r['generationRecord'],r['receipt'],r['actualPrompt'],read(r['generationRecord'])['referenceInputRecord']]
    exact += [rel(q) for q in (ROOT/OUT).rglob('*') if q.is_file()]
    exact=sorted(set(exact));need(all((ROOT/x).is_file() for x in exact),'Owned file missing')
    write(OWNED,dict(entityId='hero-03',actionId='defeat',recordedAt=stamp(),scope='Only this independent hero03 defeat task. No Git/shared index mutation.',status=STATUS,sha256Algorithm='SHA-256',selfExcludedBecause='Final manifest cannot hash itself; its SHA is returned separately.',files=[dict(path=x,absolutePath=str(ROOT/x),sha256=sha(x),bytes=(ROOT/x).stat().st_size) for x in exact],fileCount=len(exact)))
    print(json.dumps(dict(animation=OUT+'/animation.json',reviewItems=REVIEW,qa=QA,referenceList=REFMD,sourceChain=CHAIN,ownedFiles=OWNED,ownedFileCount=len(exact),ownedManifestSha256=sha(OWNED),frameCount=6,totalDurationMs=720,status=STATUS,warningCount=len(warnings)),ensure_ascii=False,indent=2))

if __name__=='__main__':package()
