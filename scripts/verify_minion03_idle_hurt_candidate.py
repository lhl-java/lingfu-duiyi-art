"""Read-only byte/pixel/timing audit, with explicit final-record mode for this pair only."""
import argparse,hashlib,html,json,re,subprocess
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import unquote
from PIL import Image
from package_minion03_idle_hurt_candidate import ROOT,EID,REC,ANCHOR,STATUS,paths,read,write,sha,clean,protected,owned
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
    for action in ['idle','hurt']:
        x=paths(action);files=[x['output']+'/previews/contact-light-dark.png',x['output']+'/previews/contact-128-light-dark.png'];notes=['Both512 and128 light/dark delivery contact sheets were actually opened with tools.view_image. Bearded stocky jade/ivory/gold/red Daoist Q-version identity, full body, same camera, one sheathed sword viewer-right in left hand and right fist viewer-left are readable.','All extremities remain on canvas; no baked checkerboard, scene, panel or stray labels in character raster. Contact labels are preview-only. Alpha edges readable over both themes at static display. Fine painted ornament variations remain; this is not proof of original-speed animation acceptance.']
        notes += (['The closed-eye blink reads at128. Idle boot support looks nearly stationary in contacts; breathing amplitude, ribbon/tassel movement and forward4->1 seam require actual-speed user review.'] if action=='idle' else ['Hurt wince and backward lean read at128, followed by calmer/ready expression. Recoil left boot shifts visibly relative to final stance; frame3 is already smiling, so recovery may be abrupt. Existing warnings retain these issues.'])
        write(x['prefix']+'-delivery-observation.json',dict(entityId=EID,actionId=action,recordedAt=stamp(),actuallyViewedDelivery512And128ContactSheets=True,viewTool='tools.view_image',files=[dict(path=f,absolutePath=str(ROOT/f),sha256=sha(f)) for f in files],notes=notes,originalSpeedActuallyWatched=False,guiOrBrowserUsed=False,unityValidation='not_started',userReviewConfirmed=False,artAcceptance=STATUS))
    journal=read(f'{REC}/minion03-idle-hurt-resume.json');assert all(x['confirmedSuccess'] for x in journal['verifiedFrames']);assert all(x['state']=='confirmed_success' for x in journal['attempts']);journal.update(status='two_complete_candidate_packages_pending_user_review',completedAt=stamp(),deliveryReviewRecords=[paths(a)['prefix']+'-delivery-observation.json' for a in ['idle','hurt']],newAcceptedActions=0);write(f'{REC}/minion03-idle-hurt-resume.json',journal)
    independent=dict(reviewer='/root/minion03_enter_package_resume',receivedAt=stamp(),method='Independent read-only source/receipt/cache/prompt/reference and exact delivery pixel audit; actual tools.view_image of both128 light/dark contact sheets. No write or Git operations.',sourceCachePromptReferenceChecks='All8source/receipt/cache hashes match;8distinct caches/native pixel images;prompt/refinput/submittedParameters and sole masterSHA verified.',exportChecks='RGB fully retained;alpha<=8cleared;45pxzeroRGBApadding to1344;root6651261;atlas slices exact;both timings/events/loop correct;8GIF timing checks;11static HTML links per action. No concrete packaging technical error found.',initialOwnedCheck='Each63files valid at independent pre-finalization snapshot; final67-file own manifests receive a separate finalSHA verification.',visualFinding='Stocky bearded pine-robed jade-disc Daoist Q-version identity and viewer-right single fully sheathed sword remain clear at128; idle blink visible. Hurt recoil left boot outward change is visible and current warnings are honest.',limitations='Static contact is not original-speed whole-action acceptance; Unity remainsnot_started.')
    report=dict(entityId=EID,recordedAt=stamp(),scope='Only Songwen idle/hurt native sources and two complete candidate packages. No Git, indexes, accepted master or other action mutation.',actions=rows,allGameArtComplete=False,newAcceptedActions=0,userReviewConfirmed=False,unityValidation='not_started',route='builtin_image_gen',actualModel=None,actualQuality=None,noGenerationRetries=True,originalSpeedUserReview='pending',independentReadOnlyReview=independent,unityImportRequirements=dict(maxTextureSizeAtLeast=4096,atlasNativeSize=[2720,2720],extrusionPixels=0,filteringCompressionColorSpaceAndRuntime='not_started'))
    write(f'{REC}/minion03-idle-hurt-final-audit.json',report)
    lines=['# 松纹剑侍 idle / hurt 候选交接','','两套完整候选包已落盘，未操作 Git。仅通过宿主 builtin imagegen 生成；idle沿用4张成功原图，hurt新画4张，一次各成功。候选并非用户验收或Unity终版。', '', '|动作|帧数|时序|循环|事件|','|---|---:|---|---|---|','|idle|4|500/420/180/500ms =1600ms|true|无|','|hurt|4|70/90/100/140ms =400ms|false|custom:recoil @160ms|','','原生1254RGBA，仅alpha≤8置0且RGB保留、统一45px加边至1344；逻辑根[665,1261]；无逐帧fit、平移、缩放、旋转、镜像或倒播。Atlas2720×2720需Unity最大纹理尺寸至少4096才能避免默认缩小；不含挤边，过滤/压缩/颜色空间/导入及运行时均未验证。','']
    for row in rows:
        a=row['action'];x=paths(a);lines += [f'## {a}','','- 审核预览：`'+str(ROOT/x['output']/'previews/index.html')+'`','- 审核条目：`'+str(ROOT/x['review'])+'`','- 逐图实际参考图清单：`'+str(ROOT/x['refmd'])+'`','- 归属文件清单：`'+str(ROOT/x['owned'])+'`',f'- animation SHA-256：`{row["animationSha256"]}`',f'- atlas SHA-256：`{row["atlasSha256"]}`','',f'全部{row["warningCount"]}条警告（原样）：','','```json',json.dumps(read(x['qa'])['warnings'],ensure_ascii=False,indent=2),'```','']
    lines += ['## 独立只读复核','','`/root/minion03_enter_package_resume`已独立核对8张source/receipt/cache/prompt/ref、RGBA像素处理、atlas切片、时序/事件/GIF/HTML，并实际打开两张128明暗联系表。未发现具体封装技术错误；同样观察到hurt后挫左靴外摆，现有警告说明诚实。该复核没有进行用户原速整段验收，也没有Unity验证。详细证据记录于`'+str(ROOT/f'{REC}/minion03-idle-hurt-final-audit.json')+'`。','','## 参考图','','8张成图逐张记录均真实使用同一个本角色已验收原生母图：`'+str(ROOT/'art/characters'/f'{EID}-master-v1.png')+'`。用途为身份、道家Q版材质/比例、绿白金红服饰、松纹与玉璧、左手持单把入鞘剑、相机/体量/构图权威；未使用拼图。每次生成前实际打开并通过referenced_image_paths传入绝对路径。所有source、prompt、receipt、ref清单均可复核SHA。','','继续事项：用户整段原速审核；必要时做真实关节姿势修订；Unity导入/过滤/色彩/事件/运行时验证。`candidate_pending_user_review`、`userReviewConfirmed=false`、Unity=0。']
    (ROOT/f'{REC}/minion03-idle-hurt-handoff.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(audit=f'{REC}/minion03-idle-hurt-final-audit.json',handoff=f'{REC}/minion03-idle-hurt-handoff.md',owned=[owned(a) for a in ['idle','hurt']]),ensure_ascii=False,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--finalize',action='store_true');p.add_argument('--owned',action='store_true');a=p.parse_args()
    if a.finalize:finalize()
    else:print(json.dumps(dict(actions=verify(a.owned),ownedManifestVerified=a.owned),ensure_ascii=False,indent=2))
