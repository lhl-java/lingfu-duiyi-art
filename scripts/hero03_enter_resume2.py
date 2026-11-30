"""Owned hero03 enter candidate workflow. No Git or shared inventory mutations."""
import argparse
import base64
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
MASTER = 'art/characters/hero-03-master-v1.png'
APPROVED = 'delivery/characters/hero-03/master.png'
REC = 'records/continuation-20261127'
QA = 'qa/continuation-20261127'
SOURCE = 'animations/hero-03/front3q/enter/source'
OUT = 'delivery/animations/hero-03/front3q/enter'
STATUS = 'candidate_pending_user_review'
DURATIONS = [70, 80, 90, 90, 100, 130]
PHASES = ['gather_stance', 'step_in', 'turn_reveal', 'open_gesture', 'settle', 'ready']

def stamp(): return datetime.now(timezone.utc).isoformat()
def path(n): return ROOT / n
def sha(n): return hashlib.sha256(path(n).read_bytes()).hexdigest()
def read(n): return json.loads(path(n).read_text(encoding='utf-8-sig'))
def write(n, d):
    p = path(n); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
def src(i,version=1): return f'{SOURCE}/frame-{i:02d}-v{version}.png'
def prompt(i,version=1): return f'prompts/continuation-20261127/hero-03-enter/frame-{i:02d}-{PHASES[i-1]}-resume2'+('' if version==1 else f'-v{version}')+'.txt'
def refname(i,version=1): return f'{REC}/hero-03-enter-frame-{i:02d}-resume2'+('' if version==1 else f'-v{version}')+'-reference-inputs.json'
def receiptname(i,version=1): return f'{REC}/hero03-enter-host-receipts/frame-{i:02d}-v{version}.json'
def selected(i): return src(i,2) if i==5 and path(src(i,2)).exists() else src(i)

