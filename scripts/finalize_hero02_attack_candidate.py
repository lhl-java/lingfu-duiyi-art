"""Audit/finalize only hero02 ordinary-weapon attack candidate; no approval or shared writes."""
import argparse,hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"delivery/animations/hero-02/front3q/attack"
REC=ROOT/"records/continuation-20261127"
PLAN=REC/"hero02-attack-continuation-plan.json"
QA=ROOT/"qa/continuation-20261127/hero-02-attack-candidate.json"
DUR=[100,140,70,90,100,140]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.resolve().relative_to(ROOT).as_posix()
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def preview():
    dest=OUT/"previews/contact-light-dark-128.png";assert not dest.exists()
    contact=Image.new("RGB",(768,300),"#eee6d4");inputs=[]
    for row,theme in enumerate(["light","dark"]):
        p=OUT/f"previews/attack-{theme}-128.gif";inputs.append(p)
        with Image.open(p)as gif:
            assert gif.n_frames==6
            for i in range(6):
                gif.seek(i);contact.paste(gif.convert("RGB"),(i*128,row*150))
        draw=ImageDraw.Draw(contact)
        draw.rectangle((0,row*150+128,768,row*150+150),fill="#eee6d4"if row==0 else"#123c36")
        for i in range(6):draw.text((i*128+3,row*150+132),f"{i+1}: {DUR[i]}ms",fill="#123c36"if row==0 else"#eee6d4")
    contact.save(dest)
    write(Path(str(dest)+".processing.json"),{"file":rel(dest),"sha256":sha(dest),
        "operation":"six_actual_128px_gif_frames_light_dark_contact_no_upscale_preview_only",
        "derivedFrom":[{"path":rel(p),"sha256":sha(p)}for p in inputs],
        "artAcceptance":"candidate_pending_user_review","userReviewConfirmed":False})
    print(rel(dest))
