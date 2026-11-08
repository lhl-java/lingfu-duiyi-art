"""Original play-entry, tutorial, results, shop and pack art states."""
from ui_batch_tools import *
from ui_art_compositor import CARDS

def wallet(s,short=False,gold=None):
    icon(s,1,(1335,50,44,44));s.text(str(gold) if gold is not None else '20' if short else '680',(1390,50,120,44),28)
    icon(s,2,(1335,103,44,44));s.text('1200',(1390,103,120,44),28)
def modes(state):
    s=Screen('ui-017',state,'进入对弈');tabs(s,['休闲对弈','排位对弈','修习对手'],{'casual':'休闲对弈','ranked':'排位对弈','practice':'修习对手','locked':'排位对弈'}[state])
    pane(s,(150,280,800,680));avatar(s,1,(200,320,310,365));s.text('起手听风',(530,350,360,70),38,weight=600);s.text('剑修 · 30张',(530,460,350,60),30,PALE);s.button('更换卡组',(490,790,360,70),'ctrl-006',next_state='ui-014::selected')
    pane(s,(1000,280,760,680));state_art(s,42 if state=='practice' else 5 if state in ['ranked','locked'] else 6,(1235,340,280,280))
    message={'casual':'轻松切磋，磨合你的卡组。','ranked':'与同道争胜，积累赛季积分。','practice':'与修习对手练习出牌与配合。','locked':'完成基础教学后开启排位对弈。'}[state];s.paragraph(message,(1070,665,620,110),32)
    s.button('尚未解锁' if state=='locked' else '选择修习关卡' if state=='practice' else '开始匹配',(1100,825,560,78),state='disabled' if state=='locked' else 'normal',next_state='ui-027::available' if state=='practice' else 'ui-018::searching');return s
def match(state):
    s=Screen('ui-018',state,'寻找道友');pane(s,(290,240,1340,730));avatar(s,1,(390,320,370,430));s.text('云台道友',(390,785,370,65),36,align='center',weight=600);icon(s,50,(860,395,180,180))
    if state=='found':avatar(s,2,(1140,320,370,430));s.text('铃间听雨',(1130,785,390,65),36,align='center',weight=600)
    else:icon(s,49 if state=='network_error' else 33,(1190,380,280,280));s.text('匹配已取消' if state=='cancel' else '连接未成功' if state=='network_error' else '暂未找到对手' if state=='timeout' else '正在寻找对手',(1070,730,510,70),34,align='center',weight=600)
    s.text('已找到道友' if state=='found' else '已等待 00:28' if state=='searching' else '可返回选择其他对弈模式',(710,860,510,50),28,PALE,'center')
    s.button('准备进入' if state=='found' else '取消匹配' if state=='searching' else '重新匹配',(680,970,560,62),next_state='ui-019::default' if state=='found' else 'ui-018::cancel' if state=='searching' else 'ui-018::searching');return s
def versus(state):
    s=Screen('ui-019',state,'同道相逢');pane(s,(155,230,690,750));pane(s,(1075,230,690,750));s.pic('delivery/characters/hero-01/master.png',(230,275,540,540));s.pic('delivery/characters/hero-02/master.png',(1150,275,540,540));s.text('对弈',(845,490,230,130),58,align='center',weight=600)
    for x,name,hero in [(220,'云台道友','沈青岚 · 剑修'),(1140,'铃间听雨','苏小铃 · 符师')]:s.text(name,(x,820,550,70),40,align='center',weight=600);s.text(hero,(x,910,550,48),29,PALE,'center')
    s.text('对局资源正在载入…',(710,1005,500,42),27,PALE,'center');s.actions.append({'label':'载入完成后','rect':[800,995,320,45],'nextDesignState':'ui-020::selecting','businessLogicImplemented':False});return s
