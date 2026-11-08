"""Produce an honest current art handoff from actual acceptance records. No Git or generation."""
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
import csv,io,json,shutil
from PIL import Image
from continue_card_production import ROOT,read,write,rel,sha,stamp

now=stamp();inv=read(ROOT/'records/art-inventory.json');audit=read(ROOT/'qa/delivery-file-audit.json')
assert not audit['errors'] and not audit['warnings'], 'Resolve acceptance metadata issues first'
ui=read(ROOT/'qa/ui/state-layout-acceptance.json');contract=read(ROOT/'animations/action-contract.json')
cats=audit['byCategory'];items=inv['items'];by_id={x['id']:x for x in items}
accepted_actions=[a for a in contract['actions'] if a.get('acceptanceStatus','').startswith('passed_')]
assert len(contract['actions'])==411
portraits=read(ROOT/'delivery/cards/battlefield-portraits.json')
assert len(portraits['outputs'])==84
extras=[]
for x in portraits['outputs']:
    p=ROOT/x['file'];assert sha(p)==x['sha256']
    with Image.open(p) as im:assert im.size==(256,256) and im.mode=='RGBA'
    extras.append({'id':x['id'],'file':x['file'],'sha256':x['sha256'],'canvas':[256,256],
        'kind':'static_card_UI_portrait_derivative','notCharacterMasterOrAction':True})
for a in accepted_actions:
    folder=ROOT/a['outputDirectory'];meta=read(folder/'animation.json')
    assert sum(meta['durationsMs'])==a['actualDurationMs'] and len(meta['frames'])==a['actualFrames']
    for f in meta['frames']:
        p=folder/f['file'];assert sha(p)==f['sha256']
        extras.append({'id':a['id']+f'::frame-{f["frameIndex"]:02d}','file':rel(p),'sha256':sha(p),
            'canvas':meta['exportCanvasSize'],'kind':'accepted_action_frame','durationMs':f['durationMs']})
    for key in ['atlas','sliceMap','playbackPreview','acceptanceRecord']:
        assert (ROOT/a[key]).is_file(), a[key]
    assert sha(ROOT/a['approvedMaster']['file'])==a['approvedMaster']['sha256']
    if a.get('portraitDerivativeStatus')=='accepted_fixed_crop_pending_unity':
        pm=read(ROOT/a['portraitDerivative']['animation'])
        assert pm['artAcceptance'].startswith('passed_') and (ROOT/a['portraitDerivative']['qa']).is_file()
        for f in pm['frames']:
            assert sha(ROOT/f['file'])==f['sha256']
            extras.append({'id':a['id']+f'::portrait-frame-{f["index"]:02d}','file':f['file'],'sha256':f['sha256'],
                'canvas':[512,512],'kind':'fixed_crop_derivative_of_accepted_action_frame','durationMs':f['durationMs'],'newActionCount':0})

accepted_rows=sum(x.get('artAcceptance')=='accepted' for x in items)
accepted_variants=sum(v.get('artAcceptance')=='accepted' for x in items for v in x['variants'])
card_count=cats['card-art']['acceptedRows']
card_total=cats['card-art']['rows']
card_back_count=sum(row['id'].startswith('card-back-') and row['artAcceptance']=='accepted' for row in items)
master_count=cats['character-master']['acceptedRows']
master_total=cats['character-master']['rows']
master_missing=master_total-master_count
portrait_count=cats['portrait']['acceptedRows']
portrait_missing=cats['portrait']['requiredVariants']-cats['portrait']['acceptedVariants']
fx_count=cats['fx-sequence']['acceptedRows']
fx_total=cats['fx-sequence']['rows']
action_count=len(accepted_actions)
action_total=len(contract['actions'])
actions_missing=action_total-action_count
ui_state_count=ui['requiredStates']
ui_ready_count=ui['finalArtReadyStates']
ui_missing_count=ui_state_count-ui_ready_count
generation=read(ROOT/'logs/builtin-generation-latest.json')
generation_note=generation['statusNote']
fx_manifests=[row['animation']['manifestPath'] for row in items
              if row['category']=='fx-sequence' and row['artAcceptance']=='accepted']
