"""Painted UI compositions for progression, social, mail and support systems."""
from ui_batch_tools import *
from PIL import ImageDraw

QUESTS=[('云台初试','完成3局对弈',2,3),('灵符勤修','使用20张法术',12,20),('同道切磋','与好友进行1次约战',0,1)]
def quest_list(state):
    s=Screen('ui-035',state,'修习任务');weekly=state=='weekly';tabs(s,['每日','每周'],'每周' if weekly else '每日')
    s.text('距刷新 6小时20分',(1390,172,410,50),27,PALE,'right')
    if state=='empty':status(s,'暂时没有新任务','新的修习目标将在刷新后出现。',31,'返回云台');return s
    for n,(title,desc,value,total) in enumerate(QUESTS):
        if weekly and n==0:desc,value,total='完成5局对弈',3,5
        y=270+n*225;pane(s,(95,y,1725,200));icon(s,31,(130,y+36,105,105));s.text(('每周·' if weekly else '')+title,(270,y+20,620,55),34,weight=600)
        done=n==0 and state in ['claimable','claimed'];value=total if done else value
        s.text(desc,(270,y+85,650,45),28,PALE);progress(s,(270,y+146,610,26),value/total);s.text(f'{value}/{total}',(900,y+135,130,44),26)
        rewards(s,[(1,60 if weekly else 30),(4,20)],(1080,y+23,340,138))
        label='已领取' if n==0 and state=='claimed' else '领取奖励' if done else '查看详情'
        s.button(label,(1500,y+72,260,66),state='disabled' if label=='已领取' else 'normal',next_state='ui-035::claimed' if done else 'ui-036::progress')
    return s
def quest_detail(state):
    s=Screen('ui-036',state,'任务详情');pane(s,(200,190,1520,820));icon(s,31,(260,270,190,190));s.text('云台初试',(530,260,1020,80),44,weight=600)
    s.paragraph('完成3局对弈，熟悉出牌、攻击与回合结束。',(530,380,1020,130),34)
    complete=state in ['completed','claimed'];value=3 if complete else 2;progress(s,(530,560,900,42),value/3);s.text(f'{value}/3',(1450,550,160,60),32,'#597267','right')
    s.text('任务已过期' if state=='expired' else '每日任务 · 刷新后更新',(530,640,1020,50),28,RED if state=='expired' else PALE)
    rewards(s,[(1,30),(4,20)],(530,730,500,145));s.button('已领取' if state=='claimed' else '任务过期' if state=='expired' else '领取奖励' if complete else '前往对战',(1140,815,430,76),state='disabled' if state in ['claimed','expired'] else 'normal',next_state='ui-036::claimed' if complete else 'ui-017::casual');return s
def achievements(state):
    s=Screen('ui-037',state,'仙途成就');side(s,['初识云台','对弈修习','卡牌收藏'],'初识云台');pane(s,(395,168,1425,850))
    if state=='categories':
        for n,(title,desc,ico,target) in enumerate([('初识云台','从第一局开始认识云台',42,'ui-037::progress'),('对弈修习','在交锋中积累修习',6,'ui-037::progress'),('卡牌收藏','收集与搭配你的灵符',38,'ui-037::progress')]):
            x=450+n*440;pane(s,(x,310,400,540));icon(s,ico,(x+100,360,200,200));s.text(title,(x+30,600,340,65),36,align='center',weight=600);s.text(desc,(x+25,690,350,50),25,PALE,'center');s.button('查看成就',(x+55,780,290,62),next_state=target)
        return s
    for n,(title,desc) in enumerate([('渐入佳境','累计完成5局对弈'),('小有所成','累计赢得10局'),('集符成册','收集30种卡牌')]):
        y=215+n*245
        if state=='locked' and n==0:state_art(s,32,(440,y+15,110,110))
        else:icon(s,32,(440,y+15,110,110))
        s.text(title,(600,y,800,60),36,weight=600);s.text(desc,(600,y+78,800,48),28,PALE)
        ratio=1 if state in ['claimable','claimed'] and n==0 else .4 if n else 0 if state=='locked' else .8
        progress(s,(600,y+145,640,30),ratio);s.text('前置成就未完成' if state=='locked' and n==0 else '已达成' if ratio==1 else '修习进度 '+str(round(ratio*100))+'%',(600,y+182,700,43),25,PALE)
        label='已领取' if state=='claimed' and n==0 else '领取' if state=='claimable' and n==0 else '未解锁' if state=='locked' and n==0 else '查看'
        s.button(label,(1460,y+75,280,66),state='disabled' if label in ['已领取','未解锁'] else 'normal',next_state='ui-037::claimed' if label=='领取' else 'ui-037::progress')
    return s
