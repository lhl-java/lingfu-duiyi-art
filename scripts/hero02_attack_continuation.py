"""Attack-only source preparation/adoption; never invokes a generator or changes shared state."""
import argparse,hashlib,json,shutil
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
REC=ROOT/"records/continuation-20261127"
PLAN=REC/"hero02-attack-continuation-plan.json"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.resolve().relative_to(ROOT).as_posix()
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def prepare():
    assert not PLAN.exists()
    old=read(REC/"hero02-extra-generation-plan.json")
    attack=old["actions"]["attack"];frames=[]
    refs=[{"path":"art/characters/hero-02-master-v1.png","role":"approved native hero02 identity, asymmetrical talisman hand, Daoist chibi anatomy and material authority"},
        {"path":"animations/hero-02/front3q/attack/source/frame-01-v1.png","role":"actual attack ready pose; equipped ruyi shape/scale, two-talisman ownership and whole-canvas registration continuity"},
        {"path":"animations/hero-02/front3q/attack/source/frame-02-v1.png","role":"actual attack windup pose; equipped same-hand ruyi and two-talisman continuity with real anatomical action"},
        {"path":"delivery/cards/art/collectible-neutral-relic-02.png","role":"accepted peach-wood ruyi object shape/material only; ignore all scene clouds, rays and background"}]
    intro="""Use case: identity-preserve. ONE independently redrawn full-body 2D animation key pose for hero-02 苏小铃, ordinary equipped-weapon attack in 灵符对弈.
REFERENCE ROLES: Input1 is her approved NATIVE identity master, fixing face, costume, rounded Q body proportions and painted material. Input2 is the actual attack READY frame01 and fixes the equipped weapon size and ownership. Input3 is the actual attack WINDUP frame02 and fixes action and whole-canvas continuity. Input4 is the accepted peach-wood ruyi OBJECT DESIGN ONLY; ignore its clouds, lights, environment and entire background.
IDENTITY LOCK: Same young chibi girl with amber eyes, dark-brown twin round hair buns, straight bangs, jade rings/gold flower ornaments, red hair tassels, two long jade/gold ribbons, ivory wide sleeves and trousers with gold cloud patterns, teal gold-trim robe, round jade belt and same jade/gold boots. Match physical head/body size and original full-canvas foot baseline of actual frame01/02; no zoom or recentering.
HANDS AND OBJECTS: Her anatomical LEFT hand on viewer-RIGHT holds exactly ONE physical peach-wood ruyi in a closed grip throughout. Preserve the same compact warm red-brown carved cloud head, central jade medallion, gold collars, narrow handle and red tassel shown in actual attack01/02. Her anatomical RIGHT hand on viewer-LEFT continuously holds exactly TWO yellow talismans with existing abstract red decorative marks, protected near chest. Do not swap hands, mirror, drop a talisman, create a third paper, make a two-finger casting sign, turn the weapon into a staff or add a second weapon.
ART AND TECHNICAL LOCK: Actual articulated melee movement and new cloth folds, no copy/paste pose, rigid shift, warp, scale trick or reversed existing frame. Same front-three-quarter camera, soft upper-left light, refined hand-painted 2D Daoist Q finish, jade/ivory/warm gold/red accents. One native1254x1254 square true RGBA isolated character, ideally at least24px clear margins; complete hair, ribbons, fingers, two papers, weapon, tassel and boots. Genuine transparent empty space outside the figure and weapon. NO background cloud or fog, white/gray matte, wash, glow, rays, aura, particles, ground, floor shadow, checkerboard, UI, label, frame, text or watermark. Interior cloth highlights remain inside the actual object silhouette. Physical ordinary melee strike, not magic casting.
"""
    for spec in attack["frames"]:
        f=dict(spec)
        if f["frame"]<=2:
            g=read(ROOT/(f["source"]+".generation.json"))
            f["references"]=[{"path":r["path"],"role":r["role"]}for r in g["references"]]
            assert sha(ROOT/f["source"])==g["sha256"]
            f["immutableExistingSourceSha256"]=g["sha256"]
        else:
            original=(ROOT/f["prompt"]).read_text(encoding="utf-8-sig")
            pose=original.split("Required new pose: ",1)[1].strip()
            prompt=intro+f"Action attack. Keyframe {f['frame']}/6. Phase {f['phase']}. REQUIRED NEW POSE: "+pose+"\n"
            path=Path(f["prompt"]);new_path=path.with_name(path.stem.replace("-v1","-v2")+path.suffix)
            assert not (ROOT/new_path).exists()
            (ROOT/new_path).write_text(prompt,encoding="utf-8",newline="")
            f["previousUnproducedPrompt"]=f["prompt"];f["prompt"]=new_path.as_posix();f["references"]=refs
            inv={"prompt":prompt,"referenced_image_paths":[str((ROOT/r["path"]).resolve())for r in refs],"transparent_background":True}
            write(REC/f"hero-02-attack-frame-{f['frame']:02d}-v2-invocation.json",inv)
        frames.append(f)
    write(PLAN,{"entityId":"hero-02","master":old["master"],"nativeIdentityMaster":"art/characters/hero-02-master-v1.png",
        "preparedAt":datetime.now(timezone.utc).isoformat(),"actions":{"attack":{**attack,"frames":frames}},
        "scope":"Only ordinary equipped-weapon attack; no victory/defeat creation.",
        "previousPlan":rel(REC/"hero02-extra-generation-plan.json"),"previousPlanSha256":sha(REC/"hero02-extra-generation-plan.json"),
        "previousProgressJson":rel(REC/"hero02-extra-progress.json"),"previousProgressSha256":sha(REC/"hero02-extra-progress.json"),
        "previousFailureRecord":rel(REC/"hero02-extra-generation-failures.json"),
        "previousFailureSha256":sha(REC/"hero02-extra-generation-failures.json"),
        "oldSources01And02Preserved":True,"artAcceptance":"candidate_pending_user_review"})
    print(rel(PLAN))
