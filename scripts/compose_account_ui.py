"""Original account, startup, notice, main hall and hero selection art states."""
from ui_batch_tools import *
from PIL import Image

def bootbase(sid,state):
    s=Screen(sid,state,'');s.image=Image.new('RGBA',(1920,1080),'#1b493d');s.texts=[];s.refs={};s.layers=[];s.actions=[]
    s.control('ctrl-001','default',(24,24,1872,1032));s.pic('art/scenes/board-01-background-v1.png',(124,70,1672,941));return s
def startup(state):
    s=bootbase('ui-001',state);s.pic('delivery/branding/logo-horizontal.png',(430,180,1060,440));pane(s,(420,695,1080,220));s.text('轻叩灵符，来一局仙趣对弈',(490,720,940,75),40,align='center');s.text('点击任意位置继续',(600,825,720,50),30,PALE,'center');s.actions.append({'label':'继续','rect':[124,70,1672,941],'nextDesignState':'ui-002::checking','businessLogicImplemented':False});return s
def updates(state):
    s=bootbase('ui-002',state);s.pic('delivery/branding/logo-horizontal.png',(590,100,740,300));pane(s,(420,485,1080,450))
    title,body,ratio={'checking':('检查更新','正在核对资源版本',.12),'progress':('资源更新','正在下载对弈资源',.65),'complete':('更新完成','资源已准备就绪',1),'network_error':('连接异常','未能连接到云台，请稍后重试',0),'maintenance':('云台维护','维护期间暂时无法进入，请稍后再来',0),'unsupported':('版本提示','请更新客户端版本后继续',0)}[state]
    s.text(title,(510,525,900,75),42,align='center',weight=600);s.text(body,(490,630,940,65),30,PALE,'center')
    if ratio:
        progress(s,(560,745,800,45),ratio);s.text(f'{round(ratio*100)}%',(720,810,480,50),30,align='center')
        if state=='complete':s.button('继续',(1270,825,170,60),next_state='ui-003::list')
    else:s.button('更新版本' if state=='unsupported' else '查看公告' if state=='maintenance' else '重新连接',(700,775,520,75),next_state='ui-003::selected' if state=='maintenance' else 'ui-002::checking')
    return s
NOTICES=[('初入云台','欢迎道友来到灵符对弈'),('修习指引','学习第一套卡组的搭配'),('维护公告','云台维护安排与说明')]
def notice(state):
    s=Screen('ui-003',state,'云台公告')
    if state in ['empty','error']:
        status(s,'暂无公告' if state=='empty' else '公告未能载入','新的来信将在这里展示。' if state=='empty' else '请检查网络后重试。',35 if state=='empty' else 49,'继续登录' if state=='empty' else '重新载入','ui-004::default' if state=='empty' else 'ui-003::list');return s
    pane(s,(75,175,560,845));pane(s,(680,175,1150,845))
    for n,(title,sub) in enumerate(NOTICES):
        y=220+n*185;row(s,title,sub,(105,y,500,155),n==0,35);s.actions.append({'label':title,'rect':[105,y,500,155],'nextDesignState':'ui-003::selected','businessLogicImplemented':False})
    s.text('初入云台',(750,225,1000,85),44,weight=600);s.text('云台公告 · 今日',(750,335,980,55),28,PALE)
    s.paragraph('欢迎道友来到灵符对弈。\n选择一位英雄，搭配属于自己的30张灵符，\n与同道展开一场从容有趣的回合对弈。\n初次到来，可先进入“初入云台”学习基础规则。',(750,455,990,330),34)
    s.button('前往登录',(1130,895,580,75),next_state='ui-004::default');return s
def login(state):
    s=bootbase('ui-004',state);s.pic('delivery/branding/logo-horizontal.png',(620,75,680,285));s.control('ctrl-002','default',(470,360,980,630));s.control('ctrl-004','default',(620,310,680,128));s.text('道友登录',(700,330,520,78),42,'#fff0c4','center',600)
    for y,label,value in [(480,'账号','道友账号'),(600,'密码','••••••••')]:s.text(label,(555,y,140,65),32);s.control('ctrl-012','disabled' if state=='submitting' else 'normal',(730,y,590,65));s.text(value,(765,y+3,520,58),30,PALE)
    checked=state!='agreement_required';s.control('ctrl-013','on' if checked else 'off',(570,716,56,56));s.text('同意《用户协议》与《隐私说明》',(650,720,670,55),27)
    message={'default':'欢迎道友来到云台','submitting':'正在连接，请稍候','failure':'连接未成功，请重试','agreement_required':'请先阅读并同意协议'}[state];s.text(message,(560,800,800,55),28,RED if state in ['failure','agreement_required'] else PALE,'center')
    s.button('连接中' if state=='submitting' else '进入云台',(715,875,490,75),state='disabled' if state in ['submitting','agreement_required'] else 'normal',next_state='ui-005::list');return s
