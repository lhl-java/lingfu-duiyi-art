"""Build a file-based review of the three existing layers; no artwork generation."""
import hashlib
import json
from html import escape
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT/'previews/continuation-20261127/board01-registered'
DEST.mkdir(parents=True,exist_ok=True)
review=json.loads((ROOT/'records/continuation-20261127/review-board01-layers-items.json').read_text(encoding='utf-8-sig'))
order=['board-01-table::default','board-01-props::default','board-01-foreground::default']
entries={entry['id']:entry for entry in review['boards']}
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
layers=[]
for key in order:
    entry=entries[key]
    assert sha(ROOT/entry['file'])==entry['sha256']
    with Image.open(ROOT/entry['file']) as opened:
        assert opened.size==(1920,1080) and opened.mode=='RGBA'
        layers.append(opened.copy())
for name,color in [('light',(240,231,211,255)),('dark',(15,38,33,255))]:
    image=Image.new('RGBA',(1920,1080),color)
    for layer in layers:image.alpha_composite(layer)
    image.convert('RGB').resize((960,540),Image.Resampling.LANCZOS).save(DEST/f'layers-{name}-960.png')
    (DEST/f'layers-{name}-960.png.processing.json').write_text(json.dumps(dict(
        file=(DEST/f'layers-{name}-960.png').relative_to(ROOT).as_posix(),
        sha256=sha(DEST/f'layers-{name}-960.png'),operation='technical_alpha_composite_review_downscale_no_new_art',
        canvas=[960,540],designCanvas=[1920,1080],scale=[.5,.5],
        derivedFrom=[dict(path=entries[key]['file'],sha256=entries[key]['sha256']) for key in order]),
        ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
imgs=''.join(f'<img id="layer{i}" class="layer" src="../../../{escape(entries[key]["file"])}" alt="{escape(key)}">' for i,key in enumerate(order))
links=''.join(f'<li>{escape(key)}：<a href="../../../{escape(entries[key]["file"])}">1920透明导出</a> · <a href="../../../{escape(entries[key]["qaRecord"])}">QA</a></li>' for key in order)
html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>棋盘01·登记修正候选</title><style>body{max-width:1200px;margin:auto;padding:24px;background:#eee6d4;color:#163e35;font:16px/1.7 system-ui}.stage{position:relative;width:100%;aspect-ratio:16/9;background:#ede3ce;border:1px solid #c1a76a}.layer{position:absolute;inset:0;width:100%;height:100%}.pair{display:flex;gap:12px;flex-wrap:wrap}.pair img{width:48%;height:auto}label{padding:8px}a{color:#17634e}</style><h1>棋盘01 · 静态分层候选</h1><p>前景沿用原生绘画，1:1导出时仅将登记位置右移3像素。设计净空矩形[325,248,1595,887]未移动，内部非零Alpha像素由9降至0。没有重画、缩放或擦除原图内容；Alpha≤8清理与上一导出相同。</p><p>三层原生画布仍未达到当前记录的1920×1080最低值；背景、边缘色晕、摆件体量/遮挡、客户端位置与视觉审核仍未完成。此页没有整棋盘PASS。</p><p>显示层：<label><input type="checkbox" checked data-layer="0">桌面</label><label><input type="checkbox" checked data-layer="1">摆件</label><label><input type="checkbox" checked data-layer="2">前景</label><button id="background">切换明暗底</button></p><div class="stage">'''+imgs+'''</div><div class="pair"><img src="layers-light-960.png" alt="明底叠层"><img src="layers-dark-960.png" alt="暗底叠层"></div><ul>'''+links+'''</ul><p><a href="../../../records/continuation-20261127/board01-registered-foreground-reference-list.md">本次前景登记导出的实际来源及原绘画输入</a> · <a href="../../../records/continuation-20261127/board01-layers-reference-list-resume.md">逐张AI绘画/编辑实际参考图绝对路径和用途</a></p><script>document.querySelectorAll('[data-layer]').forEach(box=>box.onchange=()=>document.querySelector('#layer'+box.dataset.layer).style.display=box.checked?'block':'none');let dark=false;document.querySelector('#background').onclick=()=>{dark=!dark;document.querySelector('.stage').style.background=dark?'#0f2621':'#ede3ce'}</script></html>'''
(DEST/'index.html').write_text(html,encoding='utf-8')
print(dict(page=(DEST/'index.html').relative_to(ROOT).as_posix(),layerCount=3,foregroundClearancePixels=0,
    nativeMinimumResolved=False,allGameArtComplete=False))
