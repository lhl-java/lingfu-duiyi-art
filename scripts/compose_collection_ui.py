"""Produce every collection/detail/crafting/deck-design state from real painted assets."""
from PIL import Image,ImageDraw
from pathlib import Path
import json,math
from ui_art_compositor import Screen,ROOT,ITEMS,CARDS,card_preview_values,font,read,write,rel,sha,stamp
from ui_batch_tools import state_art
PALE='#597267';RED='#a44733'
FACTIONS={'f01':'剑修','f02':'符师','f03':'丹修','neutral':'中立','token':'衍生'}
TYPES={'minion':'灵侍','spell':'法术','relic':'法器'}
CORE=['collectible-f01-minion-01','collectible-f01-minion-02','collectible-f01-spell-01','collectible-f01-spell-02','collectible-f01-relic-01','collectible-f01-relic-02']

def wallet(s,dust=1200):
    s.pic('delivery/ui/icons/icon-001.png',(1350,49,44,44));s.text('680',(1400,50,120,44),28)
    s.pic('delivery/ui/icons/icon-002.png',(1350,100,44,44));s.text(str(dust),(1400,100,120,44),28)
def sidebar(s,selected='全部卡牌'):
    s.control('ctrl-003','default',(58,162,220,870))
    for n,label in enumerate(['全部卡牌','剑修','符师','丹修','中立']):
        s.button(label,(78,190+n*77,180,60),'ctrl-005' if label==selected else 'ctrl-006',next_state='ui-010::filtered' if n else 'ui-010::list')
    s.text('卡牌类型',(88,612,160,44),26,PALE)
    for n,label in enumerate(['灵侍','法术','法器']):
        s.pic(f'delivery/ui/icons/icon-{10+n:03d}.png',(88,670+n*68,44,44));s.text(label,(148,670+n*68,90,44),26)
    s.button('卡组列表',(78,945,180,58),'ctrl-005',next_state='ui-014::list')
def search(s,label='搜索卡牌'):
    s.control('ctrl-012','normal',(320,156,780,56));s.pic('delivery/ui/icons/icon-030.png',(333,165,38,38))
    s.text(label,(390,160,680,48),26,PALE);s.button('清除筛选',(1120,156,180,56),'ctrl-006',next_state='ui-010::list')
def card_grid(s,ids,owned=True,adding=False,full=False):
    for n,cid in enumerate(ids):
        x=320+n%3*335;y=223+n//3*390;s.card(cid,(x,y,270,360),True)
        if not owned:s.pic('delivery/ui/icons/icon-046.png',(x+205,y+30,48,48))
        if adding:
            s.control('ctrl-029','disabled' if full else 'normal',(x+212,y+299,48,48));s.actions.append({'label':'加入'+CARDS[cid]['name'],'rect':[x,y,270,360],'nextDesignState':'ui-015::full' if full else 'ui-015::editing','businessLogicImplemented':False})
        else:s.actions.append({'label':'查看'+CARDS[cid]['name'],'rect':[x,y,270,360],'nextDesignState':'ui-011::owned' if owned else 'ui-011::not_owned','businessLogicImplemented':False})
def pager(s):
    s.button('上一页',(560,988,160,44),'ctrl-006');s.text('1 / 18',(750,988,190,44),26,align='center');s.button('下一页',(970,988,160,44),'ctrl-006')
def collection(state):
    s=Screen('ui-010',state,'卡牌收藏');wallet(s);sidebar(s,'符师' if state=='filtered' else '全部卡牌');search(s,'不存在的卡名' if state=='search_empty' else '搜索卡牌')
    s.control('ctrl-003','default',(1330,176,525,856))
    if state in ('search_empty','error'):
        state_art(s,30 if state=='search_empty' else 49,(665,330,250,250))
        s.text('没有找到相符卡牌' if state=='search_empty' else '收藏暂时未能同步',(430,635,720,70),36,align='center',weight=600)
        s.text('试试其他名称，或清除当前筛选条件' if state=='search_empty' else '请检查网络连接后重试',(430,720,720,55),28,PALE,align='center')
        s.button('清除搜索' if state=='search_empty' else '重新同步',(650,815,290,70),next_state='ui-010::list')
        s.text('选择卡牌后查看详情',(1390,530,400,70),30,PALE,align='center');return s
    ids=[cid.replace('f01','f02') for cid in CORE] if state=='filtered' else CORE
    card_grid(s,ids,state!='not_owned');pager(s);cid=ids[0];row=CARDS[cid]
    s.text(row['name'],(1370,193,445,60),36,align='center',weight=600);s.card(cid,(1405,260,360,480),True)
    s.text('未拥有' if state=='not_owned' else '已拥有 2 张',(1400,755,380,50),28,RED if state=='not_owned' else PALE,align='center')
    s.paragraph('点击卡牌查看规则与来源，\n也可合成或分解卡牌。',(1390,825,405,92),27)
    s.button('查看详情',(1410,940,355,64),next_state='ui-011::not_owned' if state=='not_owned' else 'ui-011::owned');return s

