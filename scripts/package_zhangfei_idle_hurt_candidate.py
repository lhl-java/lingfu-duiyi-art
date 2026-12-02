"""Inspect and package only ZhangFei idle/hurt native candidates; no services, indexes or Git."""
import argparse, hashlib, html, json, os, re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, unquote
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
EID='classic-sanguo-zhangfei'
MASTER='classic-expansion-20261129/zhangfei-master-v1/source.png'
FORMAL='classic-expansion-20261129/zhangfei-master-v1/master.png'
REC='records/continuation-20261127'
STATUS='candidate_pending_user_review'
ANCHOR=[706,1232]; SOURCE_ANCHOR=[661,1187]
NATIVE=(1254,1254); CANVAS=(1344,1344); ATLAS=(2720,2720)
def stamp():return datetime.now(timezone.utc).isoformat()
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def rel(p):return p.resolve().relative_to(ROOT).as_posix()
def write(p,d):
    q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def font(s):return ImageFont.truetype(str(ROOT/'delivery/fonts/NotoSansSC-Variable.ttf'),s)
def paths(action):
    b=f'zhangfei-{action}';prefix=f'qa/continuation-20261127/{b}'
    return dict(plan=f'{REC}/{b}-native-plan.json',source=f'animations/{EID}/front3q/{action}/source',output=f'delivery/animations/{EID}/front3q/{action}',prefix=prefix,measure=prefix+'-native-measurements.json',obs=prefix+'-manual-observation.json',reg=prefix+'-registration.json',qa=prefix+'-candidate.json',refjson=f'{REC}/{b}-reference-list.json',refmd=f'{REC}/{b}-reference-list.md',review=f'{REC}/review-{b}-items.json',owned=f'{REC}/{b}-owned-files.json')
def clean(im):
    im=im.copy();im.putalpha(im.getchannel('A').point(lambda v:0 if v<=8 else v));return im
def comp(im,c,s):
    b=Image.new('RGBA',im.size,c);b.alpha_composite(im);return b.convert('RGB').resize((s,s),Image.Resampling.LANCZOS)