OPENING=['collectible-f01-minion-01','collectible-f01-minion-02','collectible-f01-spell-01']
def mulligan(state):
    s=Screen('ui-020',state,'起手换牌');s.text('选择想要替换的卡牌',(150,190,1250,75),40,weight=600);s.text('后手 · 起手4张' if state=='second_player' else '先手 · 起手3张',(1410,185,400,65),28,PALE,'right')
    cards=OPENING+['collectible-neutral-minion-03'] if state=='second_player' else OPENING
    for n,cid in enumerate(cards):
        x=(170+n*420) if state=='second_player' else 350+n*470;s.card(cid,(x,310,340,453),True)
        if n==1 and state in ['selected','confirmed']:icon(s,29,(x+235,355,85,85));s.text('已选替换',(x+30,800,280,52),30,RED,'center')
        s.actions.append({'label':'替换'+CARDS[cid]['name'],'rect':[x,310,340,453],'nextDesignState':'ui-020::selected','businessLogicImplemented':False})
    s.text('换牌结束后获得1张借气符' if state=='second_player' else '等待对手确认起手' if state=='waiting' else '换牌选择已确认' if state=='confirmed' else '未选择的卡牌会保留',(500,875,920,60),30,PALE,'center');s.button('等待对手' if state=='waiting' else '已经确认' if state=='confirmed' else '确认换牌',(670,965,580,65),state='disabled' if state in ['waiting','confirmed'] else 'normal',next_state='ui-020::confirmed');return s
def battle_menu(state):
    s=Screen('ui-025',state,'对弈菜单');status(s,'当前对弈进行中','云台道友 · 剑修',6,None,rect=(245,220,1430,780))
    if state=='concede_confirm':modal(s,'结束本场对弈？','认输后将结束本场对弈，并记录本场结果。','确认认输','ui-026::defeat','继续对弈','ui-021::player_turn',44)
    else:
        for n,(label,target) in enumerate([('继续对弈','ui-021::player_turn'),('设置','ui-046::sound'),('帮助与规则','ui-047::categories'),('认输','ui-025::concede_confirm')]):s.button(label,(1040,350+n*138,470,78),'ctrl-007' if n==3 else 'ctrl-006',next_state=target)
    return s
def results(state):
    s=Screen('ui-026',state,'对弈结算');pane(s,(215,200,1490,800))
    if state in ('rank_up','rank_down'):
        rank_badge(s,3 if state=='rank_up' else 2,(345,300,300,300),43)
    else:
        icon(s,44 if state=='defeat' else 45 if state=='draw' else 43,(345,300,300,300))
    title={'victory':'对弈获胜','defeat':'本局惜败','draw':'本局平手','rank_up':'段位提升 · 筑基','rank_down':'段位调整 · 炼气','reward':'本局修习奖励'}[state]
    s.text(title,(790,300,790,95),46,weight=600);s.text('沈青岚 · 起手听风',(790,430,790,65),32,PALE);s.text('对手：铃间听雨  ·  回合数：8',(790,535,790,60),30,PALE)
    s.text('780 → 820 分' if state=='rank_up' else '810 → 780 分' if state=='rank_down' else '时长 06:32',(790,630,790,65),32)
    rewards(s,[(1,20),(4,30)],(790,730,660,145));s.button('返回主厅',(370,900,440,70),'ctrl-006',next_state='ui-008::reward_badge');s.button('再来一局',(1100,900,440,70),next_state='ui-017::casual');return s
STAGES=[('初入云台','守门小道','学习出牌与回合'),('竹海试剑','竹影剑客','选择目标与攻击'),('符阵修习','云铃符师','掌握法术与配合'),('赤炉修习','赤炉药翁','学习回复与护身'),('雷台试炼','雷台守将','应对状态与节奏'),('星坛问道','星坛掌教','完成综合对弈')]
def stages(state):
    s=Screen('ui-027',state,'初入云台');s.text('循序修习，通晓对弈之道',(110,170,1450,75),38,weight=600)
    if state=='locked':s.text('所选关卡尚未解锁',(1120,230,670,44),26,RED,'right')
    for n,(title,enemy,desc) in enumerate(STAGES):
        x=105+n%3*600;y=280+n//3*370;pane(s,(x,y,550,335));s.pic(f'art/scenes/board-{n+1:02d}-background-v1.png',(x+20,y+20,510,160));s.text(f'{n+1} · '+title,(x+35,y+187,480,55),32,weight=600)
        unlocked=n==0 or state=='completed' and n<=3;complete=state=='completed' and n<3
        s.text('已完成' if complete else desc if unlocked else '完成前一关后开启',(x+35,y+252,330,45),24,PALE);s.button('重玩' if complete else '进入' if unlocked else '锁定',(x+375,y+250,140,54),'ctrl-006',next_state='ui-028::replay' if complete else 'ui-028::unlocked' if unlocked else 'ui-028::locked')
        if not unlocked:icon(s,46,(x+440,y+22,70,70))
        elif complete:icon(s,47,(x+440,y+22,70,70))
    return s
