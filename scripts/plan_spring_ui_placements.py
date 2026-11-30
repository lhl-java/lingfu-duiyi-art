"""Check festive ornament proposals against actual UI geometry; no art mutation."""
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def read(name):return json.loads((ROOT/name).read_text(encoding='utf-8-sig'))
def intersect(a,b):
    x,y,w,h=a;xx,yy,ww,hh=b
    return max(x,xx)<min(x+w,xx+ww) and max(y,yy)<min(y+h,yy+hh)

def main():
    import hashlib
    manifest=read('delivery/ui/screen-manifest.json')
    proposals={'plan_left':[280,24,110,126],'plan_right':[1370,24,110,126],
        'left_header_single':[330,24,110,126]}
    checked=[]
    for row in manifest['screens']:
        layout=read(row['layout']); blockers=[]
        for group,label in [('textLayers','text'),('actions','action'),('layers','art')]:
            for index,item in enumerate(layout[group]):
                if group=='layers' and item.get('kind')=='control' and item.get('id') in {'ctrl-001','ctrl-002','ctrl-003','ctrl-004'}:
                    continue  # background panels and title frame can host decorations
                rect=item.get('actualPlacedRect',item.get('rect'))
                if not rect:continue
                blockers.append(dict(kind=label,index=index,rect=rect,label=item.get('text',item.get('label',item.get('file',item.get('id'))))))
        checks={name:dict(rect=rect,overlaps=[b for b in blockers if intersect(rect,b['rect'])]) for name,rect in proposals.items()}
        checked.append(dict(id=row['id'],file=row['file'],layout=row['layout'],
            layoutSha256=hashlib.sha256((ROOT/row['layout']).read_bytes()).hexdigest(),checks=checks))
    data=dict(recordedAt=datetime.now(timezone.utc).isoformat(),scope='Conservative rectangle preflight, before actual ornament alpha/composite visual review.',
        screenCount=len(checked),proposals=proposals,
        summary={name:dict(clear=sum(not s['checks'][name]['overlaps'] for s in checked),
            blocked=sum(bool(s['checks'][name]['overlaps']) for s in checked)) for name in proposals},screens=checked,
        visualAcceptanceGranted=False,baseArtChanged=False,allGameArtComplete=False)
    target=ROOT/'qa/continuation-20261127/spring-ui-placement-preflight-v1.json'
    assert not target.exists(),'Preserve frozen previous checks'
    target.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(report=str(target),summary=data['summary']),ensure_ascii=False))

if __name__=='__main__':main()
