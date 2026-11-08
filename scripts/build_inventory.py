from pathlib import Path
import json
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
NAME = '灵符对弈'
if (ROOT/'records/art-inventory.json').exists():
    raise SystemExit('Inventory already initialized; update existing records without resetting production or acceptance states.')
items=[]

def add(rid,name,system,category,path,size=(512,512),alpha=True,variants=None,entity=None,notes='',basis='project_design_assumption',nine=None,preview=None):
    spec={'requestedCanvas':list(size),'actualNativeCanvas':None,'format':'PNG','colorSpace':'sRGB','alphaRequired':alpha,'noUpscaleClaim':True,'unitySpriteType':'Single','pivotNormalized':[0.5,0.5],'ppuSuggested':100,'filterSuggested':'Bilinear','wrapSuggested':'Clamp','mipmapsSuggested':False,'nineSliceBorderLBRTPixels':nine}
    vs=[]
    for state in (variants or ['default']):
        vp=Path(path)
        statepath=str(vp.with_name(vp.stem+'--'+state+vp.suffix)).replace('\\','/') if state!='default' else path
        vs.append({'id':rid+'::'+state,'state':state,'outputPath':statepath,'production':'not_started','artAcceptance':'not_reviewed','unityValidation':'not_started','actualCanvas':None,'sha256':None,'generationRecord':None})
    items.append({'id':rid,'name':name,'system':system,'category':category,'entityId':entity,'basis':basis,'evidence':['docs/gameplay-research.md','config/content-scope.json'],'quantity':len(vs),'usage':notes or system,'specification':spec,'sourceDesignPath':None,'formalOutputPath':path,'previewPath':preview or 'previews/'+category+'/'+rid+'.png','production':'not_started','artAcceptance':'not_reviewed','unityValidation':'not_started','variants':vs,'directions':['front_3q'] if entity else [],'actions':[],'gaps':['待实际制作','待逐项美术验收','待Unity下一阶段接入验证']})

# Branding: transparent assets and independent adaptations.
for rid,label,file,size in [
('brand-001','组合Logo横版浅背景适配','logo-horizontal-light.png',(2048,1024)),('brand-002','组合Logo横版深背景适配','logo-horizontal-dark.png',(2048,1024)),
('brand-003','组合Logo紧凑版浅背景适配','logo-compact-light.png',(1536,1536)),('brand-004','组合Logo紧凑版深背景适配','logo-compact-dark.png',(1536,1536)),
('brand-005','独立名称字标浅背景适配','wordmark-light.png',(2048,768)),('brand-006','独立名称字标深背景适配','wordmark-dark.png',(2048,768)),
('brand-007','独立图形标志浅背景适配','symbol-light.png',(1024,1024)),('brand-008','独立图形标志深背景适配','symbol-dark.png',(1024,1024)),
('brand-009','应用图标','app-icon.png',(1024,1024)),('brand-010','启动摆放预览','placement-startup.png',(1920,1080)),
('brand-011','登录摆放预览','placement-login.png',(1920,1080)),('brand-012','加载摆放预览','placement-loading.png',(1920,1080))]:
    add(rid,label,'branding','branding','delivery/branding/'+file,size,not rid in ['brand-009','brand-010','brand-011','brand-012'],basis='explicit_user_requirement')

