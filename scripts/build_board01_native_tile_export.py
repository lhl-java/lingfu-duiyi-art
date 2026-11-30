"""Export two existing native background crops and a reversible board preview.

This performs asset layout only: no generation, repainting, resizing or seam blend.
It does not replace a formal background or grant art/native-source acceptance.
"""
import hashlib
import json
from datetime import datetime, timezone
from html import escape
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
LAYOUT = 'records/continuation-20261127/board01-native-tiles/layout-v1.json'
OUTPUT = 'delivery/boards/board-01/candidates/background-native-tiles-v1.png'
RECORD = 'records/continuation-20261127/board01-native-tiles/export-v1.json'
QA = 'qa/continuation-20261127/board01-native-tiles/export-v1.json'
REFS = 'records/continuation-20261127/board01-native-tiles/export-reference-list-v1.md'
PREVIEW = 'previews/continuation-20261127/board01-native-tiles/assembled-v1'


def read(name):
    return json.loads((ROOT/name).read_text(encoding='utf-8-sig'))


def sha(name):
    return hashlib.sha256((ROOT/name).read_bytes()).hexdigest()


def write(name, value):
    path = ROOT/name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def main():
    assert not (ROOT/OUTPUT).exists(), 'Preserve existing candidate exports'
    layout = read(LAYOUT)
    assert layout['canvas'] == [1920, 1080] and len(layout['items']) == 2
    output = Image.new('RGB', (1920, 1080))
    coverage = Image.new('L', output.size)
    derived = []
    ref_lines = ['# 棋盘01原生分块背景候选：逐图实际参考', '',
        f'合成候选：`{ROOT/OUTPUT}`。这是两次真实AI绘画的原生裁切拼接；本次仅导出布局，没有新AI调用。',
        '没有放大、补画、混合接缝或填充空白；不是单张AI原生1920×1080。静态视觉、接缝与分块交付方式待审核。', '']
    for item in layout['items']:
        name = item['source']
        assert sha(name) == item['sha256']
        generation = read(item['generationRecord'])
        assert generation['sha256'] == item['sha256']
        assert item['scale'] == [1, 1]
        with Image.open(ROOT/name) as opened:
            opened.load()
            assert list(opened.size) == item['actualNativeSize'] and opened.mode == 'RGB'
            crop = opened.crop(tuple(item['cropHalfOpen']))
        x0, y0, x1, y1 = item['outputRegion']
        assert crop.size == (x1-x0, y1-y0)
        assert coverage.crop((x0,y0,x1,y1)).getbbox() is None, 'Tiles overlap'
        output.paste(crop, (x0, y0))
        coverage.paste(255, (x0,y0,x1,y1))
        assert output.crop((x0,y0,x1,y1)).tobytes() == crop.tobytes()
        derived.append(dict(path=name,sha256=sha(name),generationRecord=item['generationRecord'],
            generationRecordSha256=sha(item['generationRecord']),actualNativeCanvas=item['actualNativeSize'],
            cropHalfOpen=item['cropHalfOpen'],outputRegion=item['outputRegion'],scale=[1,1]))
        ref_lines += [f'## 原生{item["side"]}绘画：`{ROOT/name}`', '',
            f'- 导出像素来源：原图裁切 `{item["cropHalfOpen"]}`，1:1放入 `{item["outputRegion"]}`。',
            '- 这次AI生成实际查看并输入的参考图：']
        for reference in generation['references']:
            ref_lines.append(f'  - `{reference["absolutePath"]}` — {reference["role"]}')
            if reference.get('originalAbsolutePath'):
                ref_lines.append(f'    原始文件：`{reference["originalAbsolutePath"]}`；项目输入为字节一致的副本。')
        ref_lines += ['', '没有使用参考拼图。', '']
    assert coverage.getextrema() == (255,255)
    (ROOT/OUTPUT).parent.mkdir(parents=True, exist_ok=True)
    output.save(ROOT/OUTPUT)
    with Image.open(ROOT/OUTPUT) as reopened:
        assert reopened.mode == 'RGB' and reopened.tobytes() == output.tobytes()
    recorded = datetime.now(timezone.utc).isoformat()
    warnings = ['Two independently generated tiles; single-source1920 native generation requirement is not claimed met.',
        'Center seam, repeated outer architecture, stone/cloud continuity and style require human review.',
        'Transparent table/props/foreground native-source minimum and actual client slot validation remain unresolved.']
    processing = dict(file=OUTPUT,sha256=sha(OUTPUT),canvas=[1920,1080],mode='RGB',
        operation='native_pixel_crop_and_tile_layout_no_resampling_no_blending',scale=[1,1],upscaled=False,
        derivedFrom=derived,layout=LAYOUT,layoutSha256=sha(LAYOUT),nativePixelCoverage=2073600,
        blankPaddingPixels=0,overlapPixels=0,single1920NativeImage=False,
        originalSourceCanvases=[[1254,1254],[1254,1254]],newAiCalls=0,
        sourceArtPixelsRedrawn=False,sourceArtPixelsRescaled=False,
        userReviewConfirmed=False,status='candidate_pending_user_review',warnings=warnings,recordedAt=recorded)
    write(OUTPUT+'.processing.json',processing)
    # Fixed center measurement is descriptive, never visual acceptance.
    left = output.crop((959,0,960,1080))
    right = output.crop((960,0,961,1080))
    difference = ImageChops.difference(left,right)
    differences = list(difference.get_flattened_data() if hasattr(difference,'get_flattened_data') else difference.getdata())
    seam_mean = sum(sum(pixel) for pixel in differences)/(1080*3)
    seam_max = max(sum(pixel)/3 for pixel in differences)
    review = read('records/continuation-20261127/review-board01-layers-items.json')
    layers = {row['id']:row for row in review['boards']}
    table = layers['board-01-table::default']
    props = layers['board-01-props::default']
    foreground = layers['board-01-foreground::default']
    images = {}
    for entry in (table,props,foreground):
        assert sha(entry['file']) == entry['sha256']
        with Image.open(ROOT/entry['file']) as opened:
            assert opened.mode == 'RGBA' and opened.size == output.size
            images[entry['id']] = opened.copy()
    stage_dir = ROOT/PREVIEW
    stage_dir.mkdir(parents=True,exist_ok=True)
    composites=[]
    orders = [('original-order',[table,props,foreground]),('props-front',[table,foreground,props])]
    for label, order in orders:
        stage = output.convert('RGBA')
        for entry in order:
            stage.alpha_composite(images[entry['id']])
        name = f'{PREVIEW}/stack-{label}-960.png'
        stage.convert('RGB').resize((960,540),Image.Resampling.LANCZOS).save(ROOT/name)
        inputs = [dict(path=OUTPUT,sha256=sha(OUTPUT))]+[dict(path=e['file'],sha256=e['sha256']) for e in order]
        write(name+'.processing.json',dict(file=name,sha256=sha(name),canvas=[960,540],
            designCanvas=[1920,1080],operation='technical_alpha_composite_review_downscale_no_new_art',
            scale=[.5,.5],derivedFrom=inputs,status='technical_preview_only'))
        composites.append(dict(label=label,file=name,sha256=sha(name),drawOrder=[OUTPUT]+[e['file'] for e in order]))
        ref_lines += [f'## 技术叠层预览：`{ROOT/name}`', '',
            '按下列顺序叠层；仅预览缩小至960宽，正式背景像素没有缩放。']
        ref_lines += [f'- `{ROOT/entry["path"]}` — 直接像素输入（按叠放顺序）。' for entry in inputs]
        ref_lines += ['', '各透明层原绘画实际AI参考详见 `E:\\work\\lingfu-duiyi-art\\records\\continuation-20261127\\board01-layers-reference-list-resume.md`；前景登记导出详见同目录 `board01-registered-foreground-reference-list.md`。', '']
    qa = dict(file=OUTPUT,sha256=sha(OUTPUT),processingRecord=OUTPUT+'.processing.json',
        nativePixelMappingVerified=True,outputOpaque=True,outputCanvas=[1920,1080],
        single1920NativeImage=False,singleSourceNativeMinimumResolved=False,
        seamMeanAbsoluteRgbDelta=seam_mean,seamMaxRowMeanAbsoluteRgbDelta=seam_max,
        composites=composites,userReviewConfirmed=False,visualApprovalGranted=False,wholeBoardComplete=False,
        nativeTransparentLayerMinimumResolved=False,clientSlotValidation='not_started',
        warnings=warnings,recordedAt=recorded)
    write(QA,qa)
    (ROOT/REFS).write_text('\n'.join(ref_lines)+'\n',encoding='utf-8')
    relative_background='../../../../'+OUTPUT
    layer_tags=''.join(f'<img class="layer" id="{key}" src="../../../../{escape(entry["file"])}" alt="{key}">'
        for key,entry in [('table',table),('props',props),('foreground',foreground)])
    html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>棋盘01·原生分块背景候选</title><style>body{max-width:1440px;margin:auto;padding:24px;background:#eee6d4;color:#163e35;font:16px/1.7 system-ui}.stage{position:relative;width:100%;aspect-ratio:16/9;background:#ede3ce}.layer{position:absolute;inset:0;width:100%;height:100%}.pair{display:flex;gap:12px;flex-wrap:wrap}.pair img{width:48%;height:auto}label{padding:8px}a{color:#17634e}#table{z-index:1}#props{z-index:2}#foreground{z-index:3}.front #props{z-index:4}</style><h1>棋盘01 · 原生分块背景候选</h1><p>背景由左右两张真实AI绘画各裁取960×1080原生像素，以1:1拼成1920×1080；没有放大、补画或混合接缝。这是分块交付候选，不是单张AI原生1920生成，尚未替换正式背景或通过整棋盘验收。</p><p>请检查中央接缝、外侧建筑重复感、石地与云气连续性、层次及摆件遮挡。透明三层的原生尺寸约束、实际客户端槽位和视觉审核仍待完成。</p><p>显示：<label><input checked type="checkbox" data-layer="table">桌面</label><label><input checked type="checkbox" data-layer="props">摆件</label><label><input checked type="checkbox" data-layer="foreground">前景</label><label><input type="checkbox" id="order">摆件移到前景上方（候选层序）</label></p><div class="stage"><img class="layer" src="'''+relative_background+'''" alt="原生分块背景">'''+layer_tags+'''</div><p>下方左图为原层序，右图为摆件在前候选层序；均为960宽技术预览。</p><div class="pair"><img src="stack-original-order-960.png" alt="原层序"><img src="stack-props-front-960.png" alt="摆件在前候选层序"></div><p><a href="../../../../'''+OUTPUT+'''">1920背景候选</a> · <a href="../../../../'''+QA+'''">像素映射与接缝测量</a> · <a href="../../../../'''+REFS+'''">参考图：逐张实际绝对路径及用途</a></p><script>document.querySelectorAll('[data-layer]').forEach(box=>box.onchange=()=>document.getElementById(box.dataset.layer).style.display=box.checked?'block':'none');document.getElementById('order').onchange=e=>document.querySelector('.stage').classList.toggle('front',e.target.checked)</script></html>'''
    page=f'{PREVIEW}/index.html'
    (ROOT/page).write_text(html,encoding='utf-8')
    write(RECORD,dict(file=OUTPUT,sha256=sha(OUTPUT),processingRecord=OUTPUT+'.processing.json',qaRecord=QA,
        previewPage=page,previewPageSha256=sha(page),referenceList=REFS,referenceListSha256=sha(REFS),
        composites=composites,status='candidate_pending_user_review',userReviewConfirmed=False,
        formalBackgroundReplaced=False,inventoryModified=False,contractModified=False,
        single1920NativeImage=False,wholeBoardComplete=False,recordedAt=recorded))
    print(json.dumps(dict(file=OUTPUT,sha256=sha(OUTPUT),page=page,nativePixelCoverage=2073600,
        single1920NativeImage=False,newAcceptances=0,seamMean=seam_mean),ensure_ascii=False))


if __name__ == '__main__':
    main()