def stage_detail(state):
    s=Screen('ui-028',state,'修习详情');locked=state=='locked';n=1 if locked else 0;title,enemy,desc=STAGES[n];pane(s,(190,190,1540,815));s.pic(f'delivery/characters/enemy-{n+1:02d}/master.png',(250,260,520,520));s.text(title,(875,250,735,80),44,weight=600);s.text('修习对手 · '+enemy,(875,365,735,60),32,PALE);s.paragraph(desc+'。\n循着提示，完成一场完整的修习对弈。',(875,470,735,145),32)
    s.text('完成前一关后开启' if locked else '已通过 · 可反复修习' if state in ['completed','replay'] else '首次通关可领取奖励',(875,650,735,55),29,RED if locked else PALE);rewards(s,[(1,50),(4,20)],(875,735,420,130));s.button('尚未解锁' if locked else '再次修习' if state in ['completed','replay'] else '开始修习',(1215,880,420,72),state='disabled' if locked else 'normal',next_state='ui-019::default');return s
def shop_body(s,state):
    wallet(s);tabs(s,['牌包'],'牌包')
    if state in ['empty','error']:status(s,'暂无上架商品' if state=='empty' else '商店暂未载入','新的商品将在这里展示。' if state=='empty' else '请检查网络后重试。',41 if state=='empty' else 49,'返回云台' if state=='empty' else '重新载入','ui-008::default' if state=='empty' else 'ui-029::list');return
    s.text('使用金币选购灵符牌包',(120,260,1380,60),34,weight=600)
    for n,(name,desc,count,price) in enumerate([('云台牌包','内含5张卡牌',1,100),('修习小匣','内含3个云台牌包',3,300),('同道大匣','内含6个云台牌包',6,600)]):
        x=125+n*590;pane(s,(x,360,530,590));icon(s,3,(x+140,405,250,250));s.text(name,(x+40,690,450,65),38,align='center',weight=600);s.text(desc,(x+40,773,450,45),28,PALE,'center');s.button('已售罄' if state=='sold_out' and n==1 else str(price)+' 金币',(x+65,860,400,66),state='disabled' if state=='sold_out' and n==1 else 'normal',next_state='ui-030::available')
        if state=='selected' and n==0:icon(s,47,(x+445,380,60,60))
def shop(state):s=Screen('ui-029',state,'云台商店');shop_body(s,state);return s
def product_body(s,state):
    wallet(s,state=='insufficient',580 if state=='purchased' else None);pane(s,(200,220,1520,780));icon(s,3,(350,330,256,256));s.text('云台牌包',(810,295,770,85),44,weight=600);s.paragraph('每包包含5张卡牌，可用于扩充你的收藏。\n同名牌携带数量遵循卡组规则。',(810,435,770,140),32)
    s.text('本期剩余 1 / 3' if state=='limited' else '当前拥有 2 包' if state=='owned' else '可使用金币购买',(810,655,770,60),29,PALE);icon(s,1,(810,750,65,65));s.text('100',(910,750,220,65),36)
    if state=='insufficient':s.text('金币不足，尚差80',(1190,760,370,60),28,RED)
    s.button('数量 1',(810,885,230,74),'ctrl-006',next_state='ui-050::quantity')
    s.button('金币不足' if state=='insufficient' else '前往开包' if state=='owned' else '购买牌包',(1090,885,490,74),state='disabled' if state=='insufficient' else 'normal',next_state='ui-032::selected' if state=='owned' else 'ui-031::confirm')
