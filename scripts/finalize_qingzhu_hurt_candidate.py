"""Finalize only Qingzhu hurt candidate records, never shared registration or approval."""
import argparse,hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"delivery/animations/collectible-f01-minion-02/front3q/hurt"
REC=ROOT/"records/continuation-20261127"
QA=ROOT/"qa/continuation-20261127/collectible-f01-minion-02-hurt-candidate.json"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.resolve().relative_to(ROOT).as_posix()
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def preview():
    dest=OUT/"previews/contact-light-dark-128.png"
    assert not dest.exists(),"Preserve existing review output"
    contact=Image.new("RGB",(512,300),"#eee6d4")
    paths=[]
    for row,theme in enumerate(["light","dark"]):
        p=OUT/f"previews/hurt-{theme}-128.gif";paths.append(p)
        with Image.open(p) as gif:
            assert gif.n_frames==4
            for i in range(4):
                gif.seek(i);contact.paste(gif.convert("RGB"),(i*128,row*150))
        draw=ImageDraw.Draw(contact)
        draw.rectangle((0,row*150+128,512,row*150+150),fill="#eee6d4" if row==0 else "#123c36")
        for i in range(4):draw.text((i*128+3,row*150+132),f"{i+1}: {[70,90,100,140][i]}ms",fill="#123c36" if row==0 else "#eee6d4")
    contact.save(dest)
    write(Path(str(dest)+".processing.json"),{"file":rel(dest),"sha256":sha(dest),
        "operation":"all_four_actual_128px_gif_frames_light_dark_contact_no_upscale_preview_only",
        "derivedFrom":[{"path":rel(p),"sha256":sha(p)}for p in paths],"artAcceptance":"candidate_pending_user_review",
        "userReviewConfirmed":False})
    print(rel(dest))
