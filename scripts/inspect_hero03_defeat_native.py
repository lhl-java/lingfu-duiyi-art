"""Measure and show only real hero03 defeat native sources; no art synthesis."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
PLAN='records/continuation-20261127/hero03-defeat-native-plan-v2.json'
MEASURE='qa/continuation-20261127/hero-03-defeat-observed-measurements.json'
CONTACT='qa/continuation-20261127/hero-03-defeat-native-contact.png'
BOOTS='qa/continuation-20261127/hero-03-defeat-boot-grid.png'
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def write(p,d):
    q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
    plan=json.loads((ROOT/PLAN).read_text(encoding='utf-8'))
    items=[dict(label='master',path=plan['approvedMaster']['path'])]+[dict(label=f"{f['frame']} {f['phase']}",path=f['source']) for f in plan['frames']]
    sheet=Image.new('RGB',(1792,312),'#153d36');draw=ImageDraw.Draw(sheet)
    boots=Image.new('RGB',(1480,848),'#eee6d4');bd=ImageDraw.Draw(boots)
    measurements=[]
    for i,item in enumerate(items):
        im=Image.open(ROOT/item['path']);im.load();assert im.mode=='RGBA' and im.size==(1254,1254)
        alpha=im.getchannel('A');visible=alpha.point(lambda a:255 if a>8 else 0).getbbox();hist=alpha.histogram()
        b=visible
        row=dict(label=item['label'],path=item['path'],sha256=sha(item['path']),nativeCanvas=list(im.size),mode=im.mode,rawNonzeroAlphaBBox=alpha.getbbox(),visibleAlphaGT8BBox=b,visibleMarginsLTRBPx=[b[0],b[1],1254-b[2],1254-b[3]],alpha0Pixels=hist[0],alpha255Pixels=hist[255],alpha1To8Pixels=sum(hist[1:9]),colorEncodingTagged=bool('srgb' in im.info or 'icc_profile' in im.info),pngMetadataKeys=list(im.info))
        row['bootRegions']=[]
        for name,rect in [('viewer-left',[290,1090,515,1235]),('viewer-right',[660,1090,920,1235])]:
            region=alpha.crop(rect).point(lambda a:255 if a>=128 else 0);bb=region.getbbox()
            bottom=bb[3]+rect[1]-1
            band=alpha.crop((rect[0],bottom-7,rect[2],bottom+1)).point(lambda a:255 if a>=128 else 0).getbbox()
            support_x=(band[0]+band[2]-1)/2+rect[0]
            row['bootRegions'].append(dict(name=name,roi=rect,alpha128BBox=[bb[0]+rect[0],bb[1]+rect[1],bb[2]+rect[0],bb[3]+rect[1]],bottomMostOpaqueRow=bottom,bottom8RowSupportXProxy=support_x,note='Rectangular pixel region proxy, not automatic semantic sole detection; inspect boot grid before selecting fixed root.'))
        measurements.append(row)
        bg=Image.new('RGBA',im.size,'#153d36');bg.alpha_composite(im)
        sheet.paste(bg.convert('RGB').resize((256,256),Image.Resampling.LANCZOS),(i*256,28));draw.text((i*256+6,6),item['label'],fill='#eee6d4');draw.text((i*256+6,288),f"yGT8={b[1]}..{b[3]-1}",fill='#eee6d4')
        x=(i%2)*740;y=(i//2)*212;crop=im.crop((240,1060,960,1240));paper=Image.new('RGBA',crop.size,'#eee6d4');paper.alpha_composite(crop);boots.paste(paper.convert('RGB'),(x+10,y+24))
        bd.text((x+10,y+5),item['label']+' / native x240..960 y1060..1240',fill='#153d36')
        for yy in range(1060,1241,20):
            sy=y+24+yy-1060;bd.line((x+10,sy,x+730,sy),fill='#c76a4a' if yy==1200 else '#bdb5a6',width=1);bd.text((x+12,sy+1),str(yy),fill='#294e45')
        for xx in range(240,961,100):bd.line((x+10+xx-240,y+24,x+10+xx-240,y+204),fill='#bdb5a6',width=1)
    (ROOT/CONTACT).parent.mkdir(parents=True,exist_ok=True);sheet.save(ROOT/CONTACT);boots.save(ROOT/BOOTS)
    write(MEASURE,dict(entityId='hero-03',actionId='defeat',recordedAt=datetime.now(timezone.utc).isoformat(),automaticVisualApproval=False,contact=CONTACT,bootGrid=BOOTS,rows=measurements))
    for path in [CONTACT,BOOTS]:write(path+'.processing.json',dict(file=path,sha256=sha(path),operation='review_contact_or_boot_region_crop_grid_only_no_artwork_edit',derivedFrom=[dict(path=i['path'],sha256=sha(i['path'])) for i in items],actualModel=None,actualQuality=None,artAcceptance='candidate_pending_user_review',userReviewConfirmed=False))
    print(json.dumps(dict(measurements=MEASURE,contact=CONTACT,boots=BOOTS,visibleMargins=[r['visibleMarginsLTRBPx'] for r in measurements],bootBottomRows=[[x['bottomMostOpaqueRow'] for x in r['bootRegions']] for r in measurements]),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
