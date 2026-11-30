"""Repair Qingzhu contact labels only; preserve all animation payload bytes."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
BASE='delivery/animations/collectible-f01-minion-02/front3q/attack/'
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def write(p,v):(ROOT/p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
m=read(BASE+'animation.json')
preserved=[BASE+'animation.json',BASE+'atlas.png',BASE+'atlas.json']+[BASE+f['file'] for f in m['frames']]+[f['source']['path'] for f in m['frames']]
preserved += [BASE+'previews/'+f'attack-{theme}-{size}.gif' for theme in ['light','dark'] for size in [512,128]]+[BASE+'previews/index.html']
before={p:sha(p) for p in preserved}
contact=Image.new('RGB',(1536,2200));d=ImageDraw.Draw(contact);bounds=[]
for theme,color,top in [('light','#eee6d4',0),('dark','#123c36',1100)]:
 contact.paste(color,(0,top,1536,top+1100))
 for i,f in enumerate(m['frames']):
  with Image.open(ROOT/(BASE+f['file'])) as op:frame=op.convert('RGBA')
  bg=Image.new('RGBA',frame.size,color);bg.alpha_composite(frame)
  im=bg.convert('RGB').resize((512,512),Image.Resampling.LANCZOS)
  x=512*(i%3);y=top+550*(i//3);contact.paste(im,(x,y))
  label=f"{i+1} {f['phase']} {f['durationMs']}ms"
  bb=d.textbbox((x+8,y+518),label);assert bb[0]>=x and bb[2]<=x+512 and bb[1]>=y+512 and bb[3]<y+550
  d.text((x+8,y+518),label,fill='#eee6d4' if theme=='dark' else '#123c36')
  bounds.append({'theme':theme,'frame':i+1,'text':label,'bbox':list(bb),'cellBounds':[x,y,x+512,y+550]})
d.text((8,2180),'Candidate pending user review / Unity not verified',fill='#eee6d4')
p=BASE+'previews/contact-light-dark.png';old=sha(p);contact.save(ROOT/p)
side=read(p+'.processing.json');side.update(sha256=sha(p),labelLayout='short frame-number phase and ms in each512px cell; pending status once at bottom',labelBoundsVerified=bounds)
write(p+'.processing.json',side)
assert all(sha(p)==h for p,h in before.items()),'Animation payload unexpectedly changed'
audit='qa/continuation-20261127/qingzhu-attack-preview-label-repair-v1.json'
write(audit,{'recordedAt':datetime.now(timezone.utc).isoformat(),'entityId':'collectible-f01-minion-02','actionId':'attack','operation':'contact_preview_labels_only','contact':p,'oldSHA256':old,'newSHA256':sha(p),'all12LabelsInside512pxCells':True,'perCellLabelBounds':bounds,'pendingUserReviewLabelAppearsOnce':True,'preservedPayloadSHA256':before,'allPreservedPayloadHashesUnchanged':True,'artAcceptance':'candidate_pending_user_review','userReviewConfirmed':False})
qa='qa/continuation-20261127/qingzhu-attack-candidate.json';q=read(qa);q['contactSheetSHA256']=sha(p);q['previewLabelRepair']=audit;write(qa,q)
review='records/continuation-20261127/review-qingzhu-attack-items.json';r=read(review);r['actions'][0]['contactSheetSHA256']=sha(p);write(review,r)
print(json.dumps({'contact':p,'sha256':sha(p),'labelCount':len(bounds),'labelsInsideCells':True,'sourceFramesAtlasTimingGIFHTMLUnchanged':True}))
