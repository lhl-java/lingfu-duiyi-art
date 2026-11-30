"""Inspect hero03 victory sources without modifying their pixels."""
import hashlib, json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
PLAN="records/continuation-20261127/hero03-victory-native-plan.json"
OUT="qa/continuation-20261127/hero-03-victory"
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def write(p,d):
    q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def on_bg(im,color):
    out=Image.new("RGBA",im.size,color);out.alpha_composite(im);return out.convert("RGB")

def main():
    plan=json.loads((ROOT/PLAN).read_text(encoding="utf-8"))
    sources=[plan["approvedMaster"]["path"]]+[f["source"] for f in plan["frames"]]
    contact=Image.new("RGB",(2048,1136),"#eee6d4")
    grid=Image.new("RGB",(1254,8*280),"#123c36")
    rows=[]
    for i,path in enumerate(sources):
        with Image.open(ROOT/path) as src:
            src.load();im=src.copy(); assert src.size==(1254,1254) and src.mode=="RGBA"
            srgb=bool(src.info.get("icc_profile") or "srgb" in src.info)
        a=im.getchannel("A"); mask=a.point(lambda v:255 if v>8 else 0)
        vis=mask.getbbox(); raw=a.getbbox(); hist=a.histogram()
        feet=[]
        for side,box in [("viewer-left",(0,1080,627,1254)),("viewer-right",(627,1080,1254,1254))]:
            b=mask.crop(box).getbbox()
            if b:
                b=[b[0]+box[0],b[1]+1080,b[2]+box[0],b[3]+1080]
                # Bottom-band support proxy, not an anatomy/registration verdict.
                band=mask.crop((box[0],b[3]-7,box[2],b[3])).getbbox()
                centre=(box[0]+(band[0]+band[2])/2) if band else (b[0]+b[2])/2
                feet.append(dict(side=side,lowerRegionVisibleBBox=b,soleBottomYExclusive=b[3],bottom7pxSupportXProxy=centre))
        rows.append(dict(file=path,sha256=sha(path),nativeCanvas=[1254,1254],mode="RGBA",visibleAlphaAbove8BBox=list(vis),rawNonzeroAlphaBBox=list(raw),visibleMarginsLTRBPx=[vis[0],vis[1],1254-vis[2],1254-vis[3]],alphaExtrema=list(a.getextrema()),fullyTransparentPixels=hist[0],fullyOpaquePixels=hist[255],alpha1To8Pixels=sum(hist[1:9]),colorEncodingTagged=srgb,lowerFootRegionObservations=feet))
        x,y=i%4*512,i//4*568
        tile=on_bg(im,"#eee6d4").resize((512,512),Image.Resampling.LANCZOS)
        contact.paste(tile,(x,y));ImageDraw.Draw(contact).text((x+8,y+518),"MASTER" if i==0 else f"{i} {plan['frames'][i-1]['phase']} {plan['durationsMs'][i-1]}ms",fill="#123c36")
        # Foot crop is preview only; sources and delivery registration are untouched.
        crop=on_bg(im,"#123c36").crop((0,1029,1254,1254));grid.paste(crop,(0,i*280+25))
        d=ImageDraw.Draw(grid);d.text((8,i*280+5),"MASTER" if i==0 else f"FRAME {i} {plan['frames'][i-1]['phase']} / native coordinates",fill="#eee6d4")
        for gx in range(0,1254,50):
            d.line((gx,i*280+25,gx,i*280+249),fill="#48675f",width=1)
            d.text((gx+2,i*280+26),str(gx),fill="#b6c9b1")
        for gy in range(1050,1254,25):
            yy=i*280+25+gy-1029;d.line((0,yy,1254,yy),fill="#48675f",width=1)
            d.text((3,yy+1),str(gy),fill="#b6c9b1")
        yy=i*280+25+1217-1029;d.line((0,yy,1254,yy),fill="#eea65a",width=2)
        for foot in feet:
            xx=foot["bottom7pxSupportXProxy"];yy=i*280+25+foot["soleBottomYExclusive"]-1-1029
            d.line((xx-10,yy,xx+10,yy),fill="#ff7162",width=3);d.line((xx,yy-9,xx,yy+6),fill="#ff7162",width=3)
    cp=OUT+"-native-contact.png";gp=OUT+"-foot-observation.png"
    contact.save(ROOT/cp);grid.crop((0,0,1254,7*280)).save(ROOT/gp)
    record=dict(entityId="hero-03",actionId="victory",method="alpha>8 visible bbox, lower y>=1080 half-canvas bbox and bottom7px support proxy; observational only, no pixel or registration mutation",rows=rows,contactSheet=cp,footObservationGrid=gp,deliveryTransform=dict(sourceOffset=[45,45],sourceScale=1,perFrameTranslation=[0,0],alphaCleanup=False),artAcceptance="candidate_pending_user_review",userReviewConfirmed=False)
    write(OUT+"-observed-measurements.json",record)
    print(json.dumps(record,ensure_ascii=False,indent=2))

if __name__=="__main__":main()
