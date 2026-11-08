"""Alpha cleanup and transparent padding only; preserve native painted pixels."""
import hashlib, json, sys
from pathlib import Path
from datetime import datetime
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
kind=sys.argv[1] if len(sys.argv)>1 else 'minion'
if kind not in ('minion','spell','relic'): raise ValueError('Unknown frame kind')
source=ROOT/f'art/cards/card-frame-{kind}-v1.png'
out=ROOT/f'delivery/cards/components/frame-{kind}.png'
out.parent.mkdir(parents=True,exist_ok=True)
im=Image.open(source).convert('RGBA')
original_alpha=im.getchannel('A')
im.putalpha(original_alpha.point(lambda value:0 if value<=8 else value))
canvas=Image.new('RGBA',(1200,1600))
offset=((canvas.width-im.width)//2,(canvas.height-im.height)//2)
if min(offset)<0: raise ValueError('Source exceeds fixed delivery canvas; do not silently resize')
canvas.paste(im,offset)
canvas.save(out)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
record={'file':out.relative_to(ROOT).as_posix(),'sha256':sha(out),
        'operation':'alpha_le_8_to_zero_then_add_transparent_canvas_padding',
        'derivedFrom':[{'path':source.relative_to(ROOT).as_posix(),'sha256':sha(source),'generationRecord':str(source.relative_to(ROOT))+'.generation.json'}],
        'sourcePixelSize':list(im.size),'exportSize':list(canvas.size),'sourceOffsetTopLeft':list(offset),
        'nativeDetailResampled':False,'recordedAt':datetime.now().astimezone().isoformat(),
        'alphaExtrema':list(canvas.getchannel('A').getextrema()),'portraitHoleAlphaAtCenter':canvas.getchannel('A').getpixel((600,560)),
        'unity':{'type':'Single','pivot':[.5,.5],'ppuSuggested':100,'filter':'Bilinear','wrap':'Clamp','mipmap':False,'nineSlice':False,'validated':False},
        'acceptance':'needs_visual_review'}
Path(str(out)+'.processing.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
for bg_name,bg in [('light','#f1e8d6'),('dark','#123c36')]:
    preview=Image.new('RGBA',canvas.size,bg)
    preview.alpha_composite(canvas)
    preview.thumbnail((600,800))
    dest=ROOT/f'qa/card-frame-{kind}-{bg_name}.png'
    preview.convert('RGB').save(dest)
    Path(str(dest)+'.processing.json').write_text(json.dumps({'operation':'background_composition_and_downscale',
        'derivedFrom':[{'path':str(out.relative_to(ROOT)),'sha256':sha(out)}],'sha256':sha(dest),'formalAsset':False},indent=2),encoding='utf-8')
print(json.dumps(record,ensure_ascii=False))
