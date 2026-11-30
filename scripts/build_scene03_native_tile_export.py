"""Scene03 native tile candidate: exact crops/layout, never drawing/resampling art.

Only the explicitly marked 960-wide technical preview is resampled.
Run once to export, actually inspect images, then --confirm-visual to record review.
This script does not touch inventory, contracts, formal assets, Git, or acceptance.
"""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from html import escape
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
import os

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BASE = 'records/continuation-20261127/scene03-native-tiles'
PREVIEW = 'previews/continuation-20261127/scene03-native-tiles'
OUTPUT = 'delivery/scenes/loading/candidates/background-native-tiles-v1.png'
LAYOUT = BASE+'/layout-v1.json'
RECORD = BASE+'/export-v1.json'
REFS = BASE+'/export-reference-list-v1.md'
QA = 'qa/continuation-20261127/scene03-native-tiles/export-v1.json'
OWNED = BASE+'/owned-files-v1.json'
SCRIPT = 'scripts/build_scene03_native_tile_export.py'
LEFT = 'art/scenes/scene-03-native-tiles/left-v1.png'
RIGHT = 'art/scenes/scene-03-native-tiles/right-v1.png'
DEFAULT_CROP = [147,87,1107,1167]
CHOSEN_CROP = [154,98,1114,1178]
LEFT_CROP = [0,87,960,1167]
NEW_FILES = set()
WARNINGS = [
    'Center seam remains visually detectable; numerical deltas are descriptive, not visual approval.',
    'Two real 1254x1254 paintings cropped and tiled at scale 1; not one native 1920x1080 AI image.',
    'User visual acceptance, single-source native requirement, color encoding and Unity validation remain unconfirmed.',
    'Formal scene background is unchanged; whole-game completion is not claimed.'
]


def read(name):
    return json.loads((ROOT/name).read_text(encoding='utf-8-sig'))


def sha(name):
    return hashlib.sha256((ROOT/name).read_bytes()).hexdigest()


def write(name, obj):
    path = ROOT/name
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    NEW_FILES.add(name)


def textfile(name, content):
    path = ROOT/name
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(content,encoding='utf-8')
    NEW_FILES.add(name)


def png(name, im):
    path = ROOT/name
    path.parent.mkdir(parents=True,exist_ok=True)
    stream = BytesIO()
    im.save(stream,format='PNG')
    data = stream.getvalue()
    if path.exists():
        # Existing artifacts of this isolated export must have the same pixels.
        with Image.open(path) as previous:
            assert previous.mode == im.mode and previous.size == im.size
            assert previous.tobytes() == im.tobytes(), 'Preserve differing existing artifact: '+name
    path.write_bytes(data)
    NEW_FILES.add(name)


def derived(path, crop, region):
    record = path+'.generation.json'
    generation = read(record)
    assert sha(path) == generation['sha256']
    assert generation['nativeSize'] == [1254,1254]
    assert generation['isOpaque'] is True
    assert generation['sourceManipulation'] == 'none; original native bytes copied'
    return dict(path=path,sha256=sha(path),generationRecord=record,
        generationRecordSha256=sha(record),actualNativeCanvas=[1254,1254],
        sourceCrop=crop,outputRegion=region,scale=[1,1])


def assemble(right_crop):
    regions = [[0,0,960,1080],[960,0,1920,1080]]
    inputs = [derived(LEFT,LEFT_CROP,regions[0]),derived(RIGHT,right_crop,regions[1])]
    canvas = Image.new('RGB',(1920,1080))
    coverage = Image.new('L',canvas.size)
    mapping=[]
    for item in inputs:
        with Image.open(ROOT/item['path']) as raw:
            assert raw.mode=='RGB' and raw.size==(1254,1254)
            box = item['sourceCrop']
            assert 0<=box[0]<box[2]<=1254 and 0<=box[1]<box[3]<=1254
            tile = raw.crop(tuple(box))
        region = item['outputRegion']
        assert tile.size==(region[2]-region[0],region[3]-region[1])==(960,1080)
        assert coverage.crop(tuple(region)).getbbox() is None
        canvas.paste(tile,(region[0],region[1]))
        coverage.paste(255,tuple(region))
        exact=canvas.crop(tuple(region)).tobytes()==tile.tobytes()
        assert exact
        mapping.append(dict(path=item['path'],sourceCrop=box,outputRegion=region,
            scale=[1,1],exactPixelEquality=exact,mismatchedPixels=0,pixelCount=960*1080))
    assert coverage.getextrema()==(255,255)
    return canvas,inputs,mapping