PLAYERS=['云边听风','松月闲人','小葫芦','青竹客','丹砂一粒','灯下观云','符铃轻响','清溪道友']
def ranking(state):
    s=Screen('ui-038',state,'云台排行');tabs(s,['本季排行','好友排行'],'本季排行');s.text('本季剩余 12天',(1360,175,440,45),28,PALE,'right')
    if state in ['loading','error']:
        status(s,'正在读取排行' if state=='loading' else '排行暂未载入','请稍候。' if state=='loading' else '请检查连接后重试。',50 if state=='loading' else 49,None if state=='loading' else '重新载入','ui-038::list');return s
    for n,name in enumerate(PLAYERS):
        y=265+n*74;s.control('ctrl-011','selected' if state=='self' and n==4 else 'normal',(100,y,1720,65));s.text(str(n+1),(135,y+4,90,55),30,align='center',weight=600)
        avatar(s,n%3+1,(265,y+1,60,60));s.text('云台道友' if state=='self' and n==4 else name,(380,y+4,650,55),30)
        s.text('元婴' if 1640-n*40>=1600 else '金丹',(1080,y+4,330,55),28,PALE);s.text(str(1640-n*40)+' 分',(1470,y+4,280,55),28,align='right')
    pane(s,(100,900,1720,110));s.text('尚未进入排行 · 完成定级对弈后展示名次' if state=='unranked' else '我的名次 5 · 本季积分 1480' if state=='self' else '我的名次 125 · 本季积分 980',(160,930,1540,54),30,align='center');return s
def season(state):
    s=Screen('ui-039',state,'赛季奖励');s.text('本季修习',(125,180,900,65),38,weight=600);s.text('当前积分 980 · 本季剩余 12天',(1080,184,700,55),28,PALE,'right')
    for n,label in enumerate(['初识','炼气','筑基','金丹','元婴','化神']):
        x=120+n%3*600;y=290+n//3*295;pane(s,(x,y,545,260));rank_badge(s,n+1,(x+18,y+22,112,112),5);s.text(label,(x+145,y+20,350,60),34,weight=600)
        s.text(f'{n*400} 积分',(x+145,y+92,330,50),26,PALE);rewards(s,[(1,50+n*25),(2,10+n*5)],(x+170,y+145,330,105))
    label='已领取本季奖励' if state=='claimed' else '领取阶段奖励' if state=='claimable' else '奖励预览' if state=='preview' else '继续提升积分'
    s.button(label,(650,940,620,72),state='disabled' if state=='claimed' else 'normal',next_state='ui-039::claimed' if state=='claimable' else 'ui-017::ranked');return s