def adopt(args):
    frame=read(PLAN)["actions"]["attack"]["frames"][args.frame-1]
    assert 3<=args.frame<=6
    target=ROOT/frame["source"];meta=Path(str(target)+".generation.json")
    assert not target.exists() and not meta.exists(),"Preserve every existing source"
    receipt_path=ROOT/args.receipt;rec=read(receipt_path)
    inv_path=REC/f"hero-02-attack-frame-{args.frame:02d}-v2-invocation.json";inv=read(inv_path)
    assert rec["status"]=="succeeded" and rec["referencesActuallyViewedBeforeCall"] and rec["referencesActuallyAttached"]
    returned=Path(args.returned);assert returned.is_file()
    shutil.copy2(returned,target);assert sha(returned)==sha(target)
    refs=[]
    for i,r in enumerate(frame["references"],1):
        p=ROOT/r["path"]
        refs.append({**r,"absolutePath":str(p.resolve()),"sha256":sha(p),"inputImageIndex":i,
            "actuallyViewedBeforeCall":True,"actuallyAttached":True,
            "observationEvidence":"All four inputs actually opened with tools.view_image in the two immediately preceding exec calls before this frame's builtin call."})
    assert inv["referenced_image_paths"]==[r["absolutePath"]for r in refs]
    with Image.open(target)as im:
        im.load();assert im.size==(1254,1254)and im.mode=="RGBA"
        a=im.getchannel("A");hist=a.histogram();bbox=a.point(lambda v:255 if v>8 else 0).getbbox()
        assert hist[0]>0 and hist[255]>0
        data={"file":rel(target),"sha256":sha(target),"width":im.width,"height":im.height,"mode":im.mode,"format":im.format,
            "sourcePixelSha256":hashlib.sha256(im.tobytes()).hexdigest(),"alphaExtrema":list(a.getextrema()),
            "visibleAlphaAbove8BBox":list(bbox),"visibleMarginsLTRBPixels":[bbox[0],bbox[1],1254-bbox[2],1254-bbox[3]],
            "sourceColorProfilePresent":bool(im.info.get("icc_profile")or"srgb"in im.info)}
    pp=ROOT/frame["prompt"]
    assert pp.read_text(encoding="utf-8")==inv["prompt"]
    data.update(entityId="hero-02",actionId="attack",frame=args.frame,phase=frame["phase"],
        prompt=rel(pp),promptSha256=sha(pp),references=refs,tool="image_gen.imagegen",route="builtin",
        art_source="host_image",motionSource="direct_ai_drawn_2d_keyframes",nativePixelsUnscaled=True,
        returnedNativePath=str(returned),sourceByteIdenticalToToolOutput=True,actualModel=None,actualQuality=None,
        callId=returned.stem,requestObservedAt=rec["startedAt"],responseObservedAt=rec["completedAt"],
        generatedAtEvidence="Actual host request/response observation only; no service generation timestamp/model/quality disclosed",
        submittedParameters=inv,invocationRecord=rel(inv_path),receiptRecord=rel(receipt_path),
        recordedAt=datetime.now(timezone.utc).isoformat(),artAcceptance="candidate_pending_user_review",userReviewConfirmed=False)
    write(meta,data)
    write(REC/f"hero-02-attack-frame-{args.frame:02d}-v2-reference-inputs.json",{"entityId":"hero-02","actionId":"attack",
        "frame":args.frame,"phase":frame["phase"],"source":rel(target),"sourceSha256":sha(target),
        "prompt":rel(pp),"references":refs,"referenceCollage":None})
    print(json.dumps({"source":rel(target),"sha256":sha(target),"nativeSize":[1254,1254],"visibleMargins":data["visibleMarginsLTRBPixels"]},ensure_ascii=False))
if __name__=="__main__":
    parser=argparse.ArgumentParser();subs=parser.add_subparsers(dest="command",required=True)
    subs.add_parser("prepare");a=subs.add_parser("adopt");a.add_argument("--frame",type=int,required=True)
    a.add_argument("--returned",required=True);a.add_argument("--receipt",required=True);args=parser.parse_args()
    prepare()if args.command=="prepare"else adopt(args)

