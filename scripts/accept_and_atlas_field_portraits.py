"""Accept observed UI portrait crops and pack exact pixels into a static atlas."""
from pathlib import Path
from PIL import Image
from continue_card_production import ROOT,read,write,rel,sha,stamp
p=ROOT/'delivery/cards/battlefield-portraits.json';m=read(p);outputs=m['outputs'];assert len(outputs)==84
atlas=Image.new('RGBA',(3272,1912));sprites=[]
for n,r in enumerate(outputs):
    file=ROOT/r['file'];im=Image.open(file).convert('RGBA');assert im.size==(256,256) and sha(file)==r['sha256']
    assert im.getchannel('A').getextrema()==(0,255)
    for source in r['derivedFrom']:assert sha(ROOT/source['path'])==source['sha256']
    x=8+n%12*272;y=8+n//12*272;atlas.paste(im,(x,y));assert atlas.crop((x,y,x+256,y+256)).tobytes()==im.tobytes()
    r['artAcceptance']='accepted_static_UI_portrait_crop_pending_unity';write(Path(str(file)+'.processing.json'),r)
    sprites.append({'id':r['id'],'cardId':r['cardId'],'source':r['file'],'sha256':r['sha256'],'rectTopLeft':[x,y,256,256],
      'rectUnityBottomLeft':[x,1912-y-256,256,256],'pivotNormalized':[.5,.5],'trimmed':False,'rotated':False})
dest=ROOT/'delivery/cards/atlases/card-UI-portraits.png';dest.parent.mkdir(parents=True,exist_ok=True);atlas.save(dest)
record={'recordedAt':stamp(),'file':rel(dest),'sha256':sha(dest),'canvas':list(atlas.size),'paddingPixels':8,'cellStep':272,'pixelExtrusion':0,
  'newImageGeneration':False,'operation':'static_portrait_exact_pixel_atlas_pack','sprites':sprites,'allPackedRectsPixelEqualToSources':True,'unityValidation':'not_started'}
write(dest.with_suffix('.json'),record);write(Path(str(dest)+'.processing.json'),record)
m.update({'outputs':outputs,'artAcceptance':'accepted_static_UI_portrait_crops_pending_unity','qaRecord':'qa/cards/field-portrait-acceptance.json','atlas':rel(dest),'atlasMapping':rel(dest.with_suffix('.json'))});write(p,m)
d=read(ROOT/'records/art-inventory.json')
for row in d['items']:
    for item in row.get('derivatives',[]):
        if any(item.get('id')==r['id'] for r in outputs):item.update({'artAcceptance':'accepted','qaRecord':'qa/cards/field-portrait-acceptance.json','unityValidation':'not_started'})
write(ROOT/'records/art-inventory.json',d)
write(ROOT/'qa/cards/field-portrait-acceptance.json',{'checkedAt':stamp(),'acceptedUIFieldPortraits':72,'acceptedUIRelicPortraits':12,'formalCanvas':[256,256],
 'visualReview':'Actually viewed all84 portraits on light and dark contact sheets. Compared six marginal crops with native source art. Corrected crane head, paper-crane face, squirrel, stone guardian and butterfly framing with documented art offsets, then inspected corrected dark contacts. Eyes/beaks and primary identity are readable; outer wings, hats and held props are intentional portrait crops.',
 'evidence':[f'qa/cards/field-portraits-{n:02d}-{theme}.jpg' for n in range(1,5) for theme in ['light','dark']],
 'sourceReview':'qa/cards/field-crop-focus.jpg','cropConfig':'config/battlefield-portrait-crops.json','atlas':record,
 'fullBodyTransparentCharacterMastersCreated':0,'characterAnimationFramesCreated':0,'unityValidated':False,'allGameArtComplete':False})
(ROOT/'docs/battlefield-portraits.md').write_text('# 场上卡牌肖像84件\n\n'
 '72个灵侍/衍生场上肖像与12个法器肖像已从真实卡图、已验收空卡框裁切组合导出，256×256 RGBA。它们是卡牌UI肖像，不是抠出的完整角色母图，不是动作帧，不完成任何角色动作清单项。\n\n'
 '实际查看全部明暗底联系表，对仙鹤、纸鹤等5个边缘脸部位置做了裁切调整并复查；偏移只移动框内原画，画框、画布及Pivot保持一致。源图缩小/裁切，不冒称新生成细节。裁切配置及逐件处理记录完整保留。\n\n'
 '正式入口 `delivery/cards/battlefield-portraits.json`。静态图集3272×1912，8像素留边、272像素单元步长，无旋转、无Trim。映射同时记录左上坐标与Unity左下坐标，全部图集切片与独立PNG逐像素相等。\n\n'
 '建议场上显示128—160像素，法器显示64—128像素。Unity实际采样、压缩、遮罩及交互留待下一阶段。\n',encoding='utf-8')
print({'acceptedUIFieldPortraits':72,'acceptedUIRelicPortraits':12,'atlas':list(atlas.size),'pixelMatch':True,'characterActionsCompleted':0})
