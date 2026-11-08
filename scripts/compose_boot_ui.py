"""Compose art-review screens from real painted sprites and separate text records."""
import json, hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'art/ui/composed'
OUT.mkdir(parents=True,exist_ok=True)
BG=ROOT/'art/scenes/board-01-background-v1.png'
LOGO=ROOT/'delivery/branding/logo-horizontal.png'
SKIN=ROOT/'delivery/ui/controls'
META=json.loads((ROOT/'references/art/team-slices-source-manifest.json').read_text(encoding='utf-8'))
SRC={s['name']:s for s in META['sprites']}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
FONT='C:/Windows/Fonts/msyh.ttc'
W,H=Image.open(BG).size

def nine(path,size,border):
    im=Image.open(path).convert('RGBA')
    l,b,r,t=map(int,border)
    w,h=size
    # Decrease corner bands only if the displayed widget is smaller than their sum.
    dx=min(1,w/max(1,l+r)); dy=min(1,h/max(1,t+b))
    dl,dr,dt,db=round(l*dx),round(r*dx),round(t*dy),round(b*dy)
    xs=[0,l,im.width-r,im.width]; ys=[0,t,im.height-b,im.height]
    xd=[0,dl,w-dr,w]; yd=[0,dt,h-db,h]
    canvas=Image.new('RGBA',size)
    for yi in range(3):
        for xi in range(3):
            sw,sh=xs[xi+1]-xs[xi],ys[yi+1]-ys[yi]
            tw,th=xd[xi+1]-xd[xi],yd[yi+1]-yd[yi]
            if min(sw,sh,tw,th)<=0: continue
            part=im.crop((xs[xi],ys[yi],xs[xi+1],ys[yi+1]))
            if part.size!=(tw,th): part=part.resize((tw,th),Image.Resampling.LANCZOS)
            canvas.paste(part,(xd[xi],yd[yi]))
    return canvas

def begin():
    return Image.open(BG).convert('RGBA'),[],[BG]

def painted(canvas,sources,file,rect,source_name=None):
    p=ROOT/file; sources.append(p)
    x,y,w,h=rect
    if source_name:
        im=nine(p,(w,h),SRC[source_name]['borderLeftBottomRightTop'])
    else:
        im=Image.open(p).convert('RGBA'); im.thumbnail((w,h),Image.Resampling.LANCZOS)
        x+=(w-im.width)//2; y+=(h-im.height)//2
    canvas.alpha_composite(im,(x,y))

def text(canvas,records,value,rect,size=30,color='#294d43',align='center'):
    x,y,w,h=rect
    f=ImageFont.truetype(FONT,size)
    draw=ImageDraw.Draw(canvas)
    box=draw.textbbox((0,0),value,font=f)
    if box[2]-box[0]>w or box[3]-box[1]>h: raise ValueError('Text overflows: '+value)
    px=x+(w-(box[2]-box[0]))//2 if align=='center' else x
    py=y+(h-(box[3]-box[1]))//2-box[1]
    draw.text((px,py),value,font=f,fill=color)
    records.append({'text':value,'rectTopLeftPixels':list(rect),'font':'Microsoft YaHei (preview renderer only)',
                    'fontSize':size,'color':color,'align':align,'dynamic':True})

def button(canvas,records,sources,label,rect,disabled=False,secondary=False):
    name='button_secondary' if secondary else 'button_primary'
    file=f'delivery/ui/controls/{name}'+('--disabled.png' if disabled else '--normal.png')
    painted(canvas,sources,file,rect,name)
    text(canvas,records,label,rect,30,'#294d43' if secondary else '#fff1cb')

def save(canvas,records,sources,id,state):
    name=f'{id}--{state}'
    dest=OUT/(name+'.png'); canvas.convert('RGB').save(dest)
    layout={'screenId':id,'state':state,'canvas':list(canvas.size),'coordinateOrigin':'top-left','units':'pixels',
            'textLayers':records,'businessLogicImplemented':False,'unityValidated':False,
            'designStatus':'needs_full_size_visual_and_target_resolution_review'}
    (OUT/(name+'.layout.json')).write_text(json.dumps(layout,ensure_ascii=False,indent=2),encoding='utf-8')
    unique=list(dict.fromkeys(sources))
    process={'file':dest.relative_to(ROOT).as_posix(),'sha256':sha(dest),'operation':'ui_layout_composition_with_native_text_and_nine_slice_skins',
             'newImageGeneration':False,'canvas':list(canvas.size),'backgroundNativeCanvas':[W,H],
             'backgroundUpscaled':False,'nineSliceStretchAllowedForFlatSkinRegions':True,
             'derivedFrom':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in unique],
             'layout':str((OUT/(name+'.layout.json')).relative_to(ROOT)),'acceptance':'needs_visual_review'}
    Path(str(dest)+'.processing.json').write_text(json.dumps(process,ensure_ascii=False,indent=2),encoding='utf-8')
    return dest