def finalize():
    now=datetime.now(timezone.utc).isoformat()
    anim=read(OUT/"animation.json");qa=read(QA);plan=read(PLAN)
    assert anim["entityId"]=="hero-02" and anim["actionId"]=="attack"
    assert anim["durationsMs"]==DUR and anim["totalDurationMs"]==640 and anim["events"]==[{"name":"hit","atMs":240}]
    specs=plan["actions"]["attack"]["frames"];source_files=[];refs=[]
    for i,(frame,spec)in enumerate(zip(anim["frames"],specs),1):
        src=ROOT/frame["source"]["path"];gp=ROOT/frame["source"]["generationRecord"];g=read(gp)
        assert src==ROOT/spec["source"]and sha(src)==frame["source"]["sha256"]==g["sha256"]
        if i<=2:assert sha(src)==spec["immutableExistingSourceSha256"]
        assert sha(gp)==frame["source"]["generationRecordSha256"]
        assert g["actualModel"]is None and g["actualQuality"]is None and g["route"]=="builtin"
        assert g["artAcceptance"]=="candidate_pending_user_review"and g["userReviewConfirmed"]is False
        assert len(g["references"])==(5 if i<=2 else 4)
        source=Image.open(src).convert("RGBA");assert source.size==(1254,1254)
        assert hashlib.sha256(source.tobytes()).hexdigest()==frame["source"]["sourcePixelSha256"]
        a=source.getchannel("A");source.putalpha(a.point(lambda x:0 if x<=8 else x))
        assert hashlib.sha256(source.tobytes()).hexdigest()==frame["source"]["cleanedSourcePixelSha256"]
        delivered=Image.open(OUT/frame["file"]).convert("RGBA")
        assert delivered.size==(1344,1344)and delivered.crop((45,45,1299,1299)).tobytes()==source.tobytes()
        assert sha(OUT/frame["file"])==frame["sha256"]
        assert frame["registration"]["sourceScale"]==1 and frame["registration"]["perFrameTranslation"]==[0,0]
        for r in g["references"]:
            assert r["actuallyViewedBeforeCall"]and r["actuallyAttached"]and sha(ROOT/r["path"])==r["sha256"]
            assert Path(r["absolutePath"]).resolve()==(ROOT/r["path"]).resolve()
        assert sha(ROOT/g["prompt"])==g["promptSha256"]
        refs.append({"frame":i,"phase":g["phase"],"source":rel(src),"sourceSha256":sha(src),
            "outputFrame":rel(OUT/frame["file"]),"generationRecord":rel(gp),
            "prompt":g["prompt"],"promptSha256":g["promptSha256"],"actualModel":None,"actualQuality":None,
            "references":g["references"],"referenceCollage":None})
        source_files.extend([src,gp,ROOT/g["prompt"]])
        for key in("receiptRecord","invocationRecord"):
            if g.get(key):source_files.append(ROOT/g[key])
        if spec.get("previousUnproducedPrompt"):source_files.append(ROOT/spec["previousUnproducedPrompt"])
        if i>=3:assert sha(Path(g["returnedNativePath"]))==sha(src)
    for theme in["light","dark"]:
        for size in[512,128]:
            p=OUT/f"previews/attack-{theme}-{size}.gif";dur=[]
            with Image.open(p)as gif:
                assert gif.n_frames==6 and gif.size==(size,size)
                for i in range(6):gif.seek(i);dur.append(gif.info["duration"])
            assert dur==DUR
    with Image.open(OUT/"atlas.png")as atlas:
        for f in anim["frames"]:
            x,y,w,h=f["atlasRectTopLeft"]
            assert atlas.crop((x,y,x+w,y+h)).tobytes()==Image.open(OUT/f["file"]).convert("RGBA").tobytes()
    rj=OUT/"actual-references.json";rm=OUT/"actual-references.md"
    write(rj,{"entityId":"hero-02","actionId":"attack","referenceCollage":None,"frames":refs,
        "legacy01And02ActualFiveInputsPreserved":True,"continuation03To06FourActualInputs":True,
        "allRecordedInputsActuallyOpenedAndSubmittedAtTheirOriginalCalls":True})
    lines=["# 苏小铃·普通武器攻击逐图实际参考","","六帧均为真实独立绘画。交付帧只统一45px透明补边和已声明alpha<=8弱残留处理，无逐帧fit/snap/scale。没有参考拼图。",""]
    for f in refs:
        lines += [f"## 帧{f['frame']:02d} · {f['phase']}","","源图："+str((ROOT/f["source"]).resolve()),
            "交付："+str((ROOT/f["outputFrame"]).resolve()),""]
        for r in f["references"]:lines+=["- "+r["absolutePath"],"  用途："+r["role"],"  SHA-256："+r["sha256"]]
        lines+=["","以上为该帧原调用实际view_image打开并传入referenced_image_paths的输入。",""]
    lines+=["01/02的原五图输入保持原记录。03..06改用原生母图+真实attack01+真实attack02+桃木如意，未引用公共UI图。",
        "武器始终为角色左手/屏幕右侧桃木如意；角色右手/屏幕左侧双黄符持续保留。本包普通武器attack，未创建cast或victory/defeat。",
        "实际model/quality未披露，均null。用户视觉验收与Unity验证尚未完成。"]
    rm.write_text("\n".join(lines)+"\n",encoding="utf-8")
    tiny=OUT/"previews/contact-light-dark-128.png";assert tiny.exists()
    reg=read(ROOT/anim["registrationObservation"])
    observation={"recordedAt":now,"reviewerType":"assistant_static_file_observation_only",
        "method":"Actually viewed native approved master, attack01/02 and ruyi before each new generation, all four generated new pose presentations, manual native boot-grid,512px light/dark contact and128px actual-GIF contact with view_image. No GUI or claim of user playback acceptance.",
        "observed":["Six distinct real drawings show ready, windup, physical impact, followthrough, recovery and final guard.",
            "All six poses retain exactly two yellow talismans in viewer-left/anatomical-right hand and one peach-wood ruyi in viewer-right/anatomical-left hand; there is no cast sign or spell beam.",
            "New03/04 visibly articulate a wide stance and extended club strike;05/06 return to a compact guard. Changes remain exactly as generated at scale1.",
            "No large atmospheric haze or baked scene is visible in the inspected new source presentations and light/dark review contacts.",
            "Native1254 sources remain immutable; delivery1344 is uniform45px padding plus declared weak alpha<=8 cleanup. No per-frame registration was applied."],
        "manualFootObservationRecord":anim["registrationObservation"],
        "limitations":["Wide-stance pose displacement and body/head consistency require whole-action human review at640ms.",
            "This is a six-key-pose candidate, not confirmed smooth motion or user-approved art.",
            "Source ICC/sRGB declarations and actualModel/actualQuality are unavailable.",
            "No Unity/gameplay event trigger validation or user acceptance was performed."],
        "grantsArtAcceptance":False,"userReviewConfirmed":False}
    qa["assistantVisualObservations"]=observation
    qa["actualReferences"]=rel(rj);qa["actualReferencesSha256"]=sha(rj)
    if rel(tiny)not in qa["previews"]:qa["previews"].append(rel(tiny))
    qa["technicalChecks"]["sixFrameSourcePixelsAndAllReferenceSHA256Reverified"]=True
    qa["technicalChecks"]["legacySource01And02HashesUnchanged"]=True
    qa["technicalChecks"]["newSourcesByteIdenticalToBuiltinCache"]=True
    qa["technicalChecks"]["exact640msAndHitAt240ms"]=True
    qa["status"]="candidate_pending_user_review";qa["artAcceptance"]="candidate_pending_user_review";qa["userReviewConfirmed"]=False
    write(QA,qa)
    review=REC/"review-hero02-attack-items.json";items=read(review)
    assert len(items["actions"])==1
    items["actions"][0]["warnings"]=qa["warnings"]
    items["actions"][0]["previews"]=qa["previews"]
    items["actions"][0]["actualReferences"]=rel(rj)
    write(review,items)
    failures=REC/"hero02-extra-generation-failures.json"
    assert sha(failures)==plan["previousFailureSha256"]
    history=read(failures)
    new_attempts=[]
    for i in range(3,7):
        rp=REC/f"hero-02-attack-frame-{i:02d}-v2-receipt.json";rr=read(rp)
        new_attempts.append({"frame":i,"status":rr["status"],"attempt":rr["attempt"],"receipt":rel(rp),"receiptSha256":sha(rp),
            "source":specs[i-1]["source"],"sourceSha256":sha(ROOT/specs[i-1]["source"]),"actualModel":None,"actualQuality":None})
    progress=REC/"hero02-attack-continuation-progress.json"
    write(progress,{"recordedAt":now,"entityId":"hero-02","scope":"Only ordinary equipped-weapon attack.",
        "sourceFramesSaved":6,"requiredFrames":6,"sourceSelection":[s["source"]for s in specs],
        "completeCandidatePackageExists":True,"animation":rel(OUT/"animation.json"),"animationSha256":sha(OUT/"animation.json"),
        "qaRecord":rel(QA),"reviewItems":rel(review),"durationsMs":DUR,"totalDurationMs":640,"events":anim["events"],
        "previousFailureRecord":rel(failures),"previousFailureRecordSha256":sha(failures),
        "previousFailureCount":len(history["failures"]),"previousFailureHistoryUnchanged":True,
        "newAttempts":new_attempts,"newBuiltinRequests":4,"newFailures":0,"fallbackApiUsed":False,
        "oldSource01And02Unchanged":True,"otherActionsModified":False,
        "actualReferences":rel(rj),"actualReferencesSha256":sha(rj),
        "status":"candidate_pending_user_review","userReviewConfirmed":False,"unityValidation":"not_started",
        "sharedInventoryModified":False,"actionContractModified":False,"allGameArtComplete":False})
    md=REC/"hero02-attack-continuation-progress.md"
    md.write_text("# 苏小铃普通武器攻击接续\n\n只补attack；真实源01/02保留，新增03..06每张一次内置成功。六帧候选已齐，100/140/70/90/100/140ms，共640ms，hit@240ms。\n\n原生1254RGBA，统一四边45px透明补边至1344；仅已声明alpha<=8弱残留处理，未fit、snap或缩放单帧。原失败记录7项继续原样保存，旧计划和失败提示词仍在。\n\n参考清单："+str(rm.resolve())+"\n预览："+str((OUT/"previews/index.html").resolve())+"\n手工脚点："+str((ROOT/anim["registrationObservation"]).resolve())+"\n\n状态candidate_pending_user_review；整套动作持侧、宽步/体积变化与640ms实速仍待用户审核。没有启动victory/defeat，没有更新共享表或Git，Unity未验证。\n",encoding="utf-8")
    paths={p.resolve()for p in OUT.rglob("*")if p.is_file()and p.name!="package-manifest.json"}
    paths.update(p.resolve()for p in source_files)
    paths.update([QA.resolve(),PLAN.resolve(),review.resolve(),progress.resolve(),md.resolve(),failures.resolve(),
        (ROOT/anim["registrationObservation"]).resolve(),(ROOT/plan["previousPlan"]).resolve(),
        (ROOT/plan["previousProgressJson"]).resolve(),(REC/"hero02-extra-progress.md").resolve()])
    for p in(ROOT/"qa/continuation-20261127").glob("hero-02-attack-feet-measurement*"):paths.add(p.resolve())
    for p in REC.glob("hero-02-attack-frame-*-reference-inputs*.json"):paths.add(p.resolve())
    for p in REC.glob("hero-02-attack-frame-*-v2-*.json"):paths.add(p.resolve())
    for n in["hero02_attack_continuation.py","package_hero02_attack_candidate.py","finalize_hero02_attack_candidate.py"]:
        paths.add((ROOT/"scripts"/n).resolve())
    for p in(ROOT/"scripts").glob("*hero02*attack*feet*"):paths.add(p.resolve())
    manifest={"schema":"lingfu-duiyi.action-candidate-file-chain.v1","entityId":"hero-02","actionId":"attack","recordedAt":now,
        "artAcceptance":"candidate_pending_user_review","userReviewConfirmed":False,"manifestExcludesOwnHash":True,
        "animationSha256":sha(OUT/"animation.json"),"qaSha256":sha(QA),"sharedInventoryModified":False,"actionContractModified":False,
        "files":[{"path":rel(p),"bytes":p.stat().st_size,"sha256":sha(p)}for p in sorted(paths)]}
    write(OUT/"package-manifest.json",manifest)
    for row in manifest["files"]:
        p=ROOT/row["path"];assert p.stat().st_size==row["bytes"]and sha(p)==row["sha256"]
    print(json.dumps({"animation":rel(OUT/"animation.json"),"qa":rel(QA),"reviewItems":rel(review),
        "frames":6,"durationsMs":DUR,"durationMs":640,"events":anim["events"],"verifiedManifestFiles":len(manifest["files"]),
        "oldFailuresPreserved":len(history["failures"]),"status":"candidate_pending_user_review"},ensure_ascii=False))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--prepare-preview",action="store_true");a=p.parse_args()
    preview()if a.prepare_preview else finalize()

