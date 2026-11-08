"""Accept observed portrait crops and extract frame-accurate technical window masks."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import copy,json
from continue_card_production import ROOT,read,write,rel,sha,stamp
inv=read(ROOT/'records/art-inventory.json');rows={i['id']:i for i in inv['items']}
portraits=read(ROOT/'records/characters/portrait-crops.json')
for r in portraits['portraits']:
    p=ROOT/r['file'];side=Path(str(p)+'.processing.json');d=read(side)
    if sha(p)!=r['sha256']:raise ValueError(r['id'])
    r.update({'artAcceptance':'passed_native_bust_portrait_review_pending_unity','visualReview':{'at':stamp(),
      'method':'actual seven-portrait light/dark contact inspected','note':'Faces and principal hairstyles complete. Intentional upper-body portrait clips outer equipment and lower body; does not replace full-body master.'}})
    d.update(r);write(side,d)
    row=rows[r['id']];row.update({'production':'processed','artAcceptance':'accepted','sourceDesignPath':r['derivedFrom'][0]['path'],
      'formalOutputPath':r['file'],'sha256':r['sha256'],'generationRecord':r['derivedFrom'][0]['generationRecord'],
      'processingRecord':rel(side),'actualOutputCanvas':r['canvas'],'qaEvidence':['qa/characters/portrait-seven-contact.jpg','records/characters/portrait-crops.json'],
      'unityValidation':'not_started','gaps':['待Unity肖像框实际裁显验证']})
    for v in row['variants']:v.update({'production':'processed','artAcceptance':'accepted','actualCanvas':r['canvas'],'sha256':r['sha256'],
      'actualOutputPath':r['file'],'formalFileExists':True,'mode':'RGBA','generationRecord':row['generationRecord'],'processingRecord':rel(side),'unityValidation':'not_started'})
portraits['acceptance']='passed_native_bust_portrait_review_pending_unity';write(ROOT/'records/characters/portrait-crops.json',portraits)

template=copy.deepcopy(rows['card-common-05']);layouts=[]
for number,kind in enumerate(['minion','spell','relic'],1):
    source=ROOT/f'delivery/cards/components/frame-{kind}.png';frame=Image.open(source).convert('RGBA');alpha=frame.getchannel('A')
    flood=alpha.point(lambda a:255 if a<=8 else 0);ImageDraw.floodfill(flood,(600,560),128,thresh=0)
    mask=flood.point(lambda a:255 if a==128 else 0);box=mask.getbbox()
    if not box or box[0]<=0 or box[1]<=0 or box[2]>=frame.width or box[3]>=frame.height:raise ValueError('Window not enclosed: '+kind)
    mask=mask.filter(ImageFilter.MaxFilter(5));dest=ROOT/('delivery/cards/components/common-05.png' if kind=='minion' else f'delivery/cards/components/window-mask-{kind}.png')
    out=Image.new('RGBA',frame.size,(255,255,255,0));out.putalpha(mask);out.save(dest)
    rid='card-common-05' if kind=='minion' else 'card-window-mask-'+kind
    r={'id':rid,'file':rel(dest),'sha256':sha(dest),'canvas':list(frame.size),'operation':'connected_transparent_art_window_mask_from_actual_frame_alpha_then_2px_underlap',
      'derivedFrom':[{'path':rel(source),'sha256':sha(source),'processingRecord':rel(source)+'.processing.json'}],
      'seed':[600,560],'alphaThreshold':8,'artWindowRect':[box[0],box[1],box[2]-box[0],box[3]-box[1]],
      'newGeneration':False,'technicalTexture':True,'upscaled':False,'unityValidation':'not_started','acceptance':'pending_embedded_card_visual_review'}
    write(Path(str(dest)+'.processing.json'),r)
    row=rows.get(rid)
    if not row:
        row=copy.deepcopy(template);row.update({'id':rid,'name':('法术' if kind=='spell' else '法器')+'卡图窗口遮罩','formalOutputPath':rel(dest),
          'sourceBasis':'由实际已生成卡框Alpha推导；补入遗漏的按类型窗口遮罩，非新增玩法','variants':[]})
        v=copy.deepcopy(template['variants'][0]);v.update({'id':rid+'::default','outputPath':rel(dest),'state':'default'});row['variants']=[v]
        inv['items'].append(row);rows[rid]=row
    row.update({'production':'processed','artAcceptance':'not_reviewed','sourceDesignPath':rel(source),'formalOutputPath':rel(dest),
      'generationRecord':None,'processingRecord':rel(dest)+'.processing.json','actualOutputCanvas':list(frame.size),'sha256':sha(dest),
      'gaps':['待卡图嵌入实际可见区域视觉验收']})
    row['specification'].update({'requestedCanvas':list(frame.size),'actualOutputCanvas':list(frame.size),'technicalMaskOnly':True})
    for v in row['variants']:v.update({'production':'processed','artAcceptance':'not_reviewed','actualCanvas':list(frame.size),'sha256':sha(dest),
      'actualOutputPath':rel(dest),'outputPath':rel(dest),'formalFileExists':True,'processingRecord':rel(dest)+'.processing.json','mode':'RGBA','generationRecord':None})
    layouts.append({'kind':kind,'frame':rel(source),'frameSha256':sha(source),'mask':rel(dest),'maskSha256':sha(dest),
      'canvas':list(frame.size),'artWindowRect':r['artWindowRect'],'nameRect':[330,938,540,90],'costRect':[170,225,145,140],
      'rulesRect':[270,1085,670,235],'leftStatRect':[140,1285,170,145] if kind!='spell' else None,
      'rightStatRect':[950,1285,170,145] if kind!='spell' else None,'rarityCenter':[600,1410],
      'allTextSeparate':True,'coordinateOrigin':'top-left','unityValidated':False})
write(ROOT/'delivery/cards/card-layouts.json',{'schemaVersion':1,'game':'灵符对弈','layouts':layouts,'units':'pixels',
  'notes':'Generic256 rounded mask superseded by actual1200x1600 frame windows. All names/numbers/rules are independent UI text. Embedded result still needs visual review.'})
inv['updatedAt']=stamp();write(ROOT/'records/art-inventory.json',inv)
print(json.dumps({'portraitsAccepted':7,'frameMasksPrepared':layouts,'requiredRows':len(inv['items'])},ensure_ascii=False))