# Every applicable UI screen; states are required artwork reviews, not simulated network functions.
screens=[
('启动','startup',['default'],'启动→更新检查；固定美术字仅Logo'),
('更新与维护','updater',['checking','progress','complete','network_error','maintenance','unsupported'],'更新状态/重试/维护说明/返回'),
('公告列表','announcement',['list','selected','empty','error'],'列表→详情→关闭'),
('登录','login',['default','submitting','failure','agreement_required'],'账号输入/协议/登录反馈/返回'),
('地区选择','region',['list','selected','maintenance'],'登录地区配置；不增加MMO分服'),
('账号资料创建','profile_create',['editing','invalid_name','avatar_select','confirm','success'],'昵称/头像；不增加可行走角色捏脸'),
('账号资料','profile',['default','edit','avatar_select','error'],'账号信息/展示头像/返回'),
('主厅','hall',['default','new_player','reward_badge'],'对战/收藏/教学/牌包/任务/商店/社交入口'),
('英雄与流派选择','hero_select',['list','selected','locked','unlock_detail'],'三英雄选择/能力说明/未解锁'),
('卡牌收藏','collection',['list','filtered','search_empty','not_owned','error'],'筛选/搜索/卡牌详情/卡组入口'),
('卡牌详情','card_detail',['owned','not_owned','token','rarity','craftable','insufficient'],'放大卡图/规则/数量/来源/合成分解'),
('合成确认','craft',['confirm','insufficient','pending','success','failure'],'合成数量与消耗/确认取消/回执'),
('分解确认','disenchant',['confirm','protected','pending','success','failure'],'保留卡组引用提示/批量数量/结果'),
('卡组列表','deck_list',['list','empty','selected','limit_reached'],'创建/复制/重命名/删除/选择'),
('卡组编辑','deck_editor',['editing','full','incomplete','copy_limit','hero_conflict','unsaved'],'30卡位/费用曲线/英雄限制/保存返回'),
('卡组检查弹窗','deck_validation',['valid','missing_cards','invalid_count','incompatible'],'问题列表/定位卡牌/确认返回'),
('对战模式','play_mode',['casual','ranked','practice','locked'],'普通/排位/练习；不含自走棋'),
('匹配','matchmaking',['searching','cancel','found','timeout','network_error'],'队列/取消/匹配成功/重试'),
('对手介绍','versus',['default'],'双方英雄与卡组标识/转入换牌'),
('起手换牌','mulligan',['selecting','selected','confirmed','waiting'],'保留/替换/确认/等待'),
('对战主界面','battle',['player_turn','opponent_turn','resource_shortage','hand_full','board_full','turn_timeout','fatigue'],'英雄生命/灵气/手牌/灵侍/法器/结束回合/日志'),
('对战目标选择','targeting',['valid','invalid','cancel'],'攻击/法术目标合法与非法/取消'),
('对战选择卡牌','choice',['three_choices','selected','confirm'],'检索/发现类三选一；具体内容以原创卡定义'),
('战斗记录','battle_history',['list','expanded','empty'],'最近动作/卡牌/目标回看'),
('战斗菜单','battle_menu',['default','concede_confirm'],'设置/规则/认输确认/返回战斗'),
('对战结算','battle_result',['victory','defeat','draw','rank_up','rank_down','reward'],'胜负/段位/任务进度/奖励/返回'),
('教学关卡图','lesson_map',['available','locked','completed'],'六节点选关/解锁路径/已通关'),
('教学关卡详情','lesson_detail',['unlocked','locked','completed','replay'],'敌手/目标/奖励/开始/返回'),
('商店列表','shop',['list','selected','sold_out','empty','error'],'牌包/外观商品/详情/货币'),
('商品详情','product_detail',['available','limited','owned','insufficient'],'物品内容/价格/限购/预览'),
('购买确认','purchase',['confirm','insufficient','pending','success','failure'],'购买数量/总价/确认取消/结果'),
('牌包仓库','pack_inventory',['list','empty','selected'],'已拥有牌包/选包/前往商店'),
('开包','pack_open',['sealed','opening','reveal','skip'],'开包状态与跳过；动态需真实序列帧验收'),
('开包结果','pack_result',['five_cards','new_card','duplicate','rarity_highlight'],'五张卡结果/新卡/重复/收藏返回'),
('任务列表','quests',['daily','weekly','progress','claimable','claimed','empty'],'进度/详情/领取/已领取'),
('任务详情','quest_detail',['progress','completed','claimed','expired'],'目标/奖励/跳转/领取反馈'),
('成就','achievements',['categories','progress','claimable','claimed','locked'],'分类/详情/条件/奖励领取'),
('排行','leaderboard',['list','self','unranked','loading','error'],'排行榜/自身名次/资料/刷新'),
('赛季奖励','season_rewards',['progress','preview','claimable','claimed'],'段位/奖励预览/赛季结算/领取'),
('好友列表','friends',['online','offline','empty','search','search_empty','blocked'],'好友/申请/邀请对战/私聊/移除'),
('好友资料','friend_profile',['default','online','offline','challenge_unavailable'],'头像/段位/邀请/返回'),
('好友申请与约战','friend_invite',['incoming','outgoing','accepted','declined','expired','busy'],'添加/接受拒绝/约战结果'),
('聊天','chat',['conversation','empty','sending','send_failure','muted'],'私聊/表情/重发；无MMO世界喊话'),
('邮件列表','mail',['unread','read','reward','claimed','expired','empty'],'分类/列表/一键领取/清理已读'),
('邮件详情','mail_detail',['attachment','notification','claimable','claimed','expired','claim_error'],'正文与动态文本/附件/领取/删除保护'),
('设置','settings',['sound','graphics','controls','language','confirm_reset'],'声音/画面/操作/语言/帮助/退出确认'),
('帮助与规则','help',['categories','article','search','no_results'],'规则/关键字/教学说明/返回'),
('新手引导','tutorial',['highlight','dialogue','gesture','completed','skip_confirm'],'聚焦遮罩/导师/操作提示/跳过'),
('断线与重连','reconnect',['lost','reconnecting','restored','failed','opponent_left'],'状态/重试/恢复结果/退出'),
('通用弹窗','dialog',['info','confirm_cancel','quantity','condition_shortage','locked','error','success'],'标题正文/主次按钮/数量步进/反馈'),
('通用通知','notification',['toast','badge','reward_toast','network_banner','loading'],'短提示/红点/奖励提示/加载遮罩')
]
for i,(label,slug,states,flow) in enumerate(screens,1):
    add(f'ui-{i:03}',label,'ui/'+slug,'ui-screen',f'delivery/ui/screens/{slug}.png',(1920,1080),False,states,notes=flow,basis='project_design_assumption',preview=f'previews/ui/{slug}/contact-sheet.png')

