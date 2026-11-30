"""Assemble eight actual UI bases with a real painted ornament; no acceptance."""
from datetime import datetime,timezone
from pathlib import Path
from html import escape
import hashlib,json
from PIL import Image,ImageChops

ROOT=Path(__file__).resolve().parents[1]
REC='records/continuation-20261127/spring-ui-samples-v1'
OUT='delivery/ui/candidates/continuation-20261127/spring-samples-v1'
PRE='previews/continuation-20261127/spring-ui-samples-v1'
ORN='delivery/ui/candidates/continuation-20261127/spring-ornaments/lantern-knot-v1-display-110x126.png'
SLOT=[330,24,110,126]
def read(n):return json.loads((ROOT/n).read_text(encoding='utf-8-sig'))
def sha(n):return hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
def write(n,d):
 p=ROOT/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def save(n,im,inputs,operation,**extra):
 p=ROOT/n;p.parent.mkdir(parents=True,exist_ok=True);im.save(p)
 write(n+'.processing.json',dict(file=n,sha256=sha(n),canvas=list(im.size),operation=operation,
  derivedFrom=[dict(path=x,sha256=sha(x)) for x in inputs],newImageGeneration=False,
  artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started',**extra))

def main():
 assert not (ROOT/REC/'review-v1.json').exists(),'Preserve frozen review snapshots'
 audit=read('qa/continuation-20261127/ui-spring-style-sample-audit.json')
 bases=[s for s in audit['samples'] if s['category']=='ui-screen'];assert len(bases)==8
 screens={s['file']:s for s in read('delivery/ui/screen-manifest.json')['screens']}
 geometry={s['file']:s for s in read('qa/continuation-20261127/spring-ui-placement-preflight-v1.json')['screens']}
 generation=read('art/ui/spring-ornaments/lantern-knot-v1.png.generation.json')
 ornament=Image.open(ROOT/ORN).convert('RGBA');assert ornament.size==(110,126)
 assert sha(ORN)==read(ORN+'.processing.json')['sha256']
 alpha=ornament.getchannel('A');entries=[];articles=[];reftext=['# 春节UI样例逐成图参考','','8张为真实图层组合，不新增AI调用；原先通过的基图不被覆盖，新春节层仍待用户审核。无参考拼图。','']
 contact=Image.new('RGB',(1280,1440),'#eee6d4')
 for i,sample in enumerate(bases):
  base=sample['path'];assert sha(base)==sample['sha256'] and sample['existingVariantArtAcceptance']=='accepted'
  record=screens[base];g=geometry[base];assert not g['checks']['left_header_single']['overlaps']
  layout=read(record['layout']);assert sha(record['layout'])==g['layoutSha256']
  original=Image.open(ROOT/base).convert('RGBA');assert original.size==(1920,1080)
  full=original.copy();full.alpha_composite(ornament,tuple(SLOT[:2]))
  diff=ImageChops.difference(full.convert('RGB'),original.convert('RGB'));bounds=diff.getbbox();assert bounds
  assert bounds[0]>=330 and bounds[1]>=24 and bounds[2]<=440 and bounds[3]<=150
  protected=[]
  for group in ['textLayers','actions']:
   for j,t in enumerate(layout[group]):
    x,y,w,h=t['rect'];box=(int(x),int(y),int(x+w+0.999),int(y+h+0.999))
    assert full.crop(box).tobytes()==original.crop(box).tobytes(),f'Protected region changed: {base}/{group}/{j}'
    protected.append(dict(kind=group,index=j,rect=t['rect'],changedPixelCount=0))
  stem=Path(base).stem;output=f'{OUT}/{stem}.png';preview=f'{PRE}/{stem}-960.png'
  save(output,full,[base,ORN],'existing_accepted_UI_base_plus_painted_spring_ornament_alpha_composition',
    layout=record['layout'],layoutSha256=sha(record['layout']),slot=SLOT,ornamentSourceCanvas=[110,126],
    ornamentPlacementScale=1,baseSourceScale=1,basePixelsChangedOnlyInsideSlot=True,changedPixelBBox=list(bounds))
  save(preview,full.convert('RGB').resize((960,540),Image.Resampling.LANCZOS),[output],'review_preview_uniform_half_size',sourceScale=0.5)
  contact.paste(full.convert('RGB').resize((640,360),Image.Resampling.LANCZOS),((i%2)*640,(i//2)*360))
  entry=dict(id=record['id'],name=sample['itemName'],file=output,sha256=sha(output),preview=preview,
    previewSha256=sha(preview),base=base,baseSha256=sha(base),layout=record['layout'],layoutSha256=sha(record['layout']),
    ornament=ORN,ornamentSha256=sha(ORN),slot=SLOT,changedPixelBBox=list(bounds),protectedRegions=protected,
    artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,baseAcceptancePreserved=True)
  entries.append(entry)
  articles.append(f'<article><h2>{escape(sample["itemName"])} · {escape(record["id"])}</h2><a href="../../../{output}"><img src="{stem}-960.png" alt="{escape(sample["itemName"])}春节样例"></a><p><a href="../../../{base}">既有通过基图</a> · <a href="../../../{output}.processing.json">图层、位置与SHA</a></p></article>')
  reftext += [f'## {output}','','组合实际输入：',f'- `{ROOT/base}`：本界面已验收基图，纸玉金、文字与全部内容保持。',f'- `{ROOT/ORN}`：本次真实绘制的春节灯笼/玉珠/中国结，等比规格110×126，放置在{SLOT}。','','挂饰上一次真实AI生成所实际传入参考（本组合不另发AI请求）：']
  for ref in generation['references']:reftext.append(f'- `{ROOT/ref["path"]}` — {ref["purpose"]}')
  reftext+=['']
 save(f'{PRE}/contact-8.png',contact,[e['file'] for e in entries],'eight_UI_review_contact_uniform_third_size',sourceScale=1/3)
 (ROOT/REC).mkdir(parents=True,exist_ok=True)
 (ROOT/REC/'reference-list-v1.md').write_text('\n'.join(reftext),encoding='utf-8')
 page=f'{PRE}/index.html'
 (ROOT/page).write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>8个春节UI样例</title><style>body{max-width:1100px;margin:auto;padding:24px;background:#eee6d4;color:#163e35;font:16px/1.7 system-ui}article{margin:24px 0;padding:18px;background:#fffdf7;border:1px solid #bda776;border-radius:10px}img{width:100%;height:auto}a{color:#17634e}</style><h1>道家Q版春节UI · 8个整屏样例</h1><p>新增朱红灯笼、金云饰、玉珠与中国结，保留原纸玉金界面和内容。只审核本页8张新增春节组合；既有通过记录保留，不包含其他240状态、控件全状态或Unity验收。</p><p><a href="../../../'+REC+'/reference-list-v1.md">按每张成图列出的实际参考路径与用途</a> · 点击成图查看1920×1080。</p>'+''.join(articles)+'</html>',encoding='utf-8')
 write(f'{REC}/review-v1.json',dict(recordedAt=datetime.now(timezone.utc).isoformat(),schema='lingfu-duiyi.spring-ui-sample-review.v1',
  page=page,pageSha256=sha(page),screens=entries,count=8,userReviewStatus='pending',newAcceptances=0,
  referenceList=f'{REC}/reference-list-v1.md',allGameArtComplete=False,unityValidation='not_started'))
 print(json.dumps(dict(page=page,count=8,protectedRegionsChecked=sum(len(e['protectedRegions']) for e in entries),newAcceptances=0),ensure_ascii=False))

if __name__=='__main__':main()
