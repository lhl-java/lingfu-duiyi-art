"""Record the observed icon QA verdict and build exact-pixel padded atlases."""
from pathlib import Path
from PIL import Image
import json,math,hashlib
from continue_card_production import ROOT,read,write,rel,sha,stamp
manifest=read(ROOT/'records/icons/slice-manifest.json');outputs=manifest['outputs']
inv=read(ROOT/'records/art-inventory.json');rows={i['id']:i for i in inv['items']}
qa={'reviewedAt':stamp(),'method':'Actual four returned native sheets and all eight light/dark 256/192px + 48px contact previews inspected; corrected neighbor contamination then inspected corrected previews.',
  'subjectChecks':{'icons001_016':'Currencies, resources, factions, card types and combat stats have distinct complete objects.',
    'icons017_032':'Status effects, arrows, draw/discard/summon/leave/return/search and quests/achievements readable at48px.',
    'icons033_048':'Social/navigation/results/lock/completed/claimed match IDs; neighbor fragments removed from help and shop.',
    'sheet04':'Reconnect and disconnect distinguish, three hero powers use own motifs, four rarity cuts/colors differ, portrait/socket centers truly empty.'},
  'edgeCheck':'Jade/ivory/gold finish consistent. No painted checkerboard or opaque background. Deliberate soft glow retained; alpha<=8 and disconnected islands<24 source pixels cleaned.',
  'technicalUtilities':'White rounded mask256, constant teal dim16; deterministic utility data, not generated hand painting.',
  'unityValidation':'not_started','allGameArtComplete':False}
for r in outputs:
    p=ROOT/r['file'];im=Image.open(p).convert('RGBA')
    if sha(p)!=r['sha256'] or list(im.size)!=r['size']:raise ValueError('Changed slice '+r['id'])
    lo,hi=im.getchannel('A').getextrema()
    if not r.get('technicalTexture') and (lo!=0 or hi<64):raise ValueError('Bad alpha '+r['id'])
    status='accepted_technical_texture_data_check' if r.get('technicalTexture') else 'passed_static_icon_and_48px_review_pending_unity'
    r.update({'artAcceptance':status,'qaRecord':'qa/icons/icon-batch-acceptance.json'})
    side=Path(str(p)+'.processing.json');d=read(side);d.update({'artAcceptance':status,'qaRecord':'qa/icons/icon-batch-acceptance.json'});write(side,d)
    item=rows[r['id']];item.update({'production':'processed','artAcceptance':'accepted','actualOutputCanvas':r['size'],
      'sha256':r['sha256'],'sourceDesignPath':r.get('source'),'formalOutputPath':r['file'],'generationRecord':r.get('generationRecord'),
      'processingRecord':rel(side),'qaEvidence':['qa/icons/icon-batch-acceptance.json'],
      'actualModel':None,'actualQuality':None,'unityValidation':'not_started','gaps':['待Unity实际尺寸与图集采样验证']})
    item['specification'].update({'actualOutputCanvas':r['size'],'processingOnly':True})
    for v in item['variants']:
        v.update({'production':'processed','artAcceptance':'accepted','actualCanvas':r['size'],'sha256':r['sha256'],
          'actualOutputPath':r['file'],'formalFileExists':True,'mode':'RGBA','generationRecord':r.get('generationRecord'),
          'processingRecord':rel(side),'qaEvidence':['qa/icons/icon-batch-acceptance.json'],'unityValidation':'not_started'})

