"""Independent existing-source Tingfeng idle registration, QA and review records.

Never generates art, changes native sources or grants visual acceptance.
"""
import argparse, hashlib, html, json, os, re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, unquote
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
EID='collectible-f01-minion-01'
NATIVE='art/characters/collectible-f01-minion-01-master-v1.png'
FORMAL=f'delivery/characters/{EID}/master.png'
SOURCE=f'animations/{EID}/front3q/idle/source'
OUTPUT=f'delivery/animations/{EID}/front3q/idle'
REG='qa/continuation-20261127/tingfeng-idle-registration-v1.json'
OBS='qa/continuation-20261127/tingfeng-idle-manual-observation-v1.json'
MEASURE='qa/continuation-20261127/tingfeng-idle-independent-measurements-v2.json'
DIAG='qa/continuation-20261127/tingfeng-idle-alpha8-contact-v2.png'
QA=f'qa/continuation-20261127/{EID}-idle-candidate.json'
REFJSON='records/continuation-20261127/tingfeng-idle-reference-list.json'
REFMD='records/continuation-20261127/tingfeng-idle-reference-list.md'
REVIEW='records/continuation-20261127/review-tingfeng-idle-items.json'
OWNED='records/continuation-20261127/tingfeng-idle-owned-files.json'
PHASES=['neutral','inhale','blink','settle']
DURATIONS=[500,420,180,500]
STATUS='candidate_pending_user_review'
def stamp():return datetime.now(timezone.utc).isoformat()
def sha(path):return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
def rel(path):return path.resolve().relative_to(ROOT).as_posix()
def read(path):return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))
def write(path,data):
    p=ROOT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def font(size):return ImageFont.truetype(str(ROOT/'delivery/fonts/NotoSansSC-Variable.ttf'),size)
def protected():
    names=[f'{SOURCE}/frame-{i:02d}-v1.png' for i in range(1,5)]
    names += [p+'.generation.json' for p in names]
    names += [rel(p) for directory in ['records/continuation-20261127/tingfeng-idle','prompts/continuation-20261127/tingfeng-idle'] for p in (ROOT/directory).rglob('*') if p.is_file()]
    names += ['scripts/tingfeng_idle_sources.py']
    return [dict(path=p,sha256=sha(p)) for p in sorted(set(names))]
def sidecar(path,operation,derived,**extra):
    write(path+'.processing.json',dict(file=path,sha256=sha(path),operation=operation,derivedFrom=derived,actualModel=None,actualQuality=None,artAcceptance=STATUS,userReviewConfirmed=False,**extra))
def normalize_warnings(warnings):
    for w in warnings:
        if 'value' not in w:
            w['value']=w['detail'];w['files']=[w['file']]
            w['threshold']=('Source color encoding should be documented; no sRGB/ICC verification is claimed.' if w['id']=='source_color_profile_unverified' else 'Visible alpha>8 must stay at least4px inside the native canvas; delivery clears alpha<=8 uniformly and raw source bytes remain unchanged.')
    return warnings