def friends_body(s,state):
    side(s,['我的好友','好友申请','黑名单'],'黑名单' if state=='blocked' else '我的好友',{'好友申请':'ui-042::friend_request_incoming'});pane(s,(395,168,1425,850))
    s.control('ctrl-012','focused' if state in ['search','search_empty'] else 'normal',(440,205,1000,62));icon(s,30,(455,215,42,42));s.text('未找到的道友' if state=='search_empty' else '输入道友名称或编号',(520,212,850,48),28,PALE)
    s.button('查找',(1480,205,270,62),'ctrl-006',next_state='ui-040::search');s.text('在线 0 / 0' if state=='empty' else '在线 0 / 4' if state=='offline' else '黑名单 1人' if state=='blocked' else '查找道友' if state in ['search','search_empty'] else '在线 3 / 4',(445,303,1110,55),28,PALE)
    if state in ['empty','search_empty']:
        state_art(s,33 if state=='empty' else 30,(930,410,230,230));s.text('尚未结识道友' if state=='empty' else '没有找到这位道友',(650,690,850,75),38,align='center',weight=600);s.text('输入名称，寻找一起对弈的朋友。' if state=='empty' else '请确认名称或编号后重试。',(650,800,850,60),28,PALE,'center');return
    names=['丹砂一粒'] if state=='blocked' else PLAYERS[:4] if state!='search' else ['云边听风']
    for n,name in enumerate(names):
        y=395+n*143;s.control('ctrl-011','normal',(440,y,1305,123));avatar(s,n%3+1,(465,y+4,100,112));s.text(name,(610,y+12,660,48),32,weight=600)
        s.text('已屏蔽' if state=='blocked' else '离线 · 上次在线昨日' if state=='offline' or n==3 else '正在对弈' if n==1 else '在线 · 云台主厅',(610,y+65,660,43),25,PALE)
        s.button('解除屏蔽' if state=='blocked' else '添加好友' if state=='search' else '查看',(1390,y+30,300,65),'ctrl-006',next_state='ui-040::online' if state=='blocked' else 'ui-042::friend_request_outgoing' if state=='search' else 'ui-041::default')
def friends(state):s=Screen('ui-040',state,'道友名册');friends_body(s,state);return s
def friend_profile(state):
    s=Screen('ui-041',state,'道友资料');pane(s,(200,200,1520,785));avatar(s,1,(250,260,410,480));s.text('云边听风',(760,270,840,80),46,weight=600)
    s.text('道友编号 10026',(760,370,820,50),29,PALE);s.text('离线 · 上次在线昨日' if state=='offline' else '对弈中' if state=='challenge_unavailable' else '在线 · 云台主厅',(760,440,820,55),30,PALE)
    s.text('流派偏好 · 剑修',(760,535,820,55),32);s.text('本季积分 1640',(760,620,820,55),32);s.paragraph('落符有声，与你共赏一局。',(760,710,820,90),30,PALE)
    s.button('发送消息',(770,865,350,70),'ctrl-006',next_state='ui-043::conversation');s.button('暂不可约战' if state in ['offline','challenge_unavailable'] else '邀请对弈',(1210,865,350,70),state='disabled' if state in ['offline','challenge_unavailable'] else 'normal',next_state='ui-042::outgoing');return s
def invitations(state):
    s=Screen('ui-042',state,'道友邀请');friends_body(s,'online')
    if state.startswith('friend_request_'):
        context=state.removeprefix('friend_request_');title,body,label={
          'incoming':('收到好友申请','云边听风希望与你结为道友。','同意申请'),
          'outgoing':('好友申请已发送','已向云边听风发送申请，请等待回应。','返回名册'),
          'accepted':('已结为道友','现在可以传音，也可以邀请对方进行好友对弈。','查看道友'),
          'declined':('好友申请未通过','这次未能结为道友，可稍后再尝试。','知道了'),
          'expired':('好友申请已过期','申请有效期已过，如有需要可重新发送。','重新申请')}[context]
        modal(s,title,body,label,'ui-042::friend_request_accepted' if context=='incoming' else 'ui-041::online' if context=='accepted' else 'ui-040::online','婉拒' if context=='incoming' else None,'ui-042::friend_request_declined',33);return s
    title,body,label,ico={
      'incoming':('收到对弈邀请','云边听风邀请你进行一场好友对弈。','接受邀请',33),
      'outgoing':('邀请已送出','已向云边听风发送邀请，请等待回应。','取消邀请',50),
      'accepted':('邀请已接受','双方已准备就绪，即将进入对手介绍。','进入对弈',47),
      'declined':('邀请未被接受','道友本次未接受邀请，可稍后再约。','知道了',33),
      'expired':('邀请已过期','本次邀请已失效，请重新发送。','重新邀请',33),
      'busy':('道友正在忙碌','对方正在对弈，暂时不能接受新邀请。','返回名册',46)}[state]
    modal(s,title,body,label,'ui-019::default' if state=='accepted' else 'ui-018::searching' if state=='incoming' else 'ui-040::online','婉拒' if state=='incoming' else None,'ui-042::declined',ico);return s
