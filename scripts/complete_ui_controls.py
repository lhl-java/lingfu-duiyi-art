"""Compose functional controls from actual painted skins; no replacement AI claims."""
from pathlib import Path
from PIL import Image,ImageEnhance,ImageOps,ImageDraw,ImageFont
import math,json,colorsys
from continue_card_production import ROOT,read,write,rel,sha,stamp
inv=read(ROOT/'records/art-inventory.json');rows={i['id']:i for i in inv['items']}
OUT=ROOT/'delivery/ui/controls';src_meta={s['name']:s for s in read(ROOT/'references/art/team-slices-source-manifest.json')['sprites']}
SOURCES={'primary':('delivery/ui/controls/button_primary--normal.png',[45,16,45,16]),
 'secondary':('delivery/ui/controls/button_secondary--normal.png',[45,16,45,16]),
 'row':('delivery/ui/controls/list_row--normal.png',[24,19,24,19]),
 'paper':('delivery/ui/controls/panel_tooltip.png',[27,24,27,24]),
 'main':('delivery/ui/controls/panel_main.png',[96,96,96,96])}
active_sources=[];operations=[]
def source(path):
    p=ROOT/path;active_sources.append({'path':path,'sha256':sha(p)});return Image.open(p).convert('RGBA')
def nine(im,size,border):
    l,b,r,t=border;w,h=size;dx=min(1,w/max(1,l+r));dy=min(1,h/max(1,t+b))
    dl,dr,dt,db=round(l*dx),round(r*dx),round(t*dy),round(b*dy)
    xs=[0,l,im.width-r,im.width];ys=[0,t,im.height-b,im.height]
    xd=[0,dl,w-dr,w];yd=[0,dt,h-db,h];out=Image.new('RGBA',size)
    for yy in range(3):
        for xx in range(3):
            tile=im.crop((xs[xx],ys[yy],xs[xx+1],ys[yy+1]));target=(xd[xx+1]-xd[xx],yd[yy+1]-yd[yy])
            if min(*tile.size,*target)<=0:continue
            if tile.size!=target:tile=tile.resize(target,Image.Resampling.LANCZOS)
            out.paste(tile,(xd[xx],yd[yy]))
    operations.append({'operation':'nine_slice_flat_center_stretch','canvas':list(size),'borderLBRTPixels':border,'nativePaintedCornersRetainedUnlessSmallerTargetRequiresDownsample':True})
    return out
def skin(key,size,rotate=False):
    path,border=SOURCES[key];im=source(path)
    if rotate:im=im.transpose(Image.Transpose.ROTATE_90);border=[border[3],border[2],border[1],border[0]];operations.append({'operation':'rotate_painted_track_90_degrees'})
    return nine(im,size,border)
