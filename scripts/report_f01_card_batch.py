"""Summarize only f01 card artwork production without editing the shared master inventory."""
from pathlib import Path
from datetime import datetime, timezone
import json,hashlib
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
inventory=json.loads((ROOT/'records/art-inventory.json').read_text(encoding='utf-8-sig'))
items=[x for x in inventory['items'] if x.get('category')=='card-art' and x.get('card',{}).get('factionId')=='f01']
completed=[];remaining=[]
for x in items:
    card=x['card']['cardId'];native=ROOT/f'art/cards/{card}-v1.png';formal=ROOT/x['formalOutputPath']
    if native.exists() and formal.exists():
        im=Image.open(native);im.verify();im=Image.open(native);gen=Path(str(native)+'.generation.json')
        record=json.loads(gen.read_text(encoding='utf-8-sig'))
        assert sha(native)==sha(formal)==record['sha256']
        completed.append({'cardId':card,'name':x['name'],'native':native.relative_to(ROOT).as_posix(),
          'formal':formal.relative_to(ROOT).as_posix(),'sha256':sha(native),'nativeSize':list(im.size),
          'generationRecord':gen.relative_to(ROOT).as_posix(),'copyProcessingRecord':formal.relative_to(ROOT).as_posix()+'.processing.json',
          'artAcceptance':record['acceptance'],'actualModel':None,'actualQuality':None})
    else:remaining.append({'cardId':card,'name':x['name'],'status':'not_submitted','plannedOutput':x['formalOutputPath']})
status={'faction':'f01','name':'剑修','updatedAt':datetime.now(timezone.utc).isoformat(),
        'status':'generation_paused_by_root_for_user_priority_2d_action_batch','planned':len(items),
        'completed':len(completed),'remaining':len(remaining),'inFlight':[],
        'lastResultId':'exec-51425782-9024-4eb0-b595-ed6f2bbde45e',
        'reason':'User selected direct 2D frame image animation; root prioritized hero-01 ordinary attack and instructed no new card submissions.',
        'completedItems':completed,'remainingItems':remaining,
        'notCompletedByTheseImages':['transparent battlefield portraits','character animation','effect animation','Unity integration']}
out=ROOT/'records/f01-production/batch-status.json';out.write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf-8')
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',23)
sheet=Image.new('RGB',(1140,850),(244,239,223));draw=ImageDraw.Draw(sheet)
for i,item in enumerate(completed):
    im=Image.open(ROOT/item['formal']).convert('RGB');im.thumbnail((350,350),Image.Resampling.LANCZOS)
    x=20+(i%3)*380;y=20+(i//3)*420;sheet.paste(im,(x,y));draw.text((x,y+360),item['name'],font=font,fill=(22,66,49))
preview=ROOT/'previews/card-art/f01-produced-first-six.png';preview.parent.mkdir(parents=True,exist_ok=True);sheet.save(preview)
rec={'file':preview.relative_to(ROOT).as_posix(),'sha256':sha(preview),'size':list(sheet.size),'tool':'Pillow contact sheet',
     'modelInvoked':False,'operation':'downscale and grid compose, labels for preview only','nativeResolutionClaim':False,
     'derivedFrom':[{'file':x['formal'],'sha256':x['sha256'],'generationRecord':x['generationRecord']} for x in completed]}
Path(str(preview)+'.processing.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'report':out.relative_to(ROOT).as_posix(),'completed':len(completed),'remaining':len(remaining),'inFlight':0,'preview':preview.relative_to(ROOT).as_posix()},ensure_ascii=False))