unique=[r for r in outputs if not r.get('aliasOf')]
atlas_dir=ROOT/'delivery/ui/atlases';atlas_dir.mkdir(parents=True,exist_ok=True);pages=[]
for start in range(0,len(unique),49):
    subset=unique[start:start+49];page=start//49+1;cell=272;columns=7;width=1904;height=math.ceil(len(subset)/columns)*cell
    atlas=Image.new('RGBA',(width,height));sprites=[]
    for index,r in enumerate(subset):
        im=Image.open(ROOT/r['file']).convert('RGBA');x=(index%columns)*cell+8;y=(index//columns)*cell+8
        atlas.paste(im,(x,y));pixelsha=hashlib.sha256(im.tobytes()).hexdigest()
        sprites.append({'id':r['id'],'rect':[x,y,im.width,im.height],'unityRectBottomLeft':[x,height-y-im.height,im.width,im.height],
          'sourceSize':list(im.size),'sourceFile':r['file'],'sourceSha256':r['sha256'],'rgbaPixelSha256':pixelsha,
          'pivotNormalized':[.5,.5],'trimmed':False,'rotated':False})
    p=atlas_dir/f'ui-icons-{page:02d}.png';atlas.save(p)
    with Image.open(p) as check:
        for s in sprites:
            x,y,w,h=s['rect']
            if hashlib.sha256(check.crop((x,y,x+w,y+h)).tobytes()).hexdigest()!=s['rgbaPixelSha256']:raise ValueError('Atlas pixel mismatch')
    data={'file':rel(p),'sha256':sha(p),'canvas':[width,height],'coordinateOrigin':'top-left','units':'pixels',
      'paddingPixels':8,'rotation':False,'trim':False,'filterSuggested':'Bilinear','mipmapsSuggested':False,
      'unityValidated':False,'sprites':sprites}
    write(p.with_suffix('.json'),data);write(Path(str(p)+'.processing.json'),{'operation':'unscaled_exact_RGBA_packing','newGeneration':False,
      'file':rel(p),'sha256':sha(p),'derivedFrom':[{'path':r['file'],'sha256':r['sha256']} for r in subset]})
    pages.append({'file':rel(p),'data':rel(p.with_suffix('.json')),'sha256':sha(p),'size':[width,height],'sprites':len(sprites)})
manifest.update({'artAcceptance':'passed_static_icons_pending_unity','qaRecord':'qa/icons/icon-batch-acceptance.json','atlases':pages})
write(ROOT/'records/icons/slice-manifest.json',manifest)
write(ROOT/'delivery/ui/icon-manifest.json',{'game':'灵符对弈','schemaVersion':1,'sprites':outputs,'atlases':pages,
  'aliases':{r['id']:r['aliasOf'] for r in outputs if r.get('aliasOf')},'unityValidation':'not_started'})
qa.update({'paintedSlices':62,'sharedAliases':8,'technicalUtilities':sum(bool(r.get('technicalTexture')) for r in outputs),'formalFiles':len(outputs),'atlasPages':pages})
write(ROOT/'qa/icons/icon-batch-acceptance.json',qa)
inv['updatedAt']=stamp();inv['summary'].update({'acceptedRows':sum(i['artAcceptance']=='accepted' for i in inv['items']),
  'acceptedVariants':sum(v['artAcceptance']=='accepted' for i in inv['items'] for v in i['variants'])})
write(ROOT/'records/art-inventory.json',inv)
(ROOT/'docs/icon-batch-acceptance.md').write_text('# 功能图标与卡牌部件\n\n'
 '4张原生1254方真实RGBA图集生成62件独立图形：50功能图标、3英雄能力、4稀有度宝石、5卡牌部件。另8件是明确共用引用，1件是程序生成的通用技术遮罩，不冒称新增手绘或AI原画。旧256圆角卡图遮罩已由实际卡框窗口遮罩取代并从图标图集移除，现用卡框遮罩见 `delivery/cards/card-layouts.json`。\n\n'
 '正式256方（宝石192方）由源图显式裁切后等比降采样并补透明边，未上采样。源图并非数学等分的完美网格；切片坐标按真实图形调整，已移除帮助/商店边缘邻图碎片。Alpha低值及小孤岛清理见每图记录。动态中文不烘焙在图标里。\n\n'
 '实际查看8张明暗底联系表与48像素预览；清理后复查受影响图。采用结果见 `qa/icons/icon-batch-acceptance.json`；全部对应 `records/icons/slice-manifest.json` 和 `delivery/ui/icon-manifest.json`。原生及实际型号/质量未知的证据留在原图逐图记录，不将切片尺寸称作原生生成尺寸。\n\n'
 '提供2张不旋转、不trim、8像素内边距图集，切片像素逐件与正式PNG相等；坐标为左上原点，同时附Unity左下rect。Single/Multiple、Bilinear、Clamp、PPU100为导入建议，Unity实际采样、压缩及操作状态仍待下一阶段。\n',encoding='utf-8')
print(json.dumps({'acceptedRows':inv['summary']['acceptedRows'],'acceptedVariants':inv['summary']['acceptedVariants'],'formalIconRelatedFiles':len(outputs),'atlasPages':pages},ensure_ascii=False))
