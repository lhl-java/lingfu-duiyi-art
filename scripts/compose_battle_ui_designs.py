"""Battle UI state designs over an existing painted background plate.

These remain pending the complete native layered board and motion/FX assets.
UI annotation lines are technical guides, never claimed as painted effects.
"""
from functools import lru_cache
from PIL import Image,ImageOps,ImageChops,ImageDraw,ImageFilter
from ui_batch_tools import *
from ui_art_compositor import load,CARDS,card_preview_values
PORTRAIT_CROPS=read(ROOT/'config/battlefield-portrait-crops.json')

@lru_cache(maxsize=40)
def field_portrait(cid,frame_path='delivery/cards/components/common-06.png'):
    path=CARDS[cid]['formalOutputPath'];frame=load(frame_path);alpha=frame.getchannel('A')
    # Extract only the actual enclosed central transparent region.
    binary=alpha.point(lambda p:255 if p<=8 else 0).convert('L');ImageDraw.floodfill(binary,(128,128),128,thresh=0)
    mask=binary.point(lambda p:255 if p==128 else 0).filter(ImageFilter.MaxFilter(3))
    photo=ImageOps.fit(load(path),(256,256),Image.Resampling.LANCZOS,centering=(.5,.35));offset=PORTRAIT_CROPS['artOffsets'].get(cid,PORTRAIT_CROPS['defaultArtOffset']);art=Image.new('RGBA',(256,256));art.alpha_composite(photo,tuple(offset));art.putalpha(ImageChops.multiply(art.getchannel('A'),mask));art.alpha_composite(frame);return art
def unit(s,cid,x,y,select=None):
    portrait=f'delivery/cards/field-portraits/{cid}.png';im=load(portrait).copy();im.thumbnail((160,160),Image.Resampling.LANCZOS);s.image.alpha_composite(im,(x,y));s.add_ref(portrait)
    s.layers.append({'kind':'field_portrait_crop','cardId':cid,'file':portrait,'rect':[x,y,160,160],'actualPaintedFrame':'delivery/cards/components/common-06.png','newGeneration':False,'notAnimation':True})
    values=card_preview_values(cid);pane(s,(x+9,y+140,142,42));s.text(str(values['attack'])+'  /  '+str(values['health']),(x+16,y+145,128,32),25,align='center',weight=600)
    if select:icon(s,47 if select=='valid' else 46,(x+110,y-10,48,48))
    s.actions.append({'label':'查看或选择'+CARDS[cid]['name'],'rect':[x,y,160,182],'nextDesignState':'ui-022::valid','businessLogicImplemented':False})
