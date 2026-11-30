"""Export scene03 v2 seam-repair WIP: exact native crops, no pixel repair."""
import argparse,hashlib,json,os
from datetime import datetime,timezone
from pathlib import Path
from html import escape
from html.parser import HTMLParser
from io import BytesIO
from PIL import Image
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
BASE='records/continuation-20261127/scene03-native-tiles'
PREVIEW='previews/continuation-20261127/scene03-native-tiles'
ART='art/scenes/scene-03-native-tiles'
LEFT=ART+'/left-v1.png'; RIGHT=ART+'/right-v2.png'
OUTPUT='delivery/scenes/loading/candidates/background-native-tiles-v2.png'
LAYOUT=BASE+'/layout-v2.json'; RECORD=BASE+'/export-v2.json'; REFS=BASE+'/export-reference-list-v2.md'
QA='qa/continuation-20261127/scene03-native-tiles/export-v2.json'; OWNED=BASE+'/owned-files-v2.json'
STATUS='needs_seam_repair_not_ready_for_user_review'
CONTEXT='references/art/continuation-20261127/scene03-seam-context-native-v2.png'
PROMPT='prompts/continuation-20261127/scene03-native-tiles/right-v2.txt'
NEW=set()
WARNINGS=['The upper cloud contour and lower-cloud shapes still break at x960. Not ready for user review.',
 'v2 locally improves the middle cloud transition, but visual seam continuity is unresolved.',
 'Two native 1254-square AI sources are cropped/tiled at scale 1; not a single native 1920 image.',
 'User approval, single-source native requirement, color encoding, Unity import and whole-game completion remain unconfirmed.']
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def write(p,v):
    path=ROOT/p;path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');NEW.add(p)
def txt(p,s):
    path=ROOT/p;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(s,encoding='utf-8');NEW.add(p)
def png(p,im):
    path=ROOT/p;path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        with Image.open(path) as old:assert old.mode==im.mode and old.size==im.size and old.tobytes()==im.tobytes()
    stream=BytesIO();im.save(stream,format='PNG');path.write_bytes(stream.getvalue());NEW.add(p)
def assemble(rightcrop):
    out=Image.new('RGB',(1920,1080));mask=Image.new('L',out.size);derived=[];mapping=[]
    for i,(p,box) in enumerate([(LEFT,[0,87,960,1167]),(RIGHT,rightcrop)]):
        record=p+'.generation.json';g=read(record);assert sha(p)==g['sha256']
        assert g['nativeSize']==[1254,1254] and g['mode']=='RGB'
        region=[i*960,0,(i+1)*960,1080]
        with Image.open(ROOT/p) as im:
            assert im.size==(1254,1254) and im.mode=='RGB'
            tile=im.crop(box)
        assert tile.size==(960,1080) and mask.crop(region).getbbox() is None
        out.paste(tile,(i*960,0));mask.paste(255,region)
        assert out.crop(region).tobytes()==tile.tobytes()
        derived.append(dict(path=p,sha256=sha(p),generationRecord=record,generationRecordSha256=sha(record),
            actualNativeCanvas=[1254,1254],sourceCrop=box,outputRegion=region,scale=[1,1]))
        mapping.append(dict(path=p,sourceCrop=box,outputRegion=region,exactPixelEquality=True,mismatchedPixels=0,pixelCount=1036800))
    assert mask.getextrema()==(255,255)
    return out,derived,mapping
def processing(p,im,derived,operation,scale,**extra):
    write(p+'.processing.json',dict(file=p,sha256=sha(p),canvas=list(im.size),mode=im.mode,
        operation=operation,derivedFrom=derived,scale=scale,sourceArtPixelsRedrawn=False,newAiCalls=0,
        status=STATUS,userReviewConfirmed=False,wholeGameComplete=False,**extra))
def metrics(im):
    a=np.asarray(im,dtype=np.int16);delta=np.abs(a[:,959,:]-a[:,960,:])
    return dict(method='Adjacent output x959/x960 RGB absolute delta; descriptive only, no acceptance threshold',
        meanAbsoluteRgbDelta=float(delta.mean()),maxSingleChannelDelta=int(delta.max()),
        maxRowMeanAbsoluteRgbDelta=float(delta.mean(axis=1).max()),p95RowMeanAbsoluteRgbDelta=float(np.percentile(delta.mean(axis=1),95)),
        numericalResultIsVisualPass=False)