def processing(name, im, inputs, operation, scale, **extra):
    obj=dict(file=name,sha256=sha(name),canvas=list(im.size),mode=im.mode,
        operation=operation,derivedFrom=inputs,scale=scale,
        sourceArtPixelsRedrawn=False,newAiCalls=0,userReviewConfirmed=False,
        status='candidate_pending_user_review' if name==OUTPUT else 'technical_preview_only',
        wholeGameComplete=False,**extra)
    write(name+'.processing.json',obj)
    return obj


def seam_metrics(im):
    arr=np.asarray(im,dtype=np.int16)
    delta=np.abs(arr[:,959,:]-arr[:,960,:])
    sections=[]
    for y0,y1 in [(0,270),(270,540),(540,810),(810,1080)]:
        sections.append(dict(outputY=[y0,y1],meanAbsoluteRgbDelta=float(delta[y0:y1].mean())))
    return dict(method='absolute RGB delta between output adjacent columns x959 and x960; no acceptance threshold',
        meanAbsoluteRgbDelta=float(delta.mean()),maxSingleChannelDelta=int(delta.max()),
        maxRowMeanAbsoluteRgbDelta=float(delta.mean(axis=1).max()),
        p95RowMeanAbsoluteRgbDelta=float(np.percentile(delta.mean(axis=1),95)),
        sections=sections,numericalResultIsVisualPass=False)