def chat(state):
    s=Screen('ui-043',state,'道友传音');side(s,['云边听风','小葫芦'],'云边听风');pane(s,(400,168,1420,850));avatar(s,1,(435,188,80,96));s.text('云边听风',(550,205,1100,65),36,weight=600)
    if state=='empty':s.text('互道一声好，开始传音吧。',(650,520,960,80),34,PALE,'center')
    else:
        for n,(value,mine) in enumerate([('道友好，一起来云台对弈吗？',False),('好呀，我正在调整卡组。',True),('等你准备好，我们切磋一局。',False)]):
            x=800 if mine else 470;y=340+n*154;pane(s,(x,y,880,118));s.paragraph(value,(x+35,y+22,810,80),30)
        if state in ['sending','send_failure']:s.text('发送中…' if state=='sending' else '发送失败 · 点击重试',(1190,795,520,55),27,RED if state=='send_failure' else PALE,'right')
        if state=='send_failure':s.button('重试发送',(1470,840,250,48),'ctrl-006',next_state='ui-043::sending')
    s.control('ctrl-012','disabled' if state=='muted' else 'normal',(440,910,1050,76));s.text('已屏蔽此道友，解除后可发送消息' if state=='muted' else '输入消息…',(485,925,950,48),28,PALE)
    s.button('解除屏蔽' if state=='muted' else '发送',(1530,912,220,70),state='disabled' if state=='sending' else 'normal',next_state='ui-040::blocked' if state=='muted' else 'ui-043::sending');return s
MAIL=[('云台来信','欢迎道友初入云台'),('修习奖励','每日修习已完成'),('赛季提醒','本季将在12天后结束'),('好友切磋','邀你共赏一局对弈')]
def mail_list(state):
    s=Screen('ui-044',state,'云台来信');side(s,['全部邮件','系统通知','奖励邮件'],'奖励邮件' if state in ['reward','claimed'] else '全部邮件');pane(s,(395,170,1425,850))
    s.text('邮件 4 / 100' if state!='empty' else '邮件 0 / 100',(440,200,1000,55),32,weight=600);s.button('领取附件',(1480,198,260,62),state='disabled' if state in ['empty','claimed','expired'] else 'normal',next_state='ui-044::claimed')
    if state=='empty':state_art(s,35,(940,390,230,230));s.text('暂时没有新来信',(660,700,820,70),38,PALE,'center');return s
    for n,(title,desc) in enumerate(MAIL):
        y=315+n*155;row(s,title,desc,(440,y,1305,135),n==0,35);s.text('已过期' if state=='expired' and n==0 else '已领取' if state=='claimed' and n==0 else '含附件' if state=='reward' and n<2 else '未读' if state=='unread' else '已读',(1435,y+18,240,45),26,RED if state=='expired' else PALE,'right')
        s.actions.append({'label':'阅读'+title,'rect':[440,y,1305,135],'nextDesignState':'ui-045::expired' if state=='expired' else 'ui-045::claimed' if state=='claimed' else 'ui-045::claimable' if state=='reward' else 'ui-045::notification','businessLogicImplemented':False})
        if state=='unread' and n==0:s.control('ctrl-025','default',(1700,y+85,25,25))
    return s
def mail_detail(state):
    s=Screen('ui-045',state,'来信详情');pane(s,(215,180,1490,825));s.text('云台来信',(290,230,1320,75),42,weight=600);s.text('寄信人：云台信使   ·   剩余7天',(290,325,1320,50),27,PALE)
    s.paragraph('道友亲启：\n欢迎来到灵符对弈。备好一套卡组，与同道切磋，\n在一回合一回合的交锋中，找到自己的出牌之道。\n愿你落符从容，常得仙趣。',(290,430,1320,245),32)
    if state=='notification':s.text('此信为通知，无附件。',(300,740,1250,60),30,PALE)
    else:rewards(s,[(1,100),(2,40),(3,1)],(300,710,800,145))
    label='已领取' if state=='claimed' else '附件已过期' if state=='expired' else '重试领取' if state=='claim_error' else '返回邮件' if state=='notification' else '领取附件'
    if state=='claim_error':s.text('领取未成功，请检查网络后重试。',(300,900,780,50),27,RED)
    s.button(label,(1180,875,430,72),state='disabled' if state in ['claimed','expired'] else 'normal',next_state='ui-044::read' if state=='notification' else 'ui-045::claimed');return s
