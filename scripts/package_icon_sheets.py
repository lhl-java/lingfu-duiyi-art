"""Slice actual icon sheets; do not draw replacement icon art or upscale."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
from continue_card_production import ROOT,read,write,rel,sha,stamp
# Explicit boundaries follow the returned native layout, not an assumed perfect grid.
BOUNDS={1:([0,317,636,952,1254],[0,329,640,945,1254]),
        2:([0,326,637,952,1254],[0,334,643,931,1254]),
        3:([0,338,645,957,1254],[0,359,648,976,1254]),
        4:([0,319,634,949,1254],[0,320,640,945,1254])}
outputs=[];by_id={}
def remove_tiny_islands(part):
    a=bytearray(part.getchannel('A').tobytes());w,h=part.size;seen=bytearray(w*h);removed=0
    for start,value in enumerate(a):
        if value<=8 or seen[start]:continue
        stack=[start];seen[start]=1;component=[]
        while stack:
            at=stack.pop();component.append(at);x,y=at%w,at//w
            for ny in range(max(0,y-1),min(h,y+2)):
                for nx in range(max(0,x-1),min(w,x+2)):
                    other=ny*w+nx
                    if not seen[other] and a[other]>8:seen[other]=1;stack.append(other)
        if len(component)<24:
            for at in component:a[at]=0
            removed+=len(component)
    part.putalpha(Image.frombytes('L',part.size,bytes(a)))
    return removed
for number in range(1,5):
    req=read(ROOT/f'records/icons/requests/ui-icons-sheet-{number:02d}-v1.json')
    source=ROOT/req['target'];im=Image.open(source).convert('RGBA')
    if im.size!=(1254,1254):raise ValueError('Reinspect actual dimensions before slicing')
    if im.getchannel('A').getextrema()!=(0,255):raise ValueError('Expected true transparent and opaque pixels')
    xs,ys=BOUNDS[number]
    for index,job in enumerate(req['cells']):
        col,row=index%4,index//4
        row_xs=([0,329,645,957,1254] if row==1 else [0,315,645,957,1254] if row==2 else xs) if number==3 else xs
        box=(row_xs[col],ys[row],row_xs[col+1],ys[row+1])
        part=im.crop(box);part.putalpha(part.getchannel('A').point(lambda v:0 if v<=8 else v))
        removed=remove_tiny_islands(part)
        size=tuple(job['outputSize']);padding=12 if min(size)>=256 else 9
        original_size=part.size;part.thumbnail((size[0]-2*padding,size[1]-2*padding),Image.Resampling.LANCZOS)
        canvas=Image.new('RGBA',size);offset=((size[0]-part.width)//2,(size[1]-part.height)//2);canvas.alpha_composite(part,offset)
        dest=ROOT/job['output'];dest.parent.mkdir(parents=True,exist_ok=True);canvas.save(dest)
        a=canvas.getchannel('A');r={'id':job['id'],'name':job['name'],'file':rel(dest),'size':list(size),'sha256':sha(dest),
          'source':rel(source),'generationRecord':rel(source)+'.generation.json','sourceRect':[box[0],box[1],box[2]-box[0],box[3]-box[1]],
          'sourceCellSize':list(original_size),'scaledCellSize':list(part.size),'pasteOffset':list(offset),
          'tinyDisconnectedAlphaPixelsRemoved':removed,'tinyIslandThresholdSourcePixels':24,
          'alphaExtrema':list(a.getextrema()),'alphaBBox':list(a.getbbox()),'upscaled':False,'coordinateOrigin':'top-left',
          'pivotNormalizedBottomLeft':[.5,.5],'ppuSuggested':100,'filterSuggested':'Bilinear','wrapSuggested':'Clamp','mipmapsSuggested':False,
          'nineSlice':False,'artAcceptance':'needs_individual_slice_and_48px_visual_review','unityValidation':'not_started'}
        write(Path(str(dest)+'.processing.json'),{'operation':'explicit_cell_crop_alpha_le8_and_tiny_island_cleanup_aspect_preserving_downsample_and_transparent_padding',
          'newGeneration':False,'derivedFrom':[{'path':rel(source),'sha256':sha(source)}],**r})
        outputs.append(r);by_id[r['id']]=r

ALIASES={'card-badge-01':'icon-006','card-badge-02':'icon-007','card-badge-03':'icon-008','card-badge-04':'icon-009',
         'card-common-01':'icon-015','card-common-02':'icon-013','card-common-03':'icon-014','card-common-04':'icon-016'}
inventory=read(ROOT/'records/art-inventory.json');rows={i['id']:i for i in inventory['items']}
for aid,sid in ALIASES.items():
    row=rows[aid];src=by_id[sid];dest=ROOT/row['formalOutputPath'];source=ROOT/src['file']
    dest.write_bytes(source.read_bytes())
    r={**src,'id':aid,'name':row['name'],'file':rel(dest),'aliasOf':sid,'sha256':sha(dest),'source':src['file']}
    write(Path(str(dest)+'.processing.json'),{'operation':'byte_identical_shared_icon_reuse','newGeneration':False,
      'derivedFrom':[{'path':src['file'],'sha256':src['sha256'],'processingRecord':src['file']+'.processing.json'}],**r})
    outputs.append(r);by_id[aid]=r

# Technical utility textures have no painted detail and are explicitly not AI art.
for rid,size,color,rounded in [('ctrl-032',(16,16),(10,35,30,150),False)]:
    row=rows[rid];dest=ROOT/row['formalOutputPath'];canvas=Image.new('RGBA',size,(0,0,0,0))
    if rounded:ImageDraw.Draw(canvas).rounded_rectangle((8,8,247,247),radius=24,fill=color)
    else:canvas.paste(color,(0,0,*size))
    canvas.save(dest);r={'id':rid,'name':row['name'],'file':rel(dest),'size':list(size),'sha256':sha(dest),
      'source':None,'generationRecord':None,'technicalTexture':True,'upscaled':False,'alphaExtrema':list(canvas.getchannel('A').getextrema()),
      'artAcceptance':'needs_visual_review','unityValidation':'not_started','pivotNormalizedBottomLeft':[.5,.5]}
    write(Path(str(dest)+'.processing.json'),{'operation':'deterministic_technical_alpha_mask' if rounded else 'constant_color_opacity_utility',
      'newGeneration':False,'notHandPaintedIllustration':True,'rgba':list(color),'sourceScript':rel(Path(__file__)),**r})
    outputs.append(r);by_id[rid]=r

font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
for number in range(1,5):
    subset=outputs[(number-1)*16:min(number*16,62)]
    for theme,color in [('light','#eee6d4'),('dark','#123c36')]:
        canvas=Image.new('RGB',(1152,1320),color);draw=ImageDraw.Draw(canvas)
        for index,r in enumerate(subset):
            im=Image.open(ROOT/r['file']).convert('RGBA');x=(index%4)*288;y=(index//4)*330
            canvas.paste(im,(x+16,y+8),im)
            small=im.copy();small.thumbnail((48,48),Image.Resampling.LANCZOS);canvas.paste(small,(x+12,y+274),small)
            draw.text((x+68,y+275),r['id'],font=font,fill='#f1e6c8' if theme=='dark' else '#214d42')
            draw.text((x+68,y+298),r['name'],font=font,fill='#f1e6c8' if theme=='dark' else '#214d42')
        dest=ROOT/f'qa/icons/icons-{number:02d}-{theme}.jpg';dest.parent.mkdir(parents=True,exist_ok=True);canvas.save(dest,quality=96)
        write(Path(str(dest)+'.processing.json'),{'operation':'actual256px_or192px_and48px_review_composite','formalAsset':False,
          'derivedFrom':[{'path':r['file'],'sha256':r['sha256']} for r in subset],'sha256':sha(dest)})
write(ROOT/'records/icons/slice-manifest.json',{'createdAt':stamp(),'sourceSheetCount':4,'paintedSlices':62,'aliases':8,'technicalTextures':1,
  'outputs':outputs,'allGameArtComplete':False,'acceptance':'needs_visual_review'})
print(json.dumps({'paintedSlices':62,'aliases':8,'technicalTextures':1,'formalFiles':len(outputs),'contactSheets':8},ensure_ascii=False))
