"""Scoped deterministic candidate packaging; no shared writes, acceptance, Git or generation."""
import hashlib,json,struct,sys
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image,PngImagePlugin
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(n): return json.loads((HERE/n).read_text(encoding="utf-8"))
def write(n,v): (HERE/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def alpha(im,t=0):
    a=im.getchannel("A"); h=a.histogram()
    b=(a if t==0 else a.point(lambda x:255 if x>t else 0)).getbbox()
    return {"thresholdExclusive":t,"extrema":list(a.getextrema()),"fullyTransparentPixels":h[0],
        "fullyOpaquePixels":h[255],"partiallyTransparentPixels":sum(h[1:255]),
        "bboxLTRBExclusive":list(b) if b else None,
        "marginsLTRBPixels":[b[0],b[1],im.width-b[2],im.height-b[3]] if b else None}
def options(info):
    c=PngImagePlugin.PngInfo()
    if "srgb" in info: c.add(b"sRGB",bytes([int(info["srgb"])]))
    if "gamma" in info: c.add(b"gAMA",struct.pack(">I",round(info["gamma"]*100000)))
    if "chromaticity" in info: c.add(b"cHRM",struct.pack(">8I",*(round(v*100000) for v in info["chromaticity"])))
    o={"pnginfo":c}
    if info.get("icc_profile"): o["icc_profile"]=info["icc_profile"]
    return o
def chunks(p):
    raw=p.read_bytes(); off=8; names=[]
    while off+12<=len(raw):
        n=struct.unpack(">I",raw[off:off+4])[0]
        name=raw[off+4:off+8].decode("ascii",errors="replace")
        if name not in names: names.append(name)
        off+=12+n
    return names
def preview(im,s):
    thumb=im.convert("RGBa").resize((s,s),Image.Resampling.LANCZOS).convert("RGBA")
    canvas=Image.new("RGB",(s*2,s),"#eee6d4")
    canvas.paste(Image.new("RGB",(s,s),"#123c36"),(s,0))
    canvas.paste(thumb,(0,0),thumb.getchannel("A"));canvas.paste(thumb,(s,0),thumb.getchannel("A"))
    n=f"light-dark-{s}.png";canvas.save(HERE/n)
    write(n+".processing.json",{"file":n,"sha256":sha(HERE/n),"source":"master.png",
        "sourceSha256":sha(HERE/"master.png"),"operation":"premultiplied_alpha_review_downsample_and_composite",
        "cellSize":[s,s],"backgrounds":["#eee6d4","#123c36"],"formalAsset":False,"artAcceptance":"pending_user_review"})
def manifest():
    brief=read("character-brief.json")
    names=["source.png","source.png.generation.json","master.png","master.png.processing.json","prompt.txt",
        "invocation.json","generation-receipt.json","character-brief.json","references.json","references.md",
        "light-dark-512.png","light-dark-256.png"]
    if (HERE/"visual-review.json").exists(): names.append("visual-review.json")
    chain={n:sha(HERE/n) for n in names};qa=read("qa.json")
    if (HERE/"visual-review.json").exists(): qa["assistantVisualObservations"]=read("visual-review.json")
    qa["sourceChain"]=chain;write("qa.json",qa)
    files=[{"path":p.relative_to(ROOT).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)}
        for p in sorted(HERE.iterdir()) if p.is_file() and p.name!="package-manifest.json"]
    write("package-manifest.json",{"schema":"lingfu-duiyi.independent-candidate-package.v1",
        "entityId":brief["entityId"],"name":brief["name"],"recordedAt":datetime.now(timezone.utc).isoformat(),
        "artAcceptance":"pending_user_review","packageRootRelative":HERE.relative_to(ROOT).as_posix(),
        "sourceChain":chain,"qaSha256":sha(HERE/"qa.json"),"manifestExcludesOwnHash":True,
        "sharedIndexesModified":False,"gitOperationsPerformed":False,"files":files})
