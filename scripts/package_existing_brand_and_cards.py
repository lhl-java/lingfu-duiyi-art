"""Finish exports from existing painted masters; no generation or AI editing."""
from pathlib import Path
from PIL import Image,ImageDraw
from ui_art_compositor import ROOT,read,write,rel,sha,stamp,card_face,font

def record(dest,source,operation,**extra):
    d={'file':rel(dest),'sha256':sha(dest),'recordedAt':stamp(),'operation':operation,'newImageGeneration':False,
      'derivedFrom':[{'path':rel(source),'sha256':sha(source)}],'artAcceptance':'pending_actual_visual_review','unityValidation':'not_started',**extra}
    write(Path(str(dest)+'.processing.json'),d);return d

source=ROOT/'art/cards/card-back-01-v1.png';im=Image.open(source).convert('RGBA');alpha=im.getchannel('A');alpha=alpha.point(lambda x:0 if x<=8 else x);im.putalpha(alpha)
canvas=Image.new('RGBA',(1200,1600));offset=((1200-im.width)//2,(1600-im.height)//2);canvas.alpha_composite(im,offset)
dest=ROOT/'delivery/cards/components/card-back-01.png';canvas.save(dest);record(dest,source,'alpha_threshold_cleanup_and_fixed_canvas_padding',nativeCanvas=list(im.size),outputCanvas=[1200,1600],nativeScale=1,offsetTopLeft=list(offset),alphaThreshold=8)
source=ROOT/'delivery/branding/logo-emblem.png';im=Image.open(source).convert('RGBA');im.thumbnail((900,900),Image.Resampling.LANCZOS)
app=Image.new('RGBA',(1024,1024),'#235e4d');offset=((1024-im.width)//2,(1024-im.height)//2);app.alpha_composite(im,offset)
outputs=[]
for size in [1024,512,256,128,64]:
    out=app if size==1024 else app.resize((size,size),Image.Resampling.LANCZOS);dest=ROOT/('delivery/branding/app-icon.png' if size==1024 else f'delivery/branding/app-icon-{size}.png');out.save(dest)
    outputs.append(record(dest,source,'painted_emblem_downsample_on_solid_jade_application_icon_background',outputCanvas=[size,size],emblemPlacedRect=[offset[0],offset[1],*im.size],emblemPlacementCanvas=[1024,1024],upscaled=False,background='solid_jade_technical_fill_not_new_painted_detail'))
write(ROOT/'delivery/branding/app-icon-variants.json',{'recordedAt':stamp(),'outputs':outputs,'game':'灵符对弈','newGeneration':False,'platformMaskApplication':'Apply platform-specific mask next stage; square master is opaque.'})

# Direct-size embeddings let reviewers inspect all three real art windows and text layers.
ids=['collectible-f01-minion-01','collectible-f02-spell-01','collectible-f03-relic-01'];examples=[]
for cid in ids:
    face,texts,refs=card_face(cid);dest=ROOT/f'previews/cards/{cid}--full-card.png';dest.parent.mkdir(parents=True,exist_ok=True);face.save(dest)
    write(Path(str(dest)+'.processing.json'),{'file':rel(dest),'sha256':sha(dest),'operation':'actual_card_art_frame_mask_and_preview_text_embedding','newImageGeneration':False,
      'derivedFrom':[{'path':p,'sha256':sha(ROOT/p)} for p in refs],'previewOnlyValues':True,'notImplementedRules':True,'textLayers':texts})
    examples.append({'cardId':cid,'file':rel(dest),'sha256':sha(dest)})
sheet=Image.new('RGB',(1800,1740),'#eee6d4');draw=ImageDraw.Draw(sheet)
for n,x in enumerate(examples):
    im=Image.open(ROOT/x['file']);im.thumbnail((570,760),Image.Resampling.LANCZOS)
    for row,bg in enumerate(['#eee6d4','#143c36']):
        xx=n*600+15;yy=row*870+70;tile=Image.new('RGB',(580,790),bg);tile.paste(im,((580-im.width)//2,15),im);sheet.paste(tile,(xx,yy));draw.text((xx,yy-42),x['cardId'],font=font(21),fill='#294d43')
dest=ROOT/'qa/cards/frame-mask-embedding-contact.jpg';dest.parent.mkdir(parents=True,exist_ok=True);sheet.save(dest,quality=96)
write(ROOT/'records/card-frame-embedded-examples.json',{'recordedAt':stamp(),'examples':examples,'contact':rel(dest),'artAcceptance':'pending_visual_review','notBalancedGameRules':True})
sheet=Image.new('RGB',(1280,780),'#eee6d4');draw=ImageDraw.Draw(sheet)
for n,bg in enumerate(['#eee6d4','#143c36']):
    tile=Image.new('RGBA',(600,700),bg);im=Image.open(ROOT/'delivery/cards/components/card-back-01.png');im.thumbnail((450,600),Image.Resampling.LANCZOS);tile.alpha_composite(im,((600-im.width)//2,45));sheet.paste(tile.convert('RGB'),(n*640,50))
    draw.text((30+n*640,10),'card-back-01 / '+('light' if n==0 else 'dark'),font=font(23),fill='#294d43')
sheet.save(ROOT/'qa/cards/card-back-01-edges.jpg',quality=96)
sheet=Image.new('RGB',(1280,600),'#eee6d4');draw=ImageDraw.Draw(sheet)
for n,size in enumerate([512,256,128,64]):
    im=app.resize((size,size),Image.Resampling.LANCZOS);x=[20,570,865,1040][n];sheet.paste(im,(x,65));draw.text((x,15),str(size)+' px',font=font(24),fill='#294d43')
sheet.save(ROOT/'qa/logo/app-icon-sizes.jpg',quality=96)
print({'defaultCardBack':str(ROOT/'delivery/cards/components/card-back-01.png'),'appIconSizes':[1024,512,256,128,64],'embeddedCardTypes':3,'acceptance':'pending_actual_view'})
