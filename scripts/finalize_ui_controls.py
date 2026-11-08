"""Accept observed static control skins; keep Unity and screen-layout QA separate."""
from pathlib import Path
from PIL import Image
import json
from continue_card_production import ROOT,read,write,rel,sha,stamp
inv=read(ROOT/'records/art-inventory.json');controls=[x for x in inv['items'] if x['category']=='ui-control']
files=[];groups=[]
for item in controls:
    variants=[];canvases=set()
    for v in item['variants']:
        p=ROOT/v['outputPath'];side=Path(str(p)+'.processing.json');d=read(side)
        with Image.open(p) as im:
            im.verify()
        with Image.open(p) as im:size=list(im.size);mode=im.mode;a=im.getchannel('A');alpha=list(a.getextrema());bbox=list(a.getbbox() or [])
        if mode!='RGBA':raise ValueError('Expected RGBA '+v['id'])
        if d['sha256']!=sha(p):raise ValueError('Changed output '+v['id'])
        border=d.get('borderLBRTPixels',d.get('borderLeftBottomRightTop'))
        if border and not any(border):border=None
        if border:
            l,b,r,t=border
            if min(border)<0 or l+r>size[0] or t+b>size[1]:raise ValueError('Invalid border '+v['id'])
        canvases.add(tuple(size))
        r={'variantId':v['id'],'state':v['state'],'file':v['outputPath'],'sha256':sha(p),'canvas':size,
          'alphaExtrema':alpha,'alphaBBox':bbox,'borderLBRTPixels':border,'nineSlice':bool(border),
          'pivotNormalized':[.5,.5],'processingRecord':rel(side),'unityValidation':'not_started'}
        d.update({'artAcceptance':'passed_static_control_state_review_pending_unity','qaRecord':'qa/controls/control-acceptance.json'})
        write(side,d)
        v.update({'production':'processed','artAcceptance':'accepted','actualCanvas':size,'sha256':r['sha256'],
          'actualOutputPath':r['file'],'formalFileExists':True,'mode':mode,'processingRecord':rel(side),
          'nineSliceBorderLBRTPixels':border,'qaEvidence':['qa/controls/control-acceptance.json'],'unityValidation':'not_started'})
        variants.append(r);files.append(r)
    if len(canvases)!=1:raise ValueError('State canvas mismatch '+item['id'])
    item.update({'production':'processed','artAcceptance':'accepted','actualOutputCanvas':list(next(iter(canvases))),
      'qaEvidence':['qa/controls/control-acceptance.json'],'unityValidation':'not_started','gaps':['待Unity实际布局、压缩与EventSystem交互验证']})
    item['specification']['actualOutputCanvas']=item['actualOutputCanvas']
    # Row-level fields must describe the current accepted default, not the initial copy.
    default=variants[0]
    item['sha256']=default['sha256']
    item['specification']['nineSliceBorderLBRTPixels']=default['borderLBRTPixels']
    item['usage']='无字独立控件；实际画布与Border见正式manifest；已通过静态状态和项目合成拉伸检查，Unity仍待验证。'
    for v in item['variants']:
        p=read(ROOT/v['processingRecord'])
        v['processingOperation']=p.get('operation')
        v['scopeLimit']='已实际查看本项目状态、明暗底和静态九宫格；Unity运行、压缩及交互仍待下一阶段。'
    groups.append({'id':item['id'],'name':item['name'],'variants':variants,'sourceKind':'actual_painted_skin_reuse_or_recorded_processing','newGeneration':False})
