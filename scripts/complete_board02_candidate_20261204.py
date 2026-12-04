"""Assemble existing native board art and audit a complete art-space layout."""
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
from html import escape
import json
import math
import os
from pathlib import Path
import shutil

from PIL import Image, ImageDraw
import ui_art_compositor as ui

ROOT = Path(__file__).resolve().parents[1]
DEST = 'delivery/boards/board-02/candidates/complete-20261204-v1'
REC = 'records/continuation-20261204/board02'
PRE = 'previews/continuation-20261204/board02'
QA = 'qa/continuation-20261204/board02'
METHOD = 'records/user-reviews/20261203/board-native-assembly-method-confirmed.json'
FILES = dict(background='art/scenes/board-02-background-padded-v1.png',
    table='art/scenes/board-02-table-v1.png',
    foreground='art/scenes/board-02-foreground-v1.png',
    props='art/scenes/board-02-props-v1.png')
ORDER = ['background','table','foreground','props']
CLEAR = [325,248,1595,887]
STAMP = datetime.now(timezone.utc).isoformat()
references = {}
outputs = []


def read(rel): return json.loads((ROOT / rel).read_text(encoding='utf-8-sig'))
def sha(rel): return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
def rel(path): return path.relative_to(ROOT).as_posix()


def write(name, data):
    p = ROOT / name
    assert not p.exists(), 'Preserve previous candidate: ' + name
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def ref(name, purpose):
    if name not in references:
        references[name] = dict(path=name,absolutePath=str((ROOT/name).resolve()),sha256=sha(name),purposes=[])
    if purpose not in references[name]['purposes']:references[name]['purposes'].append(purpose)
    return name


def save(name, image, inputs, operation, native=False):
    target = ROOT/name
    assert not target.exists()
    target.parent.mkdir(parents=True,exist_ok=True)
    image.save(target)
    entry=dict(file=name,absolutePath=str(target.resolve()),sha256=sha(name),canvas=list(image.size),mode=image.mode,
        operation=operation,artSource='existing',newImageGeneration=False,
        sourcePixelsUpscaled=False if native else None,boardLayerNativeScaleOne=native,
        derivedFrom=[dict(path=p,absolutePath=str((ROOT/p).resolve()),sha256=sha(p)) for p in dict.fromkeys(inputs)],
        userVisualReview='pending',unityValidation='not_started',wholeGameArtComplete=False,recordedAt=STAMP)
    write(name+'.processing.json',entry)
    outputs.append(entry)
    return entry


def load(name, purpose):
    ref(name,purpose)
    with Image.open(ROOT/name) as opened:return opened.convert('RGBA')


def inside(box, container):
    return box[0]>=container[0] and box[1]>=container[1] and box[2]<=container[2] and box[3]<=container[3]


def intersection(a,b):
    l,t,r,s=max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3])
    return max(0,r-l)*max(0,s-t)