# Common independent UI controls, kept text-free.
controls=[
('panel_main','主窗米白玉绿金边',(1024,768),['default'],[96,96,96,96]),('panel_modal','通用弹窗底板',(768,512),['default'],[72,72,72,72]),
('panel_tooltip','提示纸面',(512,256),['default'],[32,32,32,32]),('title_plaque','玉绿标题牌',(640,160),['default'],[80,32,80,32]),
('button_primary','主要按钮',(480,144),['normal','pressed','selected','disabled'],[64,36,64,36]),('button_secondary','次要按钮',(480,144),['normal','pressed','selected','disabled'],[64,36,64,36]),
('button_danger','危险操作按钮',(480,144),['normal','pressed','disabled'],[64,36,64,36]),('button_icon','方形图标按钮',(128,128),['normal','pressed','selected','disabled'],[24,24,24,24]),
('tab_horizontal','横向页签',(320,112),['normal','pressed','selected','disabled'],[48,28,48,28]),('tab_vertical','侧边页签',(256,128),['normal','pressed','selected','disabled'],[40,32,40,32]),
('list_row','通用列表行',(960,144),['normal','hover','selected','disabled'],[48,36,48,36]),('input_field','输入框',(640,128),['normal','focused','invalid','disabled'],[40,32,40,32]),
('checkbox','勾选框',(96,96),['off','on','disabled'],None),('radio','单选框',(96,96),['off','on','disabled'],None),('toggle','开关',(192,96),['off','on','disabled'],None),
('slider_track','滑条轨道',(640,64),['normal','disabled'],[24,16,24,16]),('slider_handle','滑条玉珠',(96,96),['normal','pressed','disabled'],None),
('scroll_track','滚动轨道',(64,512),['default'],[16,24,16,24]),('scroll_handle','滚动柄',(64,160),['normal','pressed'],[16,24,16,24]),
('progress_frame','进度槽',(960,80),['default'],[32,20,32,20]),('progress_fill','进度填充',(960,80),['default'],[32,20,32,20]),
('item_slot','奖励物品槽',(160,160),['normal','selected','locked','disabled'],[24,24,24,24]),('avatar_frame','头像框',(256,256),['normal','selected','offline','locked'],None),
('rank_plaque','段位牌',(256,320),['default'],None),('notification_dot','通知红点',(64,64),['default'],None),('close','关闭图形',(96,96),['normal','pressed','disabled'],None),
('back','返回图形',(96,96),['normal','pressed','disabled'],None),('stepper_minus','数量减',(96,96),['normal','pressed','disabled'],None),('stepper_plus','数量加',(96,96),['normal','pressed','disabled'],None),
('choice_outline','选中轮廓',(512,768),['selected','invalid'],[24,24,24,24]),('separator','金细分隔线',(960,16),['default'],[8,4,8,4]),
('mask_dim','半透明遮罩',(16,16),['default'],None),('focus_cutout','引导聚焦框',(512,512),['default'],[40,40,40,40])]
for i,(slug,label,size,states,border) in enumerate(controls,1):
    add(f'ctrl-{i:03}',label,'ui/common','ui-control',f'delivery/ui/controls/{slug}.png',size,True,states,notes='无字独立控件；复用位置见UI清单；Border为制作目标，实际交付后须像素复验。',nine=border)

