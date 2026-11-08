"""Crop, downscale, pad and compose generated logo art; never draw or repair logo pixels."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / 'branding'
QA = ROOT / 'qa' / 'logo'
QA.mkdir(parents=True, exist_ok=True)
REPORT = {}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def rel(path):
    return path.relative_to(ROOT).as_posix()

def source(path):
    return {'file': rel(path), 'sha256': sha(path), 'generationRecord': rel(Path(str(path) + '.generation.json'))}

def save(im, path, inputs, operations, kind='derived_logo'):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)
    record = {'file':rel(path), 'sha256':sha(path), 'processedAt':datetime.now(timezone.utc).isoformat(),
              'width':im.width,'height':im.height,'format':'PNG','mode':im.mode,
              'type':kind,'tool':'Pillow local composition','modelInvoked':False,
              'derivedFrom':inputs,'operations':operations,'nativeGeneratedResolutionClaim':False}
    if im.mode == 'RGBA':
        a=im.getchannel('A'); record['alpha']={'extrema':list(a.getextrema()),'bbox':a.getbbox(),
                                             'fullyTransparentPixels':a.histogram()[0]}
    record_path=Path(str(path)+'.processing.json')
    record_path.write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
    REPORT[rel(path)]={'size':list(im.size),'record':rel(record_path),'kind':kind}
    return record

def fitted(im, max_w, max_h):
    # Crop only existing transparent outer margins; never erase fringe or draw missing content.
    bounds=im.getchannel('A').getbbox()
    crop=im.crop(bounds)
    scale=min(max_w/crop.width,max_h/crop.height,1.0)
    out=crop.resize((round(crop.width*scale),round(crop.height*scale)),Image.Resampling.LANCZOS)
    return out, {'transparentMarginCrop':list(bounds),'sourceCropSize':list(crop.size),'scale':scale,
                 'outputSize':list(out.size),'filter':'LANCZOS','upscaled':False}

def centered(canvas, asset, y):
    x=(canvas.width-asset.width)//2
    canvas.alpha_composite(asset,(x,y))
    return [x,y,asset.width,asset.height]

emblem_path=BRAND/'logo-emblem-v1.png'; word_path=BRAND/'logo-wordmark-v1.png'
emblem=Image.open(emblem_path).convert('RGBA'); word=Image.open(word_path).convert('RGBA')
inputs=[source(emblem_path),source(word_path)]

# Independent padded pieces retain the generated artwork at 1:1 source pixel scale.
for name,im,src in [('emblem',emblem,emblem_path),('wordmark',word,word_path)]:
    bounds=im.getchannel('A').getbbox(); crop=im.crop(bounds); padding=96
    out=Image.new('RGBA',(crop.width+2*padding,crop.height+2*padding),(0,0,0,0))
    out.alpha_composite(crop,(padding,padding))
    save(out,BRAND/f'logo-{name}-padded-v1.png',[source(src)],
         [{'operation':'crop_outer_transparent_margin_and_pad','crop':list(bounds),'paddingEachSide':padding,
           'scale':1.0,'note':'Canvas is larger through transparent padding; no added native image detail.'}])

horizontal=Image.new('RGBA',(1920,800),(0,0,0,0))
e,et=fitted(emblem,512,560); w,wt=fitted(word,1232,560)
ex=64; wx=624; ey=(800-e.height)//2; wy=(800-w.height)//2
horizontal.alpha_composite(e,(ex,ey)); horizontal.alpha_composite(w,(wx,wy))
horizontal_ops=[{'operation':'compose_independent_generated_components','emblem':et,'wordmark':wt,
                 'emblemRect':[ex,ey,e.width,e.height],'wordmarkRect':[wx,wy,w.width,w.height],
                 'coordinateOrigin':'top_left_pixels','canvas':[1920,800],'upscaled':False}]
save(horizontal,BRAND/'logo-horizontal-v2.png',inputs,horizontal_ops)

compact=Image.new('RGBA',(1280,1280),(0,0,0,0))
e,et=fitted(emblem,600,600); w,wt=fitted(word,1100,480)
er=centered(compact,e,64); wr=centered(compact,w,705)
compact_ops=[{'operation':'stack_independent_generated_components','emblem':et,'wordmark':wt,
             'emblemRect':er,'wordmarkRect':wr,'coordinateOrigin':'top_left_pixels','canvas':[1280,1280],
             'upscaled':False}]
save(compact,BRAND/'logo-compact-v1.png',inputs,compact_ops)

# Background-ready plates preserve the identical transparent logo art and proportions.
for kind,base in [('light',(247,240,221,255)),('dark',(15,45,40,255))]:
    for layout,im in [('horizontal',horizontal),('compact',compact)]:
        out=Image.new('RGBA',im.size,base);out.alpha_composite(im)
        source_path=BRAND/('logo-horizontal-v2.png' if layout=='horizontal' else 'logo-compact-v1.png')
        save(out,BRAND/f'logo-{layout}-{kind}-v1.png',
             [{'file':rel(source_path),'sha256':sha(source_path),'processingRecord':rel(Path(str(source_path)+'.processing.json'))}],
             [{'operation':'alpha_composite_over_flat_background','backgroundRgba':list(base),
               'note':'Opaque background adaptation plate; transparent logo is separately delivered.'}],
             kind='opaque_background_logo_plate')

font_path=Path('C:/Windows/Fonts/msyh.ttc')
font=ImageFont.truetype(str(font_path),22) if font_path.exists() else ImageFont.load_default()
small=ImageFont.truetype(str(font_path),17) if font_path.exists() else font

# These sheets are checks of actual asset pixels, not new game UI or artwork.
sheet=Image.new('RGB',(1120,1180),(232,228,215));draw=ImageDraw.Draw(sheet)
for col,(label,bg) in enumerate([('浅底 · 真实缩小',(247,240,221,255)),('深底 · 真实缩小',(15,45,40,255))]):
    tile=Image.new('RGBA',(520,1100),bg);td=ImageDraw.Draw(tile)
    color=(32,67,54,255) if col==0 else (245,236,210,255)
    td.text((24,20),label,font=font,fill=color)
    for idx,(lab,im,maxw,maxh) in enumerate([
        ('横版，实际宽 480px',horizontal,480,240),('紧凑版，实际宽 320px',compact,320,320),
        ('字标，实际宽 320px',word,320,160),('图形，实际宽 128px',emblem,128,128)]):
        y=[70,310,710,930][idx]
        resized,transform=fitted(im,maxw,maxh)
        td.text((24,y-28),lab.replace(str(maxw)+'px',str(resized.width)+'px'),font=small,fill=color)
        tile.alpha_composite(resized,((520-resized.width)//2,y))
    sheet.paste(tile.convert('RGB'),(20+col*560,50))
draw.text((24,10),'灵符对弈 · Logo 深浅底与实际显示尺寸检查',font=font,fill=(30,60,45))
save(sheet,QA/'logo-display-review-v1.png',inputs,
     [{'operation':'review_contact_sheet','backgrounds':['#F7F0DD','#0F2D28'],'labelsArePreviewOnly':True,
       'upscaled':False}],kind='qa_preview_not_game_ui')

for kind,bg in [('light',(247,240,221,255)),('dark',(15,45,40,255))]:
    out=Image.new('RGBA',(384,224),bg);tiny,tf=fitted(horizontal,320,160)
    out.alpha_composite(tiny,((384-tiny.width)//2,(224-tiny.height)//2))
    save(out,QA/f'logo-320px-{kind}-v1.png',inputs,
         [{'operation':'actual_display_size_preview','contentWidth':tiny.width,'transform':tf,
           'backgroundRgba':list(bg),'upscaled':False}],kind='qa_preview_not_game_ui')

# Placement diagrams use a flat neutral field and dynamic text labels only.
# They do not replace the future full-screen illustrated login/loading deliverables.
for screen,y,width in [('startup',300,1280),('login',112,960),('loading',96,640)]:
    out=Image.new('RGBA',(1920,1080),(15,45,40,255)); im,tf=fitted(horizontal,width,520)
    rect=centered(out,im,y); d=ImageDraw.Draw(out)
    label={'startup':'启动摆放参考','login':'登录摆放参考 · 账号与按钮区另行设计','loading':'加载摆放参考 · 进度与提示区另行设计'}[screen]
    d.text((72,1000),label,font=font,fill=(231,220,187,255))
    save(out,QA/f'logo-placement-{screen}-v1.png',inputs,
         [{'operation':'placement_diagram','logoRect':rect,'sourceTransform':tf,
           'backgroundRgba':[15,45,40,255],'screenDesignComplete':False,'labelsArePreviewOnly':True,
           'upscaled':False}],kind='placement_preview_not_complete_screen')

usage={'schema_version':1,'name':'灵符对弈','projectId':'lingfu-duiyi',
       'coordinateOrigin':'top_left_pixels','unityPivot':[0.5,0.5],
       'spriteType':'Single','textureType':'Sprite (2D and UI)','alphaIsTransparency':True,
       'filterMode':'Bilinear recommended, pending Unity validation','mipmaps':False,
       'meshType':'Full Rect','compression':'None for initial QA; later platform profile to be measured',
       'border':{'left':0,'bottom':0,'right':0,'top':0},'nineSlice':False,
       'ppu':'UI contract dependent; 100 recommended starting value, not yet Unity validated',
       'uniformScaleOnly':True,'nativeDimensions':{'combinedV1':[1774,887],'wordmarkV1':[1774,887],'emblemV1':[1254,1254]},
       'exportDimensions':{'horizontalV2':[1920,800],'compactV1':[1280,1280]},
       'sourcePixelUpscaling':False,
       'safeArea':{'horizontalCanvasMarginsPx':64,'compactMinCanvasMarginPx':64,
                   'independentPaddedMarginPx':96,'recommendedExternalClearSpace':'at least 0.15 × total lockup height'},
       'minimumDisplay':{'combinedRecommendedWidthPx':480,'combinedCompactReviewWidthPx':320,
                         'wordmarkRecommendedWidthPx':320,'emblemRecommendedWidthPx':128,
                         'note':'Small placement checked as QA pixels; Unity device validation pending'},
       'backgroundAdaptation':'Identical jade outline/ivory face identity on light and dark; separate opaque plates are provided, transparent PNG remains preferred for UI.',
       'forbidden':['non_uniform_scaling','nine_slice','cropping_letter_strokes','adding_unapproved_title','calling_padding_or_resize_native_high_resolution'],
       'placementPreviewsCompleteScreenArt':False,
       'files':REPORT,
       'acceptance':'usable_identity_and_layout_edge_cleanup_pending_not_final_acceptance'}
(BRAND/'logo-usage.json').write_text(json.dumps(usage,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'outputs':len(REPORT),'usage':rel(BRAND/'logo-usage.json')},ensure_ascii=False))