fx_list='、'.join(by_id[read(ROOT/path)['assetId']]['name'] for path in fx_manifests)
summary={'resourceRows':len(items),'requiredVariantOutputs':sum(len(x['variants']) for x in items),
    'acceptedRows':accepted_rows,'acceptedVariants':accepted_variants,
    'unacceptedRows':len(items)-accepted_rows,'unacceptedVariants':audit['requiredVariants']-accepted_variants,
    'byCategory':{k:v['rows'] for k,v in cats.items()},
    'rowsWithAnyObservedOutput':sum(any((ROOT/v.get('actualOutputPath',v['outputPath'])).is_file() for v in x['variants']) for x in items),
    'observedUseCaseVariants':sum(v['observedVariantFiles'] for v in cats.values()),
    'unityValidatedRows':0,'cardArtRequired':card_total,'cardArtGenerated':cats['card-art']['observedVariantFiles'],
    'cardArtAccepted':card_count,'cardArtNeedsRevision':sum(x['category']=='card-art' and x['artAcceptance']=='needs_revision' for x in items),
    'characterMastersRequired':master_total,'characterMastersAccepted':master_count,'characterMastersUnaccepted':master_missing,
    'heroMastersAccepted':3,'uiRequiredSystems':ui['requiredScreens'],'uiRequiredStates':ui_state_count,
    'uiLayoutAcceptedStates':ui['layoutAcceptedStates'],'uiFinalArtReadySystems':ui['finalArtReadyScreens'],
    'uiFinalArtReadyStates':ui_ready_count,'controlsAccepted':33,'controlStatesAccepted':81,
    'cardFrameStateFilesAccepted':15,'staticCardUIPortraitsAccepted':84,'cardPortraitAttackDerivativeAccepted':True,
    'acceptedActionNativePoses':sum(a['actualFrames'] for a in accepted_actions),
    'acceptedActionFrameOutputFiles':sum(x['kind']!='static_card_UI_portrait_derivative' for x in extras),'backgroundPlatesGenerated':6,
    'completeBoardPackagesAccepted':0,'requiredActions':action_total,'completeActionsAccepted':action_count,
    'completeActionsProduced':action_count,'remainingUnacceptedActions':actions_missing,'requiredFXSequences':fx_total,'acceptedFXSequences':fx_count,
    'wholeGameArtComplete':False,'readyForFinalSubmission':False,
    'countingNote':'用途变体包含复用/派生/适配与静态UI，不等于模型生成原画数；84个卡内肖像与动作帧另外列出，不重复增补清单行。'}
inv['summary']=summary;inv['updatedAt']=now;write(ROOT/'records/art-inventory.json',inv)

report={'checkedAt':now,'projectName':'灵符对弈','projectDirectory':str(ROOT),'summary':summary,'byCategory':cats,
    'fileAudit':'qa/delivery-file-audit.json','acceptedFileAuditErrors':0,'acceptedFileAuditWarnings':0,
    'uiReview':'qa/ui/state-layout-acceptance.json','animationReview':'qa/hero01-attack-art-acceptance.json',
    'animationReviews':[a['acceptanceRecord'] for a in accepted_actions],
    'animationPortraitDerivativeReview':'qa/hero01-attack-portrait-acceptance.json',
    'missingStaticUseCaseVariants':audit['unacceptedVariants'],
    'missingActions':[{'id':a['id'],'entityId':a['entityId'],'action':a['actionId'],'acceptanceStatus':a['acceptanceStatus'],'blockers':a['blockers']} for a in contract['actions'] if a not in accepted_actions],
    'currentExternalBlocker':generation.get('currentBlocker'),'generationEvidence':'logs/builtin-generation-latest.json',
    'functionalSourceRepository':None,'implementedFunctionsVerified':False,'allGameArtComplete':False,
    'git':{'targetRepository':None,'localResultsRepositoryInitialized':False,'committed':False,'pushed':False,'publishReady':False,
        'historicalBoundaryIncident':'logs/boundary-incident.json'},'unityValidation':'not_started'}
write(ROOT/'qa/current-delivery-audit.json',report)
write(ROOT/'qa/project-progress-latest.json',{'checkedAt':now,'summary':summary,'authoritativeAudit':'qa/current-delivery-audit.json','allGameArtComplete':False})
write(ROOT/'delivery/accepted-assets.json',{'generatedAt':now,'partialDelivery':True,'wholeGameArtComplete':False,'unityValidated':False,
    'acceptedInventoryUseCases':audit['checkedAcceptedFiles'],'separatelyAcceptedDerivativesAndActionFrames':extras,
    'acceptedFXManifests':fx_manifests,
    'note':'Only listed acceptance scopes are approved. Dependencies, source records and import data remain required. UI screens are design previews; recreate from separate controls/text/layouts next stage.'})