def meta(p,op,derived,**extras):write(p+'.processing.json',dict(file=p,sha256=sha(p),operation=op,derivedFrom=derived,actualModel=None,actualQuality=None,artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started',**extras))
def protected(action):
    x=paths(action);p=read(x['plan']);files=[x['plan'],'scripts/prepare_zhangfei_idle_hurt_native.py','scripts/capture_zhangfei_idle_hurt_native.py']
    for f in p['frames']:files += [f['source'],f['source']+'.generation.json',f['prompt'],f['referenceInputRecord'],f'{REC}/zhangfei-{action}-native-frame-{f["frame"]:02d}-imagegen-receipt.json']
    return [dict(path=f,sha256=sha(f)) for f in sorted(set(files))]
def inspect(action):
    x=paths(action);p=read(x['plan']);rows=[];contact=Image.new('RGB',(1600,720));grid=Image.new('RGB',(660,1400),'#eee6d4')
    for i,path in enumerate([MASTER]+[f['source'] for f in p['frames']]):
        im=Image.open(ROOT/path);im.load();assert im.size==NATIVE and im.mode=='RGBA';a=im.getchannel('A');h=a.histogram();m=a.point(lambda v:255 if v>8 else 0);b=m.getbbox();assert b
        feet=[]
        for side,box in [('viewer-left-boot',(400,1140,565,1210)),('viewer-right-boot',(730,1140,930,1210))]:
            fb=m.crop(box).getbbox();assert fb;bottom=fb[3]+box[1];band=m.crop((box[0],bottom-7,box[2],bottom)).getbbox();assert band
            feet.append(dict(side=side,region=list(box),soleBottomYExclusive=bottom,bottom7pxSupportXProxy=box[0]+(band[0]+band[2])/2))
        rows.append(dict(file=path,sha256=sha(path),canvas=list(im.size),mode=im.mode,visibleAlphaAbove8BBox=list(b),visibleMarginsLTRBPx=[b[0],b[1],1254-b[2],1254-b[3]],rawNonzeroAlphaBBox=list(a.getbbox()),alpha1To8Pixels=sum(h[1:9]),alphaExtrema=list(a.getextrema()),fullyTransparentPixels=h[0],fullyOpaquePixels=h[255],colorEncodingTagged=bool(im.info.get('icc_profile') or 'srgb' in im.info),feet=feet))
        fixed=clean(im)
        for ti,(color,ink) in enumerate([('#eee6d4','#123c36'),('#123c36','#eee6d4')]):
            top=ti*360;contact.paste(color,(i*320,top,(i+1)*320,top+360));contact.paste(comp(fixed,color,320),(i*320,top));ImageDraw.Draw(contact).text((i*320+8,top+328),'MASTER' if i==0 else f'{i} {p["frames"][i-1]["phase"]} {p["durationsMs"][i-1]}ms',font=font(15),fill=ink)
        top=i*280;d=ImageDraw.Draw(grid);d.text((8,top+3),'MASTER / native1254' if i==0 else f'FRAME{i} {p["frames"][i-1]["phase"]} / native1254',font=font(15),fill='#123c36');grid.paste(comp(fixed,'#eee6d4',1254).crop((260,1020,920,1245)),(0,top+26));d=ImageDraw.Draw(grid)
        for gx in range(260,921,20):
            xx=gx-260;d.line((xx,top+26,xx,top+250),fill='#a9bcae');
            if gx%100==0:d.text((xx+2,top+258),str(gx),font=font(10),fill='#123c36')
        for gy in range(1020,1246,20):
            yy=top+26+gy-1020;d.line((0,yy,659,yy),fill='#a9bcae');d.text((2,yy+1),str(gy),font=font(10),fill='#123c36')
        for baseline,color in [(1187,'#c24938'),(1180,'#7964ad')]:
            yy=top+26+baseline-1020;d.line((0,yy,659,yy),fill=color,width=2)
        for foot in feet:
            xx=foot['bottom7pxSupportXProxy']-260;yy=top+26+foot['soleBottomYExclusive']-1021;d.line((xx-8,yy,xx+8,yy),fill='#d82f21',width=3);d.line((xx,yy-7,xx,yy+6),fill='#d82f21',width=3)
    cp=x['prefix']+'-native-contact.png';gp=x['prefix']+'-native-boot-grid.png';contact.save(ROOT/cp);grid.save(ROOT/gp);derived=[dict(path=r['file'],sha256=r['sha256']) for r in rows]
    for f in [cp,gp]:meta(f,'technical_alpha8_composite_or_fixed1to1_boot_crop_grid_no_source_mutation',derived,notDeliveryArt=True,newAiCalls=0)
    write(x['measure'],dict(entityId=EID,actionId=action,recordedAt=stamp(),frames=rows,method='Alpha>8 own ZhangFei fixed lower-boot ROIs left40011405651210/right73011409301210 deliberately exclude snake-spear ferrule ending above1140. Bottom7px support proxy is observational, not a whole-foot translation verdict.',contact=cp,bootGrid=gp,sourceAnchorTopLeft=SOURCE_ANCHOR,anchorTopLeft=ANCHOR,sourceToOutputOffset=[45,45],sourceScale=1,perFrameTranslation=[0,0],uniformAlphaCleanupThresholdInclusive=8,protectedSourceHashes=protected(action),technicalMeasurementsOnly=True,userReviewConfirmed=False))
    print(json.dumps(dict(action=action,measurement=x['measure'],contact=cp,bootGrid=gp),ensure_ascii=False))
def owned(action):
    x=paths(action);files=[x[k] for k in ['plan','measure','obs','reg','qa','refjson','refmd','review']]+['scripts/prepare_zhangfei_idle_hurt_native.py','scripts/capture_zhangfei_idle_hurt_native.py','scripts/zhangfei_idle_hurt_resume.py','scripts/build_zhangfei_idle_hurt_packager.py','scripts/prepare_zhangfei_registration.py','scripts/package_zhangfei_idle_hurt_candidate.py','scripts/record_zhangfei_idle_hurt_observation.py',f'{REC}/zhangfei-idle-hurt-resume.json',f'{REC}/zhangfei-registration-plan.json','qa/continuation-20261127/zhangfei-master-foot-grid.png']
    files += [rel(f) for folder in [x['source'],x['output'],f'prompts/continuation-20261127/zhangfei-{action}'] for f in (ROOT/folder).rglob('*') if f.is_file()]
    files += [rel(f) for f in (ROOT/REC).glob(f'zhangfei-{action}-native-frame-*') if f.is_file()]
    files += [x['prefix']+s for s in ['-native-contact.png','-native-contact.png.processing.json','-native-boot-grid.png','-native-boot-grid.png.processing.json']]
    files += [f for f in [x['prefix']+'-delivery-observation.json',f'{REC}/zhangfei-idle-hurt-handoff.md',f'{REC}/zhangfei-idle-hurt-final-audit.json',f'{REC}/zhangfei-idle-hurt-warnings.md','qa/continuation-20261127/zhangfei-master-foot-grid.png.processing.json','scripts/verify_zhangfei_idle_hurt_candidate.py'] if (ROOT/f).is_file()]
    files=sorted(set(files));assert all((ROOT/f).is_file() for f in files)
    deps=[MASTER,FORMAL,f'{REC}/zhangfei-registration-plan.json','qa/continuation-20261127/zhangfei-master-foot-grid.png','scripts/prepare_zhangfei_registration.py','records/continuation-20261127/classic-master-bridges/classic-sanguo-zhangfei-source-link.json','records/continuation-20261127/classic-master-bridges/classic-sanguo-zhangfei-processing.json','records/user-reviews/classic-master-adoption/c9f07cd4d3a42e8b/classic-sanguo-zhangfei.json','delivery/fonts/NotoSansSC-Variable.ttf']
    write(x['owned'],dict(entityId=EID,actionId=action,recordedAt=stamp(),scope='Only own ZhangFei idle/hurt candidate and shared own scripts. No other action, shared index, accepted-master or Git mutation.',status=STATUS,fileCount=len(files),files=[dict(path=f,absolutePath=str(ROOT/f),sha256=sha(f),bytes=(ROOT/f).stat().st_size) for f in files],dependencies=[dict(path=f,absolutePath=str(ROOT/f),sha256=sha(f)) for f in deps],selfExcludedBecause='Manifest SHA reported separately.',userReviewConfirmed=False,unityValidation='not_started'))
    return dict(owned=x['owned'],fileCount=len(files),sha256=sha(x['owned']))
def package(action):
    x=paths(action);p=read(x['plan']);m=read(x['measure']);obs=read(x['obs']);out=ROOT/x['output'];durations=p['durationsMs'];total=sum(durations);phases=[f['phase'] for f in p['frames']];loop=p['loop'];events=p['events']
    assert not out.exists() and not (ROOT/x['qa']).exists() and not (ROOT/x['review']).exists()
    assert obs['actuallyInspectedNativeContactAndBootGrid'] is True and obs['anchorTopLeft']==ANCHOR and m['protectedSourceHashes']==protected(action)
    c=next(v for v in read('animations/action-contract.json')['actions'] if v['id']==p['contractActionId']);ds=c['designSpecification'];assert ds['targetFrames']==4 and ds['targetDurationMs']==total and ds['events']==events and ds['kind']==('cycle' if loop else 'oneshot')
    assert c['approvedMaster']['file']==FORMAL and c['approvedMaster']['sha256']==sha(FORMAL) and p['approvedMaster']['sha256']==sha(MASTER) and p['anchorTopLeft']==ANCHOR
    frames=[];sources=[];refs=[];warnings=list(obs['warnings'])
    for f,measure in zip(p['frames'],m['frames'][1:]):
        src=f['source'];g=read(src+'.generation.json');ri=read(f['referenceInputRecord']);assert g['entityId']==EID and g['actionId']==action and g['frame']==f['frame'] and g['phase']==f['phase'] and g['sha256']==sha(src)==measure['sha256']
        assert g['actualPrompt']==(ROOT/f['prompt']).read_text(encoding='utf-8') and g['promptSha256']==sha(f['prompt']) and g['actualModel'] is None and g['actualQuality'] is None
        assert g['references']==ri['referenceImages'] and len(g['references'])==1;r=g['references'][0];assert r['path']==MASTER and r['sha256']==sha(MASTER) and r['actuallyViewedBeforeCall'] and r['actuallyAttached'] and r['sourceApproval']=='accepted_master_identity'
        assert g['submittedParameters']==dict(transparent_background=True,referenced_image_paths=[str(ROOT/MASTER)])
        receipt=g['evidence']['receipt'];assert (ROOT/receipt).is_file();cache=Path(g['evidence']['nativeCacheFile']);assert cache.is_file() and hashlib.sha256(cache.read_bytes()).hexdigest()==sha(src)
        im=Image.open(ROOT/src);im.load();assert im.mode=='RGBA' and im.size==NATIVE and im.format=='PNG' and min(measure['visibleMarginsLTRBPx'])>=4 and measure['fullyTransparentPixels']>0 and measure['fullyOpaquePixels']>0
        if not measure['colorEncodingTagged']:warnings.append(dict(id='source_color_encoding_unverified',frame=f['frame'],value='No ICC profile or sRGB tag in native PNG.',threshold='Document encoding; no sRGB verification claimed.',files=[src]))
        rb=measure['rawNonzeroAlphaBBox']
        if min(rb[0],rb[1],1254-rb[2],1254-rb[3])==0:warnings.append(dict(id='faint_native_alpha_edge',frame=f['frame'],value=dict(rawNonzeroAlphaBBox=rb,visibleMargins=measure['visibleMarginsLTRBPx'],alpha1To8Pixels=measure['alpha1To8Pixels']),threshold='Visible alpha>8 stays at least4px inside; delivery uniformly clears only alpha<=8; native retained.',files=[src]))
        fixed=clean(im);fr=Image.new('RGBA',CANVAS);fr.paste(fixed,(45,45));assert fr.crop((45,45,1299,1299)).tobytes()==fixed.tobytes();frames.append(fr)
        sources.append(dict(path=src,sha256=sha(src),generationRecord=src+'.generation.json',generationRecordSha256=sha(src+'.generation.json'),nativeCanvas=list(NATIVE),nativePixelHash=hashlib.sha256(im.tobytes()).hexdigest(),phase=f['phase'],measurement=measure,alphaCleanupChangedPixelCount=measure['alpha1To8Pixels']))
        refs.append(dict(frame=f['frame'],phase=f['phase'],outputSource=src,outputSourceAbsolutePath=str(ROOT/src),outputSourceSha256=sha(src),actualPrompt=f['prompt'],actualPromptAbsolutePath=str(ROOT/f['prompt']),promptSha256=sha(f['prompt']),references=g['references'],submittedParameters=g['submittedParameters'],generationRecord=src+'.generation.json',generationRecordSha256=sha(src+'.generation.json'),referenceInputRecord=f['referenceInputRecord'],receipt=receipt,receiptSha256=sha(receipt),referenceComposite=None))
    assert len({s['sha256'] for s in sources})==4 and len({s['nativePixelHash'] for s in sources})==4
    (out/'frames').mkdir(parents=True);atlas=Image.new('RGBA',ATLAS);entries=[];pivot=[ANCHOR[0]/1344,1-ANCHOR[1]/1344]
    for i,(fr,s,dur) in enumerate(zip(frames,sources,durations)):
        file=x['output']+f'/frames/frame-{i:02d}.png';fr.save(ROOT/file);xx,yy=8+i%2*1360,8+i//2*1360;atlas.paste(fr,(xx,yy));e=dict(frameIndex=i,file=f'frames/frame-{i:02d}.png',sha256=sha(file),phase=phases[i],durationMs=dur,startMs=sum(durations[:i]),atlasRectTopLeft=[xx,yy,1344,1344],atlasRectBottomLeft=[xx,2720-yy-1344,1344,1344],source=s,registration=dict(sourceOffset=[45,45],sourceScale=1,perFrameTranslation=[0,0],perFrameTrim=False,alphaCleanupThresholdInclusive=8,anchorTopLeft=ANCHOR,pivotNormalizedBottomLeft=pivot));entries.append(e);meta(file,'uniform_alpha_le8_cleanup_then45px_padding_only_no_fit_shift_scale',[s],canvas=list(CANVAS),sourceOffset=[45,45],sourceScale=1,upscaled=False)
    atlasfile=x['output']+'/atlas.png';atlas.save(ROOT/atlasfile)
    with Image.open(ROOT/atlasfile) as check:
        for fr,e in zip(frames,entries):xx,yy,w,h=e['atlasRectTopLeft'];assert check.crop((xx,yy,xx+w,yy+h)).tobytes()==fr.tobytes()
    derived=[dict(path=x['output']+'/'+e['file'],sha256=e['sha256']) for e in entries];meta(atlasfile,'2x2_fixed_canvas_atlas_no_trim_rotate_scale',derived)
    write(x['output']+'/atlas.json',dict(file='atlas.png',sha256=sha(atlasfile),canvas=list(ATLAS),coordinateOrigin='top-left',units='pixels',rotation=False,trim=False,outerPaddingPixels=8,innerGapPixels=16,extrusionPixels=0,frames=[dict(frameIndex=e['frameIndex'],rect=e['atlasRectTopLeft'],unityRectBottomLeft=e['atlasRectBottomLeft'],pivotNormalizedBottomLeft=pivot) for e in entries]))
    write(x['output']+'/timing.json',dict(entityId=EID,actionId=action,frameCount=4,durationsMs=durations,frameStartsMs=[sum(durations[:i]) for i in range(4)],totalDurationMs=total,loop=loop,userReviewConfirmed=False,unityValidation='not_started'))
    write(x['output']+'/events.json',dict(entityId=EID,actionId=action,events=events,eventAtFrameIndex=2 if events else None,source='Existing action contract only; no gameplay semantics added',userReviewConfirmed=False,unityValidation='not_started'))
    warnings.append(dict(id='atlas_filtering_unverified',value='2720x2720 untrimmed2x2 atlas,8px outer padding,16px gaps,no extrusion.',threshold='Unity filtering/compression and runtime import remain not_started.',files=[atlasfile]))
    (out/'previews').mkdir();gifs=[];contact=Image.new('RGB',(2048,1100));small=Image.new('RGB',(512,320))
    for ti,(theme,color,ink) in enumerate([('light','#eee6d4','#123c36'),('dark','#123c36','#eee6d4')]):
        top=ti*550;contact.paste(color,(0,top,2048,top+550));small.paste(color,(0,ti*160,512,(ti+1)*160))
        for size in [512,128]:
            shown=[comp(fr,color,size) for fr in frames];file=x['output']+f'/previews/{action}-{theme}-{size}.gif';shown[0].save(ROOT/file,save_all=True,append_images=shown[1:],duration=durations,loop=0,disposal=2,optimize=False)
            with Image.open(ROOT/file) as check:
                assert check.n_frames==4 and check.size==(size,size);actual=[]
                for i in range(4):check.seek(i);actual.append(check.info['duration'])
            assert actual==durations;gifs.append(dict(file=file,sha256=sha(file),canvas=[size,size],frameCount=4,durationsMs=actual,totalDurationMs=total,previewRepeats=True,clipLoop=loop));meta(file,'original_speed_light_dark_composite_downsample_preview_only',derived,durationsMs=actual,totalDurationMs=total,previewRepeats=True,clipLoop=loop)
            for i,img in enumerate(shown):
                target=contact if size==512 else small;xx=i*size;yy=top if size==512 else ti*160;target.paste(img,(xx,yy));label=f'{i+1} {phases[i]} {durations[i]}ms';ImageDraw.Draw(target).text((xx+5,yy+size+4),label,font=font(16 if size==512 else 10),fill=ink)
    for name,im in [('contact-light-dark.png',contact),('contact-128-light-dark.png',small)]:file=x['output']+'/previews/'+name;im.save(ROOT/file);meta(file,'light_dark_fixedcell_contact_preview_only',derived)
    write(x['refjson'],dict(entityId=EID,actionId=action,recordedAt=stamp(),route='builtin_image_gen',actualModel=None,actualQuality=None,referenceCompositesUsed=False,primaryAcceptedNativeMaster=dict(path=MASTER,absolutePath=str(ROOT/MASTER),sha256=sha(MASTER)),formalApprovedMaster=dict(path=FORMAL,sha256=sha(FORMAL)),frames=refs))
    lines=[f'# 张飞{action}候选：逐图实际参考图','','每一帧生成前实际以tools.view_image打开已验收同角色原生母图，并真实通过referenced_image_paths传入绝对路径。无参考拼图。模型、质量档未披露。待机01工具结果因路径解析不匹配在下一exec恢复同一原图，未重生，回执captureSameExec:false；余7帧同exec保存源图/生成记录/回执后展示。']
    for f in refs:
        lines += ['',f'## 成图{f["frame"]} · {f["phase"]}','',f'- 成图：`{f["outputSourceAbsolutePath"]}`',f'- 成图SHA-256：`{f["outputSourceSha256"]}`',f'- 实际提示词：`{f["actualPromptAbsolutePath"]}`',f'- 生成回执：`{ROOT/f["receipt"]}`']
        for r in f['references']:lines += [f'- 参考图：`{r["absolutePath"]}`',f'- 用途：{r["role"]}',f'- 参考SHA-256：`{r["sha256"]}`；归属：`{r["sourceApproval"]}`。']
        lines += ['- 拼图：未使用。']
    (ROOT/x['refmd']).write_text('\n'.join(lines)+'\n',encoding='utf-8')
    write(x['reg'],dict(entityId=EID,actionId=action,recordedAt=stamp(),nativeMaster=MASTER,nativeMasterSha256=sha(MASTER),formalMaster=FORMAL,formalMasterSha256=sha(FORMAL),sourceAnchorTopLeft=SOURCE_ANCHOR,anchorTopLeft=ANCHOR,anchorBasis='Own accepted ZhangFei boot-only proxiesx464/858 and soles1187/1180, excluding snake-spear ferrule above1140. Midpoint661/lowerboot1187 plus45padding gives7061232. Metadata never fits/moves artwork.',sourceToOutputOffset=[45,45],sourceScale=1,perFrameTranslation=[0,0],measurement=x['measure'],manualObservation=x['obs'],artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started'))
    manifest=dict(entityId=EID,entityName='张飞',actionId=action,contractActionId=p['contractActionId'],view='front3q',presentation='full_body_direct_2d_keyframe_candidate',motionSource='direct_ai_drawn_2d_keyframes',sourceNativeCanvas=list(NATIVE),exportCanvasSize=list(CANVAS),frameCount=4,durationsMs=durations,totalDurationMs=total,loop=loop,timingMode='variable_integer_frame_durations',events=events,anchorTopLeft=ANCHOR,pivotNormalizedBottomLeft=pivot,registrationObservation=x['reg'],frames=entries,atlas='atlas.png',sliceMap='atlas.json',approvedMaster=dict(file=FORMAL,sha256=sha(FORMAL)),actualNativeMaster=dict(file=MASTER,sha256=sha(MASTER)),generationPlan=x['plan'],generationPlanSha256=sha(x['plan']),referenceList=x['refjson'],referenceListMarkdown=x['refmd'],actualModel=None,actualQuality=None,status=STATUS,artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started',warnings=warnings,qaRecord=x['qa']);write(x['output']+'/animation.json',manifest)
    page=out/'previews/index.html';refhtml=[]
    for f in refs:
        r=f['references'][0];href=quote(os.path.relpath(ROOT/r['path'],page.parent).replace('\\','/'),safe='/');refhtml.append(f'<li>成图{f["frame"]} · {f["phase"]}<br><a href="{href}">{html.escape(r["absolutePath"])}</a><br>{html.escape(r["role"])}；无拼图。</li>')
    title='待机' if loop else '受击';doc='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>张飞 TITLE 候选</title><style>body{margin:24px;font:17px system-ui;background:#eee6d4;color:#123c36;line-height:1.6}img{max-width:100%}.row{display:flex;gap:16px;flex-wrap:wrap}.row img,#single{width:min(512px,90vw)}#single{background:#123c36}li{overflow-wrap:anywhere;margin:12px 0}button{font:inherit;padding:8px;margin:8px}</style><h1>张飞 · TITLE 候选</h1><p>四张独立原生关节姿势。总时长TOTALms；DURATIONTEXT。待用户整段原速验收，Unity尚未验证。GIF按原速重复展示；下方播放器只播一轮。</p><p>请检查头身体积、双脚支撑、右手屏左单把丈八蛇矛与左手屏右腰侧归属、紫色头带/矛流苏和两根象牙白腰流苏连续性。</p><div class="row"><img src="ACTION-light-512.gif" alt="浅底512原速"><img src="ACTION-dark-512.gif" alt="深底512原速"></div><p>128实际显示：</p><img src="ACTION-light-128.gif" width="128" alt="浅底128"><img src="ACTION-dark-128.gif" width="128" alt="深底128"><p><button id="play">单次播放TOTALms</button><button id="stop">回第一帧</button><span id="readout"></span> <span id="event"></span></p><img id="single" src="../frames/frame-00.png" alt="单轮PNG播放器"><p>原生1254RGBA只统一清理alpha≤8并加45px透明边至1344。固定逻辑根[706,1232]，无逐帧平移、缩放或脚吸附。</p><img src="contact-light-dark.png" alt="512明暗联系表"><img src="contact-128-light-dark.png" alt="128明暗联系表"><h2>逐图实际参考图</h2><ul>REFS</ul><script>const durations=DURATIONS,total=TOTAL,events=EVENTS,paths=Array.from({length:4},(_,i)=>'../frames/frame-0'+i+'.png');paths.forEach(p=>{const i=new Image();i.src=p});let token=0;document.querySelector('#play').onclick=()=>{const id=++token,start=performance.now();function tick(now){if(id!==token)return;const t=now-start;let sum=0,index=3;for(let i=0;i<4;i++){sum+=durations[i];if(t<sum){index=i;break}}document.querySelector('#single').src=paths[index];document.querySelector('#readout').textContent='帧'+(index+1)+' · '+Math.min(total,Math.round(t))+'ms';document.querySelector('#event').textContent=events.filter(e=>t>=e.atMs).map(e=>e.name+' @'+e.atMs+'ms').join(', ');if(t<total)requestAnimationFrame(tick)}requestAnimationFrame(tick)};document.querySelector('#stop').onclick=()=>{token++;document.querySelector('#single').src=paths[0];document.querySelector('#readout').textContent='已暂停';document.querySelector('#event').textContent=''};</script></html>'''
    doc=doc.replace('DURATIONTEXT','/'.join(map(str,durations))+'ms').replace('DURATIONS',json.dumps(durations)).replace('EVENTS',json.dumps(events)).replace('TOTAL',str(total)).replace('TITLE',title).replace('ACTION',action).replace('REFS',''.join(refhtml));page.write_text(doc,encoding='utf-8');targets=re.findall(r'(?:href|src)=[\"\x27]([^\"\x27]+)[\"\x27]',doc);assert all((page.parent/unquote(html.unescape(t))).is_file() for t in targets)
    previews=[g['file'] for g in gifs]+[x['output']+'/previews/contact-light-dark.png',x['output']+'/previews/contact-128-light-dark.png',rel(page)]
    report=dict(id=p['contractActionId'],entityId=EID,entityName='张飞',actionId=action,recordedAt=stamp(),animation=x['output']+'/animation.json',animationSha256=sha(x['output']+'/animation.json'),sourceCount=4,frameCount=4,durationsMs=durations,totalDurationMs=total,events=events,loop=loop,status=STATUS,artAcceptance=STATUS,userReviewConfirmed=False,internalChecksOnly=True,unityValidation='not_started',contactSheet=previews[4],playbackPreview=gifs[0]['file'],previews=previews,gifTechnicalChecks=gifs,manualObservation=x['obs'],registration=x['reg'],measurements=x['measure'],referenceList=x['refjson'],referenceListMarkdown=x['refmd'],perFrameActualReferences=refs,actualModel=None,actualQuality=None,htmlLinkCount=len(targets),technicalChecks=dict(fourRealDistinctNativeGenerations=True,allActualPromptReferenceHashesVerified=True,allOriginalHostCacheHashesVerified=True,native1254RGBAOutput1344RGBA=True,onlyUniformAlpha8And45pxPadding=True,noPerFrameFitTranslationScaling=True,logicalRootIdenticalForAllFrames=True,atlasSlicesPixelExact=True,fourGifsExactIntegerTiming=True,allHTMLStaticLinksExist=True,allProtectedSourceHashesUnchanged=True),warnings=warnings,visualReview='Static native contact and boot grid actually inspected. User whole-action original-speed approval pending; no GUI/browser or Unity verification performed.',sharedInventoryModified=False,actionContractModified=False,allGameArtComplete=False,remaining=['User complete-action original-speed approval','Possible true AI pose corrections after review','Unity import/runtime verification']);write(x['qa'],report)
    item=dict(id=p['contractActionId'],name='张飞'+title,entityId=EID,entityName='张飞',actionId=action,category='character-action',manifest=report['animation'],animation=report['animation'],animationSha256=report['animationSha256'],file=atlasfile,sha256=sha(atlasfile),qaRecord=x['qa'],contactSheet=report['contactSheet'],playbackPreview=report['playbackPreview'],previews=previews,referenceList=x['refjson'],referenceListMarkdown=x['refmd'],status=STATUS,artAcceptance=STATUS,userReviewConfirmed=False,frameCount=4,durationsMs=durations,totalDurationMs=total,events=events,loop=loop,exportCanvasSize=list(CANVAS),actualModel=None,actualQuality=None,unityValidation='not_started',warnings=warnings)
    write(x['review'],dict(recordedAt=stamp(),scope='Exactly one own ZhangFei complete-action candidate. No acceptance or shared-index mutation.',actions=[item],newAcceptedActions=0,allGameArtComplete=False,userReviewConfirmed=False,unityValidation='not_started'))
    print(json.dumps(dict(action=action,animation=report['animation'],review=x['review'],qa=x['qa'],referenceList=x['refmd'],warningCount=len(warnings),status=STATUS,**owned(action)),ensure_ascii=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['inspect','package','owned']);p.add_argument('--action',required=True,choices=['idle','hurt']);a=p.parse_args()
    if a.mode=='inspect':inspect(a.action)
    elif a.mode=='package':package(a.action)
    else:print(json.dumps(owned(a.action)))
