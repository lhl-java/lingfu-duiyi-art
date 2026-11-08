from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json, hashlib
ROOT=Path(__file__).resolve().parents[1]
src=ROOT/'animations/hero-01/front3q/attack/source'
paths=[src/f'frame-{i:02}-v{2 if i==4 else 1}.png' for i in range(1,7)]
out=Image.new('RGB',(1536,1084),'#eee6d6')
d=ImageDraw.Draw(out)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',22)
data=[]
labels=['准备','蓄力','挥剑','命中','收势','回位']
for n,p in enumerate(paths):
    im=Image.open(p).convert('RGBA')
    a=im.getchannel('A').point(lambda v:255 if v>32 else 0)
    left=a.crop((250,1000,600,1254)).getbbox()
    right=a.crop((750,1000,1150,1254)).getbbox()
    data.append({'frame':n,'file':p.relative_to(ROOT).as_posix(),'canvas':list(im.size),
                 'leftSoleY':left[3]+999 if left else None,
                 'rightSoleY':right[3]+999 if right else None,
                 'visibleBBox':list(a.getbbox()),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    im.thumbnail((502,502))
    x=(n%3)*512+5; y=(n//3)*542+35
    out.paste(im,(x,y),im)
    d.text((x,y-30),str(n+1)+' '+labels[n],font=font,fill='#294d43')
target=ROOT/'qa/hero01-attack-source-contact.jpg'
out.save(target,quality=95)
(ROOT/'qa/hero01-attack-source-measurements.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
Path(str(target)+'.processing.json').write_text(json.dumps({'operation':'source_contact_sheet_downsample',
    'derivedFrom':data,'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'formalAsset':False},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(data,ensure_ascii=False))