write(ROOT/'delivery/uncompleted-assets.json',{'recordedAt':now,'staticUseCases':audit['unacceptedVariants'],'actions':report['missingActions'],
    'currentBlocker':report['currentExternalBlocker'],'allGameArtComplete':False})

def cell(value):
    if isinstance(value,(dict,list)):return json.dumps(value,ensure_ascii=False,separators=(',',':'))
    return '' if value is None else str(value)
def csv_file(path,fields,rows):
    out=io.StringIO(newline='');w=csv.DictWriter(out,fieldnames=fields);w.writeheader()
    for row in rows:w.writerow({k:cell(row.get(k)) for k in fields})
    (ROOT/path).write_text(out.getvalue(),encoding='utf-8-sig',newline='')
flat=[]
for row in items:
    for v in row['variants']:
        flat.append({'resourceId':row['id'],'variantId':v['id'],'name':row['name'],'system':row['system'],'category':row['category'],
            'basis':row['basis'],'usage':row['usage'],'state':v['state'],'directions':row['directions'],'actions':row['actions'],
            'requestedSpecification':row['specification'],'actualCanvas':v.get('actualCanvas'),'outputPath':v['outputPath'],
            'actualOutputPath':v.get('actualOutputPath'),'production':v['production'],'artAcceptance':v['artAcceptance'],
            'layoutAcceptance':v.get('layoutAcceptance'),'sha256':v.get('sha256'),'sourceDesignPath':row.get('sourceDesignPath'),
            'processingRecord':v.get('processingRecord'),'generationRecord':v.get('generationRecord'),
            'qaEvidence':v.get('qaEvidence',row.get('qaEvidence')),'gaps':row['gaps'],'unityValidation':v['unityValidation']})
csv_file('records/art-inventory.csv',list(flat[0]),flat)
uirows=[x for x in items if x['category']=='ui-screen']
uiflat=[]
for row in uirows:
    for v in row['variants']:
        layout=read(ROOT/v['layoutRecord'])
        uiflat.append({'screenId':row['id'],'name':row['name'],'variantId':v['id'],'state':v['state'],
            'file':v['actualOutputPath'],'layoutRecord':v['layoutRecord'],'layoutAcceptance':v['layoutAcceptance'],
            'artAcceptance':v['artAcceptance'],'missingNativeArtDependencies':v.get('uncompletedNativeArtDependencies',[]),
            'textRegions':layout.get('texts',[]),'actions':layout['actions'],'businessLogicImplemented':False,'unityValidated':False})
csv_file('records/ui-inventory.csv',list(uiflat[0]),uiflat)
actionflat=[]
for a in contract['actions']:
    actionflat.append({'id':a['id'],'entityId':a['entityId'],'entityName':a.get('entityName'),'view':a['viewId'],'action':a['actionId'],
        'masterAssetId':a.get('masterAssetId'),'masterFile':(a.get('approvedMaster') or {}).get('file'),
        'targetDesign':a['designSpecification'],'actualFrames':a['actualFrames'],'actualDurationMs':a['actualDurationMs'],
        'durationsMs':a.get('frameDurationsMs'),'actualCanvas':a['actualOutputCanvas'],'actualAnchor':a['actualAnchor'],
        'sequence':a['rgbaSequence'],'atlas':a['atlas'],'sliceMap':a['sliceMap'],'preview':a['playbackPreview'],
        'portraitDerivative':a.get('portraitDerivative'),'acceptanceStatus':a['acceptanceStatus'],'generationRecord':a['generationRecord'],'blockers':a['blockers'],'unityValidation':'not_started'})
csv_file('records/character-actions.csv',list(actionflat[0]),actionflat)