REGIONS=['青云台','听竹台','丹霞台']
def regions(state):
    s=Screen('ui-005',state,'地区选择');s.text('选择云台',(120,185,1000,75),40,weight=600)
    for n,name in enumerate(REGIONS):
        x=130+n*590;pane(s,(x,300,530,535));icon(s,46 if state=='maintenance' and n==1 else 9,(x+155,345,220,220));s.text(name,(x+45,620,440,75),40,align='center',weight=600);s.text('维护中' if state=='maintenance' and n==1 else '流畅',(x+55,730,420,55),30,RED if state=='maintenance' and n==1 else PALE,'center')
        if state=='selected' and n==0:icon(s,47,(x+430,320,55,55))
    s.button('进入青云台',(650,925,620,78),next_state='ui-006::editing');return s
def avatar_picker(s,target='ui-006::editing'):
    modal(s,'选择头像','选择一位英雄作为你的道友头像。','使用头像',target,'返回',target)
    for n in range(3):avatar(s,n+1,(650+n*220,530,170,135))
    icon(s,47,(785,548,38,38))
def creation_body(s,invalid=False):
    pane(s,(270,190,1380,825));avatar(s,1,(340,250,360,420));s.button('选择头像',(350,740,340,65),'ctrl-006',next_state='ui-006::avatar_select');s.text('道友名号',(820,300,670,65),38,weight=600)
    s.control('ctrl-012','invalid' if invalid else 'focused',(810,420,680,85));s.text('这个名号太长且不可用！' if invalid else '云台道友',(850,430,600,65),34,RED if invalid else INK);s.text('请使用2—10个汉字、字母或数字',(820,550,670,60),28,RED if invalid else PALE)
    s.text('选定后仍可在资料中修改。',(820,660,670,60),28,PALE);s.button('确认名号',(840,845,610,78),state='disabled' if invalid else 'normal',next_state='ui-006::confirm')
def creation(state):
    s=Screen('ui-006',state,'初入云台');creation_body(s,state=='invalid_name')
    if state=='avatar_select':avatar_picker(s)
    elif state=='confirm':modal(s,'以此名号入云台？','道友名号：云台道友\n头像：沈青岚','确认创建','ui-006::success','继续修改','ui-006::editing')
    elif state=='success':modal(s,'欢迎，云台道友','名号已备妥，可以开始你的第一局修习。','进入云台','ui-008::new_player',None,icon_id=47)
    return s
def profile(state):
    s=Screen('ui-007',state,'我的资料');pane(s,(220,190,1480,825));avatar(s,1,(300,265,420,490));s.text('云台道友',(820,265,720,85),44,weight=600);s.text('道友编号 10001',(820,390,720,60),30,PALE);s.text('偏好流派 · 剑修',(820,505,720,60),32);s.text('本季积分 980 · 筑基',(820,610,720,60),32)
    s.button('修改名号',(820,860,330,72),'ctrl-006',next_state='ui-007::edit');s.button('更换头像',(1210,860,330,72),next_state='ui-007::avatar_select')
    if state=='avatar_select':avatar_picker(s,'ui-007::default')
    elif state=='edit':modal(s,'修改名号','请输入新的道友名号。','保存','ui-007::default','取消','ui-007::default');s.control('ctrl-012','focused',(650,550,620,75));s.text('云台听风',(690,560,540,55),32)
    elif state=='error':modal(s,'资料未能保存','请检查连接后重试。原有资料仍被保留。','重试','ui-007::edit','返回','ui-007::default',49)
    return s
def lobby(state):s=Screen('ui-008',state,'云台');lobby_body(s,state=='new_player',state=='reward_badge');s.actions.append({'label':'我的资料','rect':[112,190,608,126],'nextDesignState':'ui-007::default','businessLogicImplemented':False});return s
HEROES=[('沈青岚','剑修','御剑随心，善于主动出击。'),('苏小铃','符师','符阵流转，善于法术配合。'),('胡百草','丹修','百草济世，善于护身回复。')]
def heroes(state):
    s=Screen('ui-009',state,'选择英雄');s.text('选择流派，搭配你的卡组',(120,175,1350,75),38,weight=600)
    for n,(name,faction,desc) in enumerate(HEROES):
        x=120+n*600;pane(s,(x,280,550,690));s.pic(f'delivery/characters/hero-{n+1:02d}/master.png',(x+55,325,440,440));s.text(name,(x+45,760,460,65),38,align='center',weight=600);s.text(faction,(x+45,835,460,45),28,PALE,'center');s.text(desc,(x+35,898,480,50),24,PALE,'center')
        if state in ['locked','unlock_detail'] and n==2:icon(s,46,(x+400,305,100,100))
        if state=='selected' and n==0:icon(s,47,(x+450,305,65,65))
        s.actions.append({'label':'选择'+name,'rect':[x,280,550,690],'nextDesignState':'ui-009::unlock_detail' if state=='locked' and n==2 else 'ui-009::selected','businessLogicImplemented':False})
    s.button('使用剑修',(720,987,480,52),next_state='ui-015::editing')
    if state=='unlock_detail':modal(s,'丹修尚未解锁','完成“赤炉修习”教学后，即可使用胡百草。','前往教学','ui-028::unlocked','返回','ui-009::locked',46)
    return s

if __name__=='__main__':export_batch('account',[(f'ui-{n:03d}',fn) for n,fn in [(1,startup),(2,updates),(3,notice),(4,login),(5,regions),(6,creation),(7,profile),(8,lobby),(9,heroes)]])