class Sources(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sources=[]
    def handle_starttag(self,tag,attrs):
        if tag=='img':
            self.sources.extend(v for k,v in attrs if k=='src')


def main():
    args=argparse.ArgumentParser()
    args.add_argument('--confirm-visual',action='store_true')
    confirmed=args.parse_args().confirm_visual
    timestamp=datetime.now(timezone.utc).isoformat()
    source_paths=[LEFT,RIGHT,LEFT+'.generation.json',RIGHT+'.generation.json']
    before={p:sha(p) for p in source_paths}
    selected,inputs,mapping=assemble(CHOSEN_CROP)
    default,default_inputs,default_mapping=assemble(DEFAULT_CROP)
    defaults=PREVIEW+'/default-control-1920-v1.png'
    registered=PREVIEW+'/registered-test-1920-v1.png'
    for name,im,items in [(defaults,default,default_inputs),(registered,selected,inputs)]:
        png(name,im)
        processing(name,im,items,'technical_crop_position_comparison_native_pixel_layout',[1,1],
            blankPaddingPixels=0,overlapPixels=0,sourceArtPixelsRescaled=False,
            single1920NativeImage=False)
    # Read-only scan of permissible right crop origins. A low delta is not visual acceptance.
    with Image.open(ROOT/LEFT) as im: left=np.asarray(im,dtype=np.int16)
    with Image.open(ROOT/RIGHT) as im: right=np.asarray(im,dtype=np.int16)
    edge=left[87:1167,959,:]
    best=[]
    for y in range(175):
        values=np.abs(right[y:y+1080,:295,:]-edge[:,None,:]).mean(axis=(0,2))
        for x in values.argsort()[:3]: best.append((float(values[x]),int(x),y))
    best.sort()
    search_path=BASE+'/registration-search-v1.json'
    write(search_path,dict(assetId='scene-03',leftCropFixed=LEFT_CROP,
        search=dict(rightCropOriginXInclusive=[0,294],rightCropOriginYInclusive=[0,174],
            cropSize=[960,1080],candidatesMeasured=295*175),
        method='read-only adjacent edge RGB comparison; sources never modified',
        top20=[dict(meanAbsoluteRgbDelta=v,x=x,y=y) for v,x,y in best[:20]],
        defaultRightCrop=DEFAULT_CROP,selectedRightCrop=CHOSEN_CROP,
        defaultSeam=seam_metrics(default),selectedSeam=seam_metrics(selected),
        selectionReason='Actual comparison found the 7px right / 11px down source registration slightly calmer at the center cloud transition. The step is still visible; this remains a user-review candidate.',
        numericalMinimumGrantsVisualPass=False,recordedAt=timestamp))
    layout=dict(schema='lingfu-duiyi.scene03-native-tile-layout.v1',assetId='scene-03',
        canvas=[1920,1080],mode='RGB',items=[dict(side=side,**item) for side,item in zip(['left','right'],inputs)],
        pixelCoordinates='half-open [x0,y0,x1,y1]',sourceScale=[1,1],
        leftCropDeviation=dict(planned=[147,87,1107,1167],actual=LEFT_CROP,
            reason='Actual left wing extends to source x about 40; planned x147 would cut the wing. x0 preserves the complete crane.'),
        rightCropRegistration=dict(planned=DEFAULT_CROP,actual=CHOSEN_CROP,
            reason='Read-only crop search plus actual comparison; no geometric transform or source resampling.'),
        blankPaddingPixels=0,overlapPixels=0,userReviewConfirmed=False,
        status='candidate_pending_user_review',wholeGameComplete=False)
    write(LAYOUT,layout)
    png(OUTPUT,selected)
    with Image.open(ROOT/OUTPUT) as reopened:
        assert reopened.mode=='RGB' and reopened.size==(1920,1080)
        assert reopened.tobytes()==selected.tobytes()
    candidate_processing=processing(OUTPUT,selected,inputs,
        'native_pixel_crop_and_tile_layout_no_resampling_no_blending',[1,1],
        sourceArtPixelsRescaled=False,upscaled=False,blankPaddingPixels=0,overlapPixels=0,
        nativePixelCoverage=2073600,layout=LAYOUT,layoutSha256=sha(LAYOUT),
        originalSourceCanvases=[[1254,1254],[1254,1254]],single1920NativeImage=False,
        singleSourceNativeMinimumResolved=False,colorEncoding='unconfirmed',
        unityValidation='not_started',warnings=WARNINGS,recordedAt=timestamp)
    thumb_name=PREVIEW+'/assembled-960-v1.png'
    thumb=selected.resize((960,540),Image.Resampling.LANCZOS)
    png(thumb_name,thumb)
    processing(thumb_name,thumb,[dict(path=OUTPUT,sha256=sha(OUTPUT),sourceCrop=[0,0,1920,1080],
        outputRegion=[0,0,960,540],scale=[0.5,0.5])],
        'technical_review_downscale_only_not_deliverable_art',[0.5,0.5],
        sourceArtPixelsRescaled=True,designCanvas=[1920,1080],resampling='Pillow LANCZOS')
    seam_name=PREVIEW+'/seam-1to1-v1.png'
    seam=selected.crop((832,0,1088,1080))
    png(seam_name,seam)
    processing(seam_name,seam,[dict(path=OUTPUT,sha256=sha(OUTPUT),sourceCrop=[832,0,1088,1080],
        outputRegion=[0,0,256,1080],scale=[1,1])],
        'technical_review_exact_native_crop',[1,1],sourceArtPixelsRescaled=False)
    refs=['# Scene-03 纸鹤云海：逐图实际参考', '',
        '本次仅将两张已真实生成的原图裁切、布局；没有新 AI 调用，没有补画、调色、接缝混合或源图缩放。',
        '两张原图及导出候选均待用户验收；不能据此宣称整款游戏完成。', '']
    for side,path in [('左原生图',LEFT),('右原生图',RIGHT)]:
        generation=read(path+'.generation.json')
        refs += [f'## {side}：`{ROOT/path}`', '', '原生成记录登记的实际输入（原调用前已查看）：']
        for reference in generation['references']:
            assert sha(reference['path'])==reference['sha256']
            refs += [f'- `{reference["absolutePath"]}` — {reference["role"]}']
            if reference.get('originalAbsolutePath'):
                refs += [f'  原始出处：`{reference["originalAbsolutePath"]}`；实际输入为项目内字节一致副本。']
        refs += [f'- 生成记录：`{ROOT/(path+".generation.json")}`。', '没有使用参考拼图。', '']
    refs += [f'## 1920×1080 候选：`{ROOT/OUTPUT}`', '',
        f'- `{ROOT/LEFT}` — 直接原生像素输入；裁切 `{LEFT_CROP}`，以 1:1 放入 `[0,0,960,1080]`，保留完整纸鹤。',
        f'- `{ROOT/RIGHT}` — 直接原生像素输入；裁切 `{CHOSEN_CROP}`，以 1:1 放入 `[960,0,1920,1080]`，延续云海。',
        '上述原图的原始生成参考详见各自条目；此候选没有额外参考或拼图，不是单张 1920 原生 AI 画作。', '']
    for name,description in [(defaults,'默认右裁切技术对照，使用同两张原图；右裁切 [147,87,1107,1167]，无缩放。'),
        (registered,'选中右裁切技术对照，使用同两张原图；裁切与交付候选相同，无缩放。'),
        (thumb_name,'直接输入为 1920 候选，仅缩小至 960×540 便于整体查看；不是正式美术源。'),
        (seam_name,'直接输入为 1920 候选，原像素截取 [832,0,1088,1080] 供 1:1 接缝检查。')]:
        refs += [f'## 技术预览：`{ROOT/name}`', '',description,
            f'- 实际像素来源与路径：`{ROOT/OUTPUT}`。' if name in [thumb_name,seam_name] else f'- 实际像素来源：`{ROOT/LEFT}`、`{ROOT/RIGHT}`。',
            '原图生成参考沿用上方逐图记录，没有使用参考拼图。', '']
    textfile(REFS,'\n'.join(refs)+'\n')
    page=PREVIEW+'/index-v1.html'
    def rel(name): return os.path.relpath(ROOT/name,(ROOT/page).parent).replace('\\','/')
    def attr(name): return escape(rel(name),quote=True)
    content='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Scene03 纸鹤云海 · 原生分块候选</title>
<style>body{margin:0 auto;padding:24px;max-width:1400px;background:#eee8db;color:#203f36;font:16px/1.7 system-ui}a{color:#17634e}.overview{width:min(100%,960px);height:auto}.scroll{overflow:auto;max-height:78vh;border:1px solid #a7b9ad;background:#dce8e1}.native{max-width:none;display:block}.pair{display:flex;gap:20px;align-items:flex-start;flex-wrap:wrap}small{display:block}h2{margin-top:30px}</style>
<h1>Scene-03 · 纸鹤云海</h1><p>左右两张1254×1254真实AI绘画，各取960×1080原生像素，1:1布局成1920×1080候选。左侧保留完整纸鹤；右侧裁切登记为[154,98,1114,1178]。正式背景尚未替换。</p><p>中央云层仍有可见接缝；接缝数值只作测量，用户视觉验收、单源1920原生要求、色彩编码和Unity验证均未确认。整款游戏完成状态为false。</p>
<h2>整体缩略（960宽技术预览）</h2><img class="overview" src="'''+attr(thumb_name)+'''" width="960" height="540" alt="整体技术缩略图">
<h2>完整候选 · 1:1原像素</h2><p>在下方区域横向与纵向滚动检查；图片固定1920×1080，没有浏览器自适应缩放。</p><div class="scroll"><img class="native" src="'''+attr(OUTPUT)+'''" width="1920" height="1080" alt="纸鹤云海1920候选原像素"></div>
<h2>中央接缝 · 1:1</h2><p>截取输出x832..1087；中央接缝位于此图x128。请检查上段飘云与中下段云团的形状突变。</p><div class="scroll"><img class="native" src="'''+attr(seam_name)+'''" width="256" height="1080" alt="接缝原像素截取"></div>
<details><summary>默认登记位置技术对照（右裁切147,87）</summary><div class="scroll"><img class="native" src="'''+attr(defaults)+'''" width="1920" height="1080" alt="默认裁切对照"></div></details>
<details><summary>选中登记位置技术对照（右裁切154,98）</summary><div class="scroll"><img class="native" src="'''+attr(registered)+'''" width="1920" height="1080" alt="选中裁切对照"></div></details>
<p><a href="'''+attr(OUTPUT)+'''">1920候选PNG</a> · <a href="'''+attr(QA)+'''">像素映射与视觉观察</a> · <a href="'''+attr(REFS)+'''">参考图：逐张绝对路径及用途</a> · <a href="'''+attr(LAYOUT)+'''">裁切布局记录</a></p></html>'''
    textfile(page,content)
    parsed=Sources()
    parsed.feed(content)
    validated=[]
    for src in parsed.sources:
        target=((ROOT/page).parent/src).resolve()
        assert target.is_file() and target.is_relative_to(ROOT)
        relative=target.relative_to(ROOT).as_posix()
        with Image.open(target) as opened: size=list(opened.size)
        validated.append(dict(src=src,resolvedPath=relative,sha256=sha(relative),canvas=size,exists=True))
    visual=dict(performed=confirmed,reviewType='static_agent_observation_not_user_acceptance',
        method='functions tools.view_image on both raw sources, both full assembled comparisons, final candidate, 1:1 seam crop and 960-wide technical preview' if confirmed else 'pending_actual_final_export_view',
        viewedPaths=[LEFT,RIGHT,defaults,registered,OUTPUT,seam_name,thumb_name] if confirmed else [LEFT,RIGHT,defaults,registered],
        observations={
            'paperCraneCompleteness':'左翼尖约位于源x40，导出距左边仍约40像素；上翼、左翼、尾部、颈与金色喙完整，未被左裁切或中央接缝截断。',
            'paperCraneVolume':'纸鹤位于左上区域，折纸明暗面和金色云纹有体积感；约占全幅22%宽、34%高，主体大而清晰。此为静态观察，未验证真实客户端UI遮挡。',
            'cloudLayers':'薄荷玉色天空、象牙暖云、淡金光和左侧圆润山峰构成前中后层次；右侧保持大面积安静天空，没有第二只纸鹤。中央附近云团的起伏轮廓仍不连续。',
            'centerSeam':'x960附近仍能看出垂直接合：上方飘云在边界截断，中段云团从右侧开始，下半段云纹密度及明暗变化突兀。右crop(154,98)比默认位置略平顺，但不满足可宣称视觉无缝的程度。',
            'style':'道家Q版环境方向：柔和玉色圆山、奶白卷云、淡金折纸鹤；无人物，无三国志11素材。风格一致性仍由用户最终验收。'
        } if confirmed else {},visualApprovalGranted=False,userReviewConfirmed=False)
    qa=dict(schema='lingfu-duiyi.scene03-native-tile-qa.v1',assetId='scene-03',file=OUTPUT,
        sha256=sha(OUTPUT),processingRecord=OUTPUT+'.processing.json',outputCanvas=[1920,1080],
        mode='RGB',outputOpaque=True,implicitAlpha=255,exactMapping=mapping,
        nativePixelMappingVerified=True,mismatchedPixels=0,nativePixelCoverage=2073600,
        blankPaddingPixels=0,overlapPixels=0,sourceHashesUnchanged=before=={p:sha(p) for p in before},
        seam=seam_metrics(selected),defaultSeam=seam_metrics(default),
        fileSizesBytes={p:(ROOT/p).stat().st_size for p in [LEFT,RIGHT,OUTPUT,thumb_name,seam_name]},
        visualObservation=visual,previewPage=page,htmlImageSources=validated,
        imageSourcePathsVerified=True,browserRenderVerified=False,
        sourceColorMetadata={p:read(p+'.generation.json')['imageMetadataKeys'] for p in [LEFT,RIGHT]},
        colorEncodingStatus='unconfirmed_no_embedded_profile_evidence',unityValidation='not_started',
        single1920NativeImage=False,singleSourceNativeMinimumResolved=False,
        userReviewConfirmed=False,wholeGameComplete=False,visualApprovalGranted=False,
        status='candidate_pending_user_review',warnings=WARNINGS,recordedAt=timestamp)
    write(QA,qa)
    write(RECORD,dict(schema='lingfu-duiyi.scene03-native-tile-export.v1',assetId='scene-03',
        file=OUTPUT,sha256=sha(OUTPUT),processingRecord=OUTPUT+'.processing.json',
        processingRecordSha256=sha(OUTPUT+'.processing.json'),layout=LAYOUT,layoutSha256=sha(LAYOUT),
        qaRecord=QA,qaRecordSha256=sha(QA),previewPage=page,previewPageSha256=sha(page),
        referenceList=REFS,referenceListSha256=sha(REFS),registrationSearch=search_path,
        registrationSearchSha256=sha(search_path),derivedFrom=inputs,
        technicalPreviews=[dict(path=p,sha256=sha(p),processingRecord=p+'.processing.json') for p in [thumb_name,seam_name,defaults,registered]],
        status='candidate_pending_user_review',userReviewConfirmed=False,wholeGameComplete=False,
        formalBackgroundReplaced=False,inventoryModified=False,contractModified=False,
        single1920NativeImage=False,singleSourceNativeMinimumResolved=False,
        colorEncodingStatus='unconfirmed',unityValidation='not_started',newAiCalls=0,
        visualObservationPerformed=confirmed,recordedAt=timestamp))
    NEW_FILES.add(SCRIPT)
    read_only=[LEFT,RIGHT,LEFT+'.generation.json',RIGHT+'.generation.json',
        'scripts/scene03_native_tiles.py','scripts/build_board01_native_tile_export.py',
        'references/art/continuation-20261127/world-map-style.png']
    for side in ['left','right']:
        read_only.extend([BASE+f'/{side}-v1-invocation.json',BASE+f'/{side}-v1-tool-receipt.json',
            f'prompts/continuation-20261127/scene03-native-tiles/{side}-v1.txt'])
    entries=[dict(path=p,sha256=sha(p),bytes=(ROOT/p).stat().st_size,
        ownership='scene03_native_export_review',writeDisposition='new_owned_export_file') for p in sorted(NEW_FILES)]
    entries += [dict(path=p,sha256=sha(p),bytes=(ROOT/p).stat().st_size,
        ownership='existing_parent_owned_input_or_consulted_script',writeDisposition='read_only_unchanged') for p in sorted(read_only)]
    write(OWNED,dict(schema='lingfu-duiyi.scene03-export-owned-files.v1',scope='Scene03 native tile candidate export only',
        projectDirectory=str(ROOT),files=entries,allListedSha256Verified=True,
        manifestSelfHashPolicy='This manifest excludes its own recursive SHA. Its SHA is reported externally at handoff.',
        manifestPath=OWNED,excludedSharedFiles=['inventory','action contracts','queues','top-level docs','formal background'],
        gitOperationsPerformed=False,sourceHashesUnchanged=before=={p:sha(p) for p in before},
        status='candidate_pending_user_review',userReviewConfirmed=False,wholeGameComplete=False,recordedAt=timestamp))
    for entry in entries:
        assert sha(entry['path'])==entry['sha256']
    assert before=={p:sha(p) for p in before}
    print(json.dumps(dict(file=OUTPUT,sha256=sha(OUTPUT),rightCrop=CHOSEN_CROP,
        seam=seam_metrics(selected),newFiles=len(NEW_FILES),manifest=OWNED,manifestSha256=sha(OWNED),
        visualObservationPerformed=confirmed,status='candidate_pending_user_review'),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