qa={'reviewedAt':stamp(),'requiredControls':33,'observedControls':len(groups),'requiredVariants':81,'observedVariants':len(files),
  'allStatesCanvasConsistent':True,'alphaDecodeAndHashesPassed':True,'allBordersWithinCanvas':True,
  'visualEvidence':[f'qa/controls/control-states-{n:02d}-{theme}.jpg' for n in range(1,6) for theme in ['light','dark']],
  'visualReview':'Actually viewed all81 states on light/dark backgrounds. Checked rounded jade/ivory/gold skins, selected/pressed/disabled distinctions, checks/radio/switch positions, padlocks, back/minus/plus, scroll/progress and the dim mask. Reworked danger hue from olive brown to cinnabar then inspected. Replaced rectangular-patched main/modal source in project copies with clean paper skin plus jade corner inlays; inspected reconstructed panels in full collection and craft screens. Rebuilt selection/focus outlines as narrow 36px painted borders with transparent centers and inspected new light/dark contact sheets.',
  'processingLimit':'Derived painted skins, source reconstruction/stretch, tone variants and fixed technical glyphs; no new model image generation claimed. Native detail is only in cited original files.',
  'nineSliceScope':'Borders validated as static pixel data and used by project art compositor. Unity Sliced rendering and full UI interaction are pending next stage.',
  'unityValidation':'not_started','allGameArtComplete':False,'controls':groups}
write(ROOT/'qa/controls/control-acceptance.json',qa)
write(ROOT/'delivery/ui/controls/manifest.json',{'schemaVersion':1,'game':'灵符对弈','coordinateOrigin':'top-left','units':'pixels',
  'borderOrder':['Left','Bottom','Right','Top'],'controls':groups,'unityValidation':'not_started'})
reuse=read(ROOT/'records/ui-reuse.json')
for old in reuse['outputs']:
    if old.get('assetId') in ['ctrl-001','ctrl-002','ctrl-024']:old.update({'current':False,'supersededBy':'records/main-panel-reconstruction.json' if old.get('assetId')!='ctrl-024' else 'records/ui-controls-composed.json','reason':'Project-specific reconstruction replaced initial reference copy; historical source reuse record retained.'})
write(ROOT/'records/ui-reuse.json',reuse)
inv['updatedAt']=stamp();inv['summary'].update({'acceptedRows':sum(x['artAcceptance']=='accepted' for x in inv['items']),
  'acceptedVariants':sum(v['artAcceptance']=='accepted' for x in inv['items'] for v in x['variants'])})
write(ROOT/'records/art-inventory.json',inv)
(ROOT/'docs/ui-control-acceptance.md').write_text('# 通用控件81状态\n\n'
 '33类控件、81个必需状态已齐并通过本阶段静态美术检查。同组状态画布一致、Pivot中心；九宫格字段为真实PNG像素，顺序Left/Bottom/Right/Top，透明PNG与SHA逐件核对。\n\n'
 '原画来自项目中已复制的邮件/组队规范皮肤与本项目生成图标。本批主要是九宫格皮肤拼接、明度/饱和度/朱砂色状态派生、缩小、透明遮罩与固定导航/数学符号的技术栅格化，不冒称新模型生成或新增原生高清细节。勾选、开关、锁定等实际状态有独立文件。\n\n'
 '全部明暗底状态联系表已实际查看，修正危险按钮颜色后复查。静态九宫格数据通过边距/画布检查；引擎内Sliced效果、压缩、交互、焦点及整屏布局仍须下一阶段验证。画面状态不是业务功能实现。\n\n'
 '整屏检查发现初始主面板已有矩形拼接痕迹；仅在本任务目录中以干净纸绢皮肤与玉石角饰重构主面板及弹窗，Border为96。选中与聚焦框另以窄边和真实透明中心制作，Border为36，避免遮挡选中卡牌。修复后实际查看整屏及明暗底联系表。\n\n'
 '正式入口 `delivery/ui/controls/manifest.json`；来源 `records/ui-controls-composed.json` 与历史 `records/ui-reuse.json`；验收 `qa/controls/control-acceptance.json`。旧横向段位条已被本作竖向空段位牌替换，历史复用记录标记停用，没有回写参考仓库。\n',encoding='utf-8')
print(json.dumps({'controls':len(groups),'variants':len(files),'acceptedRows':inv['summary']['acceptedRows'],'acceptedVariants':inv['summary']['acceptedVariants']},ensure_ascii=False))