def main():
    assert not (ROOT/DEST).exists() and not (ROOT/(REC+'/package-v1.json')).exists()
    method=read(METHOD)
    ref(METHOD,'Actual human permission for unit-scale native tile/layer composition; not artwork acceptance.')
    layers={}
    layer_entries=[]
    for kind,source in FILES.items():
        image=load(source,'Existing native1:1 '+kind+' board layer; retain source pixels.')
        assert image.size==(1920,1080)
        target=f'{DEST}/{kind}.png';p=ROOT/target;p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes((ROOT/source).read_bytes());assert sha(target)==sha(source)
        entry=dict(id=kind,file=target,absolutePath=str(p.resolve()),sha256=sha(target),canvas=[1920,1080],
            operation='byte_identical_copy_of_existing_unit_scale_candidate',nativeScale=[1,1],
            source=source,sourceAbsolutePath=str((ROOT/source).resolve()),sourceSha256=sha(source),
            processingRecord=source+'.processing.json',processingRecordSha256=sha(source+'.processing.json'),
            userVisualReview='pending',newImageGeneration=False,sourcePixelsUpscaled=False,
            assemblyMethodEvidence=METHOD,assemblyMethodEvidenceSha256=sha(METHOD))
        write(target+'.processing.json',entry);outputs.append(entry);layer_entries.append(entry);layers[kind]=image
    background_layout=read('records/continuation-20261204/board02/background-layout-v1.json')
    rebuilt=Image.new('RGBA',(1920,1080))
    for tile in background_layout['items']:
        source=load(tile['source'],'Original generated board background tile;1:1 crop mapping retained.')
        assert sha(tile['source'])==tile['sha256'] and tile['scale']==[1,1]
        patch=source.crop(tuple(tile['cropHalfOpen']))
        x,y,r,b=tile['outputRegion'];assert patch.size==(r-x,b-y)
        rebuilt.paste(patch,(x,y))
    assert rebuilt.convert('RGB').tobytes()==layers['background'].convert('RGB').tobytes()
    board=Image.new('RGBA',(1920,1080))
    for kind in ORDER:board.alpha_composite(layers[kind])
    flat=save(f'{DEST}/composite.png',board,[FILES[k] for k in ORDER],'four_existing_unit_scale_layers_alpha_composite',native=True)
    save(f'{PRE}/board-empty-960.png',board.convert('RGB').resize((960,540),Image.Resampling.LANCZOS),
        [flat['file']],'review_thumbnail_only')
    geometry=dict(referenceCanvas=[1920,1080],coordinateOrigin='top-left',clearRectXYXY=CLEAR,
        layoutBasis='Existing14-unit technical probe expanded to a complete art-space fixture; no client code available.',
        normalizedCoordinatesAvailable=True,slots=[],hands=[],heroes=[],hud=[],hitboxes=[],
        scalingPolicy='Reference1920x1080 uniform contain with letterboxing; UI components remain anchored to edges/centers.',
        states=['full_board_14_units_10_hand','hand_card_inspection','actual_attack_original_timing'])
    fixture_inputs=list(FILES.values())
    scene=board.copy()
    text_layers=[]
    def control(identifier,state,rect,purpose):
        info=ui.CONTROLS[identifier+'::'+state];source=info['file'];im=load(source,purpose);fixture_inputs.append(source)
        x,y,w,h=rect
        image=ui.nine(im,(w,h),info['borderLBRTPixels']) if info['nineSlice'] else im.copy()
        if not info['nineSlice']:image.thumbnail((w,h),Image.Resampling.LANCZOS)
        scene.alpha_composite(image,(x,y))
        return source
    def text(value,rect,size=24,color='#294d43',weight=500):
        text_layers.append(ui.draw_text(scene,value,rect,size,color,'center',weight))
    def picture(source,rect,purpose):
        im=load(source,purpose);fixture_inputs.append(source);x,y,w,h=rect;im.thumbnail((w,h),Image.Resampling.LANCZOS)
        at=(x+(w-im.width)//2,y+(h-im.height)//2);scene.alpha_composite(im,at)
        return [at[0],at[1],im.width,im.height]
    for side,faction,y in [('opponent',2,300),('player',1,570)]:
        for i in range(7):
            x=360+170*i;source=f'delivery/cards/field-portraits/collectible-f0{faction}-minion-{i+1:02d}.png'
            footprint=[x,y,160,176];portrait=picture(source,[x,y,160,160],'Accepted static field portrait in14-unit fixture.')
            control('ctrl-003','default',[x,y+176,160,36],'Accepted paper stat panel; art-space composition only.')
            text(f'{i+1} / {i+2}',[x+8,y+176,144,34],23)
            box=[x,y,x+160,y+176]
            counts={kind:sum(layers[kind].getchannel('A').crop(tuple(box)).histogram()[1:]) for kind in ['foreground','props']}
            assert inside(box,CLEAR) and not any(counts.values())
            entry=dict(id=side+'-'+str(i+1),side=side,slot=i+1,file=source,sha256=sha(source),portraitRect=portrait,
                hitboxXYWH=footprint,statsXYWH=[x,y+176,160,36],artOcclusionPixels=counts,
                anchorNormalized=[(x+80)/1920,(y+160)/1080],anchorTopLeft=[x+80,y+160])
            geometry['slots'].append(entry);geometry['hitboxes'].append(dict(id=entry['id'],kind='field_target',rect=footprint))
    for side,eid,rect in [('opponent','hero-02',[790,24,360,176]),('player','hero-01',[35,840,285,202])]:
        x,y,w,h=rect;control('ctrl-003','default',rect,'Accepted paper hero summary control.')
        image_rect=[x+16,y+15,106,130]
        placed=picture(f'delivery/characters/{eid}/portrait.png',image_rect,'Accepted static hero portrait for upper/lower hero fixture.')
        text('苏小铃' if side=='opponent' else '沈青岚',[x+128,y+25,w-145,36],27)
        text('生命 30',[x+128,y+72,w-145,34],24)
        text('灵气 5/5' if side=='opponent' else '灵气 6/6',[x+128,y+112,w-145,32],22)
        geometry['heroes'].append(dict(side=side,entityId=eid,rect=rect,portraitRect=placed))
    for i in range(10):picture('delivery/cards/components/card-back-01.png',[420+i*32,36,70,100],'Accepted card back for opponent10-card visual capacity fixture; overlaps are intentional.')
    for side,rect in [('left',[30,300,185,360]),('right',[1705,300,185,360])]:
        x,y,w,h=rect;control('ctrl-003','default',rect,'Accepted jade/paper HUD panel.')
        labels=['第6回合','战斗记录','对弈菜单','法器 1 / 2'] if side=='left' else ['对手手牌 10','对手牌库 18','我方牌库 19','场上 7 / 7']
        for j,label in enumerate(labels):text(label,[x+12,y+28+j*74,w-24,45],24)
        geometry['hud'].append(dict(id=side+'-hud',rect=rect,labels=labels))
    endrect=[1705,730,185,70];control('ctrl-005','normal',endrect,'Accepted end-turn visual control, not functional input.')
    text('结束回合',endrect,27,'#fff0c4',600);geometry['hitboxes'].append(dict(id='end-turn',kind='ui_action',rect=endrect))
    picture('delivery/ui/candidates/continuation-20261127/spring-ornaments/lantern-knot-v1-display-110x126.png',[28,28,110,126],
        'Accepted Spring Festival ornament; control-family contextual finish.')
    hand_ids=['collectible-f01-minion-01','collectible-f01-spell-02','collectible-f01-relic-01','collectible-neutral-minion-03',
        'collectible-f01-spell-01','collectible-f02-minion-01','collectible-f02-spell-01','collectible-f03-minion-01',
        'collectible-f03-spell-01','collectible-neutral-spell-01']
    hand_assets=[]
    for i,cid in enumerate(hand_ids):
        face,_,sources=ui.card_face(cid,mini=False)
        for source in sources:ref(source,'Accepted card illustration/frame/mask/rarity input used by existing card compositor.')
        ref(str(ui.FONT.relative_to(ROOT)).replace('\\','/'),'Project font for native separate text; preview rule values are art-test data.')
        small=face.resize((120,160),Image.Resampling.LANCZOS);name=f'{PRE}/cards/{cid}-120.png'
        entry=save(name,small,sources+[str(ui.FONT.relative_to(ROOT)).replace('\\','/')],'existing_card_face_preview_downsample')
        large_name=f'{PRE}/cards/{cid}-300.png';save(large_name,face.resize((300,400),Image.Resampling.LANCZOS),
            sources+[str(ui.FONT.relative_to(ROOT)).replace('\\','/')],'existing_card_face_inspection_preview_downsample')
        fixture_inputs.extend(sources);fixture_inputs.append(name)
        rect=[350+i*123,885,120,160];scene.alpha_composite(small,tuple(rect[:2]))
        item=dict(cardId=cid,file=name,sha256=entry['sha256'],inspectFile=large_name,rect=rect,
            anchorNormalized=[rect[0]/1920,rect[1]/1080],previewOnlyRuleValues=True)
        geometry['hands'].append(item);hand_assets.append(item)
        geometry['hitboxes'].append(dict(id='hand-'+str(i+1),kind='own_hand_card',rect=rect))
    geometry['font']=str(ui.FONT.relative_to(ROOT)).replace('\\','/');fixture_inputs.append(geometry['font'])
    geometry['textLayers']=text_layers
    geometry['intentionalOverlaps']=['Opponent facedown card stack','Card inspection popup overlays the board only while explicitly opened.']
    # Hitboxes are UI/field art-space targets. Hidden opponent cards are not own-card targets.
    conflicts=[]
    for i,a in enumerate(geometry['hitboxes']):
        aa=[a['rect'][0],a['rect'][1],a['rect'][0]+a['rect'][2],a['rect'][1]+a['rect'][3]]
        assert inside(aa,[16,16,1904,1064]),a['id']
        for b in geometry['hitboxes'][i+1:]:
            bb=[b['rect'][0],b['rect'][1],b['rect'][0]+b['rect'][2],b['rect'][1]+b['rect'][3]]
            if intersection(aa,bb):conflicts.append([a['id'],b['id']])
    assert not conflicts
    full=save(f'{PRE}/gameplay-full-1920.png',scene,fixture_inputs,'complete_art_space_fixture_from_existing_accepted_components')
    save(f'{PRE}/gameplay-full-960.png',scene.convert('RGB').resize((960,540),Image.Resampling.LANCZOS),[full['file']],'review_thumbnail_only')
    inspected=scene.copy();popup=Image.open(ROOT/hand_assets[0]['inspectFile']).convert('RGBA');inspected.alpha_composite(popup,(805,355))
    save(f'{PRE}/gameplay-inspect-1920.png',inspected,[full['file'],hand_assets[0]['inspectFile']],'explicit_card_inspection_popup_fixture')
    contract=read('animations/action-contract.json');motion=[];selected=None
    overlay=Image.new('RGBA',(1920,1080))
    for action in contract['actions']:
        package=action.get('acceptedPackage') or action.get('candidatePackage') or action.get('reviewedCandidatePackage') or {}
        name=package.get('animation') or ((action.get('outputDirectory')+'/animation.json') if action.get('outputDirectory') else None)
        if not name or not (ROOT/name).is_file():continue
        data=read(name);folder=(ROOT/name).parent;anchor=data.get('anchorTopLeft') or action.get('actualAnchor')
        if not anchor:continue
        union=None;frame_rows=[]
        for frame in data['frames']:
            source=rel(folder/frame['file']);ref(source,'Actual existing runtime frame used only for motion envelope measurement.')
            with Image.open(ROOT/source) as f:
                assert f.mode=='RGBA';bbox=f.getchannel('A').point(lambda p:255 if p>8 else 0).getbbox();size=f.size
            if bbox:union=list(bbox) if union is None else [min(union[0],bbox[0]),min(union[1],bbox[1]),max(union[2],bbox[2]),max(union[3],bbox[3])]
            frame_rows.append(dict(file=source,sha256=sha(source),alphaAbove8BBox=bbox,durationMs=frame['durationMs']))
        scale=160/max(size);bounds=[]
        for slot in geometry['slots']:
            root_x,root_y=slot['anchorTopLeft'];x=root_x-anchor[0]*scale;y=root_y-anchor[1]*scale
            box=[math.floor(x+union[0]*scale)-2,math.floor(y+union[1]*scale)-2,math.ceil(x+union[2]*scale)+2,math.ceil(y+union[3]*scale)+2]
            counts={kind:sum(layers[kind].getchannel('A').crop(tuple(box)).histogram()[1:]) for kind in ['foreground','props']}
            bounds.append(dict(slot=slot['id'],envelopeXYXY=box,insideBoardClearRect=inside(box,CLEAR),
                foregroundPropsEnvelopeOcclusionPixels=counts))
        report=dict(id=action['id'],entityId=action['entityId'],action=action['actionId'],animation=name,animationSHA256=sha(name),
            sourceCanvas=list(size),fixedDisplayScale=scale,fixedAnchorTopLeft=anchor,frameCount=len(frame_rows),
            nativeUnionAlphaBBox=union,frames=frame_rows,probes=bounds,
            scope='Conservative full motion-envelope rectangle at a fixed art-space scale, not actual client collision or animation approval.')
        motion.append(report)
        if action['entityId']=='collectible-f01-minion-02' and action['actionId']=='attack':selected=report
    assert selected
    selected_slot=next(s for s in geometry['slots'] if s['id']=='player-2')
    motion_bg=scene.copy()
    # Restore the selected portrait region with the unchanged four-layer board,
    # then display source frames at one fixed uniform UI scale and fixed root.
    x,y,w,h=selected_slot['portraitRect'];motion_bg.paste(board.crop((x,y,x+w,y+h)),(x,y))
    first=Image.open(ROOT/selected['frames'][0]['file']).convert('RGBA');shown=first.resize((160,160),Image.Resampling.LANCZOS)
    rootx,rooty=selected_slot['anchorTopLeft'];ax,ay=selected['fixedAnchorTopLeft'];scale=selected['fixedDisplayScale']
    at=[round(rootx-ax*scale),round(rooty-ay*scale)];motion_scene=motion_bg.copy();motion_scene.alpha_composite(shown,tuple(at))
    motion_saved=save(f'{PRE}/gameplay-motion-first-frame-1920.png',motion_scene,
        [full['file'],selected['frames'][0]['file']],'one_fixed_root_uniform_display_scale_actual_animation_frame')
    save(f'{PRE}/motion-stage-1920.png',motion_bg,[full['file'],flat['file']],'technical_stage_for_actual_frame_playback')
    debug=scene.copy();draw=ImageDraw.Draw(debug)
    for box in geometry['hitboxes']:
        xx,yy,ww,hh=box['rect'];draw.rectangle([xx,yy,xx+ww,yy+hh],outline='#a73336',width=2)
    for probe in selected['probes']:draw.rectangle(probe['envelopeXYXY'],outline='#387e82',width=2)
    save(f'{PRE}/layout-debug-1920.png',debug,[full['file']],'technical_rectangles_only_not_environment_painting')
    write(REC+'/layout-v1.json',geometry)
    motion_fail=[m['id'] for m in motion if any(not p['insideBoardClearRect'] or any(p['foregroundPropsEnvelopeOcclusionPixels'].values()) for p in m['probes'])]
    checks=dict(recordedAt=STAMP,canvas=[1920,1080],nativeBoardLayers=4,nativeScaleOne=True,sourcePixelsUpscaled=False,
        approvedAssemblyMethod=METHOD,approvedAssemblyMethodSHA256=sha(METHOD),backgroundRebuiltFromOriginalTilesBytePixelsMatch=True,
        unitSlots=14,ownHandCards=10,opponentFacedownCards=10,heroes=2,hudPanels=2,
        interactiveHitboxes=len(geometry['hitboxes']),hitboxIntersections=conflicts,
        staticUnitForegroundPropsOcclusionPixels=0,motionPackagesMeasured=len(motion),
        motionEnvelopeProbeCount=sum(len(m['probes']) for m in motion),motionEnvelopePackagesWithClearanceWarnings=motion_fail,
        motion=motion,errors=[],
        warnings=[dict(id='background_tabletop_and_prop_composition_review',status='REVIEW',files=[FILES['background']],
            value='Original peach-creek background is retained with1:1 transparent padding; inspect the new thin tabletop bevel against the existing outer balustrade, peach-branch scale and paper-boat/mooring-post placement.'),
            dict(id='source_edge_color_and_partial_alpha',status='REVIEW',files=[FILES[k] for k in ['table','foreground','props']],
                value='Existing warm/yellow-green edge tint and partial alpha retained; only historic alpha<=8 cleanup is part of the source.'),
            dict(id='art_space_not_game_client',status='REVIEW',value='UI rectangles, art-only preview values, fixed display scale and target boxes are proposals; no functional source/Unity project is present.'),
            dict(id='whole_board_human_review_pending',status='REVIEW',value='Assembly-method permission and numeric probes do not accept this new complete board composition.')],
        wholeBoardArtAccepted=False,unityValidation='not_started',allGameArtComplete=False)
    write(QA+'/technical-v1.json',checks)
    assets=dict(layers={e['id']:e['file'] for e in layer_entries},board=flat['file'],full=full['file'],debug=f'{PRE}/layout-debug-1920.png',
        motionStage=f'{PRE}/motion-stage-1920.png',motionFrames=selected['frames'],motionAt=at,motionSize=[160,160],
        motionDurationMs=sum(f['durationMs'] for f in selected['frames']),hands=hand_assets)
    page=ROOT/PRE/'index.html';page.parent.mkdir(parents=True,exist_ok=True)
    base=page.parent
    paths={p:Path(os.path.relpath(ROOT/p,base)).as_posix() for p in set([*assets['layers'].values(),flat['file'],full['file'],assets['debug'],assets['motionStage'],
        *[f['file'] for f in assets['motionFrames']],*[h['inspectFile'] for h in hand_assets]])}
    html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>桃溪渡｜完整棋盘候选</title>
<style>body{margin:0;background:#173f36;color:#fff5dd;font:16px/1.7 system-ui}main{max-width:1600px;margin:auto;padding:24px}button,label{margin:4px 12px 4px 0}button{padding:8px 14px;border:1px solid #c6ac69;border-radius:8px;background:#fff6df;color:#254b40}canvas{display:block;width:100%;height:auto;background:#f6efdf;touch-action:manipulation}a{color:#ffe4a6}.note{background:#234d41;padding:12px;border-radius:8px}</style>
<main><h1>桃溪渡｜四层完整棋盘候选</h1><p>14 灵侍、上下英雄、十张手牌与完整 HUD；已有原画按 1:1 拼装。点击手牌可查看大图，点击空白关闭。</p>
<p><button id="full">完整布局</button><button id="empty">仅棋盘</button><button id="motion">青竹剑客攻击 · 原速</button><button id="debug">显示布局边界</button><button id="native">1920 原尺寸</button><button id="fit">适应窗口</button></p>
<p id="toggles"></p><canvas id="stage" width="1920" height="1080"></canvas><p class="note">待目验：原有外栏与新桌面薄边的组合、图层边缘颜色、泊桩／纸舟位置与完整布局。原速动作用于检查画面边界；操作与数值是离线美术预览；客户端由用户另一台电脑接入。4 个原生图层均保留，不新增第五个环境层。</p><p><a href="../../../records/continuation-20261204/board02/reference-list-v1.md">逐图实际输入与用途</a> · <a href="../../../qa/continuation-20261204/board02/technical-v1.json">技术检查及保留提示</a></p></main>
<script id="data" type="application/json">'''+json.dumps(dict(assets=assets,paths=paths),ensure_ascii=False)+'''</script><script>
const data=JSON.parse(document.getElementById('data').textContent),A=data.assets,P=data.paths,c=document.getElementById('stage'),ctx=c.getContext('2d'),images={};let mode='full',opened=null,start=performance.now();
Promise.all(Object.entries(P).map(([key,url])=>new Promise((ok,bad)=>{const i=new Image();i.onload=()=>{images[key]=i;ok()};i.onerror=bad;i.src=url}))).then(()=>requestAnimationFrame(draw));
const visible={};for(const [key,path] of Object.entries(A.layers)){visible[key]=true;const l=document.createElement('label'),box=document.createElement('input');box.type='checkbox';box.checked=true;box.onchange=()=>{visible[key]=box.checked;mode='empty'};l.append(box,document.createTextNode(' '+key));document.getElementById('toggles').append(l)}
function draw(now){ctx.clearRect(0,0,1920,1080);if(mode==='empty'){for(const [key,path] of Object.entries(A.layers)){if(visible[key])ctx.drawImage(images[path],0,0)}}else if(mode==='debug'){ctx.drawImage(images[A.debug],0,0)}else if(mode==='motion'){ctx.drawImage(images[A.motionStage],0,0);let elapsed=(now-start)%A.motionDurationMs,index=0;for(let n=0;n<A.motionFrames.length;n++){if(elapsed<A.motionFrames[n].durationMs){index=n;break}elapsed-=A.motionFrames[n].durationMs}ctx.drawImage(images[A.motionFrames[index].file],...A.motionAt,...A.motionSize)}else{ctx.drawImage(images[A.full],0,0)}if(opened){ctx.fillStyle='rgba(10,35,30,.60)';ctx.fillRect(0,0,1920,1080);ctx.drawImage(images[opened.inspectFile],805,355,300,400)}requestAnimationFrame(draw)}
for(const key of ['full','empty','debug','motion'])document.getElementById(key).onclick=()=>{mode=key;opened=null;start=performance.now()};document.getElementById('native').onclick=()=>{c.style.width='1920px';c.style.maxWidth='none'};document.getElementById('fit').onclick=()=>{c.style.width='100%';c.style.maxWidth='100%'};c.onclick=e=>{if(opened){opened=null;return}if(mode!=='full')return;const r=c.getBoundingClientRect(),x=(e.clientX-r.left)*1920/r.width,y=(e.clientY-r.top)*1080/r.height;opened=A.hands.find(h=>x>=h.rect[0]&&x<h.rect[0]+h.rect[2]&&y>=h.rect[1]&&y<h.rect[1]+h.rect[3])||null};
</script></html>'''
    page.write_text(html,encoding='utf-8')
    write(REC+'/package-v1.json',dict(schema='lingfu-duiyi.board02.complete-art-candidate.v1',recordedAt=STAMP,
        boardId='board-02',name='桃溪渡',canvas=[1920,1080],renderOrder=ORDER,layers=layer_entries,
        composite=flat['file'],layout=REC+'/layout-v1.json',qa=QA+'/technical-v1.json',preview=PRE+'/index.html',
        originalSourcesUnmodified=True,sourcePixelsUpscaled=False,newImageGeneration=3,newImageGenerationDuringAssembly=0,
        currentHumanAcceptance='pending_complete_board_review',assemblyMethodAccepted=True,
        clientIntegrationOwner='user_other_computer',completeBoardAcceptedCountIncrement=0,allGameArtComplete=False,
        preservedHistoricalSourceDimensionWarnings=True,
        sourceDimensionResolution='User permits unit-scale native layer/tile assembly and transparent padding; do not rewrite old single-source size records.'))
    write(REC+'/reference-list-v1.json',dict(recordedAt=STAMP,artSource='existing',newImageGeneration=False,
        outputs=outputs,inputs=list(references.values()),scope='Actual copied/composited source inputs; no new image-model call or invented image references.'))
    md=['# 棋盘01逐图实际输入','', '本批全部复用已有原生美术。没有新生图；四层以原始字节复制，组合只做1:1叠放。UI测试使用已通过组件与独立原生文字，不绘制环境。','']
    for output in outputs:
        md += ['## '+str((ROOT/output['file']).resolve()),'']
        parents=output.get('derivedFrom') or [dict(path=output['source'],absolutePath=output['sourceAbsolutePath'],sha256=output['sourceSha256'])]
        for parent in parents:
            md += ['- `'+parent['absolutePath']+'`；用途：'+(references.get(parent['path'],{}).get('purposes') or ['本图直接像素来源'])[0]+'；SHA256 `'+parent['sha256']+'`。']
        md.append('')
    (ROOT/REC/'reference-list-v1.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
    owned=[]
    for prefix in [DEST,REC,PRE,QA]:
        for path in (ROOT/prefix).rglob('*'):
            if path.is_file():owned.append(dict(path=rel(path),bytes=path.stat().st_size,sha256=sha(rel(path))))
    write(REC+'/owned-files-v1.json',dict(recordedAt=STAMP,files=owned,scope='Board01 candidate and technical preview only; no global contract/inventory/Git changes.'))
    print(json.dumps(dict(package=REC+'/package-v1.json',preview=PRE+'/index.html',nativeBoardLayers=4,
        staticFieldSlots=14,ownHandCards=10,heroes=2,hitboxConflicts=0,motionPackagesMeasured=len(motion),
        motionPackagesWithEnvelopeWarnings=len(motion_fail),newImageGeneration=3,newImageGenerationDuringAssembly=0,userReview='pending'),ensure_ascii=False))


if __name__=='__main__':main()