def md(path,text):(ROOT/path).write_text(text,encoding='utf-8')
cat_table='| 类别 | 资源行 | 要求用途变体 | 已验收行 | 已验收变体 |\n|---|---:|---:|---:|---:|\n'+''.join(f'| {k} | {v["rows"]} | {v["requiredVariants"]} | {v["acceptedRows"]} | {v["acceptedVariants"]} |\n' for k,v in cats.items())
status=f'''# 灵符对弈 · 当前真实交付状态

核实时间：{now}。**整款游戏美术尚未完成，不能作为全量成品提交或Push。没有执行成果Git提交、推送或发布。**

本对话目录：`{ROOT.as_posix()}`。功能源码未提供；用户已授权按常规双人回合制构筑卡牌设计原创首发范围。所有功能为设计假设，不能声称已审计实现。正式名称“灵符对弈”，表现灵符召灵、法术、法器与双人对弈；不是世界探索MMO。

## 已落盘并通过对应范围检查

- Logo完整组合、透明横版/紧凑版、独立字标/图形、深浅背景适配、应用图标及启动/登录/加载摆放预览。摆放验收不代替场景原画验收。
- 独立原生卡牌插画通过 {card_count}/{card_total} 幅。收藏卡、衍生卡和后手系统法术“借气符”均列入卡图审计。
- UI共{ui['requiredScreens']}系统、{ui_state_count}张1920×1080状态图，布局通过{ui['layoutAcceptedStates']}张。{ui_ready_count}张通过静态美术验收，{ui_missing_count}张待专用原画替换与复查。独立控件、文本区域和设计跳转见布局记录。
- 通用控件33类81状态、三类卡框15状态、三类独立窗口遮罩、{card_back_count}款卡背和71个图标/卡面部件用途文件已通过各自验收。
- {master_count}张角色母图及{portrait_count}张透明半身肖像通过。84个256方卡内场上与法器肖像另列为裁切派生。
- {fx_count}项透明序列特效通过，包括{fx_list}。可检视 [实际速度播放](../previews/fx/index.html)。
- 沈青岚普通攻击1段标准2D动作：6个重绘姿势、1344方固定画布、650ms、单次、impact290ms。RGBA帧、4096×2736打包图集、映射、逐帧时长及实际速度明暗GIF齐全。另已完成512方卡内半身固定裁切派生，保持同一六帧时序，图集1568×1048，并实际查看512/128像素播放；不计作新增动作或新增模型原画。Unity仍未验证。
{''.join(f"- 新增通过的标准2D动作 {a['entityName']}·{'受击' if a['actionId']=='hurt' else a['actionId']}。{a['actualFrames']}个独立姿势，{a['actualDurationMs']}毫秒。 [验收记录](../{a['acceptanceRecord']})\n" for a in accepted_actions if a['actionId']!='attack')}
- Noto Sans SC变量字体、完整OFL授权和来源已交付；当前1242个使用字形覆盖检查通过，Unity/TMP变量字体导入仍待验证。

机器总表为{len(items)}行和{audit['requiredVariants']}个用途变体，已通过{accepted_rows}行及{accepted_variants}个用途变体。变体统计包括适配、复用和合成。{action_total}段角色动作独立计数，已通过{action_count}段，剩{actions_missing}段。

{cat_table}
## 明确未完成

1. 角色母图尚缺{master_missing}张，半身肖像尚缺{portrait_missing}个用途变体。逐项列于角色与资源清单。
2. {actions_missing}个角色动作待验收。沿用独立绘制关键姿势的标准2D方案。
3. {fx_total-fx_count}项透明序列特效待验收。
4. 完整棋盘包仍为0/6。已有6幅1672×941在制背景，1920×1080背景及桌面、前景、交互物件层仍待完成。
5. 专用展示、教学和开包场景，以及教学节点物件与牌包等仍待制作。UI仍有{ui_missing_count}张状态图待完成静态美术验收。

完整逐项缺口见 `delivery/uncompleted-assets.json`、`records/art-inventory.csv` 和 `records/character-actions.csv`。文件存在、布局通过、静态母图通过、动画通过和Unity验证分别记录，不相互替代。

## 当前生成状态

{generation_note} [本批调用证据](../logs/builtin-generation-latest.json)

## 检查与交接

{accepted_variants}个已验收用途变体已核对实际文件、尺寸、SHA与引用记录，错误和警告均为零。相关动作帧与84个派生肖像另按各自清单校验。详情见 [当前审计](../qa/current-delivery-audit.json) 和 [文件审计](../qa/delivery-file-audit.json)。

美术检视入口 `previews/index.html`，UI可直接本地打开 `previews/ui/index.html`。浏览器实际检查了248状态入口、卡牌到法术详情设计跳转、1920原图以1280×720显示、启动场景缺失标记；没有执行匹配、购买或对弈。

正式资源位于 `delivery`；总入口为 `delivery/project-art-manifest.json`，按 `delivery/accepted-assets.json` 的用途范围取用。未通过资源和预览不能混作成品。全部Unity验证为未开始，下一阶段事项见 `docs/unity-handoff.md`。成果GitHub账号、目标和提交要求未提供；整个公共根目录不归本项目成果管理。历史共享Git元数据边界事件保留在 `logs/boundary-incident.json`，不能宣称历史完全没有Git操作。
'''
md('docs/current-delivery-status.md',status)
md('docs/production-progress.md','# 制作进度与接续\n\n当前权威截点：'+now+'。\n\n'+
    f'总表{len(items)}行和{audit["requiredVariants"]}个用途变体。已验收{accepted_rows}行及{accepted_variants}变体。卡图{card_count}/{card_total}，母图{master_count}/{master_total}，动作{action_count}/{action_total}，特效{fx_count}/{fx_total}，完整棋盘0/6。整款游戏美术尚未完成。\n\n'+
    '[当前逐类进度与缺口](current-delivery-status.md) 为接续入口。 [文件审计](../qa/delivery-file-audit.json) · [总审计](../qa/current-delivery-audit.json) · [总机器表](../records/art-inventory.json)\n\n'+generation_note+'\n')
