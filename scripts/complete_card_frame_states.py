"""Produce distinct fixed-canvas frame states from the real painted normal frames."""
from pathlib import Path
from PIL import Image,ImageEnhance,ImageOps,ImageChops,ImageDraw
import colorsys
from ui_art_compositor import ROOT,read,write,rel,sha,stamp,LAYOUTS,CARDS,card_face,draw_text,load,font,card_preview_values
d=read(ROOT/'records/art-inventory.json');outputs=[]
state_labels={'normal':'普通','selected':'选中','unplayable':'不可用','targeted':'被选为目标','locked':'锁定'}
for n,kind in enumerate(['minion','spell','relic']):
    row=next(x for x in d['items'] if x['id']==f'card-frame-{n+1:02d}');base_path=ROOT/row['formalOutputPath'];base=Image.open(base_path).convert('RGBA')
    row['artAcceptance']='not_reviewed';row['gaps']=['待完整5状态实际美术复查','待Unity接入']
    for v in row['variants']:
        state=v['state'];dest=ROOT/v['outputPath'];steps=[]
        if state=='normal':im=base.copy();process=read(Path(str(base_path)+'.processing.json'))
        else:
            rgb=base.convert('RGB')
            if state=='selected':rgb=ImageEnhance.Brightness(rgb).enhance(1.16);rgb=ImageEnhance.Color(rgb).enhance(1.08);steps.append({'operation':'brightness_and_color_state','brightness':1.16,'saturation':1.08})
            elif state in ['unplayable','locked']:
                rgb=ImageEnhance.Color(rgb).enhance(.12 if state=='unplayable' else .26);rgb=ImageEnhance.Brightness(rgb).enhance(.72 if state=='unplayable' else .85);steps.append({'operation':'desaturation_and_brightness_state','state':state})
            elif state=='targeted':
                pixels=[]
                for r,g,b in rgb.getdata():
                    h,s,val=colorsys.rgb_to_hsv(r/255,g/255,b/255)
                    if .22<h<.60 and s>.1:r,g,b=[round(c*255) for c in colorsys.hsv_to_rgb(.018,min(1,s*1.1),min(1,val*1.2))]
                    pixels.append((r,g,b))
                rgb.putdata(pixels);steps.append({'operation':'cinnabar_target_state_hue_preserving_paper_and_gold'})
            else:raise ValueError(state)
            im=rgb.convert('RGBA');im.putalpha(base.getchannel('A'));sources=[{'path':rel(base_path),'sha256':sha(base_path)}]
            if state=='locked':
                lock=load('delivery/ui/icons/icon-046.png').copy();lock.thumbnail((155,155),Image.Resampling.LANCZOS);im.alpha_composite(lock,(930,220));sources.append({'path':'delivery/ui/icons/icon-046.png','sha256':sha(ROOT/'delivery/ui/icons/icon-046.png')});steps.append({'operation':'place_actual_painted_padlock','rect':[930,220,155,155]})
            im.save(dest);process={'file':rel(dest),'sha256':sha(dest),'operation':'painted_frame_state_derivative','newImageGeneration':False,'derivedFrom':sources,
              'steps':steps,'nativeDetailUpscaled':False,'canvas':[1200,1600],'coordinateOrigin':'top-left','pivotNormalized':[.5,.5],'recordedAt':stamp()}
        process.update({'artAcceptance':'pending_five_state_visual_review','state':state,'qaRecord':'qa/cards/frame-states-acceptance.json'});write(Path(str(dest)+'.processing.json'),process)
        v.update({'production':'processed','artAcceptance':'not_reviewed','actualOutputPath':rel(dest),'actualCanvas':[1200,1600],'sha256':sha(dest),'formalFileExists':True,'processingRecord':rel(dest)+'.processing.json'})
        outputs.append({'id':v['id'],'file':rel(dest),'sha256':sha(dest),'state':state,'kind':kind})
    cid=['collectible-f01-minion-01','collectible-f02-spell-01','collectible-f03-relic-01'][n];layout=LAYOUTS[kind];face,texts,_=card_face(cid);x,y,w,h=layout['artWindowRect'];photo=ImageOps.fit(load(CARDS[cid]['formalOutputPath']),(w+4,h+4),Image.Resampling.LANCZOS,centering=(.5,.42));art=Image.new('RGBA',(1200,1600));art.paste(photo,(x-2,y-2));art.putalpha(ImageChops.multiply(art.getchannel('A'),load(layout['mask']).getchannel('A')))
    for theme,bg in [('light','#eee6d4'),('dark','#143c36')]:
        sheet=Image.new('RGB',(1800,610),bg);draw=ImageDraw.Draw(sheet)
        for index,v in enumerate(row['variants']):
            canvas=art.copy();canvas.alpha_composite(Image.open(ROOT/v['outputPath']).convert('RGBA'))
            for t in texts:draw_text(canvas,t['text'],t['rect'],t['fontSizePx'],t['color'],t['align'],t['weight'])
            gem=load(f'delivery/cards/components/rarity-{card_preview_values(cid)["rarity"]:02d}.png').copy();gem.thumbnail((115,115),Image.Resampling.LANCZOS);canvas.alpha_composite(gem,((1200-gem.width)//2,1380));canvas.thumbnail((345,460),Image.Resampling.LANCZOS);xx=index*360;sheet.paste(canvas,(xx+(360-canvas.width)//2,85),canvas)
            draw.text((xx+15,20),kind+' / '+state_labels[v['state']],font=font(23),fill='#eee6d4' if theme=='dark' else '#294d43')
        dest=ROOT/f'qa/cards/frame-{kind}-five-states-{theme}.jpg';sheet.save(dest,quality=96)
write(ROOT/'records/art-inventory.json',d);write(ROOT/'records/card-frame-states-produced.json',{'recordedAt':stamp(),'outputs':outputs,'newModelImages':0,'artAcceptance':'pending_actual_review','correctedPriorRecordError':'Additional states had wrongly referenced the normal PNG. Those false variant acceptances were revoked and real state files created.'})
print({'paintedFrameTypes':3,'realStateFiles':len(outputs),'newModelImages':0,'acceptance':'pending_actual_view'})