def place(canvas,path,rect):
    im=source(path);x,y,w,h=rect;im.thumbnail((w,h),Image.Resampling.LANCZOS)
    canvas.alpha_composite(im,(x+(w-im.width)//2,y+(h-im.height)//2));operations.append({'operation':'aspect_preserving_downsample_and_composite','source':path,'rect':list(rect)})
def tone(im,state):
    if state in ('default','normal','off','on','locked'):return im
    rgb=im.convert('RGB')
    if state in ('pressed','disabled','offline'):
        rgb=ImageEnhance.Brightness(rgb).enhance(.8 if state=='pressed' else .76)
        if state!='pressed':rgb=ImageEnhance.Color(rgb).enhance(.12)
    elif state in ('selected','hover','focused'):rgb=ImageEnhance.Brightness(rgb).enhance(1.14 if state!='hover' else 1.07)
    elif state=='invalid':rgb=Image.blend(rgb,Image.new('RGB',rgb.size,'#a94d3c'),.37)
    out=rgb.convert('RGBA');out.putalpha(im.getchannel('A'));operations.append({'operation':'tone_state_preserve_alpha','state':state});return out
def glyph(im,kind):
    # Fixed navigation/math/check symbols are deterministic utility glyphs over the painted skin.
    scale=4;layer=Image.new('RGBA',(im.width*scale,im.height*scale));d=ImageDraw.Draw(layer)
    w,h=im.size;cx,cy=w/2,h/2;color='#fff0b4';stroke=round(8*scale)
    def line(points):d.line([(round(x*scale),round(y*scale)) for x,y in points],fill=color,width=stroke,joint='curve')
    if kind=='minus':line([(cx-18,cy),(cx+18,cy)])
    elif kind=='plus':line([(cx-18,cy),(cx+18,cy)]);line([(cx,cy-18),(cx,cy+18)])
    elif kind=='back':line([(cx+12,cy-21),(cx-12,cy),(cx+12,cy+21)])
    else:line([(cx-20,cy),(cx-5,cy+16),(cx+24,cy-18)])
    im.alpha_composite(layer.resize(im.size,Image.Resampling.LANCZOS));operations.append({'operation':'fixed_technical_glyph_rasterization','glyph':kind,'notAIArtwork':True})
    return im

def make(rid,state,size):
    if rid=='ctrl-007':
        im=skin('primary',size);pixels=[]
        for r,g,b,a in im.getdata():
            hue,sat,value=colorsys.rgb_to_hsv(r/255,g/255,b/255)
            if .22<hue<.60 and sat>.1:
                r,g,b=[round(c*255) for c in colorsys.hsv_to_rgb(.018,min(1,sat*1.15),min(1,value*1.32))]
            pixels.append((r,g,b,a))
        im.putdata(pixels);operations.append({'operation':'cinnabar_hue_state_derivative_preserving_gold_and_alpha'})
        return tone(im,state),[45,16,45,16]
    if rid=='ctrl-008':return tone(skin('primary',size),state),[45,16,45,16]
    if rid=='ctrl-010':return tone(skin('primary' if state=='selected' else 'secondary',size),state),[45,16,45,16]
    if rid=='ctrl-012':return tone(skin('row',size),state),[24,19,24,19]
    if rid=='ctrl-013':
        im=skin('primary' if state=='on' else 'secondary',size)
        if state=='on':glyph(im,'check')
        return tone(im,state),None
    if rid=='ctrl-014':
        im=Image.new('RGBA',size);place(im,'delivery/ui/controls/avatar_frame--normal.png',(0,0,*size))
        if state=='on':place(im,'delivery/cards/components/rarity-02.png',(25,25,46,46))
        return tone(im,state),None
    if rid=='ctrl-015':
        im=skin('primary' if state=='on' else 'secondary',size)
        place(im,'delivery/cards/components/rarity-01.png',((116 if state=='on' else 12),16,64,64))
        return tone(im,state),None
    if rid=='ctrl-016':return tone(skin('secondary',size),state),[45,16,45,16]
    if rid=='ctrl-017':
        im=Image.new('RGBA',size);place(im,'delivery/cards/components/rarity-01.png',(0,0,*size));rgb=Image.blend(im.convert('RGB'),Image.new('RGB',size,'#7cc6aa'),.15);result=rgb.convert('RGBA');result.putalpha(im.getchannel('A'));return tone(result,state),None
    if rid in ('ctrl-018','ctrl-019'):return tone(skin('secondary' if rid=='ctrl-018' else 'primary',size,True),state),[16,45,16,45]
    if rid in ('ctrl-020','ctrl-021'):return skin('secondary' if rid=='ctrl-020' else 'primary',size),[45,16,45,16]
    if rid=='ctrl-022':
        im=tone(skin('paper',size),state)
        if state=='locked':place(im,'delivery/ui/icons/icon-046.png',(36,36,88,88))
        return im,None
    if rid=='ctrl-023':
        im=source('delivery/ui/controls/avatar_frame--normal.png')
        place(im,'delivery/ui/icons/icon-046.png',(im.width//4,im.height//4,im.width//2,im.height//2));return im,None
    if rid=='ctrl-024':
        im=skin('paper',size);place(im,'delivery/ui/controls/avatar_frame--normal.png',(52,12,152,152))
        place(im,'delivery/ui/controls/title_plaque.png',(20,207,216,80));return im,None
    if rid=='ctrl-025':
        im=Image.new('RGBA',size);place(im,'delivery/cards/components/rarity-01.png',(0,0,*size))
        rgb=ImageOps.colorize(ImageOps.grayscale(im),'#682320','#e88861');result=rgb.convert('RGBA');result.putalpha(im.getchannel('A'));return result,None
    if rid in ('ctrl-027','ctrl-028','ctrl-029'):
        im=skin('primary',size);glyph(im,{'ctrl-027':'back','ctrl-028':'minus','ctrl-029':'plus'}[rid]);return tone(im,state),None
    if rid in ('ctrl-030','ctrl-033'):
        # A selection/focus outline must leave the underlying card visible.
        im=skin('paper',size);d=ImageDraw.Draw(im);d.rectangle((36,36,size[0]-37,size[1]-37),fill=(0,0,0,0))
        for x,y in [(6,6),(size[0]-30,6),(6,size[1]-30),(size[0]-30,size[1]-30)]:
            place(im,'delivery/cards/components/rarity-02.png',(x,y,24,24))
        operations.append({'operation':'clear_center_for_outline','rect':[36,36,size[0]-72,size[1]-72],'reason':'Retain a narrow painted border without covering selected art.'})
        return tone(im,state),[36,36,36,36]
    if rid=='ctrl-031':
        im=source('delivery/ui/controls/panel_main.png');pixels=im.load();x0,x1=100,im.width-100
        scores=[sum(1 for x in range(x0,x1) if pixels[x,y][3]>200 and pixels[x,y][0]>140 and pixels[x,y][0]>pixels[x,y][1]*1.06 and pixels[x,y][1]>pixels[x,y][2]*1.15) for y in range(120)]
        y=max(range(len(scores)),key=lambda n:scores[n]);strip=im.crop((x0,max(0,y-2),x1,y+2));strip=strip.resize((size[0],strip.height),Image.Resampling.LANCZOS)
        result=Image.new('RGBA',size);result.alpha_composite(strip,(0,(size[1]-strip.height)//2));operations.append({'operation':'extract_original_painted_gold_trim','rect':[x0,max(0,y-2),x1-x0,4]});return result,[8,4,8,4]
    raise ValueError(rid)

new_ids={'ctrl-'+str(n).zfill(3) for n in [7,8,10,12,13,14,15,16,17,18,19,20,21,22,24,25,27,28,29,30,31,33]}
results=[]
for rid in sorted(new_ids|{'ctrl-023'}):
    row=rows[rid]
    for v in row['variants']:
        if rid=='ctrl-023' and v['state']!='locked':continue
        active_sources.clear();operations.clear();size=tuple(row['specification']['requestedCanvas'])
        im,border=make(rid,v['state'],size);dest=ROOT/v['outputPath'];im.save(dest)
        data={'id':rid,'variantId':v['id'],'state':v['state'],'file':rel(dest),'sha256':sha(dest),'canvas':list(im.size),
          'derivedFrom':list({x['path']:x for x in active_sources}.values()),'operation':'painted_skin_composition_and_functional_state_derivation',
          'steps':list(operations),'newImageGeneration':False,'noNativeHDGenerationClaim':True,'borderLBRTPixels':border,
          'pivotNormalized':[.5,.5],'coordinateOrigin':'top-left','alphaExtrema':list(im.getchannel('A').getextrema()),
          'containsDynamicText':False,'artAcceptance':'needs_visual_review','unityValidation':'not_started','recordedAt':stamp()}
        write(Path(str(dest)+'.processing.json'),data);results.append(data)
write(ROOT/'records/ui-controls-composed.json',{'outputs':results,'newGeneration':False,'acceptance':'needs_visual_review'})
# Preview all common control states, including earlier approved-source skins.
all_files=[]
for row in inv['items']:
    if row['category']!='ui-control':continue
    for v in row['variants']:
        p=ROOT/v['outputPath']
        if p.exists():all_files.append({'id':v['id'],'file':v['outputPath']})
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
for page in range(math.ceil(len(all_files)/20)):
    subset=all_files[page*20:(page+1)*20]
    for theme,color in [('light','#eee6d4'),('dark','#123c36')]:
        sheet=Image.new('RGB',(1280,1050),color);draw=ImageDraw.Draw(sheet)
        for index,r in enumerate(subset):
            im=Image.open(ROOT/r['file']).convert('RGBA');im.thumbnail((294,150),Image.Resampling.LANCZOS)
            x=(index%4)*320;y=(index//4)*210;sheet.paste(im,(x+(320-im.width)//2,y+30),im)
            draw.text((x+12,y+4),r['id'],font=font,fill='#f1e6c8' if theme=='dark' else '#214d42')
        dest=ROOT/f'qa/controls/control-states-{page+1:02d}-{theme}.jpg';dest.parent.mkdir(parents=True,exist_ok=True);sheet.save(dest,quality=95)
        write(Path(str(dest)+'.processing.json'),{'operation':'actual_control_state_contact_downsample','formalAsset':False,'derivedFrom':subset,'sha256':sha(dest)})
write(ROOT/'qa/controls/control-canvas-audit.json',{'recordedAt':stamp(),'existingVariants':len(all_files),
  'requiredVariants':sum(len(i['variants']) for i in inv['items'] if i['category']=='ui-control'),
  'missing':[v['id'] for i in inv['items'] if i['category']=='ui-control' for v in i['variants'] if not (ROOT/v['outputPath']).exists()],
  'allGameArtComplete':False,'visualAcceptance':'pending'})
print(json.dumps({'newProcessedVariants':len(results),'existingControlVariants':len(all_files),'pagesPerTheme':math.ceil(len(all_files)/20)},ensure_ascii=False))