md('docs/art-inventory.md',f'''# 整款游戏美术总清单

更新：{now}。完整逐用途清单：[JSON](../records/art-inventory.json)、[CSV](../records/art-inventory.csv)。每条有功能、唯一ID、名称、依据、使用位置、状态/方向/动作、请求与实际规格、目标与实际输出、来源、哈希、验收和缺口。参考功能源码未提供，所有首发数量是本项目设计假设。

当前{len(items)}行和{audit['requiredVariants']}个要求用途变体。{accepted_rows}行及{accepted_variants}个变体通过验收，剩{len(items)-accepted_rows}行含{audit['requiredVariants']-accepted_variants}个未通过变体。{action_total}段角色动作另计，已通过{action_count}段。

{cat_table}
## 内容及补漏关系

108可收集卡=3流派各14灵侍+8法术+2法器，以及中立18灵侍+12法术+6法器；另12衍生灵侍、1张后手系统借气符，共121卡图。系统卡不进入收藏或合成。卡图及其84个静态卡内肖像不能替代独立透明母图与角色动作。

角色动作实体为3英雄、6教学敌手、60可收集灵侍和12衍生灵侍。{master_count}张母图通过验收。三类卡框分别有5状态和专用Alpha窗口遮罩。

六棋盘每套背景/桌面/前景/交互物件四层，按共同槽位和1920×1080规格验收；已有6张低于目标的背景不算六套场景完成。不采用旧主城65536/256分块合同。教学路线六节点是卡牌关卡选择，不是可行走世界。

MMO纸娃娃、跑图、8方向、宠物骑乘导航和3D模型不适用；召唤灵兽已经列入卡牌实体。当前仍有必需UI、母图、动作、场景、牌包与FX缺项，不能宣布全游戏完成。详见[当前缺口](current-delivery-status.md)。
''')
uit='| ID | 系统 | 状态 | 静态通过/要求 | 未完成原画依赖 |\n|---|---|---|---:|---|\n'
for row in uirows:
    deps=sorted({p for v in row['variants'] for p in v.get('uncompletedNativeArtDependencies',[])})
    uit+=f'| {row["id"]} | {row["name"]} | '+ ' / '.join(v['state'] for v in row['variants'])+f' | {sum(v["artAcceptance"]=="accepted" for v in row["variants"])}/{len(row["variants"])} | '+('、'.join(deps) or '无缺失依赖；Unity待验证')+' |\n'