BASE = '''Use case: identity-preserve.
Asset type: ONE independently AI-redrawn full-body 2D animation key pose of 胡百草 hero-03, a round elderly Daoist alchemist, for 灵符对弈.
Input image1 is the approved native identity master. Preserve this exact round plump body volume, very large head and friendly warm face, white fluffy topknot with green jade and gold hairpin, thick white brows, swept white mustache and pointed long white beard tied with jade; green-jade outer robe with gold cloud embroidery, ivory crossed inner robe and round ivory trousers, broad ivory sleeves, jade/gold belt clasp, jade and gold hanging ornaments, jade/ivory boots. Same three-quarter-front view, same linework, delicate hand-painted 2D shading, soft light and color palette.
His RIGHT hand on VIEWER-LEFT keeps the same carved green double-gourd medicine bottle, red cord and red tassel; his LEFT hand on VIEWER-RIGHT keeps the same small lidded gold-bronze tripod alchemy censer. Do not swap hands, omit either object, add new equipment or weapons, alter facial identity or make him slimmer or younger. Keep both whole props clearly readable.
Canvas: native1254x1254 square, truly transparent RGBA including all gaps. One full character only; all hair, fingers, both props, tassels, robe hems and both whole boots inside the image, with at least24px visible clear margins. No background, floor, base, ground shadow, glow, aura, mist, magic effects, motion trail, text, grid or watermark. Keep the master body/head and prop magnification; do not shrink or bbox-fit the figure. Independently redraw articulated shoulder, elbow, knee and ankle motion: no rigid translate, scale, mirror, duplicate, or reversed pose. Slight arrival displacement is intentional and must be drawn naturally.
'''
DETAILS = [
    'Frame1/6, gather stance, 0-70ms. Start a gentle arrival from viewer-left: the round torso sits about35px left of the master rest position, knees visibly flexed in a small preparatory dip, upper body inclines forward8 degrees, both elbows tucked toward the belly. Lower the gourd beside viewer-left waist and support the censer close at viewer-right lower ribs, both safely above the knees. Viewer-right boot bears weight flat, viewer-left boot is slightly back with heel raised. Soft closed-mouth pleased smile and eyes open. This is a readable compressed preparing-to-step pose, not the master raised-arm pose.',
    'Frame2/6, step in, 70-150ms. Same round volume as image1 and image2. Mid-step toward the central mark: torso now only15px left of the master rest position and rising from the dip; viewer-left knee lifts forward modestly and that boot is clearly off the ground, angled toe down, while viewer-right leg straightens bearing weight. Gourd hand swings forward to lower chest height, elbow still bent; censer hand steadies near the belly with palm horizontal. Beard, sleeves and red tassel respond gently backward. Keep a warm closed smile and open eyes. A real distinct stride drawing with bent knee and opposite weight-bearing leg.',
    'Frame3/6, turn toward audience, 150-240ms. Forward boot has just planted near its final support spot, trailing viewer-right heel still raised as the body transfers weight and turns its shoulders toward the audience. Torso is near the master center and taller than the dip, preserving full belly. Gourd rises toward viewer-left shoulder, bent elbow opening outward; censer is presented forward at viewer-right mid-chest height with forearm horizontal. Friendly eyes brighten, mouth opens a little. Clearly draw the twist, trailing heel and asymmetrical elbows, preparing the reveal at240ms.',
    'Frame4/6, open gesture / reveal at240ms, 240-330ms. The arrival reaches its bright open presentation: both boots now plant, stance slightly wider than rest, knees softly extended, plump chest proud without changing head/body scale. Right arm opens viewer-left and holds the green gourd near shoulder height; left arm extends viewer-right to present the whole gold censer, palm up and elbow softly bent. Head lifts a little, broad joyful open smile. Sleeves, beard and red tassel swing outward slightly from the stop. This must be the widest inviting presentation pose, not an attack or spell; no effects.',
    'Frame5/6, settle, 330-430ms. Absorb the arrival stop with a small knee flex and torso settling, both boots still grounded near the final stance. Draw arms retracting from the broad reveal: gourd moves inward to viewer-left upper chest, censer comes closer toward viewer-right ribs. Shoulders lower; head tips slightly forward and mouth returns toward a smaller happy smile. The beard and red tassel continue a small follow-through, robe hems relax. Clearly distinct joint angles and compression from frame4; maintain the same round body volume and both props.',
    'Frame6/6, ready, 430-560ms. Finish in a stable cheerful ready stance, both boots flat with weight balanced and knees relaxed. Torso near the master rest center. Right forearm holds the gourd upright at viewer-left chest/shoulder height; left palm supports the gold censer at viewer-right chest height, elbows comfortably open but less spread than frame4. Head upright, friendly warm slightly open smile; beard, sleeves, tassel and hems almost settled. Preserve same plump alchemist and identity; this is a newly redrawn settled final pose, not a copy of the master or another frame.',
]

def init():
    assert sha(MASTER) == sha(APPROVED)
    contract = next(a for a in read('animations/action-contract.json')['actions'] if a['id']=='anim-hero-03-portrait-enter')
    assert contract['designSpecification']['targetFrames']==6 and contract['designSpecification']['targetDurationMs']==sum(DURATIONS)
    assert contract['designSpecification']['events']==[{'name':'custom:reveal','atMs':240}]
    assert not path(OUT).exists()
    for i in range(1,7):
        assert not path(src(i)).exists(), f'Existing source must not be overwritten: {src(i)}'
        p=path(prompt(i)); assert not p.exists(); p.parent.mkdir(parents=True,exist_ok=True)
        extra='' if i==1 else '\nInput image2 is the actual generated enter frame1 candidate, used ONLY for body/prop volume and this arrival camera continuity. It is not an approved identity. Image1 remains the sole accepted identity.\n'
        p.write_text(BASE+extra+'\nRequested pose: '+DETAILS[i-1]+'\n',encoding='utf-8')
    write(f'{REC}/hero03-enter-resume2-plan.json',dict(entityId='hero-03',actionId='enter',createdAt=stamp(),approvedNativeIdentity=MASTER,approvedDeliveryIdentity=APPROVED,masterSha256=sha(MASTER),nativeIdentityEvidence='records/art-inventory.json items master-hero-03 sourceDesignPath',targetFrames=6,durationsMs=DURATIONS,totalDurationMs=sum(DURATIONS),events=contract['designSpecification']['events'],phases=PHASES,artSource='host_image',route='builtin',actualModel=None,actualQuality=None,sourcePerFrameCanvas=[1254,1254],exportCanvas=[1344,1344],exportOffset=[45,45],sourceScale=1,userReviewConfirmed=False,allGameArtComplete=False))
    print({'prepared':6,'noExistingEnterSources':True,'durationsMs':DURATIONS})