def prepare():
    assert not (ROOT/REG).exists() and not (ROOT/OBS).exists() and not (ROOT/DIAG).exists()
    rows=[]
    paths=[NATIVE]+[f'{SOURCE}/frame-{i:02d}-v1.png' for i in range(1,5)]
    for path in paths:
        im=Image.open(ROOT/path);im.load();assert im.size==(1254,1254) and im.mode=='RGBA'
        a=im.getchannel('A');mask=a.point(lambda v:255 if v>8 else 0);bbox=mask.getbbox();feet=[]
        for side,box in [('viewer-left',(180,1000,500,1230)),('viewer-right',(600,1000,840,1230))]:
            b=mask.crop(box).getbbox();assert b
            bottom=b[3]+box[1]
            band=mask.crop((box[0],bottom-7,box[2],bottom)).getbbox();assert band
            feet.append(dict(side=side,soleBottomYExclusive=bottom,supportXProxy=box[0]+(band[0]+band[2])/2,measurementRegion=list(box),bottomBandHeight=7))
        rows.append(dict(file=path,sha256=sha(path),nativeCanvas=list(im.size),mode=im.mode,visibleAlphaAbove8BBox=list(bbox),visibleMarginsLTRBPx=[bbox[0],bbox[1],1254-bbox[2],1254-bbox[3]],rawNonzeroAlphaBBox=list(a.getbbox()),alpha1To8Pixels=sum(a.histogram()[1:9]),feet=feet))
    rootmeasure=read('qa/continuation-20261127/tingfeng-idle-native-measurements-v1.json')
    for actual,previous in zip(rows,rootmeasure['frames']):
        assert actual['file']==previous['file'] and actual['sha256']==previous['sha256']
        assert actual['visibleAlphaAbove8BBox']==previous['visibleAlphaAbove8BBox']
        for f,p in zip(actual['feet'],previous['feet']):
            assert all(f[k]==p[k] for k in ['side','soleBottomYExclusive','supportXProxy'])
    write(MEASURE,dict(entityId=EID,actionId='idle',recordedAt=stamp(),method='Independent alpha>8 mask; boot regionsx180..500 and600..840,y1000..1230; bottom7px support centre is a contour proxy, not a rigid foot translation measurement.',frames=rows,agreesWithRootV1Measurements=True,logicalSourceAnchor=[511,1172],logicalOutputAnchor=[556,1217],sourceToOutputOffset=[45,45],sourceScale=1,perFrameTranslation=[0,0],technicalMeasurementsOnly=True,userReviewConfirmed=False))
    diag=Image.new('RGB',(1536,860))
    for ti,(color,ink) in enumerate([('#eee6d4','#123c36'),('#123c36','#eee6d4')]):
        top=ti*430;diag.paste(color,(0,top,1536,top+430))
        for i,path in enumerate(paths[1:]):
            im=Image.open(ROOT/path).copy();a=im.getchannel('A');im.putalpha(a.point(lambda v:0 if v<=8 else v))
            bg=Image.new('RGBA',(1254,1254),color);bg.alpha_composite(im)
            diag.paste(bg.convert('RGB').resize((384,384),Image.Resampling.LANCZOS),(i*384,top))
            label=f'{i+1} {PHASES[i]} | alpha<=8 cleared'
            d=ImageDraw.Draw(diag);assert d.textlength(label,font=font(16))<368
            d.text((i*384+8,top+392),label,font=font(16),fill=ink)
    diag.save(ROOT/DIAG)
    sidecar(DIAG,'technical_alpha_le8_light_dark_diagnostic_v2_fullrow_background_and_legible_labels_only',rows[1:],newAiCalls=0,notDeliveryArt=True,preservesV1=True)
    files=paths[1:]
    warnings=[]
    for side in ['viewer-left','viewer-right']:
        feet=[next(f for f in r['feet'] if f['side']==side) for r in rows[1:]]
        original=next(f for f in rows[0]['feet'] if f['side']==side)
        xs=[f['supportXProxy'] for f in feet];ys=[f['soleBottomYExclusive'] for f in feet]
        warnings.append(dict(id=side.replace('-','_')+'_boot_support_proxy_variation',value=dict(bottom7pxSupportXProxyRangeNativePx=[min(xs),max(xs)],xSpanNativePx=max(xs)-min(xs),soleBottomYExclusiveRangeNativePx=[min(ys),max(ys)],ySpanNativePx=max(ys)-min(ys),soleOffsetFromNativeMasterPx=[min(ys)-original['soleBottomYExclusive'],max(ys)-original['soleBottomYExclusive']]),threshold='Planted idle contact should be visually stable. Bottom-band proxy movement alone does not prove whole-foot sliding; right toe contours look almost stationary. User original-speed review remains pending.',files=files))
    warnings.extend([dict(id='head_body_sword_costume_continuity_pending',value='Subtle head bob, hair and gold-ribbon curve changes; slight body/wooden-sword scale and painted-detail variation between native drawings.',threshold='User complete-action review needed for identity, proportions, weapon volume and acceptable breathing amplitude.',files=files),dict(id='blink_and_forward_loop_seam_pending',value='Frame3 has a clear friendly closed-eye blink; frame4 reopens. The4->1 seam and500/420/180/500ms rhythm have not been approved at actual speed.',threshold='No automatic anatomy, timing or loop-seam visual PASS; user original-speed approval required.',files=files)])
    observations=['Actually opened the native1254 master, formal1344 master, all four raw native keyframes, original1:1 boot grid andv1 alpha8 light/dark diagnostic using tools.view_image.','Same youthful Daoist Q-version identity, rounded large head, brown bun, gold cloud headband and ribbons, jade/ivory robes and boots remain present. Exactly one wooden sword is held with both hands, pointing down viewer-right.','Four drawings show subtle breathing/cloth and ribbon changes, with a clearly closed cheerful blink in frame3. The exact amount of breathing and the forward loop seam require user actual-speed review.','Boot grid shows the intentionally different perspective heights of the two feet. Native master left sole1172 and right1127 should not be flattened onto one visual baseline.','Candidate left soles1174..1175 and right1129..1130 each vary1px and sit2..3px below native master. Left support centre277.5..279.5 spans2px. Right bottom7px proxy739.5..767.5 spans28px while the overall toe contours are nearly stationary; the proxy is sensitive to changing sole highlights/curves and is not proof of whole-foot sliding.','The head/hair/ribbons change slightly in position and curve; body, sleeve folds and wooden-sword apparent dimensions are mildly redrawn. No rigid-volume or identity acceptance is claimed.','V1 alpha8 diagnostic visually has clean silhouettes on light/dark blocks, without visible cropping. Its dark labels were on pale background and illegible. V2 preservesv1 and extends the dark background behind the label area; no source pixels are changed.','All native source bytes, generation records, prompts, invocation records and receipts are protected and retained. Output processing is only one uniform alpha<=8 cleanup and45px transparent padding for all frames. No per-frame fit, translation, scaling, sole snapping or motion synthesis.']
    data=dict(entityId=EID,entityName='听风剑童',actionId='idle',recordedAt=stamp(),reviewer='Codex independent static-file inspection; not user approval or human signoff',inspectionTool='tools.view_image',actuallyInspectedNativeSourcesMasterAndBootGrid=True,inspectedImages=paths+[FORMAL,'qa/continuation-20261127/tingfeng-idle-native-boot-grid-v1.png','qa/continuation-20261127/tingfeng-idle-alpha8-contact-v1.png'],nativeMaster=dict(path=NATIVE,sha256=sha(NATIVE)),formalMaster=dict(path=FORMAL,sha256=sha(FORMAL)),logicalSourceAnchor=[511,1172],anchorTopLeft=[556,1217],anchorBasis='Round accepted native master support-x midpoint(279.5+742)/2=510.75 to511; native logical root y1172. Uniform45px padding gives556,1217. This fixed per-entity logical root does not force the perspective-asymmetric soles onto one line and never moves a frame.',sourceToOutputOffset=[45,45],sourceScale=1,perFrameTranslation=[0,0],alphaCleanupThresholdInclusive=8,observations=observations,warnings=warnings,rawProtectedHashes=protected(),artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started')
    write(OBS,data)
    write(REG,dict(entityId=EID,actionId='idle',recordedAt=stamp(),masterSha256=sha(FORMAL),nativeMasterSha256=sha(NATIVE),nativeMaster=NATIVE,master=FORMAL,sourceToOutputOffset=[45,45],sourceScale=1,perFrameTranslation=[0,0],sourceAnchorTopLeft=[511,1172],anchorTopLeft=[556,1217],anchorBasis=data['anchorBasis'],measurement=MEASURE,measurementSha256=sha(MEASURE),manualObservation=OBS,measurementImage='qa/continuation-20261127/tingfeng-idle-native-boot-grid-v1.png',measurementImageSha256=sha('qa/continuation-20261127/tingfeng-idle-native-boot-grid-v1.png'),warnings=warnings,status=STATUS,userReviewConfirmed=False,unityValidation='not_started'))
    print(json.dumps(dict(registration=REG,diagnostic=DIAG,sourceCount=4,protectedFiles=len(data['rawProtectedHashes'])),ensure_ascii=False))
def owned():
    files=[REG,OBS,MEASURE,DIAG,DIAG+'.processing.json',QA,REFJSON,REFMD,REVIEW,'scripts/package_tingfeng_idle_candidate.py','scripts/tingfeng_idle_candidate_records.py','scripts/tingfeng_idle_sources.py']
    files += [rel(p) for directory in [SOURCE,OUTPUT,'records/continuation-20261127/tingfeng-idle','prompts/continuation-20261127/tingfeng-idle'] for p in (ROOT/directory).rglob('*') if p.is_file()]
    for prefix in ['tingfeng-idle-native-measurements-v1.json','tingfeng-idle-native-boot-grid-v1.png','tingfeng-idle-native-boot-grid-v1.png.processing.json','tingfeng-idle-alpha8-contact-v1.png','tingfeng-idle-alpha8-contact-v1.png.processing.json']:
        files.append('qa/continuation-20261127/'+prefix)
    files=sorted(set(files));assert all((ROOT/p).is_file() for p in files)
    deps=[NATIVE,NATIVE+'.generation.json',FORMAL,FORMAL+'.processing.json','delivery/fonts/NotoSansSC-Variable.ttf']
    write(OWNED,dict(entityId=EID,actionId='idle',recordedAt=stamp(),scope='This Tingfeng idle candidate, original root-authored sources/call records/prompts/helper and required diagnostics only. Existing accepted master/font dependencies are listed separately, not owned.',status=STATUS,fileCount=len(files),files=[dict(path=p,absolutePath=str(ROOT/p),sha256=sha(p),bytes=(ROOT/p).stat().st_size) for p in files],dependencies=[dict(path=p,absolutePath=str(ROOT/p),sha256=sha(p)) for p in deps],selfExcludedBecause='A file cannot contain its own final content hash; report owned manifest SHA separately.',userReviewConfirmed=False,unityValidation='not_started'))
    return len(files)
def finalize():
    assert not (ROOT/REVIEW).exists() and not (ROOT/REFJSON).exists()
    obs=read(OBS);assert protected()==obs['rawProtectedHashes'],'Protected native/source call record changed'
    anim=read(OUTPUT+'/animation.json');assert anim['entityId']==EID and anim['durationsMs']==DURATIONS and anim['totalDurationMs']==1600 and anim['loop'] is True and anim['events']==[]
    refs=[];derived=[]
    for i,entry in enumerate(anim['frames'],1):
        src=f'{SOURCE}/frame-{i:02d}-v1.png';g=read(src+'.generation.json')
        assert g['sha256']==sha(src) and g['actualModel'] is None and g['actualQuality'] is None
        assert g['status']==STATUS and g['userReviewConfirmed'] is False and g['tool']=='image_gen.imagegen' and g['route']=='builtin'
        assert (ROOT/g['receipt']).is_file() and sha(g['prompt'])==g['promptSha256']
        assert g['submittedParameters']['referenced_image_paths']==[r['absolutePath'] for r in g['references']]
        assert g['references'][0]['approval']=='user_accepted_master'
        if i>1:assert g['references'][1]['approval']=='candidate_not_user_approved'
        raw=Image.open(ROOT/src);raw.load();clean=raw.copy();a=raw.getchannel('A');clean.putalpha(a.point(lambda v:0 if v<=8 else v))
        out=Image.open(ROOT/OUTPUT/entry['file']);out.load()
        expected=Image.new('RGBA',(1344,1344));expected.paste(clean,(45,45))
        assert out.tobytes()==expected.tobytes(),'Unexpected source-to-frame pixel changes'
        assert entry['registration']['anchorTopLeft']==[556,1217] and entry['registration']['sourceOffset']==[45,45] and entry['registration']['sourceScale']==1 and entry['registration']['perFrameTranslation']==[0,0]
        refs.append(dict(frame=i,phase=PHASES[i-1],outputSource=src,outputSourceAbsolutePath=str(ROOT/src),outputSourceSha256=sha(src),actualPrompt=g['prompt'],actualPromptAbsolutePath=str(ROOT/g['prompt']),promptSha256=g['promptSha256'],submittedParameters=g['submittedParameters'],references=g['references'],generationRecord=src+'.generation.json',generationRecordSha256=sha(src+'.generation.json'),receipt=g['receipt'],receiptSha256=sha(g['receipt']),invocation=f'records/continuation-20261127/tingfeng-idle/frame-{i:02d}-v1-invocation.json',originalPerFrameReferenceMarkdown=f'records/continuation-20261127/tingfeng-idle/frame-{i:02d}-v1-references.md',referenceComposite=None))
        derived.append(dict(path=OUTPUT+'/'+entry['file'],sha256=sha(OUTPUT+'/'+entry['file'])))
    write(REFJSON,dict(entityId=EID,actionId='idle',recordedAt=stamp(),actualModel=None,actualQuality=None,route='builtin',referenceCompositesUsed=False,primaryIdentityAuthority=dict(nativeMaster=NATIVE,nativeMasterAbsolutePath=str(ROOT/NATIVE),nativeMasterSha256=sha(NATIVE),approvedFormalMaster=FORMAL,approvedFormalMasterSha256=sha(FORMAL),formalProcessingRecord=FORMAL+'.processing.json'),frames=refs))
    lines=['# 听风剑童 idle候选：逐图实际参考图','','本次打包只处理已生成源图，没有新增图片调用。下列实际输入与生成前打开记录由原始generation/invocation保留并经SHA核对。没有参考拼图。','',f'已验收同角色原生母图：`{ROOT/NATIVE}`（SHA `{sha(NATIVE)}`）。',f'正式已验收1344母图：`{ROOT/FORMAL}`（SHA `{sha(FORMAL)}`），动作调用实际输入的是前述1254原生母图。','实际模型和质量未披露，均为null。']
    for f in refs:
        lines+=['',f'## 成图{f["frame"]} · {f["phase"]}','',f'- 成图：`{f["outputSourceAbsolutePath"]}`',f'- SHA-256：`{f["outputSourceSha256"]}`',f'- 实际提示词：`{f["actualPromptAbsolutePath"]}`',f'- 回执：`{ROOT/f["receipt"]}`']
        for r in f['references']:lines += [f'- 实际参考图：`{r["absolutePath"]}`',f'- 用途：{r["role"]}',f'- 审核归属：`{r["approval"]}`；SHA `{r["sha256"]}`；原生成记录实际打开/实际输入均为true。']
        lines += ['- 拼图：未使用。']
    (ROOT/REFMD).write_text('\n'.join(lines)+'\n',encoding='utf-8')
    small=Image.new('RGB',(512,320))
    for ti,(color,ink) in enumerate([('#eee6d4','#123c36'),('#123c36','#eee6d4')]):
        top=ti*160;small.paste(color,(0,top,512,top+160))
        for i,e in enumerate(anim['frames']):
            im=Image.open(ROOT/OUTPUT/e['file']);bg=Image.new('RGBA',(1344,1344),color);bg.alpha_composite(im)
            small.paste(bg.convert('RGB').resize((128,128),Image.Resampling.LANCZOS),(i*128,top))
            label=f'{i+1} {PHASES[i]} {DURATIONS[i]}ms';d=ImageDraw.Draw(small);assert d.textlength(label,font=font(11))<120
            d.text((i*128+4,top+132),label,font=font(11),fill=ink)
    smallpath=OUTPUT+'/previews/contact-128-light-dark.png';small.save(ROOT/smallpath);sidecar(smallpath,'128px_light_dark_contact_fixedcells_labels_preview_only',derived)
    page=ROOT/OUTPUT/'previews/index.html';doc=page.read_text(encoding='utf-8')
    entries=[]
    for f in refs:
        chunks=[f'成图{f["frame"]} · {f["phase"]}']
        for r in f['references']:
            href=quote(os.path.relpath(ROOT/r['path'],page.parent).replace('\\','/'),safe='/')
            chunks.append(f'<a href="{href}">{html.escape(r["absolutePath"])}</a> — {html.escape(r["role"])} [{html.escape(r["approval"])}]')
        entries.append('<li>'+'<br>'.join(chunks)+'</li>')
    doc=doc.replace('<meta charset="utf-8">','<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">')
    doc=doc.replace('img{max-width:100%}','img{max-width:100%}li{margin:12px 0;overflow-wrap:anywhere}')
    doc=doc.replace('<img src="contact-light-dark.png" alt="四帧明暗联系表">','<p>原生像素只统一清理alpha≤8并加45px透明边；固定逻辑根[556,1217]。无逐帧平移/缩放/脚吸附。</p><img src="contact-light-dark.png" alt="四帧明暗联系表"><img src="contact-128-light-dark.png" alt="128明暗联系表"><h2>逐图实际参考图</h2><ul>'+''.join(entries)+'</ul>')
    page.write_text(doc,encoding='utf-8')
    targets=re.findall(r'(?:href|src)=[\"\x27]([^\"\x27]+)[\"\x27]',doc)
    assert all((page.parent/unquote(html.unescape(t))).is_file() for t in targets),'Broken HTML static asset/reference link'
    anim.update(referenceList=REFJSON,referenceListMarkdown=REFMD,sourceColorEncoding='unverified; native sources have no ICC/sRGB tag',actualModel=None,actualQuality=None,status=STATUS,userReviewConfirmed=False)
    anim['warnings'].append(dict(id='atlas_filtering_unverified',value='2720x2720 untrimmed2x2 atlas with8px outer padding,16px gaps, no extrusion.',threshold='Unity filtering/compression and runtime import verification remain not_started.',files=[OUTPUT+'/atlas.png']))
    anim['warnings']=normalize_warnings(anim['warnings'])
    write(OUTPUT+'/animation.json',anim)
    qa=read(QA);qa.update(animationSha256=sha(OUTPUT+'/animation.json'),referenceList=REFJSON,referenceListMarkdown=REFMD,manualObservation=OBS,independentMeasurements=MEASURE,alphaDiagnosticV2=DIAG,perFrameActualReferences=refs,htmlLinkCount=len(targets),actualModel=None,actualQuality=None,warnings=anim['warnings'])
    qa['technicalChecks'].update(allHTMLLinksExist=True,allSourceFramePixelsMatchUniformAlpha8Padding=True,allProtectedSourceCallRecordsUnchanged=True,sourceScaleOne=True,noPerFrameTranslationOrFit=True,oneEntityLogicalAnchorForEveryFrame=True,firstFrameNativeMasterOnly=True,laterFramesNativeMasterPlusUnapprovedFrame1Only=True,loopTrue1600NoEvents=True)
    qa['previews'].insert(-1,smallpath);write(QA,qa)
    item=dict(id=anim['contractActionId'],name='听风剑童待机',entityId=EID,entityName='听风剑童',actionId='idle',category='character-action',manifest=OUTPUT+'/animation.json',animation=OUTPUT+'/animation.json',animationSha256=sha(OUTPUT+'/animation.json'),file=OUTPUT+'/atlas.png',sha256=sha(OUTPUT+'/atlas.png'),qaRecord=QA,contactSheet=qa['contactSheet'],playbackPreview=qa['playbackPreview'],previews=qa['previews'],referenceList=REFJSON,referenceListMarkdown=REFMD,status=STATUS,artAcceptance=STATUS,userReviewConfirmed=False,frameCount=4,durationsMs=DURATIONS,totalDurationMs=1600,events=[],loop=True,exportCanvasSize=[1344,1344],actualModel=None,actualQuality=None,unityValidation='not_started',warnings=anim['warnings'])
    write(REVIEW,dict(recordedAt=stamp(),scope='Exactly one Tingfeng idle complete candidate. No other actor, shared inventory or acceptance mutation.',actions=[item],newAcceptedActions=0,userReviewConfirmed=False,allGameArtComplete=False,unityValidation='not_started'))
    count=owned()
    print(json.dumps(dict(reviewItems=REVIEW,animation=OUTPUT+'/animation.json',qa=QA,referenceList=REFMD,ownedFiles=OWNED,ownedFileCount=count,ownedManifestSha256=sha(OWNED),frameCount=4,totalDurationMs=1600,warningCount=len(qa['warnings']),status=STATUS),ensure_ascii=False,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','finalize','owned']);a=p.parse_args()
    if a.mode=='prepare':prepare()
    elif a.mode=='finalize':finalize()
    else:print(json.dumps(dict(ownedFiles=owned(),ownedManifestSha256=sha(OWNED)),ensure_ascii=False))