def product(state):s=Screen('ui-030',state,'商品详情');product_body(s,state);return s
def purchase(state):
    s=Screen('ui-031',state,'商品详情');product_body(s,'insufficient' if state=='insufficient' else 'purchased' if state=='success' else 'available')
    title,body,label,ico={'confirm':('确认购买','云台牌包 × 1\n花费100金币，购买后剩余580金币。','确认购买',3),'insufficient':('金币不足','需要100金币，当前20金币。\n尚差80金币。','金币不足',1),'pending':('购买处理中','正在确认本次购买，请勿重复操作。','处理中',50),'success':('购买成功','云台牌包 × 1已收入牌包仓库。\n金币剩余580。','前往开包',47),'failure':('购买未完成','连接未成功，本次未扣除金币。','重试',49)}[state]
    modal(s,title,body,label,'ui-032::selected' if state=='success' else 'ui-031::pending' if state=='confirm' else 'ui-031::confirm',None if state in ['pending','success'] else '取消','ui-030::available',ico,disabled=state in ['insufficient','pending']);return s
def pack_inventory(state):
    s=Screen('ui-032',state,'牌包仓库');wallet(s);s.text('我的牌包',(125,190,1250,75),40,weight=600)
    if state=='empty':status(s,'还没有牌包','可从修习奖励、签到或商店获得牌包。',3,'前往商店','ui-029::list');return s
    pane(s,(310,310,1300,640));icon(s,3,(470,405,256,256));s.text('云台牌包',(890,380,600,80),44,weight=600);s.text('拥有 2 包',(890,510,600,60),32,PALE);s.paragraph('每包可揭晓5张卡牌，继续扩充你的收藏。',(890,615,600,115),30)
    if state=='selected':icon(s,47,(750,370,70,70))
    s.button('开启1包',(950,805,500,78),next_state='ui-033::sealed');return s
PACK_CARDS=['collectible-f01-minion-01','collectible-f02-spell-01','collectible-f03-relic-01','collectible-neutral-minion-03','collectible-neutral-spell-05']
def opening(state):
    s=Screen('ui-033',state,'灵符初现');s.text('云台牌包',(120,185,1380,75),42,weight=600)
    if state=='sealed':
        pane(s,(500,280,920,635));icon(s,3,(832,345,256,256));s.text('轻叩牌包，揭晓灵符',(655,670,610,70),38,align='center',weight=600);s.button('开启牌包',(710,800,500,75),next_state='ui-033::opening')
    else:
        for n,cid in enumerate(PACK_CARDS):
            x=125+n*335
            if state in ['reveal','skip']:s.card(cid,(x,330,300,400),True)
            else:s.pic('delivery/cards/components/card-back-01.png',(x,330,300,400))
        s.text('轻叩卡背逐张揭晓' if state=='opening' else '灵符已现，愿你出牌从容',(470,815,980,65),34,PALE,'center');s.button('跳过揭晓' if state=='opening' else '查看结果',(690,940,540,70),'ctrl-006',next_state='ui-034::five_cards' if state!='opening' else 'ui-033::skip')
    s.layers.append({'kind':'UI_opening_key_pose_only','animationAndFXDelivered':False,'runtimePlayLogicImplemented':False});return s
def pack_results(state):
    s=Screen('ui-034',state,'开包所得');s.text('本次获得5张卡牌',(120,190,1430,75),40,weight=600)
    for n,cid in enumerate(PACK_CARDS):
        x=125+n*335;s.card(cid,(x,320,300,400),True)
        text='新卡牌' if state=='new_card' and n<2 else '已拥有 × 3' if state=='duplicate' and n==0 else '仙品灵符' if state=='rarity_highlight' and n==2 else '已加入收藏'
        if state=='rarity_highlight' and n==2:s.pic('delivery/cards/components/rarity-03.png',(x+110,735,80,80))
        s.text(text,(x,830,300,55),29,RED if state=='new_card' and n<2 else PALE,'center')
    s.button('前往收藏',(400,950,470,72),'ctrl-006',next_state='ui-010::list');s.button('继续开包',(1050,950,470,72),next_state='ui-033::sealed');return s

if __name__=='__main__':
    export_batch('play-entry',[(f'ui-{n:03d}',fn) for n,fn in [(17,modes),(18,match),(19,versus),(20,mulligan),(25,battle_menu),(26,results),(27,stages),(28,stage_detail),(29,shop),(30,product),(31,purchase),(32,pack_inventory),(33,opening),(34,pack_results)]])