def detail_body(s,state,dust=1200,owned_count=None):
    wallet(s,dust);cid='token-01' if state=='token' else CORE[2] if state=='spell_owned' else CORE[4] if state=='relic_owned' else CORE[0];row=CARDS[cid];v=card_preview_values(cid)
    s.card(cid,(320,180,600,800));s.control('ctrl-003','default',(1020,190,800,810))
    s.text(row['name'],(1080,230,670,75),46,weight=600)
    s.text(FACTIONS[row['card']['factionId']]+' · '+TYPES[row['card']['type']],(1080,330,640,50),30,PALE)
    s.paragraph(v['rule'],(1080,410,650,135),34)
    s.text('灵气消耗 '+str(v['cost']),(1080,568,630,50),30)
    kind=row['card']['type'];s.text('攻击 '+str(v['attack'])+'  ·  生命 '+str(v['health']) if kind=='minion' else '攻击 '+str(v['attack'])+'  ·  耐久 '+str(v['durability']) if kind=='relic' else '法术 · 无独立攻击与生命',(1080,625,630,50),30)
    if state=='rarity':
        for n,label in enumerate(['素品','灵品','仙品','天品']):
            s.pic(f'delivery/cards/components/rarity-{n+1:02d}.png',(1080+n*160,700,104,104));s.text(label,(1080+n*160,810,104,44),24,align='center')
    else:
        s.text('衍生灵侍 · 不可合成或分解' if state=='token' else '未拥有' if state in ('not_owned','craftable','insufficient') else f'已拥有 {owned_count if owned_count is not None else 2} 张',(1080,710,660,55),30,RED if state=='insufficient' else PALE)
        s.paragraph('对战中的召唤效果可产生此灵侍。' if state=='token' else '玉风拂过，灵符自有回应。',(1080,785,650,80),26,PALE)
    if state=='token':s.button('返回收藏',(1240,900,390,70),next_state='ui-010::list')
    elif state=='insufficient':
        s.text('灵尘不足，尚缺 35',(1080,850,650,50),28,RED);s.button('合成 1 张',(1080,920,320,65),state='disabled');s.button('返回收藏',(1440,920,310,65),'ctrl-006',next_state='ui-010::list')
    else:
        s.button('合成 1 张 · 40 灵尘',(1080,920,350,65),next_state='ui-012::confirm');s.button('分解多余',(1460,920,280,65),'ctrl-006',state='disabled' if state in ('not_owned','craftable') else 'normal',next_state='ui-013::confirm')
    return cid
def detail(state):
    s=Screen('ui-011',state,'卡牌详情');detail_body(s,state,5 if state=='insufficient' else 1200);return s
def modal_frame(s,title,rect=(510,270,900,600)):
    s.dim();s.control('ctrl-002','default',rect);s.control('ctrl-004','default',(630,220,660,128));s.text(title,(720,244,480,70),40,'#fff0c4','center',600)