def settings(state):
    s=Screen('ui-046',state,'设置');selected={'sound':'声音','graphics':'画面','controls':'操作','language':'语言','confirm_reset':'声音'}[state];side(s,['声音','画面','操作','语言'],selected);pane(s,(400,170,1420,850))
    if state in ['sound','confirm_reset']:
        for n,(label,value) in enumerate([('总音量',80),('音乐',65),('音效',90)]):
            y=270+n*170;s.text(label,(470,y,380,60),34,weight=600);s.control('ctrl-016','normal',(900,y+12,660,40));s.control('ctrl-017','normal',(900+round(580*value/100),y-8,75,75));s.text(f'{value}%',(1640,y,120,60),30,align='right')
        s.text('静音',(470,800,600,65),34);s.control('ctrl-015','off',(1510,790,192,96))
    elif state=='graphics':
        for n,(label,value) in enumerate([('显示模式','窗口化'),('分辨率','1920 × 1080'),('画面质量','高清'),('帧率限制','60 帧')]):
            y=255+n*160;s.text(label,(470,y,650,60),34);s.button(value,(1190,y,520,66),'ctrl-006',next_state='ui-050::option_select');s.actions[-1]['optionSet']=['display_mode','resolution','quality','frame_rate'][n]
    elif state=='controls':
        for n,(label,value) in enumerate([('出牌确认','开启'),('目标提示','开启'),('战斗记录快捷键','Tab'),('结束回合快捷键','空格')]):
            y=250+n*160;s.text(label,(470,y,840,65),34)
            if n<2:s.control('ctrl-015','on',(1510,y-8,192,96))
            else:s.button(value,(1380,y,330,66),'ctrl-006')
    else:
        s.text('界面语言',(470,265,960,75),38,weight=600)
        for n,label in enumerate(['简体中文','English']):s.control('ctrl-014','on' if n==0 else 'off',(510,425+n*160,72,72));s.text(label,(640,425+n*160,950,72),36)
        s.text('更改后，在下一次进入主厅时生效。',(510,790,1130,70),28,PALE)
    s.button('恢复默认',(460,920,340,68),'ctrl-006',next_state='ui-046::confirm_reset');s.button('保存设置',(1350,920,370,68),next_state='ui-008::default')
    if state=='confirm_reset':modal(s,'恢复默认设置？','当前声音、画面和操作设置将恢复为默认值。','恢复默认','ui-046::sound',secondary_target='ui-046::sound')
    return s
HELP={'回合与灵气':'每回合开始时抽取1张牌，灵气上限增加1点，最多10点。\n花费灵气打出卡牌，准备妥当后结束回合。',
 '卡牌与流派':'选择一位英雄，搭配该流派与中立卡牌。\n一套卡组共30张，通常同名牌最多携带2张。',
 '攻击与目标':'灵侍通常在登场后的下一回合才能攻击。\n选择己方灵侍，再选择有效目标，完成攻击。',
 '合成与分解':'使用灵尘合成未拥有的卡牌。\n多余卡牌可以分解为灵尘，卡组正在使用的卡牌需先调整。'}
