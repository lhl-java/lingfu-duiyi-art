"""Package real hero03 key poses with fixed padding; never grants acceptance."""
import argparse, hashlib, json, math
from pathlib import Path
from PIL import Image, ImageDraw
from hero03_motion_plan import ROOT, read, write, sha, stamp, MASTER, CONFIG, STATUS, selected_sources

NATIVE=(1254,1254)
CANVAS=(1344,1344)

def rel(path):
    return path.resolve().relative_to(ROOT).as_posix()

def composite(frame,color,size):
    background=Image.new('RGBA',CANVAS,color)
    background.alpha_composite(frame)
    return background.convert('RGB').resize((size,size),Image.Resampling.LANCZOS)

def package(action,registration_name):
    config=CONFIG[action]
    durations=config['durations']; phases=config['phases']; count=len(phases)
    output=ROOT/f'delivery/animations/hero-03/front3q/{action}'
    qa_name=f'qa/continuation-20261127/hero-03-{action}-candidate.json'
    assert not output.exists() and not (ROOT/qa_name).exists(), 'Refuse to overwrite candidate package'
    registration=read(registration_name)
    assert registration['entityId']=='hero-03' and registration['actionId']==action
    assert registration['masterSha256']==sha(MASTER)
    assert registration['sourceToOutputOffset']==[45,45] and registration['sourceScale']==1
    anchor=registration['anchorTopLeft']
    assert len(anchor)==2 and all(0<=v<1344 for v in anchor)
    assert sha(registration['measurementImage'])==registration['measurementImageSha256']
    contract=read('animations/action-contract.json')
    entity=next(e for e in contract['entities'] if e['id']=='hero-03')
    assert entity['approvedMaster']['file']==MASTER and entity['approvedMaster']['sha256']==sha(MASTER)
    selected=selected_sources()['actions'][action]
    sources=[]; frames=[]; warnings=[]
    for index,phase in enumerate(phases,1):
        name=selected[str(index)]
        generation=read(name+'.generation.json')
        assert sha(name)==generation['sha256']
        assert generation['entityId']=='hero-03' and generation['actionId']==action
        assert generation['frame']==index and generation['phase']==phase
        refs=generation['references']
        assert refs[0]['path']==MASTER
        assert [r['path'] for r in refs[-2:]]==['references/art/mail-ui.png','references/art/team-ui.png']
        if index>1:
            assert len(refs)==4 and refs[1]['path']==selected[str(index-1)]
        for reference in refs:
            assert sha(reference['path'])==reference['sha256']
            assert Path(reference['absolutePath']).is_absolute()
            assert reference['actuallyViewedBeforeCall'] and reference['actuallyAttached']
        assert sha(generation['prompt'])==generation['promptSha256']
        assert generation['actualModel'] is None and generation['actualQuality'] is None
        with Image.open(ROOT/name) as opened:
            opened.load()
            assert opened.size==NATIVE and opened.mode=='RGBA' and opened.format=='PNG'
            image=opened.copy()
            if not opened.info.get('icc_profile') and 'srgb' not in opened.info:
                warnings.append(f'Frame{index}: Source has neither an sRGB chunk nor an ICC profile; sRGB encoding is unverified.')
        alpha=image.getchannel('A'); histogram=alpha.histogram()
        assert histogram[0]>0 and histogram[255]>0
        visible=alpha.point(lambda value:255 if value>8 else 0).getbbox()
        assert visible
        margins=[visible[0],visible[1],1254-visible[2],1254-visible[3]]
        assert min(margins)>=4, f'{action} frame{index}: visible source clipping requires redraw'
        raw=alpha.getbbox()
        if min(raw[0],raw[1],1254-raw[2],1254-raw[3])==0:
            warnings.append(f'Frame{index}: nonzero native alpha touches an edge; visible alpha above8 stays inside. Raw source retained; delivery clears alpha<=8 only.')
        changed=sum(histogram[1:9])
        image.putalpha(alpha.point(lambda value:0 if value<=8 else value))
        frame=Image.new('RGBA',CANVAS); frame.paste(image,(45,45))
        frames.append(frame)
        sources.append(dict(path=name,sha256=sha(name),generationRecord=name+'.generation.json',
            generationRecordSha256=sha(name+'.generation.json'),phase=phase,
            visibleAlphaAbove8BBox=list(visible),visibleMarginsLTRBPixels=margins,alphaCleanupChangedPixelCount=changed))
    assert len({s['sha256'] for s in sources})==count
    assert len({hashlib.sha256(f.tobytes()).hexdigest() for f in frames})==count
    assert registration['sourceFiles']==[dict(file=s['path'],sha256=s['sha256']) for s in sources]
    (output/'frames').mkdir(parents=True)
    cols=2 if count==4 else 3
    atlas_size=(2736 if count==4 else 4096,2736)
    atlas=Image.new('RGBA',atlas_size)
    entries=[]; pivot=[anchor[0]/1344,1-anchor[1]/1344]
    for index,(frame,source,duration) in enumerate(zip(frames,sources,durations)):
        destination=output/f'frames/frame-{index:02d}.png'; frame.save(destination)
        x,y=8+index%cols*1360,8+index//cols*1360
        atlas.paste(frame,(x,y))
        entry=dict(frameIndex=index,file=f'frames/frame-{index:02d}.png',sha256=sha(destination),
            phase=phases[index],durationMs=duration,startMs=sum(durations[:index]),
            atlasRectTopLeft=[x,y,1344,1344],atlasRectBottomLeft=[x,atlas_size[1]-y-1344,1344,1344],
            source=source,registration=dict(sourceOffset=[45,45],sourceScale=1,perFrameTranslation=[0,0],
                anchorTopLeft=anchor,pivotNormalizedBottomLeft=pivot))
        entries.append(entry)
        write(rel(destination)+'.processing.json',dict(file=rel(destination),sha256=entry['sha256'],
            operation='alpha_le8_cleanup_then_uniform45px_padding_no_scaling_no_perframe_registration',
            derivedFrom=[source],alphaCleanupChangedPixelCount=source['alphaCleanupChangedPixelCount'],
            sourceOffset=[45,45],sourceScale=1,upscaled=False,canvas=list(CANVAS),artAcceptance=STATUS,userReviewConfirmed=False))
    atlas_path=output/'atlas.png'; atlas.save(atlas_path)
    with Image.open(atlas_path) as reopened:
        for frame,entry in zip(frames,entries):
            x,y,w,h=entry['atlasRectTopLeft']
            assert reopened.crop((x,y,x+w,y+h)).tobytes()==frame.tobytes()
    write(rel(output/'atlas.json'),dict(file='atlas.png',sha256=sha(atlas_path),canvas=list(atlas_size),
        coordinateOrigin='top-left',units='pixels',rotation=False,trim=False,outerPaddingPixels=8,
        innerGapPixels=16,extrusionPixels=0,frames=[dict(frameIndex=f['frameIndex'],rect=f['atlasRectTopLeft'],
            unityRectBottomLeft=f['atlasRectBottomLeft'],pivotNormalizedBottomLeft=pivot) for f in entries]))
    write(rel(atlas_path)+'.processing.json',dict(file=rel(atlas_path),sha256=sha(atlas_path),
        operation=f'{cols}x2_fixed_canvas_rgba_atlas_no_trim_no_rotation_no_scaling',
        derivedFrom=[dict(path=rel(output/f['file']),sha256=f['sha256']) for f in entries],artAcceptance=STATUS,userReviewConfirmed=False))
    previews=output/'previews'; previews.mkdir()
    gif_records=[]
    contact=Image.new('RGB',(512*cols,2200))
    for theme,color,top in [('light','#eee6d4',0),('dark','#123c36',1100)]:
        contact.paste(color,(0,top,512*cols,top+1100))
        for size in (512,128):
            shown=[composite(frame,color,size) for frame in frames]
            path=previews/f'{action}-{theme}-{size}.gif'
            shown[0].save(path,save_all=True,append_images=shown[1:],duration=durations,loop=0,disposal=2,optimize=False)
            actual=[]
            with Image.open(path) as checked:
                assert checked.n_frames==count
                for frame_index in range(count):
                    checked.seek(frame_index); actual.append(checked.info['duration'])
            assert actual==durations
            record=dict(file=rel(path),sha256=sha(path),canvas=[size,size],frames=count,durationsMs=actual,
                totalDurationMs=sum(actual),previewRepeats=True,clipLoop=config['loop'])
            gif_records.append(record)
            write(rel(path)+'.processing.json',dict(**record,
                operation='actual_duration_gif_light_dark_composite_and_lanczos_downsample_preview_only',
                derivedFrom=[dict(path=rel(output/f['file']),sha256=f['sha256']) for f in entries],
                artAcceptance=STATUS,userReviewConfirmed=False))
            if size==512:
                for index,image in enumerate(shown):
                    tx,ty=512*(index%cols),top+550*(index//cols)
                    contact.paste(image,(tx,ty))
                    ImageDraw.Draw(contact).text((tx+8,ty+518),f'{index+1} {phases[index]} {durations[index]}ms / pending user review',
                        fill='#eee6d4' if theme=='dark' else '#123c36')
    contact_path=previews/'contact-light-dark.png'; contact.save(contact_path)
    write(rel(contact_path)+'.processing.json',dict(file=rel(contact_path),sha256=sha(contact_path),
        operation='light_dark_contact_sheet_composite_downsample_labels_preview_only',
        derivedFrom=[dict(path=rel(output/f['file']),sha256=f['sha256']) for f in entries],artAcceptance=STATUS,userReviewConfirmed=False))
    warnings.extend(registration.get('warnings',[]))
    warnings.append('Atlas uses fixed untrimmed frames and16px gaps without edge extrusion; Unity filtering/compression remains unverified.')
    total=sum(durations)
    manifest=dict(entityId='hero-03',entityName='胡百草',actionId=action,contractActionId=f'anim-hero-03-portrait-{action}',
        view='front3q',presentation='full_body_direct_2d_keyframe_candidate',motionSource='direct_ai_drawn_2d_keyframes',
        sourceNativeCanvas=list(NATIVE),exportCanvasSize=list(CANVAS),coordinateOrigin='top-left',units='pixels',
        anchorTopLeft=anchor,pivotNormalizedBottomLeft=pivot,registrationObservation=registration_name,frameCount=count,
        durationsMs=durations,totalDurationMs=total,loop=config['loop'],timingMode='variable_integer_frame_durations',
        events=config['events'],eventNote='Action events follow the recorded design contract; body motion only, projectile and FX separate.',
        frames=entries,atlas='atlas.png',sliceMap='atlas.json',approvedMaster=dict(file=MASTER,sha256=sha(MASTER)),
        artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started',warnings=warnings,qaRecord=qa_name)
    write(rel(output/'animation.json'),manifest)
    html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>胡百草 ACTIONNAME 候选</title><style>body{margin:24px;font:18px system-ui;background:#eee6d4;color:#123c36}img{max-width:100%}.row{display:flex;gap:12px;flex-wrap:wrap}.row img{width:min(512px,42vw)}button{font:inherit;margin:8px;padding:8px}#single{width:512px;background:#123c36}</style><h1>胡百草 · ACTIONNAME候选，请审核这一批</h1><p>COUNT张独立重绘姿势，整数毫秒时序 DURATIONS，总TOTALms。交付LOOPTITLE。GIF以原速重复展示；没有GUI代审或Unity验证。</p><div class="row"><img src="ACTION-light-512.gif" alt="浅底实速"><img src="ACTION-dark-512.gif" alt="深底实速"></div><p>128像素实际显示大小：</p><img src="ACTION-light-128.gif" width="128" alt="浅底128"><img src="ACTION-dark-128.gif" width="128" alt="深底128"><p><button id="play">按交付时序播放</button><button id="stop">暂停并回第一帧</button><span id="readout"></span></p><img id="single" src="../frames/frame-00.png" alt="实速PNG播放器"><p>请核对葫芦/丹炉持手侧、头脸与身体尺度、发力和恢复、脚底漂移、透明边、实速节奏及循环接缝。自动文件检查不代表用户视觉通过。</p><img src="contact-light-dark.png" alt="逐帧明暗联系表"><script>const durations=DURATIONS,paths=Array.from({length:COUNT},(_,i)=>'../frames/frame-'+String(i).padStart(2,'0')+'.png');paths.forEach(p=>{const i=new Image();i.src=p});let token=0;document.querySelector('#play').onclick=()=>{const t=++token,start=performance.now();function tick(now){if(t!==token)return;const raw=now-start,elapsed=LOOP?raw%TOTAL:Math.min(raw,TOTAL);let acc=0,index=COUNT-1;for(let i=0;i<COUNT;i++){acc+=durations[i];if(elapsed<acc){index=i;break}}document.querySelector('#single').src=paths[index];document.querySelector('#readout').textContent='帧'+(index+1)+' · '+Math.round(elapsed)+'ms';if(LOOP||raw<TOTAL)requestAnimationFrame(tick)}requestAnimationFrame(tick)};document.querySelector('#stop').onclick=()=>{token++;document.querySelector('#single').src=paths[0];document.querySelector('#readout').textContent='已暂停'};</script></html>'''
    for key,value in [('ACTIONNAME',config['name']),('LOOPTITLE','循环' if config['loop'] else '单次触发'),('ACTION',action),('DURATIONS',json.dumps(durations)),('COUNT',str(count)),('TOTAL',str(total)),('LOOP','true' if config['loop'] else 'false')]:
        html=html.replace(key,value)
    (previews/'index.html').write_text(html,encoding='utf-8')
    report=dict(entityId='hero-03',entityName='胡百草',actionId=action,id=f'anim-hero-03-portrait-{action}',recordedAt=stamp(),
        animation=rel(output/'animation.json'),animationSha256=sha(output/'animation.json'),artAcceptance=STATUS,status=STATUS,
        userReviewConfirmed=False,internalChecksOnly=True,sourceCount=count,frameCount=count,durationsMs=durations,totalDurationMs=total,
        loop=config['loop'],contactSheet=rel(contact_path),playbackPreview=gif_records[0]['file'],
        previews=[g['file'] for g in gif_records]+[rel(contact_path),rel(previews/'index.html')],gifTechnicalChecks=gif_records,
        registrationObservation=registration_name,technicalChecks=dict(distinctActualGeneratedSources=True,allReferenceAndPromptHashesVerified=True,
            native1254RGBA=True,uniform45pxPaddingNoScale=True,atlasSlicesByteIdentical=True,exactGifTiming=True,visibleSourceMarginsAtLeast4px=True),
        warnings=warnings,visualReview='File observations only; user actual-speed and visual review pending. No GUI automation used.',
        sharedInventoryModified=False,actionContractModified=False,unityValidation='not_started',allGameArtComplete=False)
    write(qa_name,report)
    review_name='records/continuation-20261127/review-hero03-items.json'
    review=read(review_name) if (ROOT/review_name).exists() else dict(actions=[])
    assert not any(e['id']==report['id'] for e in review['actions'])
    review['actions'].append(dict(id=report['id'],name='胡百草 '+config['name'],entityId='hero-03',actionId=action,
        category='character-action',animation=report['animation'],qaRecord=qa_name,previews=report['previews'],status=STATUS,
        frameCount=count,totalDurationMs=total,warnings=warnings))
    review.update(recordedAt=stamp(),userVisualReviewStatus='pending',allGameArtComplete=False)
    write(review_name,review)
    return dict(action=action,animation=report['animation'],frames=count,durationMs=total,technicalErrors=0,newAcceptances=0)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--action',choices=list(CONFIG),required=True)
    parser.add_argument('--registration',required=True)
    args=parser.parse_args()
    print(package(args.action,args.registration))