def battle_body(s,scenario='player_turn',targeting=None):
    s.pic('art/scenes/board-01-background-v1.png',(250,180,1420,799));pane(s,(70,170,230,575));s.text('第6回合',(100,190,170,55),30,align='center',weight=600)
    for n,(label,target) in enumerate([('战斗记录','ui-024::list'),('对弈菜单','ui-025::default'),('卡牌规则','ui-047::article')]):s.button(label,(95,290+n*115,180,64),'ctrl-006',next_state=target)
    pane(s,(770,160,435,175));avatar(s,2,(790,173,135,145));s.text('铃间听雨',(955,178,210,55),30,weight=600);s.text('生命 30',(955,250,210,50),28)
    s.text('已装备法器',(100,595,170,40),24,PALE,'center');s.pic('delivery/cards/relic-portraits/collectible-f01-relic-01.png',(140,625,90,90));s.text('攻击1 · 耐久2',(100,705,170,32),23,align='center')
    pane(s,(1650,180,200,290));s.text('对手手牌',(1668,200,165,48),27,align='center');s.text('3',(1670,253,160,70),40,align='center',weight=600);s.text('牌库 18',(1668,350,165,52),27,PALE,'center');s.text('灵气 5/5',(1668,413,165,42),26,PALE,'center')
    for n in range(2):unit(s,f'collectible-f02-minion-{n+1:02d}',760+n*205,335,'valid' if targeting=='valid' else 'invalid' if targeting=='invalid' and n==0 else None)
    if targeting=='invalid':icon(s,18,(775,348,35,35))
    count=7 if scenario=='board_full' else 3
    start=450 if count==7 else 680
    for n in range(count):unit(s,f'collectible-f01-minion-{n+1:02d}',start+n*165,535)
    pane(s,(80,760,325,270));avatar(s,1,(95,770,155,180));s.text('生命30',(250,790,140,55),28);s.control('ctrl-022','disabled' if scenario=='resource_shortage' else 'normal',(260,850,110,110));s.pic('delivery/characters/hero-01/power.png',(270,860,90,90));s.text('灵气2',(265,968,105,40),25,PALE,'center');s.text('云台道友',(100,975,150,42),26,align='center');s.actions.append({'label':'英雄能力','rect':[260,850,110,110],'nextDesignState':'ui-021::resource_shortage' if scenario=='resource_shortage' else 'ui-022::valid','businessLogicImplemented':False})
    hand=10 if scenario=='hand_full' else 5;step=125 if hand==10 else 195;start=445
    for n in range(hand):
        cid=['collectible-f01-minion-01','collectible-f01-spell-02','collectible-f01-relic-01','collectible-neutral-minion-03','collectible-f01-spell-01'][n%5];x=start+n*step;s.card(cid,(x,800,150,200),True)
        s.actions.append({'label':'悬停或长按查看'+CARDS[cid]['name'],'rect':[x,800,150,200],'nextDesignState':'ui-011::owned','businessLogicImplemented':False})
    mana=1 if scenario=='resource_shortage' else 6;pane(s,(440,1000,1110,35));s.text(f'灵气 {mana}/6    ·    手牌 {hand}/10    ·    牌库 '+('0' if scenario=='fatigue' else '19'),(470,1001,1050,32),24,align='center')
    own=scenario!='opponent_turn';s.button('结束回合' if own else '对手回合',(1640,530,220,85),state='normal' if own else 'disabled',next_state='ui-021::opponent_turn')
    message={'player_turn':'你的回合：选择卡牌或灵侍进行操作','opponent_turn':'对手正在思考，请稍候','resource_shortage':'灵气不足：此牌需要4点，当前1点','hand_full':'手牌已达10张，继续抽牌将失去超出上限的卡牌','board_full':'战场已满：己方最多容纳7个灵侍','turn_timeout':'本回合剩余10秒，请尽快操作','fatigue':'牌库已空：下次抽牌将受到1点疲劳伤害'}[scenario]
    pane(s,(420,726,1180,62));s.text(message,(450,734,1120,46),26,RED if scenario in ['resource_shortage','hand_full','board_full','turn_timeout','fatigue'] else INK,'center')
    if scenario=='turn_timeout':progress(s,(450,700,1090,20),.2)
    s.layers.append({'kind':'board_dependency_status','backgroundPlateOnly':True,'completeNativeLayeredBoardAccepted':False,'allAnimationAndFXComplete':False})
def battle(state):s=Screen('ui-021',state,'灵符对弈');battle_body(s,state);return s
def target(state):
    s=Screen('ui-022',state,'选择目标');battle_body(s,'player_turn',state if state!='cancel' else None)
    pane(s,(1640,750,220,180));s.text('已取消' if state=='cancel' else '目标无效' if state=='invalid' else '选择目标',(1652,765,196,55),32,RED if state=='invalid' else INK,'center',600);s.paragraph('继续其他操作。' if state=='cancel' else '隐形灵侍无法被选中。' if state=='invalid' else '选择有标记的敌方灵侍。',(1660,835,180,85),24,PALE)
    s.button('返回对弈' if state=='cancel' else '取消选择',(1640,650,220,68),'ctrl-006',next_state='ui-022::cancel' if state!='cancel' else 'ui-021::player_turn');return s
