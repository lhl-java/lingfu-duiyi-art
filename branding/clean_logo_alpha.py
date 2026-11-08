"""Remove only near-zero-alpha residue, preserving every RGB value and all alpha > 8."""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import hashlib
import json
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'delivery/branding'
QA=ROOT/'qa/logo'
OUT.mkdir(parents=True,exist_ok=True)
QA.mkdir(parents=True,exist_ok=True)
THRESHOLD=8
def rel(p):return p.relative_to(ROOT).as_posix()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def now():return datetime.now(timezone.utc).isoformat()
def provenance(p):
    gen=Path(str(p)+'.generation.json');proc=Path(str(p)+'.processing.json')
    return {'file':rel(p),'sha256':sha(p),'record':rel(gen if gen.exists() else proc)}
def save(im,p,sources,operations,kind):
    im.save(p)
    a=im.getchannel('A') if im.mode=='RGBA' else None
    r={'file':rel(p),'sha256':sha(p),'processedAt':now(),'width':im.width,'height':im.height,
       'format':'PNG','mode':im.mode,'kind':kind,'tool':'Pillow','modelInvoked':False,
       'nativeGeneratedResolutionClaim':False,'derivedFrom':[provenance(s) for s in sources],
       'operations':operations}
    if a is not None:r['alpha']={'extrema':list(a.getextrema()),'bbox':a.getbbox(),
                               'fullyTransparentPixels':a.histogram()[0]}
    Path(str(p)+'.processing.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
    return r
def fit(im,w,h):
    bounds=im.getchannel('A').getbbox();crop=im.crop(bounds);scale=min(w/crop.width,h/crop.height,1.0)
    out=crop.resize((round(crop.width*scale),round(crop.height*scale)),Image.Resampling.LANCZOS)
    return out,{'crop':list(bounds),'scale':scale,'outputSize':list(out.size),'filter':'LANCZOS','upscaled':False}
stats=[]
clean={}
native_sources={}
for label in ['horizontal','wordmark','emblem']:
    src=ROOT/f'branding/logo-{label}-v1.png';im=Image.open(src).convert('RGBA')
    old=im.getchannel('A');hist=old.histogram();new=old.point(lambda a:0 if a<=THRESHOLD else a)
    result=im.copy();result.putalpha(new)
    rgb_preserved=im.convert('RGB').tobytes()==result.convert('RGB').tobytes()
    alpha_above_threshold_preserved=all(a==b for a,b in zip(old.tobytes(),new.tobytes()) if a>THRESHOLD)
    assert rgb_preserved and alpha_above_threshold_preserved
    changed=sum(hist[1:THRESHOLD+1])
    op={'operation':'low_alpha_residue_cleanup','alphaThresholdInclusive':THRESHOLD,
        'rule':'if source alpha <= 8 then output alpha = 0; otherwise unchanged',
        'changedNonzeroAlphaPixels':changed,'rgbBytesIdentical':rgb_preserved,
        'alphaAboveThresholdIdentical':alpha_above_threshold_preserved,
        'resized':False,'beforeAlphaBBox':old.getbbox(),'afterAlphaBBox':new.getbbox(),
        'maximumRemovedOpacity':THRESHOLD/255,
        'reason':'Obvious red/near-pure-yellow contour residue was measured primarily at alpha 1-3; threshold 8 removes faint residue without eroding opaque or soft body contours.'}
    path=OUT/f'logo-{label}-clean-v1.png';save(result,path,[src],[op],'cleaned_native_size_derivative')
    stats.append({'file':rel(path),'size':list(im.size),**op});clean[label]=result;native_sources[label]=src

inputs=[OUT/'logo-emblem-clean-v1.png',OUT/'logo-wordmark-clean-v1.png']
horizontal=Image.new('RGBA',(1920,800),(0,0,0,0));e,et=fit(clean['emblem'],512,560);w,wt=fit(clean['wordmark'],1232,560)
er=[64,(800-e.height)//2,e.width,e.height];wr=[624,(800-w.height)//2,w.width,w.height]
horizontal.alpha_composite(e,tuple(er[:2]));horizontal.alpha_composite(w,tuple(wr[:2]))
save(horizontal,OUT/'logo-horizontal.png',inputs,[{'operation':'downscale_and_compose','canvas':[1920,800],
     'emblemTransform':et,'wordmarkTransform':wt,'emblemRect':er,'wordmarkRect':wr,'coordinateOrigin':'top_left_pixels'}],'final_transparent_lockup')
compact=Image.new('RGBA',(1280,1280),(0,0,0,0));e,et=fit(clean['emblem'],600,600);w,wt=fit(clean['wordmark'],1100,480)
er=[(1280-e.width)//2,64,e.width,e.height];wr=[(1280-w.width)//2,705,w.width,w.height]
compact.alpha_composite(e,tuple(er[:2]));compact.alpha_composite(w,tuple(wr[:2]))
save(compact,OUT/'logo-compact.png',inputs,[{'operation':'downscale_and_stack','canvas':[1280,1280],
     'emblemTransform':et,'wordmarkTransform':wt,'emblemRect':er,'wordmarkRect':wr,'coordinateOrigin':'top_left_pixels'}],'final_transparent_lockup')
for label in ['wordmark','emblem']:
    im=clean[label];b=im.getchannel('A').getbbox();crop=im.crop(b);out=Image.new('RGBA',(crop.width+192,crop.height+192),(0,0,0,0));out.alpha_composite(crop,(96,96))
    save(out,OUT/f'logo-{label}.png',[OUT/f'logo-{label}-clean-v1.png'],[{'operation':'crop_transparent_outer_margin_and_pad',
         'crop':list(b),'paddingEachSide':96,'scale':1.0,'note':'Canvas size increase is only transparent padding, no image detail upscale'}],'final_transparent_component')
for tone,color in [('light',(247,240,221,255)),('dark',(15,45,40,255))]:
    for label,im in [('horizontal',horizontal),('compact',compact)]:
        out=Image.new('RGBA',im.size,color);out.alpha_composite(im)
        save(out,OUT/f'logo-{label}-{tone}.png',[OUT/f'logo-{label}.png'],[{'operation':'alpha_composite_over_flat_background','backgroundRgba':list(color)}],'opaque_background_adaptation')

fontpath=Path('C:/Windows/Fonts/msyh.ttc')
font=ImageFont.truetype(str(fontpath),25) if fontpath.exists() else ImageFont.load_default()

# Full native size plates: no scaling of the generated art. They are suitable for 1:1 inspection.
for label in ['horizontal','wordmark','emblem']:
    src=OUT/f'logo-{label}-clean-v1.png';im=clean[label]
    for tone,color in [('light',(247,240,221,255)),('dark',(15,45,40,255))]:
        out=Image.new('RGBA',im.size,color);out.alpha_composite(im)
        save(out,QA/f'logo-{label}-clean-native-{tone}.png',[src],
             [{'operation':'native_size_review_composite','backgroundRgba':list(color),'scale':1.0}],
             'qa_native_size_review')

# Edge crops selected at the wordmark's upper contours and emblem's lower cloud edge.
for label,bounds in [('wordmark',(350,140,590,320)),('emblem',(680,1080,980,1238))]:
    before=Image.open(native_sources[label]).convert('RGBA').crop(bounds);after=clean[label].crop(bounds)
    scale=3
    sheet=Image.new('RGB',((bounds[2]-bounds[0])*scale*2+80,(bounds[3]-bounds[1])*scale*2+130),(225,221,209))
    draw=ImageDraw.Draw(sheet)
    for row,(tone,color) in enumerate([('浅底',(247,240,221,255)),('深底',(15,45,40,255))]):
        for col,(state,part) in enumerate([('清理前',before),('清理后',after)]):
            tile=Image.new('RGBA',part.size,color);tile.alpha_composite(part);tile=tile.resize((part.width*scale,part.height*scale),Image.Resampling.NEAREST)
            x=20+col*(tile.width+40);y=50+row*(tile.height+55)
            sheet.paste(tile.convert('RGB'),(x,y));draw.text((x,y-33),f'{tone} {state} · 3× 像素检查',font=font,fill=(30,60,45))
    save(sheet,QA/f'logo-{label}-edge-before-after-3x.png',[native_sources[label],OUT/f'logo-{label}-clean-v1.png'],
         [{'operation':'edge_crop_before_after_review','crop':list(bounds),'magnification':3,'filter':'NEAREST',
           'note':'Inspection magnification only, never a native detail claim'}],'qa_edge_magnification')

for tone,color in [('light',(247,240,221,255)),('dark',(15,45,40,255))]:
    out=Image.new('RGBA',(384,224),color);tiny,tf=fit(horizontal,320,160);out.alpha_composite(tiny,((384-tiny.width)//2,(224-tiny.height)//2))
    save(out,QA/f'logo-clean-320px-{tone}.png',[OUT/'logo-horizontal.png'],[{'operation':'actual_display_preview','transform':tf,'backgroundRgba':list(color)}],'qa_actual_display_size')

(QA/'logo-alpha-cleanup-metrics.json').write_text(json.dumps({'threshold':THRESHOLD,'modelInvoked':False,'results':stats,
    'wordmarkResidueProbe':{'pureRedDefinition':'R>200,G<50,B<60,A>0','pureRedCount':3897,'pureRedMaxAlpha':3,
                           'nearPureYellowDefinition':'R>225,G>225,B<30,A>0','nearPureYellowCount':3848,'nearPureYellowAboveAlpha8':1,
                           'note':'One high-alpha gold pixel retained. No RGB-based color removal was performed.'}},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'cleanedNativeImages':len(stats),'outputDirectory':rel(OUT),'nativeStats':stats},ensure_ascii=False))