def main():
    if "--finalize-review" in sys.argv:
        manifest();print(json.dumps({"package":str(HERE),"files":len(read("package-manifest.json")["files"])}));return
    for n in ["master.png","source.png.generation.json","qa.json","preview.html"]:
        if (HERE/n).exists(): raise RuntimeError("Refusing to overwrite packaged candidate: "+n)
    b=read("character-brief.json");inv=read("invocation.json");rec=read("generation-receipt.json");refs=read("references.json")
    entity=b["entityId"];name=b["name"];now=datetime.now(timezone.utc).isoformat();sp=HERE/"source.png"
    assert sha(Path(rec["nativeCacheFile"]))==sha(sp)
    assert rec["status"]=="succeeded" and rec["referencesViewedImmediatelyBefore"] is True
    with Image.open(sp) as opened:
        opened.load();assert opened.format=="PNG" and opened.mode=="RGBA"
        assert opened.size==(1254,1254),f"Actual native size {opened.size}; no automatic resizing"
        src=opened.copy();info=dict(opened.info)
    a=alpha(src);vis=alpha(src,8)
    assert a["extrema"]==[0,255] and a["fullyTransparentPixels"]>0 and a["fullyOpaquePixels"]>0
    master=Image.new("RGBA",(1344,1344),(0,0,0,0));master.paste(src,(45,45))
    assert master.crop((45,45,1299,1299)).tobytes()==src.tobytes()
    master.save(HERE/"master.png",**options(info))
    with Image.open(HERE/"master.png") as check:
        check.load();assert check.crop((45,45,1299,1299)).tobytes()==src.tobytes()
    assert inv["referenced_image_paths"]==[r["path"] for r in refs["references"]]
    for r in refs["references"]:
        r["sha256"]=sha(Path(r["path"]));r["viewedBeforeGeneration"]=True
        r["viewEvidence"]="Actually opened using tools.view_image immediately before this character imagegen call in the same exec."
    write("references.json",refs)
    write("source.png.generation.json",{"schemaVersion":1,"entityId":entity,"name":name,"file":"source.png","sha256":sha(sp),
        "tool":"image_gen.imagegen","route":"builtin","actualModel":None,"actualQuality":None,
        "modelQualityReason":"Host-managed; actual model and quality not disclosed.","recordedAt":now,
        "exactGenerationTimeDisclosed":False,"attempts":[rec],"submittedParameters":inv,"promptFile":"prompt.txt",
        "referencesFile":"references.json","references":refs["references"],"originalNativeSize":list(src.size),
        "mode":src.mode,"pngMetadataKeys":sorted(info),"pngChunkNames":chunks(sp),
        "sourceByteIdenticalToToolOutput":True,
        "embeddedProvenance":"Native source retained byte-identical including PNG chunks; derivative does not claim original credentials.",
        "outputKind":"generated_original_static_character_master_candidate",
        "artAcceptance":"pending_user_review","userReview":None,"unityValidation":"not_started"})
    warnings=[]
    if not info.get("icc_profile") and "srgb" not in info:
        warnings.append("Source has no declared ICC or sRGB chunk; color-space encoding remains unverified.")
    if min(a["marginsLTRBPixels"])==0:
        warnings.append("Native nonzero alpha touches an edge; faint residue is retained, no alpha cleanup.")
    if min(vis["marginsLTRBPixels"])<76:
        warnings.append("Native visible-alpha margins do not meet every requested 6% margin; full art retained and master only adds 45px transparent padding per side.")
    write("master.png.processing.json",{"schemaVersion":1,"entityId":entity,"file":"master.png",
        "sha256":sha(HERE/"master.png"),
        "derivedFrom":[{"path":"source.png","sha256":sha(sp),"generationRecord":"source.png.generation.json"}],
        "sourceNativeSize":list(src.size),"canvas":[1344,1344],"sourceOffset":[45,45],"sourceScale":1,
        "operation":"native_rgba_preserved_and_centered_transparent_padding","upscaled":False,"cropped":False,
        "alphaCleanup":{"enabled":False,"changedPixelCount":0},"centerPixelsIdenticalToSource":True,
        "sourceAlpha":a,"sourceVisibleAlphaAbove8":vis,"alpha":alpha(master),"visibleAlphaAbove8":alpha(master,8),
        "colorMetadata":{"sRGBChunkPresent":"srgb" in info,"iccProfilePresent":bool(info.get("icc_profile")),
            "colorSpaceVerified":False,"metadataPreservedInSource":True,"colorConversionPerformed":False},
        "pivotNormalized":[0.5,0.5],"pivotOrigin":"bottom-left; static master only","actionRoot":None,
        "artAcceptance":"pending_user_review","userReview":None,"unityValidation":"not_started","warnings":warnings,"recordedAt":now})
    preview(master,512);preview(master,256)
    write("qa.json",{"entityId":entity,"name":name,"recordedAt":now,"status":"pending_user_review",
        "artAcceptance":"pending_user_review","allGameArtComplete":False,
        "technicalChecks":{"sourcePngDecodable":True,"nativeSize":list(src.size),"sourceMode":src.mode,
            "trueVariableAlpha":True,"sourceByteIdenticalToToolCache":True,"masterSize":[1344,1344],
            "paddingPixelsPerEdge":45,"masterCenterPixelsIdentical":True,"sourceScale":1,"upscaled":False,
            "alphaCleanupApplied":False,"alpha":a,"visibleAlphaAbove8":vis,
            "masterAlpha":alpha(master),"masterVisibleAlphaAbove8":alpha(master,8)},
        "referencesActuallyViewedAndSubmitted":refs["references"],"assistantVisualObservations":None,
        "userVisualAcceptance":None,"reviewChecklist":b["reviewChecklist"],"warnings":warnings,
        "sharedIndexesModified":False,"animationCreated":False,
        "remaining":"User visual review and any revisions; separate portrait/action production and engine validation."})
    html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>NAME·原创道家Q版候选</title><style>body{font:16px system-ui;margin:24px;color:#e9e3d3;background:#202925}a{color:#a6dcc7}button{font:inherit;margin:4px;padding:7px 14px}p{max-width:980px;line-height:1.7}.row{display:flex;gap:20px;flex-wrap:wrap}.cell{overflow:auto;max-width:100%;padding:12px;background:#eee6d4;color:#23483c}.dark{background:#123c36;color:#eee6d4}.asset{width:512px;height:512px;display:block;max-width:none}small{display:block;margin:8px 0}</style><h1>NAME·原创道家Q版静态母图候选</h1><p>状态pending_user_review。原生1254×1254真RGBA；1344母图仅四边+45px透明补边，保留1:1源像素，不缩放、不裁剪、不清理Alpha。未获用户视觉验收，不计入已通过81位。</p><p><button onclick="s(256)">256px</button><button onclick="s(512)">512px</button><button onclick="s(1344)">1344母图</button> · <a href="source.png">1254原生源图</a> · <a href="master.png">透明母图</a> · <a href="qa.json">QA与实际边距</a> · <a href="references.md">参考清单</a> · <a href="prompt.txt">提示词</a></p><div class="row"><div class="cell"><small>明底#eee6d4</small><img class="asset" src="master.png" alt="NAME明底"></div><div class="cell dark"><small>暗底#123c36</small><img class="asset" src="master.png" alt="NAME暗底"></div></div><p>水浒经典身份取自文字；同类项目母图仅用于Q版比例、绘画与材质。未使用《三国志11》。未制作此角色卡内肖像、动作、图集或引擎接入。</p><script>function s(n){document.querySelectorAll('.asset').forEach(i=>{i.style.width=n+'px';i.style.height=n+'px'})}</script></html>'''.replace("NAME",name)
    (HERE/"preview.html").write_text(html,encoding="utf-8")
    lines=[f"# 参考图 — {name}候选母图v1","","成图：source.png（真实生成源图）与master.png（同源透明补边母图）。",
        "","每张输入均在本次生成前使用tools.view_image实际打开，并真实传referenced_image_paths。无参考拼图。",""]
    for i,r in enumerate(refs["references"],1):
        lines += [f"{i}. "+r["path"],"   - 用途："+r["purpose"],"   - SHA-256："+r["sha256"],""]
    lines += ["经典身份："+b["identity"],"","内置image_gen.imagegen，实际model/quality未知，均为null。未使用《三国志11》。未使用公共UI、地图或纸张图作为本张输入。"]
    (HERE/"references.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    handoff=f"""# {name}静态母图候选接续说明

本包为原创道家Q版水浒角色，pending_user_review；不替换81位已通过人物，不修改共享inventory、action-contract或验收数。

- source.png：真实1254×1254 RGBA输出，保留源字节；actualModel/actualQuality未披露，均null。
- master.png：1344方，仅四边45px透明补边；原像素1:1保留，不缩放、不裁剪、不清理Alpha。
- source.png.generation.json、generation-receipt.json、invocation.json、prompt.txt：实际调用与来源。
- references.json / references.md：每张实际打开并输入的绝对路径、用途、SHA；无拼图。
- master.png.processing.json、qa.json：技术检查与实际边距，不授予视觉PASS。
- preview.html、light-dark-512.png、light-dark-256.png：明暗底审阅。
- package_candidate.py：仅处理本包，不绘画、不注册、不验收、不执行Git。
- package-manifest.json：逐文件SHA链，清单不包含自身哈希。

经典身份：{b["identity"]}
未使用三国志11。未宣称整款游戏美术完成。卡内肖像、动作、图集、引擎验证仍未开始；后续动作必须独立测本角色身体和脚点，禁止沿用别人根节点。
"""
    (HERE/"handoff.md").write_text(handoff,encoding="utf-8")
    manifest()
    print(json.dumps({"entityId":entity,"candidate":str(HERE/"master.png"),"nativeSize":list(src.size),"mode":src.mode,
        "sourceAlpha":a,"sourceVisibleAlphaAbove8":vis,"masterVisibleAlphaAbove8":alpha(master,8),
        "warnings":warnings,"artAcceptance":"pending_user_review"},ensure_ascii=False))
if __name__=="__main__":main()