def help_ui(state):
    s=Screen('ui-047',state,'帮助与规则');side(s,list(HELP),list(HELP)[0]);pane(s,(395,170,1425,850));s.control('ctrl-012','focused' if state in ['search','no_results'] else 'normal',(440,205,1110,65));s.text('不存在的关键词' if state=='no_results' else '搜索规则',(480,215,1020,48),28,PALE);s.button('检索',(1580,205,175,65),'ctrl-006',next_state='ui-047::search')
    if state=='no_results':state_art(s,30,(930,410,230,230));s.text('没有找到相关说明',(660,720,820,70),38,PALE,'center')
    elif state in ['categories','search']:
        for n,(title,body) in enumerate(HELP.items()):
            y=315+n*165;row(s,title,body.split('。')[0]+'。',(440,y,1305,145),n==0,37);s.actions.append({'label':title,'rect':[440,y,1305,145],'nextDesignState':'ui-047::article','businessLogicImplemented':False})
    else:
        s.text('回合与灵气',(470,330,1240,85),42,weight=600);s.paragraph(HELP['回合与灵气'],(470,470,1240,260),34);s.text('接着了解：攻击与目标',(470,840,1130,65),30,PALE)
    return s
def reconnect(state):
    s=Screen('ui-049',state,'云台');lobby_body(s)
    title,body,label,ico={
      'lost':('连接已断开','正在保留当前对弈，请尝试重新连接。','重新连接',49),
      'reconnecting':('正在重新连接','正在恢复对弈状态，请稍候。','连接中',50),
      'restored':('连接已恢复','已重新连接到当前对弈。','返回对弈',47),
      'failed':('暂时无法恢复连接','请检查网络。当前对弈结果可稍后在主厅查看。','返回主厅',49),
      'opponent_left':('对手已离开','对手已退出本场对弈，结果已经确认。','查看结算',43)}[state]
    modal(s,title,body,label,'ui-021::player_turn' if state in ['lost','restored'] else 'ui-026::victory' if state=='opponent_left' else 'ui-008::default',None,icon_id=ico,disabled=state=='reconnecting');return s
def generic(state):
    if state=='option_select':
        s=settings('graphics');s.sid='ui-050';s.state=state;modal(s,'选择分辨率','选定后保存设置，即可应用。','使用选项','ui-046::graphics','取消','ui-046::graphics')
        for n,label in enumerate(['1920 × 1080','1600 × 900','1280 × 720']):
            s.control('ctrl-011','selected' if n==0 else 'normal',(650,500+n*55,620,48));s.control('ctrl-014','on' if n==0 else 'off',(668,505+n*55,38,38));s.text(label,(740,505+n*55,490,38),28)
        return s
    s=Screen('ui-050',state,'云台');lobby_body(s)
    data={'info':('温馨提示','调整卡组后记得保存。','知道了',None,37),'confirm_cancel':('返回主厅？','当前界面尚有未保存的修改。','确认返回','继续编辑',37),
      'quantity':('选择数量','选择要购买的牌包数量。','确认购买','取消',3),'condition_shortage':('灵尘不足','需要40灵尘，当前5灵尘。\n还差35灵尘。','前往收藏','取消',2),
      'locked':('此功能尚未解锁','完成“初入云台”教学后即可开启。','前往教学','返回',46),'error':('操作未完成','请检查连接后重试。本次未扣除资源。','重试','返回',49),
      'success':('操作成功','奖励已领取，愿你常得仙趣。','完成',None,47)}
    title,body,label,secondary,ico=data[state];target={'quantity':'ui-031::confirm','condition_shortage':'ui-010::list','locked':'ui-027::available','error':'ui-050::info'}.get(state,'ui-008::default');modal(s,title,body,label,target,secondary,'ui-015::editing' if state=='confirm_cancel' else 'ui-008::default',ico)
    if state=='quantity':
        # Repaint a compact quantity band between message and action row.
        s.control('ctrl-028','normal',(800,595,60,60));s.text('1',(890,595,140,60),36,align='center');s.control('ctrl-029','normal',(1070,595,60,60))
    return s
def notifications(state):
    s=Screen('ui-051',state,'云台');lobby_body(s,reward_badge=state=='badge')
    if state=='badge':s.text('有新奖励可领取',(890,968,930,55),27,PALE,'center')
    elif state=='network_banner':pane(s,(400,987,1120,45));icon(s,49,(420,991,36,36));s.text('网络连接不稳定，正在尝试恢复。',(480,990,980,38),27,RED)
    elif state=='loading':modal(s,'正在载入','资源载入中，请稍候。','载入中',None,None,icon_id=50,disabled=True)
    else:
        pane(s,(585,780,750,155));icon(s,1 if state=='reward_toast' else 47,(620,810,90,90));s.text('获得 100 金币' if state=='reward_toast' else '卡组已保存',(760,820,500,70),34,weight=600)
    return s
