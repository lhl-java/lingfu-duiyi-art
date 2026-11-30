"""Create only a hero02-attack native boot-grid for manual observation; no art edits."""
import hashlib,json
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"qa/continuation-20261127/hero-02-attack-feet-measurement.png"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.resolve().relative_to(ROOT).as_posix()
def main():
    assert not OUT.exists(),"Preserve an existing manual measurement image"
    files=[("native approved master",ROOT/"art/characters/hero-02-master-v1.png")]
    files += [(f"attack frame-{i:02d}",ROOT/f"animations/hero-02/front3q/attack/source/frame-{i:02d}-v1.png")for i in range(1,7)]
    crop=(0,1000,1254,1254);cell_h=284;mini=254;gap=16
    grid=Image.new("RGB",(1254+gap+mini,cell_h*len(files)),"#123c36")
    for row,(label,p)in enumerate(files):
        with Image.open(p)as opened:
            opened.load();assert opened.mode=="RGBA"and opened.size==(1254,1254)
            im=opened.copy()
        y0=row*cell_h
        section=im.crop(crop)
        grid.paste(section,(0,y0+30),section.getchannel("A"))
        # Supplemental body thumbnail is explicitly a review downsample; boot crop remains1:1.
        thumb=im.convert("RGBa").resize((mini,mini),Image.Resampling.LANCZOS).convert("RGBA")
        grid.paste(thumb,(1254+gap,y0+30),thumb.getchannel("A"))
        draw=ImageDraw.Draw(grid)
        draw.text((8,y0+7),label+" | BOOTS1:1 x0..1254 y1000..1254; absolute50px grid; source root hypothesis(645,1205)",fill="#fff0c4")
        draw.text((1254+gap,y0+7),"body review only254px",fill="#fff0c4")
        for x in range(0,1255,50):
            draw.line((x,y0+30,x,y0+283),fill="#52776c")
            draw.text((x+2,y0+31),str(x),fill="#f7dda6")
        for y in range(1000,1251,50):
            yy=y0+30+y-1000
            draw.line((0,yy,1253,yy),fill="#52776c")
            draw.text((2,yy+2),str(y),fill="#f7dda6")
        xx=645;yy=y0+30+205
        draw.line((xx-9,yy,xx+9,yy),fill="#f8aa39",width=2)
        draw.line((xx,yy-9,xx,yy+9),fill="#f8aa39",width=2)
    grid.save(OUT)
    record={"file":rel(OUT),"sha256":sha(OUT),
        "operation":"native_1to1_boot_crops_absolute50px_grid_and_labeled254px_body_review_thumbnail",
        "bootCropRectXYWH":[0,1000,1254,254],"bootCropPixelScale":1,"labelPaddingTop":30,
        "gridPixels":50,"sourceRootHypothesis":[645,1205],"rootNotAppliedToPixels":True,
        "supplementalBodyThumbnailPixels":[254,254],"supplementalBodyThumbnailIsReviewOnly":True,
        "derivedFrom":[{"path":rel(p),"sha256":sha(p)}for _,p in files],
        "notAutomaticFootDetection":True,"noSourceModification":True,
        "noPerFrameScaleFitSnapOrTranslation":True,"artAcceptance":"candidate_pending_user_review","userReviewConfirmed":False}
    Path(str(OUT)+".processing.json").write_text(json.dumps(record,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"grid":rel(OUT),"sha256":record["sha256"],"sourceCount":len(files),"bootCropPixelScale":1},ensure_ascii=False))
if __name__=="__main__":main()

