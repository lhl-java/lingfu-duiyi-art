"""Package only this independent Zhuge Liang candidate; no shared registration or art generation.

Native source stays byte-identical. Deterministic transparent padding and review
composites are not new AI artwork and do not grant user acceptance.
"""
import hashlib
import json
import struct
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, PngImagePlugin

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def write(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def alpha_info(image, threshold=0):
    alpha = image.getchannel("A")
    histogram = alpha.histogram()
    mask = alpha if threshold == 0 else alpha.point(lambda a: 255 if a > threshold else 0)
    box = mask.getbbox()
    return {"thresholdExclusive": threshold, "extrema": list(alpha.getextrema()),
            "fullyTransparentPixels": histogram[0], "fullyOpaquePixels": histogram[255],
            "partiallyTransparentPixels": sum(histogram[1:255]),
            "bboxLTRBExclusive": list(box) if box else None,
            "marginsLTRBPixels": [box[0], box[1], image.width-box[2], image.height-box[3]] if box else None}


def retained_color_options(info):
    chunks = PngImagePlugin.PngInfo()
    if "srgb" in info:
        chunks.add(b"sRGB", bytes([int(info["srgb"])]))
    if "gamma" in info:
        chunks.add(b"gAMA", struct.pack(">I", round(info["gamma"] * 100000)))
    if "chromaticity" in info:
        chunks.add(b"cHRM", struct.pack(">8I", *(round(v * 100000) for v in info["chromaticity"])))
    options = {"pnginfo": chunks}
    if info.get("icc_profile"):
        options["icc_profile"] = info["icc_profile"]
    return options


def png_chunk_names(path):
    raw = path.read_bytes()
    offset = 8
    result = []
    while offset + 12 <= len(raw):
        length = struct.unpack(">I", raw[offset:offset+4])[0]
        name = raw[offset+4:offset+8].decode("ascii", errors="replace")
        if name not in result:
            result.append(name)
        offset += 12 + length
    return result


def contact(image, size, outname):
    # Preview resizing only. Never resize source or master.
    thumb = image.convert("RGBa").resize((size, size), Image.Resampling.LANCZOS).convert("RGBA")
    canvas = Image.new("RGB", (size*2, size), "#eee6d4")
    dark = Image.new("RGB", (size, size), "#123c36")
    canvas.paste(dark, (size, 0))
    canvas.paste(thumb, (0, 0), thumb.getchannel("A"))
    canvas.paste(thumb, (size, 0), thumb.getchannel("A"))
    path = HERE / outname
    canvas.save(path)
    write(outname + ".processing.json", {"file":outname,"sha256":sha(path),
          "source":"master.png","sourceSha256":sha(HERE / "master.png"),
          "operation":"premultiplied_alpha_review_downsample_and_composite",
          "cellSize":[size,size],"backgrounds":["#eee6d4","#123c36"],
          "formalAsset":False,"artAcceptance":"pending_user_review"})


def main():
    protected = ["master.png", "source.png.generation.json", "master.png.processing.json", "qa.json", "preview.html"]
    if any((HERE / name).exists() for name in protected):
        raise RuntimeError("Refusing to overwrite already packaged candidate")
    recorded = datetime.now(timezone.utc).isoformat()
    source_path = HERE / "source.png"
    receipt = read("generation-receipt.json")
    invocation = read("invocation.json")
    references = read("references.json")
    source_hash = sha(source_path)
    native_cache = Path(receipt["nativeCacheFile"])
    if sha(native_cache) != source_hash:
        raise ValueError("Source copy differs from native generated cache")
    with Image.open(source_path) as opened:
        opened.load()
        assert opened.format == "PNG" and opened.mode == "RGBA"
        assert opened.size == (1254, 1254), f"Unexpected native size {opened.size}; do not rescale automatically"
        source = opened.copy()
        metadata = dict(opened.info)
    a = alpha_info(source)
    assert a["fullyTransparentPixels"] > 0 and a["fullyOpaquePixels"] > 0
    assert a["extrema"] == [0,255]
    master = Image.new("RGBA", (1344,1344), (0,0,0,0))
    master.paste(source, (45,45))
    assert master.crop((45,45,1299,1299)).tobytes() == source.tobytes()
    master_path = HERE / "master.png"
    master.save(master_path, **retained_color_options(metadata))
    with Image.open(master_path) as reopened:
        reopened.load()
        assert reopened.crop((45,45,1299,1299)).tobytes() == source.tobytes()
    for ref in references["references"]:
        ref["sha256"] = sha(Path(ref["path"]))
    references["referenceCollage"] = None
    write("references.json", references)
    generation = {"schemaVersion":1,"entityId":"classic-sanguo-zhugeliang","name":"诸葛亮",
        "file":"source.png","sha256":source_hash,"tool":"image_gen.imagegen","route":"builtin",
        "actualModel":None,"actualQuality":None,"modelQualityReason":"Host-managed; no actual model or quality disclosed",
        "recordedAt":recorded,"exactGenerationTimeDisclosed":False,
        "attempts":[receipt],"submittedParameters":invocation,
        "promptFile":"prompt.txt","referencesFile":"references.json",
        "references":references["references"],"originalNativeSize":list(source.size),"mode":source.mode,
        "pngMetadataKeys":sorted(metadata.keys()),"pngChunkNames":png_chunk_names(source_path),
        "sourceByteIdenticalToToolOutput":True,
        "embeddedProvenance":"Native source is kept byte-identical, including original PNG chunks. Padded derivative does not claim original credentials.",
        "outputKind":"generated_original_static_character_master_candidate",
        "artAcceptance":"pending_user_review","userReview":None,"unityValidation":"not_started"}
    write("source.png.generation.json",generation)
    color={"sRGBChunkPresent":"srgb" in metadata,"iccProfilePresent":bool(metadata.get("icc_profile")),
           "colorSpaceVerified":False,"metadataPreservedInSource":True,
           "note":"No color conversion performed; source bytes retained. Available sRGB/gamma/chromaticity/ICC metadata retained in derivative."}
    warnings=[]
    if not color["sRGBChunkPresent"] and not color["iccProfilePresent"]:
        warnings.append("Source contains neither declared sRGB chunk nor ICC; sRGB encoding remains unverified.")
    if min(a["marginsLTRBPixels"]) == 0:
        warnings.append("Native nonzero alpha touches an outer edge; inspect faint residue. No alpha cleanup was applied.")
    processing={"schemaVersion":1,"entityId":"classic-sanguo-zhugeliang","file":"master.png","sha256":sha(master_path),
        "derivedFrom":[{"path":"source.png","sha256":source_hash,"generationRecord":"source.png.generation.json"}],
        "sourceNativeSize":[1254,1254],"canvas":[1344,1344],"sourceOffset":[45,45],"sourceScale":1,
        "operation":"native_rgba_preserved_and_centered_transparent_padding","upscaled":False,
        "cropped":False,"alphaCleanup":{"enabled":False,"changedPixelCount":0},
        "centerPixelsIdenticalToSource":True,"sourceAlpha":a,"alpha":alpha_info(master),
        "visibleAlphaAbove8":alpha_info(master,8),"colorMetadata":color,
        "pivotNormalized":[0.5,0.5],"pivotOrigin":"bottom-left; static master only",
        "actionRoot":None,"artAcceptance":"pending_user_review","visualReview":None,
        "userReview":None,"unityValidation":"not_started","warnings":warnings,"recordedAt":recorded}
    write("master.png.processing.json",processing)
    contact(master,512,"light-dark-512.png")
    contact(master,256,"light-dark-256.png")
    qa={"entityId":"classic-sanguo-zhugeliang","name":"诸葛亮","recordedAt":recorded,
        "status":"pending_user_review","artAcceptance":"pending_user_review","allGameArtComplete":False,
        "technicalChecks":{"sourcePngDecodable":True,"nativeSize":[1254,1254],"sourceMode":"RGBA",
            "trueVariableAlpha":True,"sourceByteIdenticalToToolCache":True,"masterSize":[1344,1344],
            "paddingPixelsPerEdge":45,"masterCenterPixelsIdentical":True,"sourceScale":1,"upscaled":False,
            "alphaCleanupApplied":False,"alpha":a,"masterAlpha":alpha_info(master),
            "masterVisibleAlphaAbove8":alpha_info(master,8)},
        "referencesActuallyViewedAndSubmitted":references["references"],
        "assistantVisualObservations":None,"userVisualAcceptance":None,
        "reviewChecklist":["Read source at native scale","Inspect light and dark previews at 512 and 256 pixels",
            "Check folded blue scholar headwrap, neat moustache and tapered beard, feather fan, pale-blue/ivory broad sleeves",
            "Check fingers, shaft connection, boots and all edge margins","Compare material/proportions against approved input references"],
        "warnings":warnings,"sharedIndexesModified":False,"animationCreated":False,
        "remaining":"User visual review, any requested revisions, separate portrait/action production and engine validation."}
    write("qa.json",qa)
    html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>诸葛亮 · 原创道家Q版候选</title><style>body{font:16px system-ui;margin:24px;color:#e9e3d3;background:#202925}a{color:#a6dcc7}button{font:inherit;margin:4px;padding:7px 14px}p{max-width:960px;line-height:1.7}.row{display:flex;gap:20px;flex-wrap:wrap}.cell{overflow:auto;max-width:100%;padding:12px;background:#eee6d4;color:#23483c}.dark{background:#123c36;color:#eee6d4}.asset{width:512px;height:512px;display:block;max-width:none}small{display:block;margin:8px 0}</style><h1>诸葛亮 · 原创道家 Q 版静态母图候选</h1><p>状态：pending_user_review。原生 1254×1254 真 RGBA；母图 1344×1344，仅四边补 45px 透明边，不缩放、不裁剪、不清理 Alpha。尚未获用户视觉验收，不计入已通过81位。</p><p><button onclick="s(256)">256px</button><button onclick="s(512)">512px</button><button onclick="s(1344)">母图原生1344px</button> · <a href="source.png">源图1254px</a> · <a href="master.png">透明母图</a> · <a href="qa.json">QA</a> · <a href="references.md">参考图清单</a> · <a href="prompt.txt">完整提示词</a></p><div class="row"><div class="cell"><small>明底 #eee6d4</small><img class="asset" src="master.png" alt="诸葛亮候选明底"></div><div class="cell dark"><small>暗底 #123c36</small><img class="asset" src="master.png" alt="诸葛亮候选暗底"></div></div><p>仅沿用项目已验收图的人物比例与绘画材质。身份取自古典诸葛亮意象；未使用《三国志11》资源或设计。此页用于静态视觉审阅，未生成动作、图集或引擎验证。</p><script>function s(n){document.querySelectorAll('.asset').forEach(i=>{i.style.width=n+'px';i.style.height=n+'px'})}</script></html>'''
    (HERE / "preview.html").write_text(html,encoding="utf-8")
    lines=["# 参考图 — 诸葛亮候选母图 v1", "", "成图：`source.png`（真实生成源图）与 `master.png`（同源透明补边母图）。", "", "每张实际引用图均已在本次生成前使用 `view_image` 实际打开，并作为 `referenced_image_paths` 输入。未使用参考拼图。", ""]
    for i,ref in enumerate(references["references"],1):
        lines += [f"{i}. `{ref['path']}`",f"   - 用途：{ref['purpose']}",f"   - SHA-256：`{ref['sha256']}`",""]
    lines += ["原生工具路由：内置 `image_gen.imagegen`；实际 model/quality 未披露，均记为 null。", "", "诸葛亮的纶巾、羽扇、细须与蓝白玉绿宽袖取自古典身份描述，以原创道家Q版重设；未使用《三国志11》任何图像或造型。", "", "未使用的公共UI/地图/纸张参考不列为本张实际输入。"]
    (HERE / "references.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    notes="""# 诸葛亮静态母图候选 · 接续说明

本包是新增古典人物组的原创道家Q版诸葛亮候选，状态 `pending_user_review`。不替换项目已通过81位，不更改共享inventory、action-contract或验收统计。

- `source.png`：内置图像工具实际返回的1254×1254 RGBA原图，字节未改。
- `master.png`：1344×1344，仅四边+45px透明补边，原图像素1:1完整保留，未清理Alpha。
- `source.png.generation.json`、`generation-receipt.json`、`invocation.json`、`prompt.txt`：真实调用与来源。
- `references.json` / `references.md`：逐图实际输入绝对路径、用途和SHA。
- `master.png.processing.json`、`qa.json`：技术检查与来源加工记录；不授予视觉PASS。
- `preview.html`、`light-dark-512.png`、`light-dark-256.png`：明暗底原生/缩小审阅。
- `package_candidate.py`：仅此包的确定性打包逻辑；拒绝覆盖已打包候选，不生成绘画、不写共享表。

仅生成1张诸葛亮。尚未制作此角色的卡内肖像、动作帧、图集或引擎资源。需用户审阅身份、造型、比例、完整武器、手部和边缘；后续动作需另量本角色脚点与身体基准，不沿用其他角色根节点。实际model/quality未知，不推断；未走付费API/CLI。保留原生内置输出的嵌入来源信息；补边衍生不冒称原始签名。
"""
    (HERE / "handoff.md").write_text(notes,encoding="utf-8")
    print(json.dumps({"candidate":str(master_path),"source":str(source_path),"nativeSize":list(source.size),"sourceAlpha":a,"masterAlpha":alpha_info(master),"warnings":warnings,"artAcceptance":"pending_user_review"},ensure_ascii=False))


if __name__ == "__main__":
    main()
