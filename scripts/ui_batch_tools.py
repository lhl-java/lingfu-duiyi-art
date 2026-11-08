"""Shared art layout helpers; no engine or application behavior."""
from pathlib import Path
import math
from PIL import Image,ImageDraw
from ui_art_compositor import Screen,ROOT,ITEMS,read,write,rel,sha,stamp,font
INK='#294d43';PALE='#597267';RED='#a44733'
EMPTY_ART_BY_STATE={
    ('ui-003','error'):'empty-08',
    ('ui-010','search_empty'):'empty-06',('ui-010','error'):'empty-08',
    ('ui-014','empty'):'empty-02',('ui-017','locked'):'empty-07',
    ('ui-029','error'):'empty-08',('ui-035','empty'):'empty-05',
    ('ui-037','locked'):'empty-07',('ui-038','error'):'empty-08',
    ('ui-040','empty'):'empty-04',('ui-040','search_empty'):'empty-06',
    ('ui-044','empty'):'empty-03',('ui-047','no_results'):'empty-06'
}

def pane(s,rect):s.control('ctrl-003','default',rect)
def icon(s,n,rect):s.pic(f'delivery/ui/icons/icon-{n:03d}.png',rect)
def state_art(s,fallback,rect):
    asset_id=EMPTY_ART_BY_STATE.get((s.sid,s.state))
    if asset_id and ITEMS[asset_id]['artAcceptance']=='accepted':
        s.pic(ITEMS[asset_id]['formalOutputPath'],rect)
    else:
        icon(s,fallback,rect)
def rank_variant(asset_id, screen_id, state):
    achieved = state=='rank_up' or (screen_id=='ui-039' and state!='preview' and int(asset_id[-2:])<=3)
    return 'achieved' if achieved else 'normal'

def rank_badge(s, number, rect, fallback):
    asset_id=f'rank-{number:02d}'
    row=ITEMS[asset_id]
    state=rank_variant(asset_id,s.sid,s.state)
    variant=next(v for v in row['variants'] if v['state']==state)
    if variant['artAcceptance']=='accepted':
        s.pic(variant['outputPath'],rect)
    else:
        icon(s,fallback,rect)

def avatar(s,n,rect):s.pic(f'delivery/characters/hero-{n:02d}/portrait.png',rect)
def tabs(s,labels,selected,y=164,x=94,width=230):
    for n,label in enumerate(labels):
        s.button(label,(x+n*(width+18),y,width,60),'ctrl-005' if label==selected else 'ctrl-006',next_state=None)
def side(s,labels,selected,targets=None):
    pane(s,(65,164,290,864))
    for n,label in enumerate(labels):
        s.button(label,(90,194+n*82,240,64),'ctrl-005' if label==selected else 'ctrl-006',next_state=(targets or {}).get(label))
def progress(s,rect,ratio):
    x,y,w,h=rect;s.control('ctrl-020','default',rect)
    if ratio>0:s.control('ctrl-021','default',(x+4,y+4,max(12,round((w-8)*min(1,ratio))),h-8))
    s.layers.append({'kind':'progress_value','rect':list(rect),'ratio':ratio,'previewOnly':True})