# Original collectible card identities; titles are production content assumptions, not sourced game data.
sets={
'f01':{'name':'剑修','minion':['听风剑童','青竹剑客','松纹剑侍','踏云女侠','桃木剑灵','归雁剑士','霜眉剑师','双剑小师妹','护山石狮','游峰剑鹤','藏锋老道','晨星剑狐','御风剑主','问心剑仙'],'spell':['清风一剑','踏叶追锋','回雪剑阵','收剑养气','剑意护身','落霞连斩','万竹听风','太清归一'],'relic':['青竹剑匣','松纹桃木剑']},
'f02':{'name':'符师','minion':['朱砂符童','摇铃小师妹','巡山纸鹤','抱符灵狐','云笺使者','墨眉判官','灯穗小仙','执印玄龟','纸甲卫士','踏罡符师','镇岳符将','星斗铃灵','天书守卷人','紫府符宗'],'spell':['引雷符','护心符','缚灵符','清净符','纸鹤传书','借风换位','五雷正法','太极封阵'],'relic':['朱砂符笔','星纹法铃']},
'f03':{'name':'丹修','minion':['采露药童','小炉灵','白眉药师','抱罐小熊','青瓷丹灵','灵芝小仙','背篓药婆','护炉石傀','百草鹿','流火丹侍','醉葫芦仙','云顶丹鹤','九转炉君','长生丹祖'],'spell':['回春露','培元丹','清毒散','引炉火','百草同心','玉液还灵','三昧丹火','九转归元'],'relic':['玉葫芦','三足青炉']},
'neutral':{'name':'中立','minion':['青石小龟','桃花狸','送信雀','竹篓小狸','赶集小道','山门石灵','云朵绵羊','灯笼团子','护院木偶','寻宝小鼬','太极小熊','荷叶青蛙','月桂玉兔','河灯水灵','守桥老翁','巡夜小虎','云海幼龙','镇山灵狮'],'spell':['灵气吐纳','投桃报李','引路灯','竹叶传声','云开见月','回风拂尘','山泉洗心','相逢赠礼','天降灵雨','仙音入梦','斗转星移','万象归宁'],'relic':['竹叶护符','桃木如意','青瓷香炉','玉珠手串','云纹罗盘','葫芦灯']}}
for faction,data in sets.items():
    for kind in ['minion','spell','relic']:
        for idx,title in enumerate(data[kind],1):
            entity=f'collectible-{faction}-{kind}-{idx:02}'
            add('card-'+entity,title,'cards/'+data['name'],'card-art',f'delivery/cards/art/{entity}.png',(1024,1024),False,entity=entity if kind=='minion' else None,notes=f'{data["name"]}可收集{kind}；无卡框/数字/规则文字原画；卡面与场上肖像同源。实体ID {entity}。')
            items[-1]['card']={'cardId':entity,'factionId':faction,'type':kind,'collectible':True,'rulesStatus':'needs_original_rules_definition','ruleDataSource':'config/content-scope.json'}
            if kind=='minion': items[-1]['actions']=['idle','enter','attack','hurt','exit']
for idx,title in enumerate(['竹剑残影','护身纸人','灵火团','青木芽灵','小雷灵','丹炉火童','云中小鹤','桃花小妖','召来石卫','太极纸虎','药香灵蝶','星砂灯灵'],1):
    entity=f'token-{idx:02}'
    add('card-'+entity,title,'cards/token','card-art',f'delivery/cards/art/{entity}.png',(1024,1024),False,entity=entity,notes='不可收集衍生灵侍，独立原画；召唤关系在原创卡规则确定后回填。')
    items[-1]['card']={'cardId':entity,'factionId':'token','type':'minion','collectible':False,'rulesStatus':'needs_summon_mapping'}
    items[-1]['actions']=['idle','enter','attack','hurt','exit']

# Card components, skins, portraits, and boards.
for i,(slug,label) in enumerate([('minion','灵侍卡框'),('spell','法术卡框'),('relic','法器卡框')],1):
    add(f'card-frame-{i:02}',label,'cards/frame','card-component',f'delivery/cards/components/frame-{slug}.png',(768,1088),True,['normal','selected','unplayable','targeted','locked'],notes='图文分离；主画框约[64,96,640,512]，最终以实际原画确定。')
for i,label in enumerate(['剑修','符师','丹修','中立'],1):
    add(f'card-badge-{i:02}',label+'流派徽记','cards/faction','card-component',f'delivery/cards/components/faction-{i:02}.png',(256,256),True)
for i,label in enumerate(['素品','灵品','仙品','天品'],1):
    add(f'card-rarity-{i:02}',label+'稀有度宝石','cards/rarity','card-component',f'delivery/cards/components/rarity-{i:02}.png',(192,192),True)
