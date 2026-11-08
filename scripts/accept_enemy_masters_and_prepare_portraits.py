"""Adopt reviewed master identities; crop honest native bust portraits, not animation frames."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
from continue_card_production import ROOT,read,write,rel,sha,stamp
inv=read(ROOT/'records/art-inventory.json');rows={i['id']:i for i in inv['items']}
action=read(ROOT/'animations/action-contract.json');batch=read(ROOT/'qa/characters/enemy-master-batch.json')
for c in batch['candidates']:
    cid=c['entityId'];p=ROOT/c['file'];side=Path(str(p)+'.processing.json')
    if sha(p)!=c['sha256']:raise ValueError(cid)
    c['artAcceptance']='passed_master_identity_and_alpha_review_pending_unity';c['previewReview']={'at':stamp(),'method':'actual light and dark preview inspected','result':'complete limbs and equipment, clean transparent margins, identity readable at reduced display'}
    d=read(side);d.update(c);write(side,d)
    genpath=ROOT/c['generationRecord'];g=read(genpath);g['acceptance']=c['artAcceptance'];g['visualReview']=c['visualReviewOfNative'];write(genpath,g)
    item=rows['master-'+cid];item.update({'production':'processed','artAcceptance':'accepted','sourceDesignPath':c['source'],
      'formalOutputPath':c['file'],'generationRecord':c['generationRecord'],'processingRecord':rel(side),'actualNativeCanvas':[1254,1254],
      'actualOutputCanvas':[1344,1344],'sha256':c['sha256'],'qaEvidence':['qa/characters/enemy-master-batch.json',c['preview']],
      'unityValidation':'not_started','gaps':['动作与Unity接入另行制作验证']})
    for v in item['variants']:v.update({'production':'processed','artAcceptance':'accepted','actualCanvas':[1344,1344],'sha256':c['sha256'],
      'actualOutputPath':c['file'],'formalFileExists':True,'generationRecord':c['generationRecord'],'processingRecord':rel(side),'mode':'RGBA','unityValidation':'not_started'})
    master={'file':c['file'],'sha256':c['sha256'],'generationRecord':c['generationRecord'],'canvas':[1344,1344],'sourceOffset':[45,45],'sourceScale':1}
    for e in action['entities']:
        if e['id']==cid:e.update({'name':c['name'],'identity':c['identityBrief'],'masterStatus':'accepted_master_identity','approvedMaster':master})
    for a in action['actions']:
        if a['entityId']==cid:
            a['approvedMaster']=master;a['blockers']=[b for b in a['blockers'] if b!='approved_character_master_missing']
# Fifth and sixth remain blocked; do not promote invalid or absent art.
for item in inv['items']:
    if item['id']=='master-enemy-05':item.update({'production':'generated','artAcceptance':'needs_revision','sourceDesignPath':'art/characters/enemy-05-master-v1.png','generationRecord':'art/characters/enemy-05-master-v1.png.generation.json','gaps':['头盔上缘截断，需内置入口重置后返修；正式母图未交付']})
    if item['id']=='master-enemy-06':item['gaps']=['内置入口用量上限，尚未生成；重置时间见logs/builtin-usage-limit-20261030.json']
batch.update({'accepted':4,'pendingPreviewReview':0,'reviewedAt':stamp()});write(ROOT/'qa/characters/enemy-master-batch.json',batch)
action['updatedAt']=stamp();write(ROOT/'animations/action-contract.json',action)
inv['updatedAt']=stamp();write(ROOT/'records/art-inventory.json',inv)

CROPS={'hero-01':(300,0,768,896),'hero-02':(240,0,768,896),'hero-03':(270,0,768,896),
       'enemy-01':(300,0,768,896),'enemy-02':(300,0,768,896),'enemy-03':(260,0,768,896),'enemy-04':(280,0,768,896)}
portraits=[];font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
for cid,(x,y,w,h) in CROPS.items():
    source=ROOT/f'art/characters/{cid}-master-v1.png';im=Image.open(source).convert('RGBA')
    crop=im.crop((x,y,x+w,y+h));crop.putalpha(crop.getchannel('A').point(lambda v:0 if v<=8 else v))
    dest=ROOT/f'delivery/characters/{cid}/portrait.png';dest.parent.mkdir(parents=True,exist_ok=True);crop.save(dest)
    r={'id':'portrait-'+cid,'entityId':cid,'file':rel(dest),'sha256':sha(dest),'canvas':[w,h],
      'operation':'native_pixel_bust_crop_and_alpha_le8_cleanup','derivedFrom':[{'path':rel(source),'sha256':sha(source),'generationRecord':rel(source)+'.generation.json'}],
      'sourceNativeCanvas':list(im.size),'cropRect':[x,y,w,h],'resized':False,'upscaled':False,'isFullBody':False,
      'intentionalCrop':'Upper-body portrait. Lower torso and outer weapon/ribbon portions may be clipped by the portrait rectangle; full-body master remains separate.',
      'coordinateOrigin':'top-left','pivotNormalized':[.5,.5],'artAcceptance':'needs_portrait_visual_review','unityValidation':'not_started'}
    write(Path(str(dest)+'.processing.json'),r);portraits.append(r)
sheet=Image.new('RGB',(1400,930),'#eee6d4');sheet.paste('#123c36',(0,465,1400,930));draw=ImageDraw.Draw(sheet)
for i,r in enumerate(portraits):
    im=Image.open(ROOT/r['file']).convert('RGBA');im.thumbnail((190,400),Image.Resampling.LANCZOS)
    for yy in [0,465]:
        sheet.paste(im,(i*200+(200-im.width)//2,yy+25),im)
        draw.text((i*200+10,yy+425),r['entityId'],font=font,fill='#f1e6c8' if yy else '#214d42')
p=ROOT/'qa/characters/portrait-seven-contact.jpg';sheet.save(p,quality=97)
write(Path(str(p)+'.processing.json'),{'operation':'light_dark_portrait_contact_downsample','formalAsset':False,'derivedFrom':portraits,'sha256':sha(p)})
write(ROOT/'records/characters/portrait-crops.json',{'preparedAt':stamp(),'portraits':portraits,'acceptance':'needs_visual_review'})
(ROOT/'docs/enemy-masters.md').write_text('# 教学敌手母图\n\n'
 '守门小道、竹影剑客、云铃符师、赤炉药翁四位母图已通过身份和明暗透明边检查。原生1254方，加透明45像素边导出1344方，未放大。持物、发型和实际采用差异逐件记录，后续动作从这四张母图逐姿势生成。\n\n'
 '雷台守将已生成但头盔顶部截断，未采用；星坛掌教因内置入口用量上限没有生成。缺项不以加透明边、裁头或复用其他身份填补。动作仍全部未生成和未验收。\n\n'
 '来源见各原生PNG旁逐图记录；验收 `qa/characters/enemy-master-batch.json`；动作合同只补入母图引用，未改变动作完成数量。Unity未接入。\n',encoding='utf-8')
print(json.dumps({'enemyMastersAccepted':4,'portraitsPrepared':7,'portraitPreview':rel(p),'enemy05Accepted':False,'enemy06Generated':False},ensure_ascii=False))