def finalize():
    now=datetime.now(timezone.utc).isoformat();anim=read(OUT/"animation.json");qa=read(QA)
    assert anim["durationsMs"]==[70,90,100,140] and anim["totalDurationMs"]==400
    selected_path=ROOT/anim["selectedSources"];selected=read(selected_path)
    assert [Path(s["path"]).name for s in selected["frames"]]==["frame-01-v1.png","frame-02-v1.png","frame-03-v3.png","frame-04-v1.png"]
    assert sha(selected_path)==anim["selectedSourcesSha256"]
    references=[];source_files=[]
    for i,frame in enumerate(anim["frames"],1):
        src=ROOT/frame["source"]["path"];gen_path=ROOT/frame["source"]["generationRecord"];gen=read(gen_path)
        assert sha(src)==frame["source"]["sha256"]==gen["sha256"]
        assert sha(gen_path)==frame["source"]["generationRecordSha256"]
        assert gen["actualModel"] is None and gen["actualQuality"] is None
        assert gen["acceptance"]=="candidate_pending_user_review"
        source=Image.open(src).convert("RGBA")
        assert source.size==(1254,1254)
        assert hashlib.sha256(source.tobytes()).hexdigest()==frame["source"]["sourcePixelSha256"]
        alpha=source.getchannel("A");source.putalpha(alpha.point(lambda a:0 if a<=8 else a))
        assert hashlib.sha256(source.tobytes()).hexdigest()==frame["source"]["cleanedSourcePixelSha256"]
        delivery=Image.open(OUT/frame["file"]).convert("RGBA")
        assert delivery.size==(1344,1344) and delivery.crop((45,45,1299,1299)).tobytes()==source.tobytes()
        assert sha(OUT/frame["file"])==frame["sha256"]
        assert frame["registration"]["sourceScale"]==1 and frame["registration"]["perFrameTranslation"]==[0,0]
        for r in gen["references"]:
            assert r["actuallyViewedBeforeCall"] and r["actuallyAttached"] and sha(ROOT/r["path"])==r["sha256"]
        assert sha(ROOT/gen["prompt"])==gen["promptSha256"]
        references.append({"frame":i,"phase":gen["phase"],"source":rel(src),"sourceSha256":sha(src),
            "outputFrame":rel(OUT/frame["file"]),"generationRecord":rel(gen_path),"prompt":gen["prompt"],
            "promptSha256":gen["promptSha256"],"actualModel":None,"actualQuality":None,
            "references":gen["references"],"referenceCollage":None})
        source_files.extend([src,gen_path,ROOT/gen["prompt"]])
        for key in ("receiptRecord","invocationRecord"):
            if gen.get(key):source_files.append(ROOT/gen[key])
    for theme in ["light","dark"]:
        for size in [512,128]:
            p=OUT/f"previews/hurt-{theme}-{size}.gif";durations=[]
            with Image.open(p) as gif:
                assert gif.n_frames==4 and gif.size==(size,size)
                for i in range(4):gif.seek(i);durations.append(gif.info["duration"])
            assert durations==[70,90,100,140]
    with Image.open(OUT/"atlas.png") as atlas:
        for frame in anim["frames"]:
            x,y,w,h=frame["atlasRectTopLeft"]
            assert atlas.crop((x,y,x+w,y+h)).tobytes()==Image.open(OUT/frame["file"]).convert("RGBA").tobytes()
    ref_json=OUT/"actual-references.json";ref_md=OUT/"actual-references.md"
    write(ref_json,{"entityId":anim["entityId"],"actionId":"hurt","referenceCollage":None,"frames":references,
        "allReferencesActuallyViewedBeforeTheirOriginalCall":True,"noRejectedHazeFrameUsedFor03v3Or04":True})
    lines=["# 青竹剑客·受击逐图实际参考","","四帧为真实独立绘制源图；交付帧仅alpha<=8弱残留清理和四边45px透明补边，无单帧缩放、脚点吸附或合成姿势。无参考拼图。",""]
    for f in references:
        lines += [f"## 帧{f['frame']:02d} · {f['phase']}","",
            "源图："+str((ROOT/f["source"]).resolve()),"交付："+str((ROOT/f["outputFrame"]).resolve()),""]
        for r in f["references"]:
            lines += ["- 参考："+r["absolutePath"],"  用途："+r["role"],"  SHA-256："+r["sha256"]]
        lines += ["","每张参考均在该帧原始调用前实际view_image打开并作为referenced_image_paths输入；模型/质量未披露，记null。",""]
    lines += ["旧03-v1/v2继续保留needs_revision及各自原调用链；未用其雾底作为03-v3或04输入。","尚未获用户视觉验收，尚未完成Unity验证。"]
    ref_md.write_text("\n".join(lines)+"\n",encoding="utf-8")
    tiny=OUT/"previews/contact-light-dark-128.png";assert tiny.exists()
    observation={"recordedAt":now,"reviewerType":"assistant_static_file_observation_only",
        "method":"Actually viewed clean master and frame01 before each new generation; then viewed all four selected native sources, 1:1 coordinate boot-grid, 512px light/dark contact and128px actual-GIF contact with view_image. No GUI was used and no claim of human-speed playback acceptance is made.",
        "observed":["Identity retains long high dark ponytail, amber eyes, bamboo hat, ivory/jade bamboo robe, paired boots and one two-handed sword with same side ownership.",
            "The four real drawings show startled contact, painful peak recoil, easing half-recovery and calm regained guard; four distinct source hashes and frame pixels were verified.",
            "New03-v3 and04-v1 show no large white/gray haze or atmospheric background in the inspected clean cutouts and light/dark contacts.",
            "Each selected source1254 is preserved at scale1 in a1344 canvas with45px padding; only alpha<=8 weak residue is cleared according to processing sidecars.",
            "Native boot-grid shows the peak-recoil viewer-right boot about50px left and13px lower than neutral; this displacement is retained for review rather than hidden through per-frame registration."],
        "limitations":["This is a four-key-pose candidate, not a confirmed smooth animation.","Actual400ms timing and anatomy/boot continuity require user review.","Source ICC/sRGB encoding is undeclared; actualModel/actualQuality remain null.","No Unity import, runtime or user approval."],
        "grantsArtAcceptance":False,"userReviewConfirmed":False}
    qa["assistantVisualObservations"]=observation
    qa["actualReferences"]=rel(ref_json);qa["actualReferencesSha256"]=sha(ref_json)
    qa["selectedSources"]=rel(selected_path);qa["selectedSourcesSha256"]=sha(selected_path)
    qa["rejectedPreservedSources"]=selected["rejectedPreservedSources"]
    if rel(tiny) not in qa["previews"]:
        qa["previews"].append(rel(tiny))
    qa["technicalChecks"]["selected03v3And04v1ExplicitlyVerified"]=True
    qa["technicalChecks"]["allNativeReferenceAndPromptSHA256Reverified"]=True
    qa["technicalChecks"]["sourcePixelsExceptDeclaredAlphaLE8Verified"]=True
    qa["status"]="candidate_pending_user_review";qa["artAcceptance"]="candidate_pending_user_review"
    qa["userReviewConfirmed"]=False
    write(QA,qa)
    # Existing animation file is the review candidate itself; no acceptance mutation.
    review=REC/"review-qingzhu-hurt-items.json"
    write(review,{"actions":[{"id":anim["contractActionId"],"entityId":anim["entityId"],"name":"青竹剑客 hurt",
        "actionId":"hurt","animation":rel(OUT/"animation.json"),"qaRecord":rel(QA),
        "previews":qa["previews"],"warnings":qa["warnings"],"status":"candidate_pending_user_review"}],
        "sharedRegistrationRequiredByRoot":True,"sharedInventoryModified":False,"actionContractModified":False,
        "userReviewConfirmed":False})
    package_files={p.resolve()for p in OUT.rglob("*")if p.is_file()and p.name!="package-manifest.json"}
    package_files.update(p.resolve() for p in source_files)
    package_files.update([selected_path.resolve(),QA.resolve(),(ROOT/anim["registrationObservation"]).resolve(),
        (ROOT/"qa/continuation-20261127/collectible-f01-minion-02-hurt-feet-measurement.png").resolve(),
        (ROOT/"qa/continuation-20261127/collectible-f01-minion-02-hurt-feet-measurement.png.processing.json").resolve(),review.resolve()])
    for r in selected["rejectedPreservedSources"]:
        package_files.add((ROOT/r["path"]).resolve());package_files.add((ROOT/r["generationRecord"]).resolve())
        g=read(ROOT/r["generationRecord"]);package_files.add((ROOT/g["prompt"]).resolve())
    package_files.update(p.resolve()for p in REC.glob("collectible-f01-minion-02-hurt-frame-*-reference-inputs*.json"))
    package_files.update(p.resolve()for p in REC.glob("collectible-f01-minion-02-hurt-frame-03-v3-*.json"))
    package_files.update(p.resolve()for p in REC.glob("collectible-f01-minion-02-hurt-frame-04-v1-*.json"))
    package_files.add((REC/"qingzhu-hurt-generation-attempts.json").resolve())
    package_files.add((REC/"qingzhu-hurt-generation-attempts-v3-continuation.json").resolve())
    for n in ["prepare_qingzhu_hurt_sources.py","package_qingzhu_hurt_candidate.py","finalize_qingzhu_hurt_candidate.py"]:
        package_files.add((ROOT/"scripts"/n).resolve())
    manifest={"schema":"lingfu-duiyi.action-candidate-file-chain.v1","entityId":anim["entityId"],"actionId":"hurt",
        "recordedAt":now,"artAcceptance":"candidate_pending_user_review","userReviewConfirmed":False,
        "qaSha256":sha(QA),"animationSha256":sha(OUT/"animation.json"),
        "manifestExcludesOwnHash":True,"sharedInventoryModified":False,"actionContractModified":False,
        "files":[{"path":rel(p),"bytes":p.stat().st_size,"sha256":sha(p)}for p in sorted(package_files)]}
    write(OUT/"package-manifest.json",manifest)
    for row in manifest["files"]:
        p=ROOT/row["path"];assert p.stat().st_size==row["bytes"]and sha(p)==row["sha256"]
    print(json.dumps({"animation":rel(OUT/"animation.json"),"reviewItems":rel(review),"qa":rel(QA),
        "sourceCount":4,"frameCount":4,"durationsMs":anim["durationsMs"],"manifestFiles":len(manifest["files"]),
        "nativeCanvas":[1254,1254],"deliveryCanvas":[1344,1344],"status":"candidate_pending_user_review",
        "actualReferences":rel(ref_json)},ensure_ascii=False))
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--prepare-preview",action="store_true");a=parser.parse_args()
    preview() if a.prepare_preview else finalize()

