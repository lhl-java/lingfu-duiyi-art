"""Export real card-art-derived battlefield portraits, never character cutouts."""
from pathlib import Path
import math
from PIL import Image,ImageChops,ImageDraw
from ui_batch_tools import ROOT,read,write,rel,sha,stamp,font
from compose_battle_ui_designs import field_portrait,PORTRAIT_CROPS

d=read(ROOT/'records/art-inventory.json');outputs=[]
for row in d['items']:
    if row['category']!='card-art' or row['card']['type'] not in ['minion','relic']:continue
    cid=row['card']['cardId'];is_relic=row['card']['type']=='relic';frame='delivery/cards/components/'+('common-10.png' if is_relic else 'common-06.png')
    im=field_portrait(cid,frame);mask=im.getchannel('A').point(lambda p:255 if p>0 else 0)
    channels=[ImageChops.multiply(c,mask) for c in im.split()[:3]];im=Image.merge('RGBA',(*channels,im.getchannel('A')))
    folder='relic-portraits' if is_relic else 'field-portraits';dest=ROOT/f'delivery/cards/{folder}/{cid}.png';dest.parent.mkdir(parents=True,exist_ok=True);im.save(dest)
    result={'id':cid+'::'+folder,'cardId':cid,'file':rel(dest),'sha256':sha(dest),'canvas':[256,256],'alphaExtrema':list(im.getchannel('A').getextrema()),
      'operation':'card_art_downsample_crop_under_actual_frame_window_mask','derivedFrom':[{'path':row['formalOutputPath'],'sha256':sha(ROOT/row['formalOutputPath'])},{'path':frame,'sha256':sha(ROOT/frame)},{'path':'config/battlefield-portrait-crops.json','sha256':sha(ROOT/'config/battlefield-portrait-crops.json')}],
      'frame':frame,'newImageGeneration':False,'fullBodyCharacterCutout':False,'characterMaster':False,'animationFrame':False,'imageSourceUpscaled':False,
      'sourceSquareFittedTo':[256,256],'artOffsetTopLeft':PORTRAIT_CROPS['artOffsets'].get(cid,PORTRAIT_CROPS['defaultArtOffset']),'viewport':'Actual enclosed transparent region extracted by flood fill at128,128 with1px dilation under frame.',
      'pivotNormalized':[.5,.5],'coordinateOrigin':'top-left','units':'pixels','displayWidthSuggestionPx':[128,160] if not is_relic else [64,128],
      'artAcceptance':'pending_actual_portrait_contact_review','unityValidation':'not_started','recordedAt':stamp()}
    write(Path(str(dest)+'.processing.json'),result);outputs.append(result)
    derivatives=row.get('derivatives',[]);derivatives=[x for x in derivatives if x.get('id')!=result['id']];derivatives.append({'id':result['id'],'category':'card_UI_portrait_only','quantity':1,'file':rel(dest),'processingRecord':rel(dest)+'.processing.json','artAcceptance':result['artAcceptance'],'notCharacterMasterOrAnimation':True});row['derivatives']=derivatives
write(ROOT/'records/art-inventory.json',d)
for page in range(math.ceil(len(outputs)/24)):
    subset=outputs[page*24:(page+1)*24]
    for theme,color in [('light','#eee6d4'),('dark','#143c36')]:
        sheet=Image.new('RGB',(1440,1120),color);draw=ImageDraw.Draw(sheet)
        for n,r in enumerate(subset):
            im=Image.open(ROOT/r['file']);im.thumbnail((210,210),Image.Resampling.LANCZOS);x=n%6*240+15;y=n//6*280+45;sheet.paste(im,(x+(210-im.width)//2,y),im);draw.text((x,y-34),r['cardId'].replace('collectible-',''),font=font(15),fill='#eee6d4' if theme=='dark' else '#294d43')
        dest=ROOT/f'qa/cards/field-portraits-{page+1:02d}-{theme}.jpg';sheet.save(dest,quality=96)
        write(Path(str(dest)+'.processing.json'),{'operation':'card_UI_portrait_contact_downsample','formalAsset':False,'sha256':sha(dest),'derivedFrom':subset})
write(ROOT/'delivery/cards/battlefield-portraits.json',{'recordedAt':stamp(),'requiredFieldPortraits':72,'requiredRelicPortraits':12,'outputs':outputs,
  'artAcceptance':'pending_actual_view','scope':'UI card-art portraits; do not substitute them for missing transparent character masters or actions.','unityValidated':False})
print({'exported':len(outputs),'fieldPortraits':sum('field-portraits' in x['file'] for x in outputs),'relicPortraits':sum('relic-portraits' in x['file'] for x in outputs),'characterMastersCreated':0,'animationFramesCreated':0})
