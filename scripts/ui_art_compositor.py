"""Art-only 1920x1080 UI compositor; no Unity or game business implementation."""
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageChops
import json,math
from continue_card_production import ROOT,read,write,rel,sha,stamp
FONT=ROOT/'delivery/fonts/NotoSansSC-Variable.ttf'
INV=read(ROOT/'records/art-inventory.json');ITEMS={i['id']:i for i in INV['items']}
CARDS={i['card']['cardId']:i for i in INV['items'] if i['category']=='card-art'}
LAYOUTS={x['kind']:x for x in read(ROOT/'delivery/cards/card-layouts.json')['layouts']}
CONTROLS={v['variantId']:v for x in read(ROOT/'delivery/ui/controls/manifest.json')['controls'] for v in x['variants']}
@lru_cache(maxsize=80)
def font(size,weight=400):
    f=ImageFont.truetype(str(FONT),size);f.set_variation_by_axes([weight]);return f
@lru_cache(maxsize=200)
def load(path):return Image.open(ROOT/path).convert('RGBA')
def nine(im,size,border):
    l,b,r,t=map(int,border);w,h=size;dx=min(1,w/max(1,l+r));dy=min(1,h/max(1,t+b))
    dl,dr,dt,db=round(l*dx),round(r*dx),round(t*dy),round(b*dy)
    xs=[0,l,im.width-r,im.width];ys=[0,t,im.height-b,im.height]
    xd=[0,dl,w-dr,w];yd=[0,dt,h-db,h];out=Image.new('RGBA',size)
    for yy in range(3):
        for xx in range(3):
            target=(xd[xx+1]-xd[xx],yd[yy+1]-yd[yy])
            if min(target)<=0:continue
            part=im.crop((xs[xx],ys[yy],xs[xx+1],ys[yy+1]));out.paste(part.resize(target,Image.Resampling.LANCZOS),(xd[xx],yd[yy]))
    return out
def draw_text(canvas,value,rect,size=28,color='#294d43',align='left',weight=400):
    x,y,w,h=rect;draw=ImageDraw.Draw(canvas)
    while size>=18:
        f=font(size,weight);box=draw.textbbox((0,0),value,font=f)
        if box[2]-box[0]<=w and box[3]-box[1]<=h:break
        size-=1
    else:raise ValueError('Text overflow: '+value)
    xx=x+(w-(box[2]-box[0]))/2 if align=='center' else x+w-(box[2]-box[0]) if align=='right' else x
    yy=y+(h-(box[3]-box[1]))/2-box[1];draw.text((round(xx),round(yy)),value,font=f,fill=color)
    return {'text':value,'rect':list(rect),'fontFile':rel(FONT),'fontSizePx':size,'weight':weight,'color':color,'align':align,'dynamic':True}