def adopt(i, source, receipt_b64, version=1):
    target=path(src(i,version)); assert not target.exists()
    r=json.loads(base64.b64decode(receipt_b64))
    native=Path(source); assert native.is_file()
    target.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(native,target)
    refs=[]
    for index,absolute in enumerate(r['submittedParameters']['referenced_image_paths'],1):
        n=Path(absolute).resolve().relative_to(ROOT).as_posix()
        role='已验收原生胡百草母图：唯一身份、圆润体量、服饰配色、镜头、原持物手侧' if n==MASTER else ('本动作真实出场第1帧候选：仅连续体量及镜头参考，非已验收身份' if n==src(1) else '本动作真实收势第5帧未采用源：定向清理背景光晕，锁定原姿势，不作为已验收身份')
        refs.append(dict(path=n,absolutePath=str(path(n).resolve()),sha256=sha(n),inputImageIndex=index,role=role,actuallyViewedBeforeCall=True,actuallyAttached=True))
    write(refname(i,version),dict(file=src(i,version),absolutePath=str(target),references=refs,referenceCollagesUsed=False,newAcceptances=0))
    r.update(returnedNativePath=str(native),projectCopy=src(i,version),projectCopySha256=sha(src(i,version)),entityId='hero-03',actionId='enter',frame=i,version=version,actualModel=None,actualQuality=None)
    write(receiptname(i,version),r)
    with Image.open(target) as im:
        im.load(); data=dict(width=im.width,height=im.height,mode=im.mode,format=im.format,imageMetadataKeys=list(im.info))
        if 'A' in im.getbands():
            a=im.getchannel('A'); data['alpha']=dict(extrema=list(a.getextrema()),fullyTransparentPixels=a.histogram()[0],bbox=list(a.getbbox() or []),visibleAbove8BBox=list(a.point(lambda x:255 if x>8 else 0).getbbox() or []))
    data.update(file=src(i,version),sha256=sha(src(i,version)),entityId='hero-03',actionId='enter',frame=i,version=version,phase=PHASES[i-1],durationMs=DURATIONS[i-1],recordedAt=stamp(),tool='image_gen.imagegen',route='builtin',art_source='host_image',callId=r.get('callId'),actualModel=None,actualQuality=None,prompt=prompt(i,version),promptSha256=sha(prompt(i,version)),references=refs,submittedParameters=r['submittedParameters'],evidence=dict(returnedNativePath=str(native),receipt=receiptname(i,version),receiptSha256=sha(receiptname(i,version))),nativePixelsUnscaled=True,motionSource='direct_ai_drawn_2d_keyframes',acceptance=STATUS,userReviewConfirmed=False,unverifiedReason='Builtin tool exposes neither actual model nor actual quality; native size is inspected after generation.')
    write(src(i,version)+'.generation.json',data)
    print({'saved':src(i,version),'sha256':sha(src(i,version)),'width':data['width'],'height':data['height'],'mode':data['mode'],'receipt':receiptname(i,version)})

def failure(i, receipt_b64):
    r=json.loads(base64.b64decode(receipt_b64)); n=f'{REC}/hero03-enter-host-receipts/frame-{i:02d}-failure-{r["attempt"]:02d}.json'
    assert not path(n).exists(); write(n,r); print({'failureRecorded':n})