md('docs/ui-inventory.md',f'''# UI功能与状态清单

更新 {now}。{ui['requiredScreens']}系统与{ui_state_count}状态，画布1920×1080。布局通过{ui['layoutAcceptedStates']}张，静态美术通过{ui_ready_count}张，完整系统通过{ui['finalArtReadyScreens']}个。 [状态清单](../delivery/ui/screen-manifest.json) · [CSV](../records/ui-inventory.csv) · [UI检视](../previews/ui/index.html)

启动→更新/公告→登录/地区/资料→主厅；主厅连接收藏/构筑、模式/匹配/换牌/战斗/结算、教学、商店/开包、任务/成就/排行/签到、好友/聊天/邮件、设置/帮助。新增卡组管理7状态和好友申请5状态已单列；后手换牌、法术/法器详情与设置选择器已覆盖。

{uit}
## 设计与运行的边界

整屏PNG是视觉布局与状态表达。控件资源、中文文本区域、字体/字号/色值/对齐、精确资源引用与设计跳转在各自layout.json；动态卡牌/筛选/数量通过dataBinding记录。仅与展示数据精确对应的跳转有nextDesignState，不能把切换示例图当作实际筛选或业务实现。

{ui_missing_count}个状态保留 in_review。完成专用图后需采用到对应画面并目检，画面与依赖SHA登记在 `records/ui-native-replacements-accepted.json`。功能联调留待Unity下一阶段。
''')
chart='| 实体 | 名称 | 母图 | 方向 | 动作 | 已验收/要求 |\n|---|---|---|---|---|---:|\n'
for e in contract['entities']:
    acts=[a for a in contract['actions'] if a['entityId']==e['id']];master=by_id[e['masterAssetId']]
    chart+=f'| {e["id"]} | {e["name"]} | {master["artAcceptance"]} | '+','.join(e['viewIds'])+' | '+','.join(a['actionId'] for a in acts)+f' | {sum(a in accepted_actions for a in acts)}/{len(acts)} |\n'
md('docs/character-action-inventory.md',f'''# 角色、方向与动作清单

更新 {now}。81实体、{master_total}张必需透明母图和{action_total}段动作。母图{master_count}张通过，剩{master_missing}张。动作{action_count}段通过，剩{actions_missing}段。标准2D动作采用独立重绘的关键姿势。

每个动作的母图、方向、建议帧数/节奏、实际帧数/时长、固定画布、定位、序列/图集/映射/预览、来源和验收见 [动作合同](../animations/action-contract.json) 与 [411行CSV](../records/character-actions.csv)。建议帧数不表示已经制作；母图或卡内静态裁片通过不表示动作通过。

{chart}
首个通过动作使用全身front3q表现，6帧1344方、650ms，实际锚点[715,1252]，不能用全局卡内胸点覆盖。规范变量时长[100,120,70,100,120,140]，impact290ms。另已完成同动作512方半身固定裁切派生，Pivot为UI视窗中心(0.5,0.5)，不使用全身脚点；实际播放/明暗底检查见qa/hero01-attack-portrait-acceptance.json，不计新增动作。其他实体后续逐动作实看身份、持械、发力/恢复、循环、透明边缘与实际速度，再独立验收。
''')

# Preserve the required rule file as a reference, not an active local instruction file.
source=ROOT.parent/'AGENTS.md';target=ROOT/'references/art/root-AGENTS.source.md'
shutil.copyfile(source,target)
write(ROOT/'records/reference-rule-snapshot.json',{'copiedAt':now,'source':str(source),'file':rel(target),'sha256':sha(target),
    'referenceOnly':True,'originalReadOnly':True,'projectSpecificUserRulesTakePrecedence':True,
    'note':'仅保留交接参考；旧地图合同、旧项目进度、上传者与共享Git管理不继承为本项目范围。'})