for i,label in enumerate(['默认云纹','剑竹','符铃','丹炉'],1):
    add(f'card-back-{i:02}',label+'卡背','cards/back','card-component',f'delivery/cards/components/card-back-{i:02}.png',(768,1088),False)
for i,label in enumerate(['费用灵气珠','攻击桃木剑','生命玉葫芦','法器耐久','卡牌遮罩','场上灵侍框','护身罩','已攻击标记','沉睡标记','法器槽'],1):
    add(f'card-common-{i:02}',label,'cards/common','card-component',f'delivery/cards/components/common-{i:02}.png',(256,256),True)
heroes=[('沈青岚','剑修；年轻男，束黑发，青蓝短道袍，桃木剑，沉稳圆脸'),('苏小铃','符师；年轻女，黑双髻，象牙白/玉绿道袍，朱砂符纸，活泼圆眼'),('胡百草','丹修；矮胖白眉老者，米白/暖绿道袍，玉葫芦与丹炉，亲切')]
for i,(title,identity) in enumerate(heroes,1):
    entity=f'hero-{i:02}'
    add('master-'+entity,title+'母图','characters/hero','character-master',f'delivery/characters/{entity}/master.png',(1536,1536),True,entity=entity,notes=identity+'；需正面略3/4同一身份，不镜像法器持侧。')
    items[-1]['actions']=['idle','enter','cast','hurt','victory','defeat']
    add('portrait-'+entity,title+'英雄肖像','characters/hero','portrait',f'delivery/characters/{entity}/portrait.png',(768,896),True,entity=entity,notes='由通过母图派生，派生关系与裁切矩形须记录。')
    add('power-'+entity,title+'英雄能力图标','characters/hero','icon',f'delivery/characters/{entity}/power.png',(256,256),True)
for i,(title,identity) in enumerate([('守门小道','青衣少年，门规卷轴'),('竹影剑客','高瘦女子，竹纹剑匣'),('云铃符师','圆脸中年女道，青玉铃'),('赤炉药翁','胖老翁，红陶小炉'),('雷台守将','敦实石灵，云雷护肩'),('星坛掌教','白发女道，星纹拂尘')],1):
    entity=f'enemy-{i:02}'
    add('master-'+entity,title+'教学敌手母图','characters/enemy','character-master',f'delivery/characters/{entity}/master.png',(1536,1536),True,entity=entity,notes=identity+'；原创独立身份，教学阶段敌手与关卡一一对应。')
    items[-1]['actions']=['idle','enter','attack','hurt','defeat']
    add('portrait-'+entity,title+'教学敌手肖像','characters/enemy','portrait',f'delivery/characters/{entity}/portrait.png',(768,896),True,entity=entity,notes='同母图裁切，不能另造脸型。')
for i,(title,identity) in enumerate([('引路童','教程引导，玉绿短袍小道童'),('牌铺掌柜','商店，米白胖掌柜'),('云笺信使','邮件，双髻少女纸鹤'),('山门执事','任务，短须中年道士')],1):
    add(f'npc-{i:02}',title,'characters/npc','portrait',f'delivery/characters/npc-{i:02}/portrait.png',(768,896),True,variants=['normal','happy','concerned'],entity=f'npc-{i:02}',notes=identity+'；三种独立表情图，非动画。')
boards=['天游道院','桃溪渡','竹海丹房','云台雷阁','霜松剑坪','太虚星坛']
for i,title in enumerate(boards,1):
    for layer,label,alpha in [('background','远景背景',False),('table','对战桌面',True),('foreground','前景遮挡',True),('props','交互装饰',True)]:
        add(f'board-{i:02}-{layer}',title+label,'scenes/board','board-layer',f'delivery/scenes/board-{i:02}/{layer}.png',(1920,1080),alpha,notes='固定俯视桌面；双方各7灵侍位、上下英雄、手牌扇区、左右法器与灵气区不被遮挡。六棋盘使用相同逻辑槽位。')
for i,(slug,label) in enumerate([('login','登录仙山牌亭'),('hall','主厅云台牌阁'),('loading','加载纸鹤云海'),('lesson_map','六节点教学路线'),('pack','开包玉台'),('result','结算云纹底景')],1):
    add(f'scene-{i:02}',label,'scenes/display','scene-background',f'delivery/scenes/{slug}/background.png',(1920,1080),False,notes='展示背景无烘焙动态文案，Logo独立叠放；教学图是节点选择图，不是可行走世界地图。')
