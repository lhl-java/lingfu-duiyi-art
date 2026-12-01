"""Read-only byte/pixel/timing audit, with explicit final-record mode for this pair only."""
import argparse,hashlib,html,json,re,subprocess
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import unquote
from PIL import Image
from package_minion04_idle_hurt_candidate import ROOT,EID,REC,ANCHOR,STATUS,paths,read,write,sha,clean,protected,owned
def stamp():return datetime.now(timezone.utc).isoformat()
def verify(check_owned=False):
    rows=[]
    for action in ['idle','hurt']:
        x=paths(action);p=read(x['plan']);m=read(x['measure']);manifest=read(x['output']+'/animation.json');qa=read(x['qa']);review=read(x['review'])['actions'][0]
        durations=[500,420,180,500] if action=='idle' else [70,90,100,140];events=[] if action=='idle' else [dict(name='custom:recoil',atMs=160)]
        assert manifest['durationsMs']==durations and manifest['totalDurationMs']==sum(durations) and manifest['loop']==(action=='idle') and manifest['events']==events
        assert manifest['anchorTopLeft']==ANCHOR and manifest['sourceNativeCanvas']==[1254,1254] and manifest['exportCanvasSize']==[1344,1344]
        assert manifest['status']==STATUS and manifest['userReviewConfirmed'] is False and manifest['unityValidation']=='not_started'
        assert qa['warnings']==manifest['warnings']==review['warnings'] and review['animationSha256']==sha(x['output']+'/animation.json') and qa['animationSha256']==review['animationSha256']
        assert m['protectedSourceHashes']==protected(action);frames=[];allhash=[]
        for i,f in enumerate(p['frames']):
            source=ROOT/f['source'];g=read(f['source']+'.generation.json');receipt=read(g['evidence']['receipt']);assert sha(f['source'])==g['sha256']==hashlib.sha256(Path(receipt['nativeCacheFile']).read_bytes()).hexdigest()
            with Image.open(source) as raw:
                raw.load();assert raw.size==(1254,1254) and raw.mode=='RGBA';fixed=clean(raw)
                allhash.append(hashlib.sha256(raw.tobytes()).hexdigest())
            with Image.open(ROOT/x['output']/f'frames/frame-{i:02d}.png') as delivered:
                delivered.load();assert delivered.size==(1344,1344) and delivered.mode=='RGBA';expected=Image.new('RGBA',(1344,1344));expected.paste(fixed,(45,45));assert delivered.tobytes()==expected.tobytes();frames.append(delivered.copy())
            r=g['references'];assert len(r)==1 and r[0]['path']==p['approvedMaster']['path'] and r[0]['sha256']==sha(r[0]['path']) and r[0]['actuallyViewedBeforeCall'] and r[0]['actuallyAttached']
            assert g['submittedParameters']['referenced_image_paths']==[str(ROOT/r[0]['path'])]
        assert len(set(allhash))==4
        amap=read(x['output']+'/atlas.json')
        with Image.open(ROOT/x['output']/'atlas.png') as atlas:
            assert atlas.size==(2720,2720) and atlas.mode=='RGBA' and amap['sha256']==sha(x['output']+'/atlas.png')
            for f,e in zip(frames,amap['frames']):xx,yy,w,h=e['rect'];assert atlas.crop((xx,yy,xx+w,yy+h)).tobytes()==f.tobytes()
        for theme in ['light','dark']:
            for size in [512,128]:
                with Image.open(ROOT/x['output']/f'previews/{action}-{theme}-{size}.gif') as gif:
                    assert gif.n_frames==4 and gif.size==(size,size);actual=[]
                    for i in range(4):gif.seek(i);actual.append(gif.info['duration'])
                    assert actual==durations
        page=ROOT/x['output']/'previews/index.html';doc=page.read_text(encoding='utf-8');links=re.findall(r'(?:href|src)=[\"\x27]([^\"\x27]+)[\"\x27]',doc);assert all((page.parent/unquote(html.unescape(t))).is_file() for t in links)
        js=re.search(r'<script>([\s\S]*?)</script>',doc).group(1);node=subprocess.run(['node','--check'],input=js,text=True,capture_output=True);assert node.returncode==0,node.stderr
        assert f'const durations={json.dumps(durations)},total={sum(durations)},events={json.dumps(events)}' in js
        assert len(read(x['refjson'])['frames'])==4 and read(x['refjson'])['referenceCompositesUsed'] is False
        if check_owned:
            own=read(x['owned'])
            for e in own['files']+own['dependencies']:assert (ROOT/e['path']).is_file() and sha(e['path'])==e['sha256'],e['path']
        rows.append(dict(action=action,animation=x['output']+'/animation.json',animationSha256=sha(x['output']+'/animation.json'),atlasSha256=sha(x['output']+'/atlas.png'),nativeDistinctFrames=4,durationsMs=durations,totalDurationMs=sum(durations),loop=action=='idle',events=events,root=ANCHOR,sourceToOutput='pixel-exact uniformalpha<=8clean-RGBpreserved plus45pxpadding; no fit/scale/translate',atlasSlicesPixelExact=True,gifTimingExact=True,htmlLinksExisting=len(links),singlePlayerJavaScriptSyntaxChecked=True,warningCount=len(manifest['warnings']),status=STATUS,userReviewConfirmed=False,unityValidation='not_started'))
    return rows
