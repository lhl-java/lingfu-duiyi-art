"""Prepare four visually approved tutorial masters, with fifth rejected and sixth quota-blocked."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
from continue_card_production import ROOT,read,write,rel,sha,stamp
notes={
 'enemy-01':'实看守门道童：棕发小髻和玉带、竹杖、腰钥匙、双手与双靴完整，童子身份与剑修英雄持物区分。未出现简报的独立布帽，采用实际玉发带。',
 'enemy-02':'实看成年竹剑女客：单长辫、竹叶簪、背后斗笠、竹剑与左侧剑鞘清楚，双手双靴完整，发型与英雄不同。',
 'enemy-03':'实看云铃女符师：单侧大髻、珍珠簪、玉铃、三张无字符纸、珊瑚腰绳与双靴完整。Q版面容偏年轻，采用成年女符师，不把中年年龄表现宣称已验证。',
 'enemy-04':'实看赤炉药翁：宽鼻、灰赤须、红围裙、铜炉、灵芝和草药袋完整，双手承物、脚趾与鞋合理，年龄与白须英雄有区别；胡须采用实际短结辫。'
}
report=[]
for cid,note in notes.items():
    req=read(ROOT/f'records/characters/requests/{cid}-master-v1.json');source=ROOT/req['target']
    gen=read(Path(str(source)+'.generation.json'));im=Image.open(source).convert('RGBA')
    if im.size!=(1254,1254) or im.getchannel('A').getextrema()!=(0,255) or sha(source)!=gen['sha256']:raise ValueError(cid)
    im.putalpha(im.getchannel('A').point(lambda v:0 if v<=8 else v))
    canvas=Image.new('RGBA',(1344,1344));canvas.alpha_composite(im,(45,45))
    dest=ROOT/req['formal'];dest.parent.mkdir(parents=True,exist_ok=True);canvas.save(dest)
    data={'entityId':cid,'name':req['name'],'file':rel(dest),'sha256':sha(dest),'source':rel(source),
      'generationRecord':rel(source)+'.generation.json','sourceNativeSize':[1254,1254],'canvas':[1344,1344],
      'operation':'alpha_le8_cleanup_then_transparent_padding','sourceOffset':[45,45],'scale':1,'upscaled':False,
      'view':'front_three_quarter','mirrorAllowed':False,'artAcceptance':'pending_light_dark_preview_review',
      'visualReviewOfNative':{'at':stamp(),'note':note},'identityBrief':req['identity'],'unityValidation':'not_started'}
    write(Path(str(dest)+'.processing.json'),data)
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',22)
    preview=Image.new('RGB',(1200,690),'#eee6d4');preview.paste('#123c36',(600,0,1200,690));draw=ImageDraw.Draw(preview)
    for x in [0,600]:
        thumb=canvas.copy();thumb.thumbnail((580,600),Image.Resampling.LANCZOS);preview.paste(thumb,(x+(600-thumb.width)//2,40),thumb)
        draw.text((x+30,645),cid+' '+req['name'],font=font,fill='#f1e6c8' if x else '#214d42')
    p=ROOT/f'qa/characters/{cid}-master-light-dark.jpg';p.parent.mkdir(parents=True,exist_ok=True);preview.save(p,quality=96)
    write(Path(str(p)+'.processing.json'),{'operation':'light_dark_master_downsample_review','derivedFrom':[{'path':rel(dest),'sha256':sha(dest)}],'sha256':sha(p),'formalAsset':False})
    data['preview']=rel(p);report.append(data)
fifth=ROOT/'art/characters/enemy-05-master-v1.png.generation.json';f=read(fifth)
f.update({'acceptance':'needs_revision_clipped_helmet_crest','visualReview':{'at':stamp(),'method':'actual returned native image inspected',
  'note':'头盔顶部云饰/羽穗触到上画框，不能通过；右盾也偏贴边。母图未采用，不能用于正式动作。'}});write(fifth,f)
write(ROOT/'qa/characters/enemy-master-batch.json',{'checkedAt':stamp(),'accepted':0,'pendingPreviewReview':4,'needsRevision':['enemy-05'],
  'notGenerated':['enemy-06'],'generationBlock':'logs/builtin-usage-limit-20261030.json','candidates':report,'allGameArtComplete':False})
print(json.dumps({'preparedFormalCandidates':4,'needsRevision':['enemy-05'],'notGenerated':['enemy-06'],'previews':[r['preview'] for r in report]},ensure_ascii=False))
