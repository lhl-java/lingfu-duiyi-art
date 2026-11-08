"""Record observed static card-window, card-back and app-icon acceptance."""
from pathlib import Path
from PIL import Image
from continue_card_production import ROOT,read,write,rel,sha,stamp
d=read(ROOT/'records/art-inventory.json');ids=['card-common-05','card-window-mask-spell','card-window-mask-relic','card-back-01','brand-009'];outputs=[]
for rid in ids:
    row=next(x for x in d['items'] if x['id']==rid);p=ROOT/row['formalOutputPath'];side=Path(str(p)+'.processing.json');record=read(side)
    with Image.open(p) as im:
        size=list(im.size);mode=im.mode;alpha=list(im.getchannel('A').getextrema());bbox=list(im.getchannel('A').getbbox())
    if mode!='RGBA' or (rid!='brand-009' and alpha!=[0,255]):raise ValueError('Unexpected alpha '+rid)
    if record['sha256']!=sha(p):raise ValueError('Changed formal component '+rid)
    row.update({'production':'processed','artAcceptance':'accepted','sha256':sha(p),'sourceRecord':rel(side),'qaEvidence':['qa/cards/frame-component-acceptance.json'],
      'actualOutputCanvas':size,'unityValidation':'not_started','gaps':['待Unity实际裁剪、文字布局与压缩验证']})
    row['specification']['actualOutputCanvas']=size
    if rid=='brand-009':row['specification'].update({'alphaRequired':False,'opaqueApplicationIcon':True})
    if rid=='card-back-01':row.update({'sourceDesignPath':'art/cards/card-back-01-v1.png'});row['specification'].update({'actualNativeCanvas':[1088,1445],'fixedCanvasPaddingOnly':True})
    for v in row['variants']:v.update({'production':'processed','artAcceptance':'accepted','actualCanvas':size,'sha256':sha(p),'actualOutputPath':rel(p),'formalFileExists':True,'processingRecord':rel(side),'qaEvidence':['qa/cards/frame-component-acceptance.json'],'unityValidation':'not_started'})
    record.update({'artAcceptance':'passed_actual_light_dark_embedding_or_size_review_pending_unity','qaRecord':'qa/cards/frame-component-acceptance.json'});write(side,record)
    outputs.append({'id':rid,'file':rel(p),'sha256':sha(p),'canvas':size,'alphaExtrema':alpha,'alphaBBox':bbox})
for p in (ROOT/'delivery/branding').glob('app-icon-*.png.processing.json'):
    r=read(p);r.update({'artAcceptance':'passed_actual_size_review_pending_platform_validation','qaRecord':'qa/cards/frame-component-acceptance.json'});write(p,r)
e=read(ROOT/'records/card-frame-embedded-examples.json');e['artAcceptance']='passed_actual_three_types_on_light_and_dark';write(ROOT/'records/card-frame-embedded-examples.json',e)
write(ROOT/'qa/cards/frame-component-acceptance.json',{'checkedAt':stamp(),'assets':outputs,
  'visualReview':'Actually viewed native frame PNGs, full minion and spell embedded cards, three-kind light/dark contact, padded card-back on light/dark and app-icon at512/256/128/64px. Art windows close cleanly under painted frames; no checkerboard drawn into alpha. Exported frames/masks/back share1200x1600. Card text is independent preview data, not painted into formal frames or an implemented ruleset.',
  'evidence':['qa/cards/frame-mask-embedding-contact.jpg','qa/cards/card-back-01-edges.jpg','qa/logo/app-icon-sizes.jpg','delivery/ui/screens/card_detail--owned.png'],
  'processingOnly':'Frame padding, technical flood-filled window masks, alpha threshold cleanup, crop/downsample/composition and solid app-icon background; no new native model details claimed.',
  'remainingCardBacks':['card-back-02','card-back-03','card-back-04'],'unityValidation':'not_started','allGameArtComplete':False})
write(ROOT/'records/art-inventory.json',d)
(ROOT/'docs/card-components-acceptance.md').write_text('# 卡框、遮罩、默认卡背与应用图标\n\n'
 '三类卡框及各自1200×1600真实Alpha窗口遮罩已通过静态嵌图检查。窗口由实际卡框透明连通域提取并留2像素下压，非通用矩形遮罩；遮罩是技术文件，不是新生成原画。动态名称、费用、属性和规则文字位置见 `delivery/cards/card-layouts.json`。\n\n'
 '默认卡背原生1088×1445，清理极低Alpha后按原始尺度居中补透明画布至1200×1600；未插值放大。另三种卡背尚未生成。\n\n'
 '应用图标从已验收独立图形标志降采样，与纯玉绿色底组合，提供1024/512/256/128/64方形PNG。实际查看缩小辨识度，太极、葫芦、灵符轮廓清楚；平台裁圆及打包图标验证留待下一阶段。该图标是已有原画派生，不冒称新增原生生成。\n\n'
 '明暗底及实际尺寸证据、逐件文件SHA见 `qa/cards/frame-component-acceptance.json`。Unity内遮罩、文字、压缩和平台显示尚未验证。\n',encoding='utf-8')
print({'acceptedComponents':len(outputs),'otherCardBacksComplete':False,'unityValidated':False})