def finalize():
    rows=verify(False)
    pre=read(f'{REC}/minion04-idle-hurt-preflight.json');assert pre['sourceAnchorTopLeft']==[797,1202] and pre['anchorTopLeft']==[842,1247] and pre['sourceRootDecision']=='actually_viewed_own_native_footgrid'
    assert pre['nativeMaster']['sha256']==sha(pre['nativeMaster']['path']) and pre['formalMaster']['sha256']==sha(pre['formalMaster']['path'])
    for action in ['idle','hurt']:
        x=paths(action);files=[x['output']+'/previews/contact-light-dark.png',x['output']+'/previews/contact-128-light-dark.png'];notes=['Both512and128 light/dark delivery contact sheets actually opened with tools.view_image. Youthful Daoist Q swordswoman, blue-black high ponytail, gold/jade white-flower crown, jade/ivory/gold layered short robe/skirt, two red tassels and tall white boots remain identifiable. Right hand viewer-left holds one drawn silver sword; empty left hand viewer-right remains natural articulated palm/fingers.','All extremities remain complete inside canvas; no baked checkerboard, scenery, panels or labels in character frames. Native faint background residue is removed only through uniform alpha<=8cleanup; actual512/128 composites have no large surrounding haze. Fine hair/flower/fitting/robe motif variations remain.']
        notes += (['Blink is legible at128, breathing subtler. Idle boots look nearly stationary relative to other idle drawings; accepted master-to-candidate sole contours differ.4->1 seam and actual-speed rhythm still require user review.'] if action=='idle' else ['Hurt eyes/shoulders/knees show clear wince/crouch at128. Frame2 feet move viewer-left in native grid and pose reads more as forward hunch than requested backward lean. Frame3 neutral mouth and frame4 cheerful face distinguish recovery phases; actual-speed rhythm and blade rigidity remain pending.'])
        write(x['prefix']+'-delivery-observation.json',dict(entityId=EID,actionId=action,recordedAt=stamp(),actuallyViewedDelivery512And128ContactSheets=True,viewTool='tools.view_image',files=[dict(path=f,absolutePath=str(ROOT/f),sha256=sha(f)) for f in files],notes=notes,originalSpeedActuallyWatched=False,guiOrBrowserUsed=False,unityValidation='not_started',userReviewConfirmed=False,artAcceptance=STATUS))
    journal=read(f'{REC}/minion04-idle-hurt-resume.json');assert len(journal['attempts'])==8 and all(x['confirmedSuccess'] for x in journal['verifiedFrames']) and all(x['state']=='confirmed_success' and x['attempt']==1 for x in journal['attempts']);journal.update(status='two_complete_candidate_packages_pending_user_review',completedAt=stamp(),deliveryReviewRecords=[paths(a)['prefix']+'-delivery-observation.json' for a in ['idle','hurt']],newAcceptedActions=0);write(f'{REC}/minion04-idle-hurt-resume.json',journal)
    report=dict(entityId=EID,entityName='踏云女侠',recordedAt=stamp(),scope='Only Tayun idle/hurt source+two complete candidate packages; no accepted master, other actions, global indexes or Git mutation.',acceptedMasterPreflight=f'{REC}/minion04-idle-hurt-preflight.json',nativeMaster=pre['nativeMaster'],formalMaster=pre['formalMaster'],sourceAnchorTopLeft=[797,1202],anchorTopLeft=ANCHOR,actions=rows,route='builtin_image_gen',artSource='host_image',actualModel=None,actualQuality=None,generationAttempts=8,noGenerationRetries=True,newAcceptedActions=0,allGameArtComplete=False,userReviewConfirmed=False,unityValidation='not_started',originalSpeedUserReview='pending',independentReadOnlyReview='requested_from_minion03_enter_package_resume',unityImportRequirements=dict(maxTextureSizeAtLeast=4096,atlasSize=[2720,2720],extrusionPixels=0,filteringCompressionColorSpaceEventAndRuntime='not_started'))
    write(f'{REC}/minion04-idle-hurt-final-audit.json',report)
    lines=['# 踏云女侠 idle / hurt 完整候选交接','','本组8张原生帧均通过宿主builtin imagegen真实生成，一次各成功；已逐张保存source/generation/receipt/refinput及begin/finish日志。没有API/CLI付费路径，没有Git操作。全部为待用户整段原速审核候选，不能称作整款终版。','','|动作|帧数|时序|循环|事件|','|---|---:|---|---|---|','|idle|4|500/420/180/500ms =1600ms|true|无|','|hurt|4|70/90/100/140ms =400ms|false|custom:recoil @160ms|','','已齐：1344RGBA frames、2720atlas/map、animation时序/事件、512/128明暗原速GIF、单轮HTML、512/128联系表、原生母图对照联系表和1:1脚网格、逐帧绝对路径参考清单、QA/review/owned。GIF按原速重复展示；hurt manifest仍是非循环，HTML只播一轮。','','原生全部1254RGBA；仅alpha≤8置0、RGB保留，再统一45px透明加边。该角色实际独立根点原生[797,1202]→交付[842,1247]，来自自己的两靴支撑中点与较低靴底；从未沿用松纹剑侍根点。无逐帧fit、平移、缩放、旋转、镜像、变形、复制倒播。','','Unity限制：2720atlas需maxTextureSize≥4096以避免默认缩小，未挤边；过滤、压缩、色彩空间、事件和运行时未验证。原PNG无ICC/sRGB标签，不冒称色彩编码已核实。','']
    for row in rows:
        a=row['action'];x=paths(a);lines += [f'## {a}','','- 审核预览：`'+str(ROOT/x['output']/'previews/index.html')+'`','- 审核条目：`'+str(ROOT/x['review'])+'`','- 逐图实际参考图：`'+str(ROOT/x['refmd'])+'`','- 精确归属清单：`'+str(ROOT/x['owned'])+'`',f'- animation SHA-256：`{row["animationSha256"]}`',f'- atlas SHA-256：`{row["atlasSha256"]}`','',f'全部{row["warningCount"]}条警告原样保留：','','```json',json.dumps(read(x['qa'])['warnings'],ensure_ascii=False,indent=2),'```','']
    lines += ['## 每张成图实际参考图','','每张source frame01–04（idle四张、hurt四张）生成前均实际打开并传入已验收原生母图：`'+str(ROOT/pre['nativeMaster']['path'])+'`，SHA-256 `'+pre['nativeMaster']['sha256']+'`。用途为身份、道家Q版比例与绘画材质、深色高马尾/金玉白花冠、绿白金短袍/白靴、右手屏左单银剑及左手屏右张掌、相机/体量/光照/构图权威。各帧完整输出路径与参考用途在两份reference-list.md和JSON逐项列明；没有参考拼图。卡图实际打开仅作身份核对，没有传入生图。','','保持`candidate_pending_user_review`、`userReviewConfirmed=false`、Unity=0。下一步是用户整段原速审核；若需修正脚点、后挫方向或刚性银剑，应修改真实关节原画。']
    (ROOT/f'{REC}/minion04-idle-hurt-handoff.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(audit=f'{REC}/minion04-idle-hurt-final-audit.json',handoff=f'{REC}/minion04-idle-hurt-handoff.md',owned=[owned(a) for a in ['idle','hurt']]),ensure_ascii=False,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--finalize',action='store_true');p.add_argument('--owned',action='store_true');a=p.parse_args()
    if a.finalize:finalize()
    else:print(json.dumps(dict(actions=verify(a.owned),ownedManifestVerified=a.owned),ensure_ascii=False,indent=2))