def grid():
    names=[MASTER]+[selected(i) for i in range(1,7)]
    files=[]
    for page in range(4):
        subset=names[page*2:page*2+2]
        im=Image.new('RGB',(900,278*len(subset)),'#eee6d4')
        for row,n in enumerate(subset):
            with Image.open(path(n)) as opened:
                assert opened.size==(1254,1254) and opened.mode=='RGBA'
                crop=opened.crop((150,1000,1050,1254))
            pane=Image.new('RGBA',crop.size,'#eee6d4'); pane.alpha_composite(crop)
            d=ImageDraw.Draw(pane)
            for x in range(150,1050,50):
                d.line((x-150,0,x-150,253),fill='#a4b2a0');d.text((x-148,2),str(x),fill='#123c36')
            for y in range(1050,1254,50):
                d.line((0,y-1000,899,y-1000),fill='#a4b2a0');d.text((2,y-999),str(y),fill='#123c36')
            im.paste(pane.convert('RGB'),(0,row*278+24));ImageDraw.Draw(im).text((4,row*278+5),n+' / native 1:1 crop y1000..1253',fill='#123c36')
        n=f'{QA}/hero-03-enter-boot-grid-{page+1}.png';assert not path(n).exists();im.save(path(n))
        write(n+'.processing.json',dict(file=n,sha256=sha(n),operation='native1to1_boot_crop_with50px_source_coordinate_grid_preview_only',sourceCropRect=[150,1000,900,254],pixelScale=1,derivedFrom=[dict(path=x,sha256=sha(x)) for x in subset],registrationPerformed=False,userReviewConfirmed=False))
        files.append(n)
    print({'nativeBootGridPages':files})