def craft(state,disenchant=False):
    sid='ui-013' if disenchant else 'ui-012';title='分解卡牌' if disenchant else '合成卡牌';s=Screen(sid,state,'卡牌详情')
    background_state='owned' if disenchant or state=='success' else 'insufficient' if state=='insufficient' else 'not_owned'
    dust=5 if state=='insufficient' else 1205 if state=='success' and disenchant else 1160 if state=='success' else 1200
    owned=2 if disenchant and state in ['protected','success'] else 3 if disenchant else 1 if state=='success' else 0
    detail_body(s,background_state,dust,owned)
    modal_frame(s,title);cid=CORE[0];s.card(cid,(565,350,240,320),True)
    if state in ('success','failure','pending'):
        icon='icon-047' if state=='success' else 'icon-049' if state=='failure' else 'icon-050';s.pic('delivery/ui/icons/'+icon+'.png',(890,370,104,104))
        message=('分解成功' if disenchant else '合成成功') if state=='success' else '本次操作未完成' if state=='failure' else '正在处理，请稍候'
        s.text(message,(1020,375,310,80),34,RED if state=='failure' else '#294d43',weight=600)
        tail=('已获得 5 灵尘，剩余 2 张' if disenchant else '已获得 1 张，剩余 1160 灵尘') if state=='success' else '未扣除资源，可稍后重试' if state=='failure' else '处理中请勿重复操作'
        s.paragraph(tail,(875,510,450,125),28,PALE)
        s.button('返回详情' if state=='success' else '重试' if state=='failure' else '处理中',(855,735,450,70),state='disabled' if state=='pending' else 'normal',next_state='ui-011::owned' if state=='success' else sid+'::confirm')
        return s
    protected=state=='protected';short=state=='insufficient';quantity=0 if protected else 1
    s.text(CARDS[cid]['name'],(865,350,460,65),34,weight=600);s.text('可分解 0 张' if protected else '拥有 3 张' if disenchant else '拥有 0 张',(865,425,460,50),27,PALE)
    s.control('ctrl-028','disabled' if protected else 'normal',(870,500,64,64));s.text(str(quantity),(980,500,110,64),36,align='center');s.control('ctrl-029','disabled' if protected else 'normal',(1140,500,64,64))
    s.pic('delivery/ui/icons/icon-002.png',(868,595,48,48));s.text('获得 5 灵尘' if disenchant else '消耗 40 灵尘',(935,590,390,60),30)
    if protected:s.paragraph('卡组正在使用此牌。\n请先调整“起手听风”卡组。',(865,650,440,85),25,RED)
    elif short:s.text('现有 5，尚缺 35',(865,663,440,52),27,RED)
    else:s.text('分解后剩余 2 张' if disenchant else '现有灵尘 1200',(865,663,440,52),27,PALE)
    s.button('取消',(610,744,210,66),'ctrl-006',next_state='ui-011::owned');s.button('先调整卡组' if protected else '灵尘不足' if short else '确认分解' if disenchant else '确认合成',(860,744,450,66),state='disabled' if short else 'normal',next_state='ui-015::editing' if protected else sid+'::pending')
    return s

DECKS=['起手听风','竹海试剑','云台守心','符铃流转','护身成阵','流云收势','百草回春','灵露生机','玉液归元']
def deck_list(state):
    s=Screen('ui-014',state,'我的卡组');wallet(s);limit=state=='limit_reached';count=0 if state=='empty' else 9 if limit else 3
    s.text(f'卡组 {count} / 9',(105,168,450,65),34,weight=600);s.button('卡牌收藏',(1330,165,220,62),'ctrl-006',next_state='ui-010::list');s.button('新建卡组',(1590,165,230,62),state='disabled' if limit else 'normal',next_state='ui-009::list')
    if state=='empty':
        state_art(s,38,(780,330,330,330));s.text('还没有卡组',(570,710,780,70),40,align='center',weight=600);s.text('选择英雄，搭配30张卡牌开始对弈',(480,805,960,70),30,PALE,align='center');s.button('创建第一套卡组',(710,930,500,75),next_state='ui-009::list');return s
    for n in range(count):
        x=110+n%3*590;y=275+n//3*238;hero=n//3+1 if limit else n+1;hero=min(3,hero)
        s.control('ctrl-003','default',(x,y,545,212));s.pic(f'delivery/characters/hero-{hero:02d}/portrait.png',(x+20,y+8,140,175))
        s.text(DECKS[n],(x+175,y+20,330,54),32,weight=600);s.text(['剑修','符师','丹修'][hero-1]+' · 30 张',(x+175,y+85,330,45),26,PALE)
        s.button('编辑',(x+175,y+144,100,48),'ctrl-006',next_state='ui-015::full');s.button('管理',(x+290,y+144,100,48),'ctrl-006',next_state='ui-053::menu');s.button('已选中' if state=='selected' and n==0 else '对战',(x+405,y+144,115,48),next_state='ui-017::casual')
        if state=='selected' and n==0:s.pic('delivery/ui/icons/icon-047.png',(x+490,y+2,40,40))
    s.text('卡组位已满，请删除不再使用的卡组后新建。' if limit else '选择一套卡组，可编辑、重命名、复制或删除。',(150,1004,1610,46),26,RED if limit else PALE,align='center');return s