def signin(state):
    s=Screen('ui-052',state,'七日签到');s.text('清风赴约，日日有礼',(120,185,1100,75),40,weight=600);s.text('本期累计签到 '+('7' if state=='all_complete' else '3' if state=='claimed' else '2')+' 天',(1270,190,540,65),30,PALE,'right')
    for n in range(7):
        x=120+(n%4)*445;y=300+(n//4)*295;pane(s,(x,y,405,250));s.text('第'+str(n+1)+'天',(x+30,y+20,345,55),32,align='center',weight=600)
        icon(s,3 if n==6 else 2 if n in [2,4] else 1,(x+145,y+86,115,115));s.text('牌包 × 1' if n==6 else '灵尘 × 20' if n in [2,4] else '金币 × 50',(x+45,y+191,315,44),27,align='center')
        done=state=='all_complete' or n<2 or state=='claimed' and n==2
        if done:icon(s,48,(x+325,y+12,60,60))
        elif state=='missed' and n==2:icon(s,46,(x+325,y+12,60,60))
    label='本期已全部领取' if state=='all_complete' else '今日已签到' if state=='claimed' else '领取今日奖励' if state=='claimable' else '下次再来' if state=='missed' else '今日可签到'
    s.button(label,(650,930,620,74),state='disabled' if state in ['claimed','all_complete','missed'] else 'normal',next_state='ui-052::claimed');return s
def deck_manage(state):
    s=Screen('ui-053',state,'我的卡组');status(s,'起手听风','剑修 · 30张卡牌',39,None,rect=(200,200,1520,780))
    if state=='menu':
        modal(s,'卡组管理','起手听风 · 剑修 · 30张','返回卡组','ui-014::selected',None)
        for n,(label,target) in enumerate([('重命名','ui-053::rename'),('复制卡组','ui-053::copy'),('删除卡组','ui-053::delete_confirm')]):s.button(label,(610+n*240,550,220,66),'ctrl-007' if n==2 else 'ctrl-006',next_state=target)
        return s
    if state=='deleted':modal(s,'卡组已删除','卡牌仍保留在收藏中，可以重新搭配。','返回卡组','ui-014::list',None,icon_id=47);return s
    if state=='delete_confirm':modal(s,'删除这套卡组？','将删除“起手听风”的卡组配置，卡牌仍会保留。','确认删除','ui-053::deleted','保留卡组','ui-014::selected',39);return s
    if state=='limit_reached':modal(s,'卡组位已满','当前已有9套卡组，请先删除一套再复制。','返回卡组','ui-014::limit_reached',None,icon_id=46);return s
    title='复制卡组' if state=='copy' else '重命名卡组';modal(s,title,'为卡组起一个好记的名字。','保存','ui-014::selected','取消','ui-014::selected',disabled=state=='invalid_name')
    s.control('ctrl-012','invalid' if state=='invalid_name' else 'focused',(650,550,620,70));s.text('名字太长而且含有不可用字符！' if state=='invalid_name' else '起手听风·副本' if state=='copy' else '起手听风',(685,558,550,55),29,RED if state=='invalid_name' else INK)
    if state=='invalid_name':s.text('请使用2—10个汉字、字母或数字',(655,630,610,42),24,RED)
    return s

if __name__=='__main__':
    export_batch('support',[(f'ui-{n:03d}',fn) for n,fn in [(35,quest_list),(36,quest_detail),(37,achievements),(38,ranking),(39,season),(40,friends),(41,friend_profile),(42,invitations),(43,chat),(44,mail_list),(45,mail_detail),(46,settings),(47,help_ui),(49,reconnect),(50,generic),(51,notifications),(52,signin),(53,deck_manage)]])