def registration(points):
    pts=json.loads(points);assert len(pts)==7
    grids=[f'{QA}/hero-03-enter-boot-grid-{i}.png' for i in range(1,5)]
    out=f'{QA}/hero-03-enter-registration.json';assert not path(out).exists()
    # Root is based on this action's observed final planted stance, not another entity/action.
    anchor=[605,1225]
    write(out,dict(entityId='hero-03',actionId='enter',recordedAt=stamp(),masterFile=MASTER,masterSha256=sha(MASTER),method='Manual view_image observation of all four actual native1to1 boot-grid pages for this action. Approximate boot-sole centers, not alpha-bbox inference. Shared root suggested from this action final planted pair midpoint near[605,1225].',measurementImages=[dict(file=n,sha256=sha(n)) for n in grids],coordinateOrigin='top-left',units='pixels',sourceCanvas=[1254,1254],sourceAnchorTopLeft=anchor,anchorTopLeft=[anchor[0]+45,anchor[1]+45],sourceToOutputOffset=[45,45],sourceScale=1,perFrameRegistrationShift=[0,0],perFrameBboxFit=False,perFrameRescaling=False,approximateManualSolePoints=[dict(file=n,viewerLeftSole=p[0],viewerRightSole=p[1],uncertaintyPixels=12) for n,p in zip([MASTER]+[selected(i) for i in range(1,7)],pts)],sourceFiles=[dict(file=selected(i),sha256=sha(selected(i))) for i in range(1,7)],anchorMeaning='One constant candidate root at the final ready stance. Arrival step, lifted boot, heel roll, widened reveal stance and settling remain physically visible; no per-frame foot snapping.',warnings=[dict(id='native_enter_step_and_stance_displacement_retained',detail='Arrival uses a raised viewer-left boot in frame2 and rolled viewer-right heel in frame3. Frame1 support and frame4 wide reveal stance differ visibly from final ready. These native positions are retained without registration; review actual-speed step continuity and foot sliding.'),dict(id='manual_action_root_pending_user_review',detail='This action root is a manual final-stance suggestion from its own boot-grid; Unity pivot and visual review pending.'),dict(id='independent_drawing_detail_variation',detail='Independent drawings vary in face, beard, robe ornament, prop angle and hand detail. Identity and hand ownership remain; inspect silhouette and volume continuity at512 and128 before adoption.')],artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started'))
    print(out)

def package():
    assert not path(OUT).exists()
    regname=f'{QA}/hero-03-enter-registration.json';reg=read(regname)
    assert reg['sourceFiles']==[dict(file=selected(i),sha256=sha(selected(i))) for i in range(1,7)]
    for m in reg['measurementImages']:assert sha(m['file'])==m['sha256']
    contract=next(a for a in read('animations/action-contract.json')['actions'] if a['id']=='anim-hero-03-portrait-enter')
    assert contract['approvedMaster']['sha256']==sha(APPROVED)==sha(MASTER)
    assert sum(DURATIONS)==contract['designSpecification']['targetDurationMs']==560
    frames=[];sources=[];warnings=list(reg['warnings']);references=[]
    for i in range(1,7):
        n=selected(i);g=read(n+'.generation.json');assert g['sha256']==sha(n)
        assert g['actualModel'] is None and g['actualQuality'] is None
        assert g['submittedParameters']['transparent_background'] is True
        assert g['references'][0]['path']==MASTER
        for r in g['references']:
            assert sha(r['path'])==r['sha256'] and r['actuallyViewedBeforeCall'] and r['actuallyAttached']
            assert str(path(r['path']).resolve())==r['absolutePath']
        assert g['submittedParameters']['referenced_image_paths']==[r['absolutePath'] for r in g['references']]
        assert sha(g['prompt'])==g['promptSha256']
        # PowerShell stdout converts LF to CRLF when loading the stored prompt;
        # preserve actual submission verbatim, compare textual content after EOL normalization.
        assert path(g['prompt']).read_text(encoding='utf-8').strip()==g['submittedParameters']['prompt'].replace('\r\n','\n')
        with Image.open(path(n)) as opened:
            assert opened.format=='PNG' and opened.size==(1254,1254) and opened.mode=='RGBA'
            im=opened.copy();info=dict(opened.info)
        a=im.getchannel('A');h=a.histogram();assert h[0]>0 and h[255]>0
        bbox=a.point(lambda x:255 if x>8 else 0).getbbox();margins=[bbox[0],bbox[1],1254-bbox[2],1254-bbox[3]];assert min(margins)>=4,(n,bbox)
        if not info.get('icc_profile') and 'srgb' not in info:warnings.append(f'Frame{i}: source sRGB/ICC encoding not disclosed or verified.')
        raw=a.getbbox()
        if min(raw[0],raw[1],1254-raw[2],1254-raw[3])==0:warnings.append(f'Frame{i}: native alpha1..8 noise can touch canvas edge. Original preserved; delivery clears alpha<=8 only.')
        changed=sum(h[1:9]);im.putalpha(a.point(lambda x:0 if x<=8 else x));frame=Image.new('RGBA',(1344,1344));frame.paste(im,(45,45));frames.append(frame)
        sources.append(dict(path=n,sha256=sha(n),generationRecord=n+'.generation.json',generationRecordSha256=sha(n+'.generation.json'),visibleAlphaAbove8BBox=list(bbox),visibleMarginsLTRBPixels=margins,alphaCleanupChangedPixelCount=changed,phase=PHASES[i-1]))
        references.append(dict(frame=i,source=n,output=f'{OUT}/frames/frame-{i-1:02d}.png',references=g['references'],referenceCollagesUsed=False))
    assert len({s['sha256'] for s in sources})==6
    assert len({hashlib.sha256(f.tobytes()).hexdigest() for f in frames})==6
    path(OUT+'/frames').mkdir(parents=True);entries=[];atlas=Image.new('RGBA',(4096,2736))
    pivot=[reg['anchorTopLeft'][0]/1344,1-reg['anchorTopLeft'][1]/1344]
    for k,(f,s,d) in enumerate(zip(frames,sources,DURATIONS)):
        n=f'{OUT}/frames/frame-{k:02d}.png';f.save(path(n));x=8+k%3*1360;y=8+k//3*1360;atlas.paste(f,(x,y))
        entry=dict(frameIndex=k,file=f'frames/frame-{k:02d}.png',sha256=sha(n),phase=PHASES[k],startMs=sum(DURATIONS[:k]),durationMs=d,atlasRectTopLeft=[x,y,1344,1344],atlasRectBottomLeft=[x,2736-y-1344,1344,1344],source=s,registration=dict(sourceOffset=[45,45],sourceScale=1,perFrameTranslation=[0,0],anchorTopLeft=reg['anchorTopLeft'],pivotNormalizedBottomLeft=pivot));entries.append(entry)
        write(n+'.processing.json',dict(file=n,sha256=sha(n),operation='alpha_le8_cleanup_then_uniform45px_transparent_padding_no_scale_or_per_frame_fit',derivedFrom=[s],alphaCleanupChangedPixelCount=s['alphaCleanupChangedPixelCount'],sourceOffset=[45,45],sourceScale=1,canvas=[1344,1344],artAcceptance=STATUS,userReviewConfirmed=False))
    atlas.save(path(OUT+'/atlas.png'))
    with Image.open(path(OUT+'/atlas.png')) as check:
        for f,e in zip(frames,entries):
            x,y,w,h=e['atlasRectTopLeft'];assert check.crop((x,y,x+w,y+h)).tobytes()==f.tobytes()
    write(OUT+'/atlas.json',dict(file='atlas.png',sha256=sha(OUT+'/atlas.png'),canvas=[4096,2736],coordinateOrigin='top-left',units='pixels',rotation=False,trim=False,outerPaddingPixels=8,innerGapPixels=16,extrusionPixels=0,frames=[dict(frameIndex=e['frameIndex'],rect=e['atlasRectTopLeft'],unityRectBottomLeft=e['atlasRectBottomLeft'],pivotNormalizedBottomLeft=pivot) for e in entries]))
    write(OUT+'/atlas.png.processing.json',dict(file=OUT+'/atlas.png',sha256=sha(OUT+'/atlas.png'),operation='3x2_untrimmed_rgba_atlas_fixed_canvases_no_scaling',derivedFrom=[dict(path=f'{OUT}/'+e['file'],sha256=e['sha256']) for e in entries],artAcceptance=STATUS,userReviewConfirmed=False))
    path(OUT+'/previews').mkdir();previews=[];gifchecks=[];contact=Image.new('RGB',(1536,2200))
    for theme,color,top in [('light','#eee6d4',0),('dark','#123c36',1100)]:
        contact.paste(color,(0,top,1536,top+1100))
        for size in (512,128):
            shown=[]
            for f in frames:
                bg=Image.new('RGBA',(1344,1344),color);bg.alpha_composite(f);shown.append(bg.convert('RGB').resize((size,size),Image.Resampling.LANCZOS))
            n=f'{OUT}/previews/enter-{theme}-{size}.gif';shown[0].save(path(n),save_all=True,append_images=shown[1:],duration=DURATIONS,loop=0,disposal=2,optimize=False)
            actual=[]
            with Image.open(path(n)) as check:
                assert check.n_frames==6
                for k in range(6):check.seek(k);actual.append(check.info['duration'])
            assert actual==DURATIONS
            record=dict(file=n,sha256=sha(n),canvas=[size,size],frameCount=6,durationsMs=actual,totalDurationMs=sum(actual),previewRepeats=True,clipLoop=False);gifchecks.append(record);previews.append(n)
            write(n+'.processing.json',dict(**record,operation='actual_speed_integer_ms_light_dark_composite_lanczos_preview_only',derivedFrom=[dict(path=f'{OUT}/'+e['file'],sha256=e['sha256']) for e in entries],artAcceptance=STATUS,userReviewConfirmed=False))
            if size==512:
                for k,f in enumerate(shown):
                    tx=k%3*512;ty=top+k//3*550;contact.paste(f,(tx,ty));ImageDraw.Draw(contact).text((tx+6,ty+518),f'{k+1} {PHASES[k]} {DURATIONS[k]}ms / pending review',fill='#eee6d4' if theme=='dark' else '#123c36')
    cn=OUT+'/previews/contact-light-dark.png';contact.save(path(cn));previews.append(cn)
    write(cn+'.processing.json',dict(file=cn,sha256=sha(cn),operation='light_dark_contact_sheet_composite_downsample_labels_preview_only',derivedFrom=sources,artAcceptance=STATUS,userReviewConfirmed=False))
    html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>胡百草 出场候选</title><style>body{margin:24px;font:18px system-ui;background:#eee6d4;color:#123c36}img{max-width:100%}.row{display:flex;gap:12px;flex-wrap:wrap}.row img{width:512px}button{font:inherit;padding:8px;margin:8px}#single{width:512px;background:#123c36}</style><h1>胡百草 · 出场候选 · 待用户验收</h1><p>6张独立AI二维姿势；70/80/90/90/100/130ms，总560ms，240ms触发custom:reveal。交付单次；GIF为便于审阅按原速重复。</p><div class="row"><img src="enter-light-512.gif"><img src="enter-dark-512.gif"></div><p>128px实际显示大小：</p><img src="enter-light-128.gif" width="128"><img src="enter-dark-128.gif" width="128"><p><button id="play">播放一次</button><button id="stop">暂停并回第一帧</button><span id="readout"></span></p><img id="single" src="../frames/frame-00.png"><p>原始移步、抬脚、脚跟滚动和宽站姿保留；未逐帧平移、缩放或脚底吸附。请审核脚滑、体量与细节连续、原持物手侧、透明边及实际节奏。尚未Unity验证。</p><p><a href="../../../../../../records/continuation-20261127/hero-03-enter-reference-list.md">逐帧参考图清单</a></p><img src="contact-light-dark.png"><script>const durations=[70,80,90,90,100,130],paths=Array.from({length:6},(_,i)=>'../frames/frame-'+String(i).padStart(2,'0')+'.png');paths.forEach(p=>{let i=new Image();i.src=p});let token=0;document.querySelector('#play').onclick=()=>{const t=++token,start=performance.now();function tick(now){if(t!==token)return;let e=Math.min(now-start,560),a=0,k=5;for(let j=0;j<6;j++){a+=durations[j];if(e<a){k=j;break}}document.querySelector('#single').src=paths[k];document.querySelector('#readout').textContent='帧'+(k+1)+' '+Math.round(e)+'ms'+(e>=240?' · reveal':'');if(e<560)requestAnimationFrame(tick)}requestAnimationFrame(tick)};document.querySelector('#stop').onclick=()=>{token++;document.querySelector('#single').src=paths[0];document.querySelector('#readout').textContent='已暂停'};</script></html>'''
    hn=OUT+'/previews/index.html';path(hn).write_text(html,encoding='utf-8');previews.append(hn)
    warnings.append('Atlas uses fixed untrimmed frames and16px gaps without extrusion. Unity filtering/compression and in-engine playback are not verified.')
    manifest=dict(entityId='hero-03',entityName='胡百草',actionId='enter',contractActionId=contract['id'],view='front3q',presentation='full_body_direct_2d_keyframe_candidate',motionSource='direct_ai_drawn_2d_keyframes',sourceNativeCanvas=[1254,1254],exportCanvasSize=[1344,1344],coordinateOrigin='top-left',units='pixels',anchorTopLeft=reg['anchorTopLeft'],pivotNormalizedBottomLeft=pivot,registrationObservation=regname,frameCount=6,durationsMs=DURATIONS,totalDurationMs=560,loop=False,timingMode='variable_integer_frame_durations',events=contract['designSpecification']['events'],eventNote='Reveal at240ms starts frame4. Body only; separate FX are not included.',frames=entries,atlas='atlas.png',sliceMap='atlas.json',approvedMaster=dict(file=APPROVED,sha256=sha(APPROVED)),nativeIdentitySource=dict(file=MASTER,sha256=sha(MASTER)),artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started',warnings=warnings,qaRecord=f'{QA}/hero-03-enter-candidate.json',actualModel=None,actualQuality=None)
    write(OUT+'/animation.json',manifest)
    write(f'{REC}/hero-03-enter-reference-list.json',dict(entityId='hero-03',actionId='enter',frames=references,referenceCollagesUsed=False,actuallyViewedAndAttached=True,userReviewConfirmed=False))
    lines=['# 胡百草出场候选：参考图','', '每次生成或编辑前，实际通过 view_image 打开下列当次图像，再将绝对路径传入 referenced_image_paths。未使用参考拼图。','']
    for r in references:
        lines.extend([f'## 成图第{r["frame"]}帧：`{path(r["output"])}`','',f'源文件：`{path(r["source"])}`',''])
        for ref in r['references']:lines.append(f'- `{ref["absolutePath"]}` — {ref["role"]}。')
        lines.append('')
    lines.extend(['## 未采用且保留的第5帧v1','',f'`{path(src(5))}`：头顶半透明光晕，未进入交付帧。实际输入为已验收native母图和enter01体量候选；参见该帧独立reference-inputs记录。v2为原姿势的定向透明清理，已在上文逐图列出实际原图。',''])
    path(f'{REC}/hero-03-enter-reference-list.md').write_text('\n'.join(lines),encoding='utf-8')
    report=dict(entityId='hero-03',entityName='胡百草',actionId='enter',id=contract['id'],recordedAt=stamp(),animation=OUT+'/animation.json',animationSha256=sha(OUT+'/animation.json'),artAcceptance=STATUS,status=STATUS,userReviewConfirmed=False,internalChecksOnly=True,sourceCount=6,rawSourceCountIncludingRejected=7,frameCount=6,durationsMs=DURATIONS,totalDurationMs=560,events=manifest['events'],loop=False,contactSheet=cn,playbackPreview=previews[0],previews=previews,gifTechnicalChecks=gifchecks,registrationObservation=regname,technicalChecks=dict(distinctActualGeneratedSources=True,allReferenceAndPromptHashesVerified=True,native1254RGBA=True,uniform45pxPaddingNoScale=True,atlasSlicesByteIdentical=True,exactGifTiming=True,visibleSourceMarginsAtLeast4px=True,noPerFrameBboxFit=True),warnings=warnings,visualReview='Native sources and boot grids opened using view_image; actual-speed previews supplied for user review. No GUI acceptance or Unity validation.',referenceList=f'{REC}/hero-03-enter-reference-list.json',generationCalls=7,networkFailures=0,rejectedSource=src(5),rejectionRecord=f'{REC}/hero03-enter-frame05-v1-rejection.json',sharedInventoryModified=False,actionContractModified=False,unityValidation='not_started',allGameArtComplete=False)
    write(f'{QA}/hero-03-enter-candidate.json',report)
    review=dict(actions=[dict(id=contract['id'],name='胡百草 出场',entityId='hero-03',actionId='enter',category='character-action',animation=report['animation'],animationSha256=report['animationSha256'],qaRecord=f'{QA}/hero-03-enter-candidate.json',previews=previews,status=STATUS,acceptanceStatus='pending_user_review',frameCount=6,totalDurationMs=560,events=manifest['events'],warnings=warnings,referenceList=report['referenceList'])],recordedAt=stamp(),userVisualReviewStatus='pending',completedActionCount=0,allGameArtComplete=False,sharedInventoryModified=False,actionContractModified=False)
    write(f'{REC}/review-hero03-enter-items.json',review)
    owned=[str(Path(__file__).resolve().relative_to(ROOT)).replace('\\','/')]
    for folder in (SOURCE,OUT,'prompts/continuation-20261127/hero-03-enter',f'{REC}/hero03-enter-host-receipts'):
        owned.extend(p.relative_to(ROOT).as_posix() for p in path(folder).rglob('*') if p.is_file() and ('prompts/' not in folder or 'resume2' in p.name))
    owned.extend(p.relative_to(ROOT).as_posix() for p in path(REC).glob('*') if p.is_file() and ('hero-03-enter' in p.name and ('resume2' in p.name or 'reference-list' in p.name) or p.name in ('hero03-enter-resume2-plan.json','hero03-enter-frame05-v1-rejection.json','review-hero03-enter-items.json')))
    owned.extend(p.relative_to(ROOT).as_posix() for p in path(QA).glob('hero-03-enter*') if p.is_file())
    owned=sorted(set(owned));ownedname=f'{REC}/hero03-enter-owned-files.json'
    write(ownedname,dict(entityId='hero-03',actionId='enter',recordedAt=stamp(),files=[dict(path=n,sha256=sha(n),bytes=path(n).stat().st_size) for n in owned],selfManifest=ownedname,selfManifestExcludedFromOwnHash=True,artAcceptance=STATUS,userReviewConfirmed=False,gitOperationsPerformed=False))
    print({'animation':report['animation'],'sha256':report['animationSha256'],'review':f'{REC}/review-hero03-enter-items.json','ownedFiles':len(owned),'networkFailures':0,'newAcceptances':0})

if __name__=='__main__':
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='mode',required=True)
    sub.add_parser('init')
    sub.add_parser('grid'); sub.add_parser('package')
    a=sub.add_parser('registration');a.add_argument('--points',required=True)
    a=sub.add_parser('adopt'); a.add_argument('--frame',type=int,required=True); a.add_argument('--source',required=True); a.add_argument('--receipt-base64',required=True); a.add_argument('--version',type=int,default=1)
    a=sub.add_parser('failure'); a.add_argument('--frame',type=int,required=True); a.add_argument('--receipt-base64',required=True)
    args=p.parse_args()
    if args.mode=='init': init()
    elif args.mode=='adopt': adopt(args.frame,args.source,args.receipt_base64,args.version)
    elif args.mode=='failure': failure(args.frame,args.receipt_base64)
    elif args.mode=='grid': grid()
    elif args.mode=='registration': registration(args.points)
    elif args.mode=='package': package()