def status(s,title,body,icon_id=47,button='返回',target='ui-008::default',rect=(410,270,1100,610)):
    x,y,w,h=rect;pane(s,rect);state_art(s,icon_id,(x+60,y+95,160,160));s.text(title,(x+270,y+90,w-340,80),40,weight=600)
    s.paragraph(body,(x+270,y+215,w-340,145),30,PALE)
    if button:s.button(button,(x+w//2-220,y+h-125,440,70),next_state=target)
def modal(s,title,body,primary='确认',target=None,secondary='取消',secondary_target=None,icon_id=None,disabled=False):
    s.dim();s.control('ctrl-002','default',(490,290,940,530));s.control('ctrl-004','default',(620,240,680,128));s.text(title,(700,262,520,74),40,'#fff0c4','center',600)
    if icon_id:icon(s,icon_id,(600,420,120,120));rect=(770,418,530,165)
    else:rect=(620,418,680,165)
    s.paragraph(body,rect,32)
    if secondary:s.button(secondary,(610,690,270,66),'ctrl-006',next_state=secondary_target)
    s.button(primary,(940 if secondary else 735,690,370 if secondary else 450,66),state='disabled' if disabled else 'normal',next_state=target)
def rewards(s,values,rect=(620,710,700,145)):
    x,y,w,h=rect;each=w//max(1,len(values))
    for n,(kind,value) in enumerate(values):
        size=min(130,h,each-12);xx=x+n*each;s.control('ctrl-022','normal',(xx,y,size,size));icon(s,kind,(xx+round(size*.21),y+round(size*.09),round(size*.58),round(size*.58)));s.text(str(value),(xx+6,y+round(size*.67),size-12,round(size*.27)),min(25,round(size*.20)),align='center')
def row(s,title,body,rect,selected=False,icon_id=None):
    x,y,w,h=rect;s.control('ctrl-011','selected' if selected else 'normal',rect)
    if icon_id:icon(s,icon_id,(x+22,y+22,70,70));offset=112
    else:offset=28
    s.text(title,(x+offset,y+14,w-offset-30,48),30,weight=600);s.text(body,(x+offset,y+65,w-offset-30,42),24,PALE)
def lobby_body(s,new_player=False,reward_badge=False):
    pane(s,(80,170,720,790));avatar(s,1,(112,190,108,126));s.text('云台道友',(250,200,480,55),34,weight=600)
    s.text('初识 · 剑修',(250,267,430,45),26,PALE);s.pic('delivery/characters/hero-01/master.png',(160,335,560,560))
    s.text('一符一念，落子有道',(170,890,535,52),30,align='center')
    entries=[('进入对弈',6,'ui-017::casual'),('我的卡组',39,'ui-014::list'),('卡牌收藏',38,'ui-010::list'),('云台商店',41,'ui-029::list'),('修习任务',31,'ui-035::daily'),('仙途成就',32,'ui-037::categories'),('七日签到',47,'ui-052::claimable'),('初入云台',42,'ui-027::available')]
    for n,(label,ico,target) in enumerate(entries):
        x=855+n%2*500;y=180+n//2*175;pane(s,(x,y,460,150));icon(s,ico,(x+20,y+30,90,90));s.button(label,(x+125,y+42,300,65),'ctrl-005' if n==0 else 'ctrl-006',next_state=target)
        if reward_badge and n in [4,6]:s.control('ctrl-025','default',(x+412,y+8,28,28))
    for n,(label,ico,target) in enumerate([('好友',33,'ui-040::online'),('邮件',35,'ui-044::unread'),('设置',36,'ui-046::sound'),('帮助',37,'ui-047::categories')]):
        x=870+n*245;icon(s,ico,(x,927,44,44));s.button(label,(x+50,926,165,50),'ctrl-006',next_state=target)
    if new_player:s.text('先完成“初入云台”，学习出牌与回合规则。',(810,1000,1020,42),26,PALE,align='center')
def export_batch(batch,functions,only=None):
    path=ROOT/f'records/ui-{batch}-state-production.json'
    existing={x['id']:x for x in read(path)['outputs']} if path.exists() else {}
    outputs=[]
    for sid,fn in functions:
        subset=[]
        for variant in ITEMS[sid]['variants']:
            if only is not None and variant['id'] not in only:
                subset.append(existing[variant['id']])
                continue
            s=fn(variant['state']);s.group=batch;result=s.save();outputs.append(result);subset.append(result)
        height=400*math.ceil(len(subset)/3);sheet=Image.new('RGB',(1920,height),'#eee6d4');draw=ImageDraw.Draw(sheet)
        for n,r in enumerate(subset):
            with Image.open(ROOT/r['file']) as im:
                im.thumbnail((630,355),Image.Resampling.LANCZOS);x=n%3*640+5;y=n//3*400+40;sheet.paste(im,(x,y))
            draw.text((x,y-34),r['id'],font=font(22),fill=INK)
        dest=ROOT/f'qa/ui/{batch}/{sid}-states.jpg';dest.parent.mkdir(parents=True,exist_ok=True);sheet.save(dest,quality=96)
        write(Path(str(dest)+'.processing.json'),{'operation':'UI_state_contact_downsample','formalAsset':False,'sha256':sha(dest),'derivedFrom':subset})
    existing.update({x['id']:x for x in outputs})
    outputs=sorted(existing.values(),key=lambda x:x['id'])
    record={'recordedAt':stamp(),'screens':len({x['id'].split('::')[0] for x in outputs}),'states':len(outputs),'outputs':outputs,'artAcceptance':'pending_actual_visual_review',
      'processing':'Painted sources plus independent licensed text and technical layout; not new model art.','allGameArtComplete':False,'businessLogicImplemented':False,'unityValidated':False}
    write(path,record)
    print({'batch':batch,'refreshedScreens':len(functions),'totalStates':len(outputs)})