def card_preview_values(cid):
    # Original visual-design test data only, never claimed as implemented/balanced rules.
    row=CARDS[cid]
    if row['card'].get('role')=='system_compensation':return {'cost':0,'attack':0,'health':0,'durability':0,'rarity':1,'rule':'本回合获得1点临时灵气。','ruleLines':['本回合获得1点','临时灵气。'],'craftDust':None,'disenchantDust':None,'previewOnly':True,'notImplementedRules':True,'collectible':False}
    n=int(cid.rsplit('-',1)[1]);cost=1+(n-1)%7;kind=row['card']['type']
    return {'cost':cost,'attack':max(1,cost//2+1),'health':cost+1,'durability':2,'rarity':3 if kind=='relic' else 2 if n>=12 else 1,
      'rule':('登场：获得1点护身。' if kind=='minion' else '使一个友方灵侍获得+2攻击。' if kind=='spell' else '每回合首次出手时，获得1点护身。'),
      'ruleLines':(['登场：获得1点护身。'] if kind=='minion' else ['使一个友方灵侍','获得+2攻击。'] if kind=='spell' else ['每回合首次出手时，','获得1点护身。']),
      'craftDust':40,'disenchantDust':5,'previewOnly':True,'notImplementedRules':True}
@lru_cache(maxsize=48)
def card_face(cid,mini=False):
    row=CARDS[cid];kind=row['card']['type'];layout=LAYOUTS[kind];values=card_preview_values(cid)
    canvas=Image.new('RGBA',(1200,1600));x,y,w,h=layout['artWindowRect'];photo=load(row['formalOutputPath'])
    fit=ImageOps.fit(photo,(w+4,h+4),method=Image.Resampling.LANCZOS,centering=(.5,.42));layer=Image.new('RGBA',canvas.size);layer.paste(fit,(x-2,y-2))
    layer.putalpha(ImageChops.multiply(layer.getchannel('A'),load(layout['mask']).getchannel('A')))
    canvas.alpha_composite(layer);canvas.alpha_composite(load(layout['frame']));texts=[]
    texts.append(draw_text(canvas,row['name'],layout['nameRect'],80,align='center',weight=600))
    texts.append(draw_text(canvas,str(values['cost']),layout['costRect'],132,align='center',weight=600))
    if kind!='spell':
        texts.append(draw_text(canvas,str(values['attack']),layout['leftStatRect'],120,align='center',weight=600))
        texts.append(draw_text(canvas,str(values['health'] if kind=='minion' else values['durability']),layout['rightStatRect'],120,align='center',weight=600))
    if mini:texts.append(draw_text(canvas,{'minion':'灵侍','spell':'法术','relic':'法器'}[kind],layout['rulesRect'],90,align='center'))
    else:
        chunks=values['ruleLines']
        for j,line in enumerate(chunks):texts.append(draw_text(canvas,line,(280,1095+j*70,650,65),50,align='center'))
    gem_path=f'delivery/cards/components/rarity-{values["rarity"]:02d}.png';gem=load(gem_path).copy();gem.thumbnail((115,115),Image.Resampling.LANCZOS);canvas.alpha_composite(gem,((1200-gem.width)//2,1380))
    refs=[row['formalOutputPath'],layout['frame'],layout['mask'],gem_path]
    return canvas,texts,refs

class Screen:
    def __init__(self,sid,state,title):
        self.sid,self.state=sid,state;self.image=Image.new('RGBA',(1920,1080),'#1b493d');self.texts=[];self.refs={};self.layers=[];self.actions=[]
        self.control('ctrl-001','default',(24,24,1872,1032));self.control('ctrl-004','default',(600,27,720,125))
        self.text(title,(670,48,580,70),44,align='center',weight=600,color='#fff0c4')
        parent={'ui-011':'ui-010::list','ui-012':'ui-011::owned','ui-013':'ui-011::owned','ui-015':'ui-014::list','ui-016':'ui-015::editing'}.get(sid,'ui-008::default')
        self.pic('delivery/branding/logo-horizontal.png',(1518,40,310,125));self.button('返回',(54,52,100,66),'ctrl-006',next_state=parent)
    def add_ref(self,path):
        if path not in self.refs:self.refs[path]=sha(ROOT/path)
    def pic(self,path,rect):
        self.add_ref(path);im=load(path).copy();x,y,w,h=map(int,rect);im.thumbnail((w,h),Image.Resampling.LANCZOS)
        at=(x+(w-im.width)//2,y+(h-im.height)//2);self.image.alpha_composite(im,at)
        self.layers.append({'kind':'painted_image','file':path,'rect':list(rect),'actualPlacedRect':[at[0],at[1],im.width,im.height],'aspectPreserved':True,'upscaled':False})
    def control(self,rid,state,rect):
        info=CONTROLS[rid+'::'+state];path=info['file'];self.add_ref(path);x,y,w,h=map(int,rect);im=load(path)
        if info['nineSlice']:im=nine(im,(w,h),info['borderLBRTPixels']);at=(x,y)
        else:im=im.copy();im.thumbnail((w,h),Image.Resampling.LANCZOS);at=(x+(w-im.width)//2,y+(h-im.height)//2)
        self.image.alpha_composite(im,at);self.layers.append({'kind':'control','id':rid,'state':state,'rect':list(rect),'file':path,'borderLBRTPixels':info['borderLBRTPixels']})
    def text(self,value,rect,size=28,color='#294d43',align='left',weight=400):
        self.texts.append(draw_text(self.image,str(value),rect,size,color,align,weight))
    def paragraph(self,value,rect,size=28,color='#294d43'):
        x,y,w,h=rect;line='';lines=[]
        for c in value:
            if c=='\n' or ImageDraw.Draw(self.image).textlength(line+c,font=font(size))>w:
                lines.append(line);line='' if c=='\n' else c
            else:line+=c
        if line:lines.append(line)
        closing='，。！？：；、）】”》,.;!?:)'
        for n in range(1,len(lines)):
            if lines[n] and lines[n][0] in closing and lines[n-1]:
                lines[n]=lines[n-1][-1]+lines[n];lines[n-1]=lines[n-1][:-1]
        if len(lines)>1 and len(lines[-1])<4 and len(lines[-2])>8:
            move=4-len(lines[-1]);lines[-1]=lines[-2][-move:]+lines[-1];lines[-2]=lines[-2][:-move]
        line_h=round(size*1.45)
        if len(lines)*line_h>h:raise ValueError('Paragraph overflow '+value)
        for n,line in enumerate(lines):self.text(line,(x,y+n*line_h,w,line_h),size,color)
    def button(self,label,rect,rid='ctrl-005',state='normal',next_state=None):
        self.control(rid,state,rect);self.text(label,rect,28,'#fff0c4' if rid in ['ctrl-005','ctrl-007'] else '#294d43','center',600)
        self.actions.append({'label':label,'rect':list(rect),'controlId':rid,'state':state,'nextDesignState':next_state,'businessLogicImplemented':False})
    def card(self,cid,rect,mini=False):
        im,texts,refs=card_face(cid,mini);x,y,w,h=rect
        if abs(w/h-.75)>.001:raise ValueError('Card aspect distortion')
        self.image.alpha_composite(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        for path in refs:self.add_ref(path)
        scale=w/1200
        for t in texts:
            self.texts.append({**t,'rect':[x+t['rect'][0]*scale,y+t['rect'][1]*scale,t['rect'][2]*scale,t['rect'][3]*scale],
              'fontSizePx':t['fontSizePx']*scale,'renderedInCardPreview':True})
        self.layers.append({'kind':'card','cardId':cid,'rect':list(rect),'textSeparateFromFormalFrame':True,'previewValues':card_preview_values(cid)})
    def dim(self):
        self.add_ref('delivery/ui/controls/mask_dim.png');im=load('delivery/ui/controls/mask_dim.png').resize(self.image.size,Image.Resampling.NEAREST);self.image.alpha_composite(im)
        self.layers.append({'kind':'technical_dim','file':'delivery/ui/controls/mask_dim.png','rect':[0,0,1920,1080]})
    def save(self):
        row=ITEMS[self.sid];variant=next(v for v in row['variants'] if v['state']==self.state)
        name=self.sid+'--'+self.state;native=ROOT/f'art/ui/{getattr(self,"group","collection")}/{name}.png';native.parent.mkdir(parents=True,exist_ok=True)
        self.image.convert('RGB').save(native);dest=ROOT/variant['outputPath'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(native.read_bytes())
        layout={'screenId':self.sid,'state':self.state,'canvas':[1920,1080],'coordinateOrigin':'top-left','units':'pixels',
          'layers':self.layers,'textLayers':self.texts,'actions':self.actions,'font':rel(FONT),'fontSha256':sha(FONT),
          'previewDataStatus':'original_art_layout_assumptions_not_account_or_implemented_game_data','businessLogicImplemented':False,'unityValidated':False}
        lp=dest.with_suffix('.layout.json');write(lp,layout)
        process={'file':rel(dest),'sha256':sha(dest),'operation':'1920x1080_painted_UI_skin_card_and_independent_text_layout_composition',
          'sourceComposition':rel(native),'sourceCompositionSha256':sha(native),'newImageGeneration':False,
          'derivedFrom':[{'path':p,'sha256':h} for p,h in self.refs.items()]+[{'path':rel(FONT),'sha256':sha(FONT)}],
          'layout':rel(lp),'artAcceptance':'needs_actual_full_screen_state_review','unityValidation':'not_started','recordedAt':stamp()}
        write(Path(str(dest)+'.processing.json'),process);write(Path(str(native)+'.processing.json'),process)
        return {'id':variant['id'],'file':rel(dest),'sha256':sha(dest),'layout':rel(lp),'source':rel(native),'size':[1920,1080],'acceptance':'needs_actual_full_screen_state_review'}
