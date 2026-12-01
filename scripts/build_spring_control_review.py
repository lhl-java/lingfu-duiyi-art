"""Review existing control state art beside the new festive ornament, no repaint."""
import hashlib,json,math,os
from datetime import datetime,timezone
from pathlib import Path
from html import escape
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT='previews/continuation-20261127/spring-control-states-v1'
REC='records/continuation-20261127/spring-control-states-v1'
ORN='delivery/ui/candidates/continuation-20261127/spring-ornaments/lantern-knot-v1-display-110x126.png'
FONT='delivery/fonts/NotoSansSC-Variable.ttf'
def sha(n):return hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
def read(n):return json.loads((ROOT/n).read_text(encoding='utf-8-sig'))
def write(n,d):
 p=ROOT/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def href(n):return Path(os.path.relpath(ROOT/n,ROOT/OUT)).as_posix()
def main():
 assert not (ROOT/REC/'review-v1.json').exists(),'Do not overwrite review snapshots'
 manifest=read('delivery/ui/controls/manifest.json');inventory=read('records/art-inventory.json')
 accepted={v['id'] for row in inventory['items'] if row['category']=='ui-control' for v in row['variants'] if v.get('artAcceptance')=='accepted'}
 entries=[];articles=[]
 for family in manifest['controls']:
  cards=[]
  for v in family['variants']:
   assert v['variantId'] in accepted and sha(v['file'])==v['sha256']
   with Image.open(ROOT/v['file']) as im:assert list(im.size)==v['canvas']
   e=dict(id=v['variantId'],familyId=family['id'],familyName=family['name'],state=v['state'],file=v['file'],sha256=v['sha256'],nativeCanvas=v['canvas'],nineSlice=v['nineSlice'],borderLBRTPixels=v['borderLBRTPixels'],existingBaseArtAcceptance='accepted',springContextAcceptance='pending_user_review',sourcePixelsChanged=False)
   entries.append(e)
   cards.append('<div class="state"><p>'+escape(v['state'])+'</p><div class="pair">'+''.join('<a class="'+bg+'" href="'+href(v['file'])+'"><img src="'+href(v['file'])+'" alt="'+escape(v['variantId'])+'"></a>' for bg in ['light','dark'])+'</div><small>'+str(v['canvas'][0])+'×'+str(v['canvas'][1])+' · '+escape(v['variantId'])+'</small></div>')
  articles.append('<article><h2>'+escape(family['name'])+' · '+family['id']+'</h2><div class="states">'+''.join(cards)+'</div></article>')
 assert len(entries)==81 and len(manifest['controls'])==33
 font=ImageFont.truetype(str(ROOT/FONT),18);titlefont=ImageFont.truetype(str(ROOT/FONT),27)
 contacts=[]
 for page in range(3):
  group=entries[page*27:(page+1)*27];im=Image.new('RGBA',(1200,1870),'#eee6d4');draw=ImageDraw.Draw(im)
  im.alpha_composite(Image.open(ROOT/ORN).convert('RGBA'),(20,10));draw.text((160,38),f'春节控件同族状态检查 {page+1}/3',font=titlefont,fill='#173e35')
  draw.text((160,84),'既有控件像素保持；新主题适配待审核。明底／暗底。',font=font,fill='#173e35')
  for i,e in enumerate(group):
   x=(i%3)*400;y=150+(i//3)*190
   draw.text((x+10,y+4),e['id'],font=font,fill='#173e35')
   for side,color in [(0,'#fff9e8'),(1,'#173e35')]:
    bx=x+10+side*190;by=y+36;draw.rectangle((bx,by,bx+180,by+134),fill=color)
    pic=Image.open(ROOT/e['file']).convert('RGBA');pic.thumbnail((174,126),Image.Resampling.LANCZOS)
    im.alpha_composite(pic,(bx+(180-pic.width)//2,by+(134-pic.height)//2))
  n=f'{OUT}/contact-{page+1}.png';(ROOT/n).parent.mkdir(parents=True,exist_ok=True);im.convert('RGB').save(ROOT/n)
  inputs=[ORN,FONT]+[e['file'] for e in group]
  write(n+'.processing.json',dict(file=n,sha256=sha(n),operation='technical_contact_of_existing_control_states_on_light_dark_with_real_festive_ornament_header',derivedFrom=[dict(path=p,sha256=sha(p)) for p in inputs],nativeArtCreated=0,existingControlPixelsModified=False,artAcceptance='pending_user_festive_context_review'))
  contacts.append(dict(file=n,sha256=sha(n),stateIds=[e['id'] for e in group]))
 refs=['# 春节控件同族状态检查的实际输入','','本页只组合和展示现有已验收控件与真实新灯笼挂饰，没有新增AI调用或重新绘画控件，没有参考拼图。点击原图可看原生尺寸。','','共享挂饰：`'+str(ROOT/ORN)+'`，用于本页春节材质语境；每个控件保持原有正常/悬停/按下/禁用等像素。','']
 for e in entries:refs+=['## '+e['id'],'','- `'+str(ROOT/e['file'])+'` — '+e['familyName']+'的'+e['state']+'真实现有状态；原生'+str(e['nativeCanvas'])+'，既有验收保留。','- `'+str(ROOT/ORN)+'` — 同族审阅页的春节语境，不是强加在小控件内部的新图案。','']
 refs+=['## 新挂饰原始AI调用实际传入参考','']
 for r in read('art/ui/spring-ornaments/lantern-knot-v1.png.generation.json')['references']:refs.append('- `'+str(ROOT/r['path'])+'` — '+r['purpose'])
 (ROOT/REC).mkdir(parents=True,exist_ok=True);(ROOT/REC/'reference-list-v1.md').write_text('\n'.join(refs),encoding='utf-8')
 page=f'{OUT}/index.html';(ROOT/page).write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>春节控件81状态检查</title><style>body{max-width:1280px;margin:auto;padding:24px;background:#eee6d4;color:#173e35;font:16px/1.65 system-ui}header{display:flex;gap:24px;align-items:center}header img{width:110px;height:126px}article{background:#fffdf7;padding:20px;margin:22px 0;border:1px solid #bdac80;border-radius:10px}.states{display:flex;flex-wrap:wrap;gap:18px}.state{width:370px}.pair{display:flex;gap:6px}.pair a{display:flex;width:180px;height:150px;align-items:center;justify-content:center}.pair img{max-width:174px;max-height:144px;width:auto;height:auto}.light{background:#fff9e8}.dark{background:#173e35}h2{font-size:21px}a{color:#17634e}</style><header><img src="'+href(ORN)+'" alt="已用于通过样例的春节挂饰"><h1>道家Q版春节 · 33族控件／81状态</h1></header><p>既有控件图像与原验收保持，检查其纸面／玉绿／金边材质、明暗可读性及正常、悬停、按下、禁用、开关等同族状态在春节主题中的适配。没有重绘81张，也没有给每个小控件加灯笼。这里只交审视觉适配，不包含输入业务、九宫格运行效果或Unity验证。</p><p><a href="'+href(REC+'/reference-list-v1.md')+'">按每状态列出的实际输入绝对路径与用途</a> · 点击各图查看原生尺寸。</p>'+''.join(articles)+'</html>',encoding='utf-8')
 write(f'{REC}/review-v1.json',dict(recordedAt=datetime.now(timezone.utc).isoformat(),schema='lingfu-duiyi.spring-control-state-context-review.v1',page=page,pageSha256=sha(page),familyCount=33,count=81,states=entries,contacts=contacts,ornament=ORN,ornamentSha256=sha(ORN),newImageGeneration=0,newControlPaintings=0,userReviewStatus='pending',existingControlAcceptancesChanged=False,allGameArtComplete=False,unityValidation='not_started'))
 print(json.dumps(dict(page=page,controlFamilies=33,states=81,contacts=3,newPaintings=0),ensure_ascii=False))
if __name__=='__main__':main()