def editor_body(s,scenario):
    wallet(s);sidebar(s,'剑修');search(s);pool=CORE;full=scenario in ['full','copy_limit','hero_conflict'];card_grid(s,pool,adding=True,full=full)
    s.control('ctrl-003','default',(1325,176,535,856));s.pic('delivery/characters/hero-01/portrait.png',(1345,185,105,122))
    s.text('起手听风',(1470,190,335,55),34,weight=600);s.text('剑修 · 沈青岚',(1470,251,335,42),26,PALE)
    total=30 if full else 26 if scenario=='incomplete' else 29 if scenario=='unsaved' else 28
    s.text(f'{total}/30',(1715,286,120,45),30,RED if scenario in ['copy_limit','hero_conflict','incomplete'] else '#294d43','right',600)
    ids=[cid for cid in CARDS if cid.startswith('collectible-f01-')][:15]
    for n,cid in enumerate(ids):
        yy=340+n*34;quantity=2 if n<total//2 else 1 if total%2 and n==total//2 else 0
        if scenario=='copy_limit':quantity=3 if n==0 else 1 if n==14 else 2
        if scenario=='hero_conflict' and n==14:cid='collectible-f02-minion-01'
        s.control('ctrl-011','normal',(1350,yy,480,32));color=RED if scenario=='copy_limit' and n==0 or scenario=='hero_conflict' and n==14 else '#294d43'
        s.text(CARDS[cid]['name'] if quantity else '待加入卡牌',(1360,yy,330,32),24,color)
        s.text('×'+str(quantity) if quantity else '—',(1700,yy,62,32),24,color,'right')
        if quantity:
            s.control('ctrl-028','normal',(1788,yy,32,32));s.actions.append({'label':'移除'+CARDS[cid]['name'],'rect':[1788,yy,32,32],'nextDesignState':'ui-015::editing','businessLogicImplemented':False})
    message={'editing':'还可加入2张卡牌','full':'卡组已满，可移除卡牌进行替换','incomplete':'还需加入4张卡牌后参与对战','copy_limit':'同名卡牌最多携带2张','hero_conflict':'含有符师专属卡牌，请移除','unsaved':'当前有未保存的更改'}[scenario]
    s.text(message,(1350,866,480,48),25,RED if scenario in ['copy_limit','hero_conflict','incomplete'] else PALE,align='center')
    s.layers.append({'kind':'dynamic_cost_curve','previewValues':[2,5,7,6,4,3,2,1],'rect':[1360,920,450,53]})
    draw=ImageDraw.Draw(s.image)
    for n,value in enumerate([2,5,7,6,4,3,2,1]):
        xx=1365+n*56;draw.rounded_rectangle((xx,962-value*6,xx+28,962),radius=4,fill='#438e76');s.text(str(n),(xx,965,28,22),18,PALE,'center')
    s.button('保存卡组',(1350,988,220,44),next_state='ui-014::selected');s.button('进入对战',(1600,988,220,44),'ctrl-006',state='normal' if scenario=='full' else 'disabled',next_state='ui-016::valid')
def editor(state):
    s=Screen('ui-015',state,'卡组编辑');editor_body(s,state)
    if state=='unsaved':
        modal_frame(s,'保存更改？',(520,320,880,430));s.paragraph('卡组“起手听风”有未保存的更改。\n保存后返回，或继续编辑。',(620,410,680,135),32)
        s.button('继续编辑',(610,630,285,66),'ctrl-006',next_state='ui-015::editing');s.button('保存并返回',(955,630,345,66),next_state='ui-014::selected')
    return s
def validation(state):
    s=Screen('ui-016',state,'卡组编辑');scenario='incomplete' if state=='invalid_count' else 'hero_conflict' if state=='incompatible' else 'full';editor_body(s,scenario)
    modal_frame(s,'卡组检查',(500,270,920,590));s.pic('delivery/ui/icons/icon-047.png' if state=='valid' else 'delivery/ui/icons/icon-046.png',(570,375,110,110))
    title,body,button,target={
      'valid':('卡组可以参与对战','卡牌30/30；流派一致；携带数量符合要求。','进入对战','ui-017::casual'),
      'missing_cards':('缺少2张卡牌','当前尚未拥有所需卡牌，请合成或替换后再参与对战。','前往合成','ui-012::confirm'),
      'invalid_count':('卡组尚未补齐','当前26/30张，还需加入4张卡牌。','继续编辑','ui-015::incomplete'),
      'incompatible':('存在流派不符卡牌','朱砂符童属于符师，无法加入沈青岚的剑修卡组。','定位卡牌','ui-015::hero_conflict')}[state]
    s.text(title,(730,385,590,70),38,RED if state!='valid' else '#294d43',weight=600);s.paragraph(body,(620,535,685,125),30)
    s.button('返回',(570,740,230,66),'ctrl-006',next_state='ui-015::editing');s.button(button,(860,740,470,66),next_state=target);return s

if __name__=='__main__':
    from ui_batch_tools import export_batch
    export_batch('collection',[('ui-010',collection),('ui-011',detail),('ui-012',lambda state:craft(state)),('ui-013',lambda state:craft(state,True)),('ui-014',deck_list),('ui-015',editor),('ui-016',validation)])
    write(ROOT/'records/ui-preview-data-scope.json',{'scope':'Original art-layout test values only; not copied account/business data and not implemented game balance.',
      'wallet':{'gold':680,'dust':1200,'shortageDust':5},'defaultCard':{'id':CORE[0],**card_preview_values(CORE[0])},
      'deckNames':DECKS,'cardExamples':{cid:card_preview_values(cid) for cid in CORE},'source':'config/content-scope.json','implemented':False})