for i,label in enumerate(['关卡节点','路径线','锁定封印','完成玉印','当前节点光环','关卡奖励箱'],1):
    add(f'lesson-prop-{i:02}',label,'scenes/lesson','map-prop',f'delivery/scenes/lesson_map/prop-{i:02}.png',(256,256),True,variants=['default'] if i!=1 else ['available','selected','locked','completed'])

# Reusable inventory icons, no external business data.
icons=['金币','灵尘','牌包','经验','段位积分','剑修','符师','丹修','中立','灵侍','法术','法器','攻击','生命','灵气','耐久','护身','隐形','封术','冻结','中毒','回血','增攻','减攻','抽牌','弃牌','召唤','离场','回手','检索','任务','成就','好友','聊天','邮件','设置','帮助','收藏','构筑','排行榜','商店','教学','胜利','失败','平局','锁定','已完成','已领取','断线','重连']
for i,label in enumerate(icons,1):
    add(f'icon-{i:03}',label,'ui/icons','icon',f'delivery/ui/icons/icon-{i:03}.png',(256,256),True)
for i,label in enumerate(['初识','炼气','筑基','金丹','元婴','化神'],1):
    add(f'rank-{i:02}',label+'段位徽章','rank','badge',f'delivery/ui/rank/rank-{i:02}.png',(512,512),True,variants=['normal','achieved'])
for i,label in enumerate(['无卡牌','无卡组','无邮件','无好友','无任务','无搜索结果','未解锁','网络异常'],1):
    add(f'empty-{i:02}',label+'空态插画','ui/empty','ui-illustration',f'delivery/ui/empty/empty-{i:02}.png',(512,384),True)
for i,label in enumerate(['基础牌包','剑竹牌包','符铃牌包','丹炉牌包'],1):
    add(f'pack-{i:02}',label,'packs','prop',f'delivery/packs/pack-{i:02}.png',(768,896),True,variants=['sealed','open_shell'],notes='开包动态另列FX，壳体状态不是动作序列。')

# Real sequences; frame count is an authoring target until source motion has passed review.
fxs=[('draw','抽牌云气',True),('play_minion','灵侍入场',False),('spell_sword','剑气命中',False),('spell_talisman','符雷命中',False),('spell_alchemy','丹火命中',False),('attack','普通攻击命中',False),('hurt','受击闪光',False),('heal','回春治疗',False),('shield','护身罩循环',True),('buff','增益',False),('debuff','减益',False),('freeze','冰缚循环',True),('poison','毒雾循环',True),('silence','封术',False),('death','灵侍退场',False),('summon','衍生召唤',False),('hero_power','英雄能力',False),('resource','灵气恢复',False),('turn','回合切换',False),('rope','回合倒计时',True),('target','目标选中',True),('card_rare','稀有卡揭示',False),('pack_open','牌包开启',False),('victory','胜利玉光',False),('defeat','落败云散',False),('rank_up','升段',False),('reward','奖励领取',False),('button','按钮点击',False),('loading','加载云纹',True),('board_ambient','棋盘环境云气',True)]
for i,(slug,label,loop) in enumerate(fxs,1):
    add(f'fx-{i:03}',label,'fx/'+slug,'fx-sequence',f'delivery/fx/{slug}/atlas.png',(1024,1024),True,notes='必须交付真实RGBA序列帧+图集+映射+实际速度预览；单张效果概念不算动态完成。')
    items[-1]['animation']={'loop':loop,'fpsSuggested':24,'frameCount':None,'durationsMs':None,'framesDirectory':f'delivery/fx/{slug}/frames','manifestPath':f'delivery/fx/{slug}/animation.json','previewPath':f'previews/fx/{slug}.gif','events':[],'production':'not_started','acceptance':'not_reviewed'}

# Documentation-adjacent font delivery is licensed supporting material, never AI typography for dynamic body text.
add('font-001','中文正文与数字字体及授权','ui/text','font-support','delivery/fonts/font-license-and-selection.json',(0,0),False,notes='待选择可分发中文字体及记录许可证；动态文案不烘焙于底图。字体实际文件格式由授权确定。',basis='unity_delivery_requirement')
items[-1]['specification']['format']='JSON + licensed font files'
items[-1]['previewPath']='previews/ui/font-legibility.png'