outputs=[]
canvas,rec,src=begin()
painted(canvas,src,str(LOGO.relative_to(ROOT)),(326,220,1020,430))
text(canvas,rec,'轻叩灵符，来一局仙趣对弈',(300,680,1072,65),34)
text(canvas,rec,'点击任意位置继续',(450,815,772,60),28)
outputs.append(save(canvas,rec,src,'ui-001','default'))

login_status={'default':'欢迎道友来到云台','submitting':'正在连接云台，请稍候','failure':'连接未成功，请重试','agreement_required':'请先阅读并同意用户协议与隐私说明'}
for state,status in login_status.items():
    canvas,rec,src=begin()
    painted(canvas,src,str(LOGO.relative_to(ROOT)),(496,30,680,280))
    painted(canvas,src,'delivery/ui/controls/panel_modal.png',(396,310,880,565),'main_frame')
    painted(canvas,src,'delivery/ui/controls/title_plaque.png',(536,275,600,120),'title_plate')
    text(canvas,rec,'道友登录',(636,308,400,55),36,'#fff1cb')
    for y,label,value in [(415,'账号','道友账号'),(515,'密码','••••••••')]:
        text(canvas,rec,label,(446,y,130,65),30)
        painted(canvas,src,'delivery/ui/controls/list_row--normal.png',(586,y,600,65),'member_row')
        text(canvas,rec,value,(610,y,540,65),28,'#597267',align='left')
    text(canvas,rec,'《用户协议》与《隐私说明》',(450,620,770,42),24)
    text(canvas,rec,status,(430,672,810,45),25,'#a64c37' if state in ('failure','agreement_required') else '#597267')
    button(canvas,rec,src,'连接中' if state=='submitting' else '进入云台',(620,737,432,86),state in ('submitting','agreement_required'))
    outputs.append(save(canvas,rec,src,'ui-004',state))

updates={'checking':('检查更新','正在检查资源版本',.12),
         'progress':('资源更新','正在下载对弈资源',.65),
         'complete':('更新完成','资源已准备就绪',1),
         'network_error':('连接异常','网络连接未成功，请稍后重试',0),
         'maintenance':('云台维护','维护期间暂时无法进入，请稍后再来',0),
         'unsupported':('版本提示','当前版本需更新后继续',0)}
for state,(title,message,progress) in updates.items():
    canvas,rec,src=begin()
    painted(canvas,src,str(LOGO.relative_to(ROOT)),(416,100,840,345))
    painted(canvas,src,'delivery/ui/controls/panel_modal.png',(356,460,960,360),'main_frame')
    text(canvas,rec,title,(440,490,792,60),36)
    text(canvas,rec,message,(390,580,892,50),28)
    if progress:
        painted(canvas,src,'delivery/ui/controls/button_secondary--normal.png',(486,660,700,58),'button_secondary')
        painted(canvas,src,'delivery/ui/controls/button_primary--normal.png',(492,665,max(80,int(688*progress)),48),'button_primary')
        text(canvas,rec,str(round(progress*100))+'%',(486,734,700,45),26)
    else:
        button(canvas,rec,src,'更新版本' if state=='unsupported' else '稍后重试',(620,690,432,86))
    outputs.append(save(canvas,rec,src,'ui-002',state))

sheet=Image.new('RGB',(1254,((len(outputs)+2)//3)*265),'#eee6d4')
draw=ImageDraw.Draw(sheet); f=ImageFont.truetype(FONT,18)
for i,p in enumerate(outputs):
    im=Image.open(p);im.thumbnail((408,230))
    x=(i%3)*418+5;y=(i//3)*265+28
    sheet.paste(im,(x,y));draw.text((x,y-24),p.stem,font=f,fill='#294d43')
dest=ROOT/'qa/boot-ui-contact.jpg';sheet.save(dest,quality=94)
Path(str(dest)+'.processing.json').write_text(json.dumps({'operation':'contact_sheet_composition',
    'derivedFrom':[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)} for p in outputs],'sha256':sha(dest),'formalAsset':False},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'screens':len(outputs),'canvas':[W,H],'contactSheet':str(dest)},ensure_ascii=False))
