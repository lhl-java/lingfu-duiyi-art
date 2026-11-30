"""Record only Qingzhu hurt native source provenance and a deterministic review boot grid."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
RECORDS=ROOT/"records/continuation-20261127"
SOURCE=ROOT/"animations/collectible-f01-minion-02/front3q/hurt/source"
QA=ROOT/"qa/continuation-20261127"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.resolve().relative_to(ROOT).as_posix()
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def main():
    new=[]
    for frame,version,phase in [(3,3,"brace"),(4,1,"regain_guard")]:
        stem=f"collectible-f01-minion-02-hurt-frame-{frame:02d}-v{version}"
        inv=read(RECORDS/(stem+"-invocation.json"));rec=read(RECORDS/(stem+"-receipt.json"))
        prompt=ROOT/"prompts/continuation-20261127"/(stem+".txt")
        prompt.write_text(inv["prompt"],encoding="utf-8",newline="")
        path=SOURCE/f"frame-{frame:02d}-v{version}.png"
        meta=Path(str(path)+".generation.json")
        assert not meta.exists(),"Preserve existing generation metadata"
        assert rec["status"]=="succeeded" and rec["referencesActuallyViewedBeforeCall"]
        original=Path(rec["nativeCacheFile"]);assert sha(path)==sha(original)
        with Image.open(path) as opened:
            opened.load();assert opened.mode=="RGBA" and opened.size==(1254,1254)
            im=opened.copy();info=dict(opened.info)
        a=im.getchannel("A");hist=a.histogram()
        refs=[]
        for i,value in enumerate(inv["referenced_image_paths"],1):
            p=Path(value)
            refs.append({"path":rel(p),"absolutePath":str(p),"sha256":sha(p),
                "role":"exact approved native identity master; clean transparency and material authority" if i==1 else "actual clean hurt frame01; whole-canvas anatomy and registration continuity",
                "inputImageIndex":i,"actuallyViewedBeforeCall":True,"actuallyAttached":True,
                "observationEvidence":"tools.view_image actually opened both inputs in the same exec immediately before this successful builtin imagegen call."})
        data={"file":rel(path),"sha256":sha(path),"width":im.width,"height":im.height,
            "format":"PNG","mode":im.mode,"imageMetadataKeys":sorted(info),
            "sourcePixelSha256":hashlib.sha256(im.tobytes()).hexdigest(),
            "alpha":{"extrema":list(a.getextrema()),"fullyTransparentPixels":hist[0],
                "fullyOpaquePixels":hist[255],"partiallyTransparentPixels":sum(hist[1:255]),
                "bbox":list(a.getbbox()),"visibleAbove8BBox":list(a.point(lambda v:255 if v>8 else 0).getbbox())},
            "colorEncoding":{"iccPresent":bool(info.get("icc_profile")),"sRGBChunkPresent":"srgb" in info,"verified":False},
            "recordedAt":datetime.now(timezone.utc).isoformat(),"callStartedAt":rec["startedAt"],"callCompletedAt":rec["completedAt"],
            "exactServiceGenerationTimestampDisclosed":False,"tool":"image_gen.imagegen","route":"builtin",
            "art_source":"host_image","callId":original.stem,"actualModel":None,"actualQuality":None,
            "prompt":rel(prompt),"promptSha256":sha(prompt),"references":refs,"submittedParameters":inv,
            "invocationRecord":rel(RECORDS/(stem+"-invocation.json")),
            "receiptRecord":rel(RECORDS/(stem+"-receipt.json")),"originalGeneratedFile":str(original),
            "sourceByteIdenticalToToolOutput":True,"frame":frame,"phase":phase,
            "entityId":"collectible-f01-minion-02","actionId":"hurt",
            "acceptance":"candidate_pending_user_review","userVisualReviewRequired":True,
            "newIndependentDrawing":True,"notCopiedFromAnotherFrame":True}
        write(meta,data)
        write(RECORDS/(stem+"-reference-inputs.json"),{"entityId":data["entityId"],"actionId":"hurt","frame":frame,
            "selectedSource":rel(path),"references":refs,"referenceCollage":None,
            "sourceAcceptance":"candidate_pending_user_review","noRejectedHazeFrameUsed":True})
        new.append({"frame":frame,"version":version,"source":rel(path),"sha256":sha(path),
            "generationRecord":rel(meta),"receiptRecord":data["receiptRecord"],"status":"succeeded",
            "actualModel":None,"actualQuality":None})
    entries=[]
    phases=["contact","recoil","brace","regain_guard"]
    for i,version in [(1,1),(2,1),(3,3),(4,1)]:
        path=SOURCE/f"frame-{i:02d}-v{version}.png"
        entries.append({"frame":i,"phase":phases[i-1],"path":rel(path),"sha256":sha(path),
            "generationRecord":rel(Path(str(path)+".generation.json"))})
    rejected=[]
    for v in (1,2):
        p=SOURCE/f"frame-03-v{v}.png";m=read(Path(str(p)+".generation.json"))
        assert m["acceptance"]=="needs_revision"
        rejected.append({"path":rel(p),"sha256":sha(p),"generationRecord":rel(Path(str(p)+".generation.json")),
            "status":"needs_revision","reason":m["visualIssue"],"selected":False})
    selected=SOURCE.parent/"selected-sources.json"
    write(selected,{"entityId":"collectible-f01-minion-02","actionId":"hurt","frames":entries,
        "rejectedPreservedSources":rejected,"status":"candidate_pending_user_review"})
    write(RECORDS/"qingzhu-hurt-generation-attempts-v3-continuation.json",{"recordedAt":datetime.now(timezone.utc).isoformat(),
        "previousAttemptsRecord":"records/continuation-20261127/qingzhu-hurt-generation-attempts.json",
        "previousAttemptsSha256":sha(RECORDS/"qingzhu-hurt-generation-attempts.json"),
        "newAttempts":new,"rejectedPreservedSources":rejected,"selectedSources":rel(selected),
        "networkAttemptCountPerNewImage":1,"paidFallbackUsed":False,"completeActionApproval":False})
    crop=(200,1030,1120,1254);w=920;h=254
    grid=Image.new("RGB",(w,h*5),"#123c36")
    inputs=[("master",ROOT/"art/characters/collectible-f01-minion-02-master-v1.png")]+[(f"hurt{i:02d}",ROOT/e["path"])for i,e in enumerate(entries,1)]
    for row,(label,p) in enumerate(inputs):
        im=Image.open(p).convert("RGBA").crop(crop)
        grid.paste(im,(0,row*h+30),im.getchannel("A"))
        draw=ImageDraw.Draw(grid)
        draw.text((8,row*h+7),label+" | native 1:1 crop x200..1120 y1030..1254; grid50px; root hypothesis(642,1211)",fill="#fff1c7")
        for x in range(200,1121,50):
            draw.line((x-200,row*h+30,x-200,row*h+253),fill="#547268")
            draw.text((x-200+2,row*h+31),str(x),fill="#e9d9ad")
        for y in range(1050,1251,50):
            yy=row*h+30+y-1030
            draw.line((0,yy,w,yy),fill="#547268");draw.text((2,yy+2),str(y),fill="#e9d9ad")
        xx=642-200;yy=row*h+30+1211-1030
        draw.line((xx-8,yy,xx+8,yy),fill="#f8ae45",width=2)
        draw.line((xx,yy-8,xx,yy+8),fill="#f8ae45",width=2)
    image=QA/"collectible-f01-minion-02-hurt-feet-measurement.png";grid.save(image)
    write(Path(str(image)+".processing.json"),{"file":rel(image),"sha256":sha(image),
        "operation":"native_1to1_boot_crops_with_absolute_grid_and_reference_root_cross_review_only",
        "cropRectXYWH":[200,1030,920,224],"cellLabelPaddingTop":30,"gridPixels":50,"pixelScale":1,
        "derivedFrom":[{"path":rel(p),"sha256":sha(p)} for _,p in inputs],
        "notCharacterArt":True,"notAutomaticFootDetection":True,"noCharacterPixelRegistrationApplied":True})
    print(json.dumps({"selectedSources":rel(selected),"newSources":new,"bootGrid":rel(image)},ensure_ascii=False))
if __name__=="__main__":main()