class ImagePaths(HTMLParser):
    def __init__(self):super().__init__();self.sources=[]
    def handle_starttag(self,tag,attrs):
        if tag=='img':self.sources.extend(v for k,v in attrs if k=='src')
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--confirm-visual',action='store_true');confirmed=parser.parse_args().confirm_visual
    stamp=datetime.now(timezone.utc).isoformat()
    v1manifest=BASE+'/owned-files-v1.json';v1sha=sha(v1manifest)
    assert v1sha=='52f635f230de5737fd21c5749aabd40309e4df72f8efcc964a6b3d2bf8d4757b'
    for entry in read(v1manifest)['files']:assert sha(entry['path'])==entry['sha256'],entry['path']
    rawsha={p:sha(p) for p in [LEFT,RIGHT,ART+'/right-v1.png']}
    # Persist the review disposition beside the v2 source, leaving all v1 records intact.
    g=read(RIGHT+'.generation.json')
    assert g['requestedNativeFrameConforms'] is True
    g.update(status=STATUS,visualReviewRecord=QA,visualReviewDisposition='Partial middle-cloud improvement, upper/lower seam unresolved; no quality retry.',
        userReviewConfirmed=False,wholeGameComplete=False)
    write(RIGHT+'.generation.json',g)
    with Image.open(ROOT/LEFT) as im:a=np.asarray(im,dtype=np.int16)
    with Image.open(ROOT/RIGHT) as im:b=np.asarray(im,dtype=np.int16)
    best=[]
    for y in range(175):
        values=np.abs(b[y:y+1080,:295,:]-a[87:1167,959,None,:]).mean(axis=(0,2))
        for x in values.argsort()[:3]:best.append((float(values[x]),int(x),y))
    best.sort();bx,by=best[0][1:];bestcrop=[bx,by,bx+960,by+1080]
    chosen=[147,87,1107,1167]
    out,derived,mapping=assemble(chosen);alternative,altderived,_=assemble(bestcrop)
    defaults=PREVIEW+'/default-test-1920-v2.png';registered=PREVIEW+'/registered-test-1920-v2.png'
    for p,im,inputs in [(defaults,out,derived),(registered,alternative,altderived)]:
        png(p,im);processing(p,im,inputs,'technical_native_crop_position_comparison',[1,1],
            sourceArtPixelsRescaled=False,blankPaddingPixels=0,overlapPixels=0,single1920NativeImage=False)
    search=BASE+'/registration-search-v2.json'
    write(search,dict(leftCropFixed=[0,87,960,1167],rightCropOriginXInclusive=[0,294],rightCropOriginYInclusive=[0,174],
        candidatesMeasured=51625,top20=[dict(meanAbsoluteRgbDelta=v,x=x,y=y) for v,x,y in best[:20]],
        selectedRightCrop=chosen,selectedSeam=metrics(out),numericalMinimumCrop=bestcrop,numericalMinimumSeam=metrics(alternative),
        numericalMinimumRejected=True,reason='Actual full assembled inspection: y5 shifts the right cloud structure 82 pixels from the requested y87 and makes top/horizon discontinuity more apparent. Choose the requested registration despite its higher numerical delta.',
        numericalMinimumGrantsVisualPass=False,status=STATUS))
    write(LAYOUT,dict(assetId='scene-03',canvas=[1920,1080],mode='RGB',pixelCoordinates='half-open [x0,y0,x1,y1]',
        items=[dict(side=s,**d) for s,d in zip(['left','right'],derived)],scale=[1,1],blankPaddingPixels=0,overlapPixels=0,
        leftCropReason='x0 retains original paper-crane left wing near source x40; no crane pixel is cut.',
        rightCropReason='Retain planned seam vertical registration; numerical-minimum y5 was visually rejected.',
        status=STATUS,userReviewConfirmed=False,wholeGameComplete=False))
    png(OUTPUT,out)
    with Image.open(ROOT/OUTPUT) as im:assert im.mode=='RGB' and im.size==(1920,1080) and im.tobytes()==out.tobytes()
    processing(OUTPUT,out,derived,'native_pixel_crop_and_tile_layout_no_resampling_no_blending',[1,1],
        sourceArtPixelsRescaled=False,upscaled=False,blankPaddingPixels=0,overlapPixels=0,nativePixelCoverage=2073600,
        layout=LAYOUT,layoutSha256=sha(LAYOUT),single1920NativeImage=False,singleSourceNativeMinimumResolved=False,
        colorEncodingStatus='unconfirmed',unityValidation='not_started',warnings=WARNINGS)
    thumb=PREVIEW+'/assembled-960-v2.png';thumbim=out.resize((960,540),Image.Resampling.LANCZOS);png(thumb,thumbim)
    processing(thumb,thumbim,[dict(path=OUTPUT,sha256=sha(OUTPUT),sourceCrop=[0,0,1920,1080],outputRegion=[0,0,960,540],scale=[0.5,0.5])],
        'technical_review_downscale_not_deliverable_art',[0.5,0.5],sourceArtPixelsRescaled=True,resampling='Pillow LANCZOS')
    seam=PREVIEW+'/seam-1to1-v2.png';seamim=out.crop((832,0,1088,1080));png(seam,seamim)
    processing(seam,seamim,[dict(path=OUTPUT,sha256=sha(OUTPUT),sourceCrop=[832,0,1088,1080],outputRegion=[0,0,256,1080],scale=[1,1])],
        'technical_review_exact_native_crop',[1,1],sourceArtPixelsRescaled=False)
    refs=['# Scene-03 v2：逐图实际参考与用途','',f'状态：`{STATUS}`。一次 builtin 图像编辑，网络尝试1次。没有程序补画、调色、模糊或接缝混合。v1所有文件原封保留。','',
        f'## 新右原生图：`{ROOT/RIGHT}`','',f'完整实际提示词：`{ROOT/PROMPT}`；真实调用记录：`{ROOT/(BASE+"/right-v2-invocation.json")}`。']
    for r in read(RIGHT+'.generation.json')['references']:
        assert sha(r['path'])==r['sha256']
        refs += [f'- `{r["absolutePath"]}` — {r["role"]}；实际已打开并输入builtin。']
    refs += ['',f'### 上下文参考图：`{ROOT/CONTEXT}`',
        f'- 所含原图：`{ROOT/LEFT}`，原生裁切 `[704,87,1216,1167]`，放置 `[0,0,512,1080]`，scale=1。',
        '- 这是单源原生裁切，不是参考拼图；没有其他所含原图。x256对应固定全景接缝；右半保留原左图本来的自然延续，用于指导云形、明暗和轮廓切线。',
        f'- 裁切及SHA记录：`{ROOT/(CONTEXT+".processing.json")}`。','',
        f'## 左原生图沿用：`{ROOT/LEFT}`',
        f'- 原生成实际输入：`{ROOT/"references/art/continuation-20261127/world-map-style.png"}` — 道家Q版地图环境画法、玉色/象牙色/淡金材质；原出处 `F:\\work\\image\\designs\\world-map-original-20260925\\world-map-original.png`。',
        '- 该世界地图没有直接输入本次v2编辑；它是left-v1和right-v1的原始风格来源。没有使用参考拼图。','',
        f'## 1920×1080 v2在制布局：`{ROOT/OUTPUT}`',
        f'- `{ROOT/LEFT}` — 原生裁切 `[0,87,960,1167]` 1:1放在 `[0,0,960,1080]`，完整纸鹤。',
        f'- `{ROOT/RIGHT}` — 原生裁切 `{chosen}` 1:1放在 `[960,0,1920,1080]`，云海延续修正。',
        '- 没有额外图像输入，不是单张原生1920 AI画作。','']
    for p,role in [(defaults,'默认裁切1:1对照；实际输入为上述left-v1与right-v2，右crop[147,87,1107,1167]。'),
        (registered,f'数值最低但视觉拒绝的1:1登记对照；实际输入left-v1与right-v2，右crop{bestcrop}。'),
        (thumb,'直接输入v2 1920在制布局，缩小为960×540技术缩略；不是正式美术源。'),
        (seam,'直接输入v2 1920在制布局，原生截取[832,0,1088,1080]用于1:1接缝检查。')]:
        refs += [f'## 技术预览：`{ROOT/p}`',f'- {role}',f'- 来源绝对路径：`{ROOT/OUTPUT}`。' if p in [thumb,seam] else f'- 来源绝对路径：`{ROOT/LEFT}`、`{ROOT/RIGHT}`。','- 原始绘画参考沿用以上逐图记录；没有参考拼图。','']
    txt(REFS,'\n'.join(refs)+'\n')
    page=PREVIEW+'/index-v2.html'
    def rel(p):return escape(os.path.relpath(ROOT/p,(ROOT/page).parent).replace('\\','/'),quote=True)
    html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Scene03 v2 在制接缝修正</title><style>body{margin:auto;padding:24px;max-width:1400px;background:#eee8db;color:#203f36;font:16px/1.7 system-ui}a{color:#17634e}.overview{width:min(960px,100%);height:auto}.scroll{overflow:auto;max-height:78vh;border:1px solid #a7b9ad}.native{max-width:none;display:block}</style><h1>Scene03 v2 · 仍需接缝修复</h1><p>一次真实AI右图编辑后，中段云团突变有所减轻，上方飘云与下方云纹仍未连贯。状态：needs_seam_repair_not_ready_for_user_review。该页用于保留制作进度，尚未就绪交审。</p><p>两原生1254方图各裁取960×1080，以1:1布局；正式背景和v1原样保留。用户验收、单源1920、色彩编码及Unity验证未确认，整款游戏完成为false。</p><h2>整体技术缩略</h2><img class="overview" src="'''+rel(thumb)+'''" width="960" height="540" alt="v2在制整体"><h2>完整1:1在制布局</h2><div class="scroll"><img class="native" src="'''+rel(OUTPUT)+'''" width="1920" height="1080" alt="v2原生像素布局"></div><h2>1:1接缝</h2><p>截取输出x832..1087，接缝位于图x128。</p><div class="scroll"><img class="native" src="'''+rel(seam)+'''" width="256" height="1080" alt="v2接缝原像素"></div><details><summary>已拒绝的数值最低登记位置</summary><p>数值最低不代表视觉通过；y5导致云层高度偏移。</p><div class="scroll"><img class="native" src="'''+rel(registered)+'''" width="1920" height="1080" alt="视觉拒绝的数值最低位置"></div></details><p><a href="'''+rel(QA)+'''">QA</a> · <a href="'''+rel(REFS)+'''">逐图实际参考</a> · <a href="'''+rel(RECORD)+'''">导出记录</a></p></html>'''
    txt(page,html);parser=ImagePaths();parser.feed(html);validated=[]
    for src in parser.sources:
        path=((ROOT/page).parent/src).resolve();assert path.is_file() and path.is_relative_to(ROOT)
        p=path.relative_to(ROOT).as_posix();validated.append(dict(src=src,resolvedPath=p,sha256=sha(p),exists=True))
    visual=dict(performed=confirmed,observedComparisonPaths=[defaults,registered,RIGHT],
        viewedFinalPaths=[OUTPUT,seam,thumb] if confirmed else [],
        method='Actual tools.view_image on source/edit/context and both full assembled comparisons; final output/seam/thumbnail also opened' if confirmed else 'Final output image views pending; both comparisons already actually viewed',
        paperCrane='Left tile exact unchanged; left-wing tip near x40 and all crane extremities remain in crop.',
        centerMiddle='v2 removes part of the conspicuous cloud lobe that began abruptly at x960 in v1. This is a local geometric improvement despite higher adjacent-edge mean delta.',
        upperSeam='Upper drifting cloud still terminates/restarts at x960 and sky value changes are visible; not visually continuous.',
        lowerSeam='Lower cloud curls, light/shadow grouping and density still differ at the vertical boundary; not visually continuous.',
        alternativeCrop='Numerical-minimum crop [158,5,1118,1085] rejected: right-side cloud heights shift 82 pixels and the bright upper cloud bank becomes more conspicuous.',
        artDirection='Soft Daoist Q-version jade/ivory/gold environment maintained. No extra crane, person, UI or Three Kingdoms11 material observed.',
        verdict=STATUS,visualApprovalGranted=False,userReviewConfirmed=False)
    qa=dict(assetId='scene-03',file=OUTPUT,sha256=sha(OUTPUT),outputCanvas=[1920,1080],mode='RGB',outputOpaque=True,
        exactMapping=mapping,nativePixelMappingVerified=True,mismatchedPixels=0,nativePixelCoverage=2073600,
        blankPaddingPixels=0,overlapPixels=0,seam=metrics(out),v1SelectedSeam=read('qa/continuation-20261127/scene03-native-tiles/export-v1.json')['seam'],
        numericalMinimumSeam=metrics(alternative),visualObservation=visual,imageSourcePathsVerified=True,htmlImageSources=validated,
        browserRenderVerified=False,sourceHashesUnchanged=rawsha=={p:sha(p) for p in rawsha},
        allV1ManifestEntriesUnchanged=all(sha(e['path'])==e['sha256'] for e in read(v1manifest)['files']),v1ManifestSha256=v1sha,
        actualBuiltinEditCalls=1,networkAttempts=1,actualModel=None,actualQuality=None,
        colorEncodingStatus='unconfirmed_no_embedded_profile_evidence',unityValidation='not_started',single1920NativeImage=False,
        singleSourceNativeMinimumResolved=False,wholeGameComplete=False,userReviewConfirmed=False,visualApprovalGranted=False,
        readyForUserReview=False,status=STATUS,warnings=WARNINGS,recordedAt=stamp)
    write(QA,qa)
    write(RECORD,dict(assetId='scene-03',file=OUTPUT,sha256=sha(OUTPUT),derivedFrom=derived,
        processingRecord=OUTPUT+'.processing.json',processingRecordSha256=sha(OUTPUT+'.processing.json'),
        layout=LAYOUT,layoutSha256=sha(LAYOUT),qaRecord=QA,qaRecordSha256=sha(QA),
        referenceList=REFS,referenceListSha256=sha(REFS),previewPage=page,previewPageSha256=sha(page),
        registrationSearch=search,registrationSearchSha256=sha(search),
        technicalPreviews=[dict(path=p,sha256=sha(p),processingRecord=p+'.processing.json') for p in [defaults,registered,thumb,seam]],
        status=STATUS,readyForUserReview=False,userReviewConfirmed=False,wholeGameComplete=False,formalBackgroundReplaced=False,
        inventoryModified=False,contractModified=False,sourceV1Preserved=True,actualBuiltinEditCalls=1,networkAttempts=1,
        actualModel=None,actualQuality=None,single1920NativeImage=False,colorEncodingStatus='unconfirmed',unityValidation='not_started',recordedAt=stamp))
    new_before_export=[RIGHT,RIGHT+'.generation.json',CONTEXT,CONTEXT+'.processing.json',PROMPT,
        BASE+'/right-v2-invocation.json',BASE+'/right-v2-tool-receipt.json','scripts/scene03_seam_repair_v2.py','scripts/build_scene03_native_tile_export_v2.py']
    NEW.update(new_before_export)
    for p in (ROOT/BASE).glob('right-v2-network-attempt-*.json'):NEW.add(p.relative_to(ROOT).as_posix())
    existing=[LEFT,LEFT+'.generation.json',ART+'/right-v1.png',ART+'/right-v1.png.generation.json',
        'delivery/scenes/loading/candidates/background-native-tiles-v1.png',v1manifest,
        'references/art/continuation-20261127/world-map-style.png','scripts/scene03_native_tiles.py','scripts/build_scene03_native_tile_export.py']
    entries=[dict(path=p,sha256=sha(p),bytes=(ROOT/p).stat().st_size,ownership='scene03_seam_repair_v2',writeDisposition='new_owned_v2_file') for p in sorted(NEW)]
    entries += [dict(path=p,sha256=sha(p),bytes=(ROOT/p).stat().st_size,ownership='existing_v1_or_style_input',writeDisposition='read_only_unchanged') for p in existing]
    write(OWNED,dict(projectDirectory=str(ROOT),files=entries,manifestPath=OWNED,
        manifestSelfHashPolicy='Own SHA excluded to avoid recursive self-hash; reported externally at handoff.',
        allListedSha256Verified=True,allV1ManifestEntriesUnchanged=True,v1ManifestSha256=v1sha,
        status=STATUS,readyForUserReview=False,userReviewConfirmed=False,wholeGameComplete=False,
        gitOperationsPerformed=False,sharedIndexesModified=False,recordedAt=stamp))
    for e in entries:assert sha(e['path'])==e['sha256']
    assert rawsha=={p:sha(p) for p in rawsha} and sha(v1manifest)==v1sha
    for e in read(v1manifest)['files']:assert sha(e['path'])==e['sha256']
    print(json.dumps(dict(file=OUTPUT,sha256=sha(OUTPUT),rightCrop=chosen,seam=metrics(out),
        status=STATUS,readyForUserReview=False,v1Unchanged=True,newFilesIncludingManifest=len(NEW),
        manifest=OWNED,manifestSha256=sha(OWNED)),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