md('delivery/README.md','''# 本阶段局部正式资源与待完成资源

整款游戏美术尚未完成。当前通过范围与逐文件SHA见 [accepted-assets.json](accepted-assets.json)，未完成项见 [uncompleted-assets.json](uncompleted-assets.json)。目录中存在的画面/在制资产不能一概视为已通过。

Logo位于branding，卡图、卡背与卡内肖像位于cards，控件和状态图位于ui，母图与半身肖像位于characters。角色逐帧动画位于animations，透明特效序列位于fx，中文授权字体位于fonts。

UI整屏是设计预览，正式接入由独立控件、文本、布局和引用组成。全部Sprite/九宫格/切片/Pivot/PPU建议需下一阶段Unity实测。未搭建Unity工程或业务代码。正式资源与源码/工具参考克隆分目录，未提交或Push。
''')
md('README.md',f'''# 灵符对弈 · 独立美术制作

**整款游戏美术尚未完成，未提交或Push。** 本对话唯一制作目录为 `{ROOT.as_posix()}`。公共根目录与其他任务资料只读，所有制作和交接在本目录内完成。当前核实：{now}。

正式名“灵符对弈”，英文短名Talisman Duel，稳定标识lingfu-duiyi。以灵符召灵、施法、法器和双人回合对弈为核心；[命名依据](docs/naming.md)。用户没有功能GitHub地址，已授权按常规构筑卡牌设计原创首发范围并记录全部假设；未克隆功能源码，分支、提交、实现状态均未知。[玩法研究](docs/gameplay-research.md) · [内容合同](config/content-scope.json)。

## 当前可查看的成果

- [总预览入口](previews/index.html) · [53系统248张UI状态](previews/ui/index.html) · [{card_count}幅独立卡图](previews/cards/index.html)
- [正式Logo](delivery/branding/README.md)：透明组合、独立字标/图形、横版/紧凑版/深浅适配、应用图标与三种摆放预览。
- 通用控件33类81状态、三类卡框15状态、71图标及卡面部件用途文件、84个静态卡内肖像；均有真实文件和来源记录。
- {master_count}张透明人物母图、{portrait_count}张半身肖像、{action_count}段角色动作及{fx_count}项特效通过验收。 [动作包](delivery/animations/hero-01/front3q/attack/README.md) · [特效播放](previews/fx/index.html)

完整进度为{len(items)}资源行及{audit['requiredVariants']}用途变体，其中{accepted_rows}行和{accepted_variants}变体通过。卡图{card_count}/{card_total}，母图{master_count}/{master_total}，动作{action_count}/{action_total}，特效{fx_count}/{fx_total}，完整棋盘0/6。UI布局通过{ui['layoutAcceptedStates']}张，静态美术通过{ui_ready_count}张。

## 接手续读

1. [当前真实状态与具体缺口](docs/current-delivery-status.md) · [核验JSON](qa/current-delivery-audit.json) · [本批生成证据](logs/builtin-generation-latest.json)
2. [美术总清单](docs/art-inventory.md)：[机器JSON](records/art-inventory.json)、[754行CSV](records/art-inventory.csv)。
3. [UI清单](docs/ui-inventory.md)、[248行CSV](records/ui-inventory.csv)、[静态布局与验收](qa/ui/state-layout-acceptance.json)。
4. [81实体与动作方向](docs/character-action-inventory.md)、[411行动作CSV](records/character-actions.csv)、[直接2D制作合同](docs/action-production.md)。
5. [来源与项目关联](docs/image-reference-associations.md)、[逐图索引](records/image-provenance-index.json)、[本项目图像配置](config/image-generation.json)、[型号证据边界](docs/model-evidence-audit.md)。
6. [资源规格](docs/resource-specifications.md)、[Unity下一阶段事项](docs/unity-handoff.md)、[当前局部正式资源入口](delivery/README.md)。

## 目录与边界

`references/game`功能研究资料（无源码）；`references/agent-sprite-forge`固定commit必要文档副本（clone未成功）；`references/art`实际风格参考/规则快照；`branding`Logo母版设计；`art`当前原画与状态设计；`animations`动作合同与有效来源；`delivery`按验收索引取用的正式资源；`previews/qa`预览与检查；`docs/records/config/prompts/scripts/logs`说明、来源、配置、提示词、加工与日志。

没有搭建Unity工程、C#、Animator、Prefab或业务功能。引擎显示、压缩、播放控制和业务联调留待下一阶段。新增配置与关联只写本项目，未改根README/AGENTS或共享配置；未提交、推送或发布。早期失败clone的共享Git元数据边界事件保留在 [记录](logs/boundary-incident.json)，不宣称历史完全没有Git操作。成果远端仍待用户后续提供，公共根目录不是本项目成果仓库。
''')
md('docs/image-reference-associations.md',f'''# 来源与项目关联

本地项目：`{ROOT.as_posix()}`。正式名灵符对弈；标识lingfu-duiyi。核实截点：{now}。当前功能、风格、动作方法与成果提交分别管理。

## 功能依据

用户明确没有GitHub地址，已授权按《炉石传说》常规双人回合制构筑卡牌范围推进并记录假设。地址/分支/提交未提供，`references/game`未克隆源码，不声称审计既有实现。[玩法研究](gameplay-research.md)保存公开官方功能资料；[首发合同](../config/content-scope.json)是本项目设计假设，非原作全部历史内容复刻。

## 原美术参考资料，只读

已实际阅读 `D:/work/image/AGENTS.md`、根README接手说明及其 `docs/WUXING_QITAN_HANDOFF.md`，`docs/QDAO_ART_DIRECTION.md`、`docs/IMAGE_MODEL_POLICY.md`、`config/image-generation.json`、`designs/README.md`、`docs/AI_DESIGN_TOOLS_SETUP.md`；邮件目录README/UI_SPEC和组队目录README。指定 `qdao_ui_redesign_v5/UI_SPEC.md` 当前缺失，未从旧Git恢复。旧任务进度、业务数据、主城地图尺寸/上传分工不继承为本项目合同。

| 原有路径 | 本项目位置/使用位置 | 关联类型与证据 |
|---|---|---|
| designs/mail-ui-v1/01-mail-event.png | references/art/mail-ui.png；Logo、UI、卡图、角色生成参考 | 风格参考；实际查看原图并在相应内置调用中实际附图，逐图记录引用SHA |
| designs/team-ui-v2/team-ui-v2.png | references/art/team-ui.png；同上 | 风格参考；实际查看，非只在提示词提及文件名 |
| designs/team-ui-v2/unity-slices/manifest.json及png | references/art/team-slices-source-manifest.json；delivery/ui/controls | 直接复用及改造；27个初始用途记录见records/ui-reuse.json，当前33类81状态见正式manifest。只在本项目修复原切片中的纸面拼接痕迹和状态，未回写来源 |
| 原AGENTS.md | references/art/root-AGENTS.source.md | 交接规则快照；来源/当前SHA见records/reference-rule-snapshot.json，不作为新增活动AGENTS文件 |

其他人物风格参考的实际路径与副本见 `references/art/character-style.png.processing.json`。后续图像加工和采用位置由 `records/image-provenance-index.json`、逐文件侧车与动作animation.json追溯，不将复用/裁切当作本项目新模型绘制。

原美术仓库当前本地origin配置为 `https://luyuacpp.visualstudio.com/image/_git/image`，它是Azure DevOps地址，不能称为已核实GitHub对应仓库。只读配置证据见 `records/art-reference-local-remote-evidence.json`；远端实际内容及历史来源均未核验。此地址不是本项目成果目标。早期失败clone触发共享FETCH_HEAD边界事件，保留 `logs/boundary-incident.json`，后续没有为补救而修改共享HEAD/index/refs，也未提交/推送。

## 动作方法来源

[agent-sprite-forge](https://github.com/0x0funky/agent-sprite-forge)，main固定提交 `5324342fdfab72430f4e9604f3fe427009f8596d`，上游0.4.0。完整clone未成功，HTTP只读取得13份必要文档及MIT许可，位于 `references/agent-sprite-forge`。已读README、generate2dsprite/video2dsprite说明、母图/动作规划/配准/导出/检查/已知限制；完整证据见 [工具核实](motion-reference-audit.md)。

关联类型为流程参考：母图身份锁定、每动作独立、固定画布、逐帧检查、实际速度、透明序列/图集/元数据。用户已改用直接几帧的标准2D方案，视频不是前置，不采用上游像素人物、默认尺寸、八方向或Godot接入证明。

## 字体与图像入口

Noto Sans SC来自Google Fonts官方固定提交 `6c1dbe27dcf7d817d4b62cec033ba77fa8e2a5ec`，未修改TTF及完整OFL许可在 `delivery/fonts`；来源 `records/font-source.json`。字体是授权直接使用，不是AI生成。Unity/TMP待验证。

本项目图像目标在 `config/image-generation.json` 维护。官方配置核实证据见 `docs/model-evidence-audit.md`。宿主管理入口未公开调用型号及画质，逐图保存目标、实参、返回证据和源图哈希。完整索引见 `records/image-provenance-index.json`。

## 成果目标

GitHub账号、目标地址、提交要求：待用户后续提供。当前本项目未初始化成果Git仓库，未commit/Push/发布，不能默认使用上级美术仓库远端。参考文档/完整工具或游戏源码克隆不混入正式运行交付；规则快照与两张风格参考按交接用途保留。
''')
print({'rows':len(items),'variants':audit['requiredVariants'],'acceptedRows':accepted_rows,'acceptedVariants':accepted_variants,
    'extraStaticCardUIPortraits':84,'acceptedNativeActionPoses':summary['acceptedActionNativePoses'],
    'acceptedActionFrameOutputPNGs':summary['acceptedActionFrameOutputFiles'],'unacceptedActions':actions_missing,
    'allGameArtComplete':False,'statusDocument':str(ROOT/'docs/current-delivery-status.md')})