now=datetime.now(timezone(timedelta(hours=-4))).isoformat()
summary=Counter(x['category'] for x in items)
manifest={'schemaVersion':1,'projectName':NAME,'projectId':'lingfu-duiyi','updatedAt':now,'scopeStatus':'original_first_release_assumptions_no_game_source','gameSourceRepository':None,'implementedFunctionStatus':'not_verified_no_source','referenceGame':'炉石传说（仅常规构筑双人卡牌玩法）','scopeContract':'config/content-scope.json','animationContract':'animations/action-contract.json','styleReferences':['references/art/mail-ui.png','references/art/team-ui.png'],'designResolution':[1920,1080],'technicalRoute':'fixed_top_down_2d_board_and_front_three_quarter_portraits','statusSemantics':{'not_started':'未制作，不代表文件存在','generated':'文件已生成，尚待检查','in_review':'检查中','accepted':'本阶段美术检查通过；Unity仍单独待验证','blocked_capability':'缺少已授权的生成能力','not_applicable':'有明确玩法依据不适用'},'summary':{'resourceRows':len(items),'requiredVariantOutputs':sum(x['quantity'] for x in items),'acceptedRows':0,'acceptedVariants':0,'byCategory':dict(summary)},'notApplicable':[{'category':'可行走世界/主城4K分块/导航碰撞','reason':'本作固定桌面双人卡牌；六棋盘与六节点教学图已列，旧MMO合同不适用'},{'category':'八方向行走/奔跑/坐骑跟随','reason':'英雄/灵侍以正面略3/4肖像呈现，动作合同另列；无可行走角色'},{'category':'MMO帮会/组队副本/拍卖交易/仓库/装备穿戴/时装/骑乘','reason':'常规构筑卡牌范围未含这些系统；法器是卡牌类型，不是装备穿戴'},{'category':'自走棋/竞技场/历年扩展全集','reason':'用户确认常规双人回合制构筑范围；本作原创首发108收藏卡+12衍生卡，不称覆盖原作全部卡池'},{'category':'3D模型/骨骼/贴图烘焙','reason':'本项目技术路线2D，未要求3D引擎资源'}],'items':items}
(ROOT/'records/art-inventory.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

counts='\n'.join(f'| {k} | {v} |' for k,v in summary.items())
lines=[f'# {NAME} · 整款游戏美术总清单','',f'建立时间：{now}。功能源码未提供；实现状态未核实。用户确认以常规双人回合制集换式卡牌对战为功能参考。完整首发内容合同见 [content-scope.json](../config/content-scope.json)，研究见 [gameplay-research.md](gameplay-research.md)。','',
'本项目是原创首发资源集合：3流派英雄、108可收集卡、12衍生灵侍、6教学敌手、6战斗棋盘。它不是原作全部历史扩展资源的复刻。数量是明确写出的设计假设，不能用生成几张示例图替代。未来改变规则、新增卡类、召唤关系或玩法时，先增补清单。','',
'## 状态与统计','',f'机器清单 [art-inventory.json](../records/art-inventory.json) 有 **{len(items)} 个资源行、{sum(x["quantity"] for x in items)} 个要求输出变体**，不包括动作合同按实体展开的角色序列帧数量。当前建立时全部待制作；本文件的初始统计不代表后续状态，验收以机器清单逐行证据为准。','',
'| 类别 | 资源行 |','|---|---:|',counts,'',
'`production`、`artAcceptance`、`unityValidation` 独立记录。文件存在不代表验收通过；概念、母图、派生肖像、正式切片和动画各自计数。每个变体有唯一ID和正式目标路径。目标路径不表示文件已生成。只有全部必需变体通过美术验收、动作合同无必需缺项时，才可宣布整款游戏美术完成。','',
'## 基础关系','',
'- 可收集卡：剑修/符师/丹修各14灵侍+8法术+2法器；中立18灵侍+12法术+6法器，共60灵侍+36法术+12法器=108。另12不可收集衍生灵侍，共120张独立卡图。','- 灵侍卡图与场上肖像可引用同一母版，必须保存真实派生裁切关系，不重复声称独立生成。所有卡图无规则文案、数字和卡框；卡框、徽记、稀有度、费用、攻击和生命独立。','- 三英雄为沈青岚（剑修）、苏小铃（符师）、胡百草（丹修）；英雄母图、肖像、能力图标独立交付。母图须作为所有后续动作身份依据。','- 六棋盘各有背景/桌面/前景/交互装饰四层；共同使用同一槽位坐标。六节点教学图独立；不使用旧主城地图分块规格。','- 角色动作参见 [action-contract.json](../animations/action-contract.json)；FX有独立序列帧要求。图集是打包结果，不替代逐帧质量检查。','',
'## 逐项资源','',
'| ID | 名称 | 系统/类别 | 变体数 | 正式目标路径 | 初始状态 |','|---|---|---|---:|---|---|']
for x in items: lines.append(f'| {x["id"]} | {x["name"]} | {x["system"]} / {x["category"]} | {x["quantity"]} | `{x["formalOutputPath"]}` | 未制作/未验收 |')
lines += ['', '## 不适用项与缺口','']
for x in manifest['notApplicable']:lines.append('- **'+x['category']+'**：'+x['reason']+'。')
lines += ['', '首批关键缺口：全部未交付图像与控件变体、120独立卡图、角色母图和动作、6棋盘分层、真实动态特效及播放预览；原创卡规则与12衍生召唤来源尚需定稿。缺少已授权的视频生成能力时，动作保持未完成并继续独立静态资源制作。', '', '只读规范缺失：`D:/work/image/qdao_ui_redesign_v5/UI_SPEC.md` 当前不存在，未恢复。已读取根长期规则、统一模型策略、美术定调及现存邮件UI规范/组队说明。两张指定图在本项目 `references/art` 使用复制件。缺失旧规范不能视为已读或完成。', '']
(ROOT/'docs/art-inventory.md').write_text('\n'.join(lines),encoding='utf-8')

ui=['# 灵符对弈 · UI功能与资源清单','','本清单以1920×1080横屏2D为设计基准，界面图用于布局验收，正式控件独立切片且动态中文与业务数据独立。无源码时以下系统均为本作首发设计假设，未证明已实现。','','## 流程覆盖','','启动→更新/维护→公告→登录/地区→资料→主厅；主厅分别进入对战、收藏/构筑、教学、商店/开包、任务/成就/排行、好友/聊天/邮件、设置/帮助。对战为选英雄/卡组→匹配→对手介绍→换牌→回合与目标选择→结算→返回；断线/异常覆盖全过程。','','每系统适用的入口、列表、详情、选择、确认、结果与返回见下表；明确空态、锁定、条件不足、成功/已领取、失败等状态。未使用某状态时以表内功能依据判断，不机械为所有画面增加无意义状态。','','| ID | 功能界面 | 必需状态 | 操作与返回 |','|---|---|---|---|']
for i,(label,slug,states,flow) in enumerate(screens,1):ui.append(f'| ui-{i:03} | {label} | {" / ".join(states)} | {flow} |')
ui += ['', '## 控件与图文拆分','','控件正式目标路径在总清单 `ctrl-001`—`ctrl-033`。主要按钮、次要按钮、页签、列表、输入框、滑条、滚动区、数量步进、关闭和返回均独立；每个状态相同画布和Pivot。正文默认不烘焙于底板，只有Logo和明确固定美术字可烘焙。','',
'| 文本类型 | 1920×1080建议字号 | 色彩建议 | 排版 |','|---|---:|---|---|','| 主标题 | 42–56 px | 深玉绿/暖金；深底米白 | 单行优先，留10%安全边 |','| 页签/按钮 | 28–34 px | 米白或深玉绿 | 水平垂直居中 |','| 正文/规则 | 24–28 px | #294D43 | 左对齐，1.35倍行高 |','| 辅助说明 | 20–22 px | #597267 | 不低于实际显示可读性底线 |','| 费用/攻击/生命 | 32–48 px | 高对比独立数字 | 独立锚点，不能沿底图缩放裁字 |','',
'建议文字颜色和字号在接入前需用正式字体复验，当前不是已安装字体或Unity结果。长昵称、长卡名、0/1/30/9999数量、满手牌、7灵侍、条件不足等必须有状态预览。', '',
'## 画面与正式交付分开','','整屏设计保存在 `art/ui`，导出检视状态保存在 `previews/ui`；正式无字控件在 `delivery/ui/controls`，图标在 `delivery/ui/icons`。整屏设计中出现按钮不代表已有独立按钮；表中每状态预览存在亦不等于该状态业务功能实现。','',
'共用素材：标题牌/主窗/弹窗用于全部系统；列表行用于收藏、任务、邮件、社交；奖励槽用于任务/结算/开包；头像框用于英雄/好友/教学；卡框用于收藏/手牌/详情，但场上肖像使用独立灵侍框。界面需记引用ID，避免复制出不一致皮肤。', '',
'## 不适用系统','','无可行走MMO角色创建/装备穿戴/属性加点/背包仓库/组队/帮会/拍卖/宠物跟随/骑乘。本作“资料创建”只含昵称与头像，“法器”是卡牌类型，“牌包仓库”是开包入口，不能把这些名称当作MMO系统。启动地区选择是可记录假设，不额外制作分服角色数据。','']
(ROOT/'docs/ui-inventory.md').write_text('\n'.join(ui),encoding='utf-8')
print(json.dumps(manifest['summary'],ensure_ascii=False))