CHOICES=['collectible-f01-spell-01','collectible-f02-spell-01','collectible-f03-spell-01']
def choices(state):
    s=Screen('ui-023',state,'选择一张灵符');battle_body(s);s.dim();s.control('ctrl-002','default',(330,210,1260,760));s.text('从三张灵符中选择一张',(440,255,1040,75),40,align='center',weight=600)
    for n,cid in enumerate(CHOICES):
        x=475+n*360;s.card(cid,(x,375,250,333),True)
        if n==1 and state in ['selected','confirm']:icon(s,47,(x+180,370,70,70))
        s.actions.append({'label':'选择'+CARDS[cid]['name'],'rect':[x,375,250,333],'nextDesignState':'ui-023::selected','businessLogicImplemented':False})
    s.text('已确认，灵符将加入手牌' if state=='confirm' else '轻叩一张灵符查看并选择',(520,770,880,60),30,PALE,'center');s.button('已确认' if state=='confirm' else '确认选择',(690,860,540,65),state='disabled' if state in ['confirm','three_choices'] else 'normal',next_state='ui-023::confirm');return s
def history(state):
    s=Screen('ui-024',state,'战斗记录');battle_body(s);s.dim();s.control('ctrl-002','default',(380,190,1160,800));s.text('战斗记录',(480,225,960,75),42,align='center',weight=600)
    if state=='empty':icon(s,25,(835,400,250,250));s.text('尚无战斗记录',(640,720,640,65),36,PALE,'center')
    else:
        entries=[('第6回合 · 云台道友','打出“听风剑童”'),('第5回合 · 铃间听雨','使用“引雷符”'),('第5回合 · 云台道友','灵侍进行攻击'),('第4回合 · 铃间听雨','回合开始，抽取1张牌')]
        for n,(title,body) in enumerate(entries):row(s,title,body,(460,350+n*130,1000,112),n==0,25 if n==3 else 13 if n==2 else 11 if n==1 else 10)
        if state=='expanded':s.card('collectible-f01-minion-01',(1120,380,240,320),True)
    s.button('返回对弈',(720,885,480,65),'ctrl-006',next_state='ui-021::player_turn');return s
def guide(state):
    s=Screen('ui-048',state,'初识对弈');battle_body(s)
    if state in ['completed','skip_confirm']:
        modal(s,'基础操作已学会' if state=='completed' else '跳过引导？','你已学会出牌、选择目标与结束回合。' if state=='completed' else '之后仍可在帮助与修习关卡中查看规则。','前往修习' if state=='completed' else '跳过引导','ui-027::available',None if state=='completed' else '继续学习','ui-048::highlight',47 if state=='completed' else 37);return s
    if state=='dialogue':
        s.dim();s.control('ctrl-002','default',(330,300,1260,540));avatar(s,1,(385,390,220,255));s.text('沈青岚',(655,365,800,65),38,weight=600);s.paragraph('道友好。先看手中的灵符，\n花费足够的灵气，将它打入战场。',(655,460,800,155),34);s.button('我来试试',(1060,710,380,70),next_state='ui-048::gesture');return s
    before=s.image.copy();s.dim();s.image.alpha_composite(before.crop((445,800,595,1000)),(445,800));s.control('ctrl-033','default',(409,764,222,272))
    pane(s,(600,235,900,185));s.paragraph('拖动这张灵符到己方战场。' if state=='gesture' else '先查看灵符左上角的灵气消耗。',(645,275,810,100),34)
    if state=='gesture':
        draw=ImageDraw.Draw(s.image);points=[(620,900),(630,820),(620,735),(600,650)]
        for a,b in zip(points,points[1:]):draw.line((a,b),fill='#f8d780',width=7)
        draw.line([(582,680),(600,650),(628,677)],fill='#f8d780',width=7)
        s.layers.append({'kind':'technical_UI_drag_instruction_arrow','notPaintedSkillEffect':True,'notCharacterAnimation':True,'points':points})
    s.button('下一步',(1120,875,430,70),next_state='ui-048::gesture' if state=='highlight' else 'ui-048::completed');s.button('跳过',(1660,900,170,60),'ctrl-006',next_state='ui-048::skip_confirm');return s

if __name__=='__main__':
    export_batch('battle-design',[(f'ui-{n:03d}',fn) for n,fn in [(21,battle),(22,target),(23,choices),(24,history),(48,guide)]])
