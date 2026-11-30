"""Native tile candidate records and 1:1 HTML layout. Never paints or changes images."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BATCH = "continuation-20261127/board01-native-tiles"
ART = ROOT / "art/scenes/board-01-native-tiles"
PROMPTS = ROOT / "prompts" / BATCH
RECORDS = ROOT / "records" / BATCH
QA = ROOT / "qa" / BATCH
PREVIEW = ROOT / "previews" / BATCH
CROP = [147, 87, 1107, 1167]  # half-open; 960 x 1080 source pixels


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rel(path):
    return Path(path).relative_to(ROOT).as_posix()


def write_new(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(f"Refuse to overwrite: {path}")
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def prepare(side):
    world = ROOT / "references/art/continuation-20261127/world-map-style.png"
    old = ROOT / "art/scenes/board-01-background-v2.png"
    left = ART / "left-v1.png"
    if side == "left":
        entries = [
            (world, "User-selected environment painting/color reference: rounded miniature Daoist roofs, jade/teal greenery, pale rock, soft cloud shapes. Do not copy map layout, UI or labels."),
            (old, "Unaccepted board01 draft only for fixed elevated camera, daylight and court/environment family. Do NOT reproduce its tabletop, ornamental rim, foreground, lamps, props or trees across center."),
        ]
    else:
        entries = [
            (left, "Actual generated LEFT tile candidate, not approved: match camera, natural material scale, daylight, warm ivory stone and pale jade mist at its inner RIGHT crop edge x1106, y87..1166. Generate its RIGHT continuation, do not duplicate its outer-left landmarks."),
            (world, "User-selected environment painting/color reference: rounded miniature Daoist roofs, jade/teal greenery, pale rock, soft cloud shapes. Do not copy map layout, UI or labels."),
            (old, "Unaccepted board01 draft only for courtyard/environment setting and fixed camera. Its table/rim/props/foreground are excluded from this new background-only painting."),
        ]
    refs = []
    for index, (path, role) in enumerate(entries, 1):
        if not path.is_file():
            raise FileNotFoundError(path)
        item = {
            "path": rel(path), "absolutePath": str(path), "sha256": digest(path),
            "role": role, "inputImageIndex": index,
            "actuallyViewedBeforeThisCall": True,
            "viewEvidence": "tools.view_image opened this exact path in this subagent before preparation and generation",
            "referenceApproval": "user_supplied_style_reference" if path == world else "candidate_not_user_approved",
        }
        if path == world:
            item["originalAbsolutePath"] = r"F:\work\image\designs\world-map-original-20260925\world-map-original.png"
            item["copyOperation"] = "pre-existing byte-identical project reference copy"
        refs.append(item)
    if side == "left":
        input_text = "Image1 is the user-selected world-map STYLE reference only. Image2 is the old unaccepted board01 CAMERA/ENVIRONMENT reference only."
        specific = "LEFT half: place the only complex landmarks at the far LEFT edge: a partial rounded jade-tiled Daoist pavilion roof at upper-left, a small cluster of soft round jade foliage and pale mountain stone at the extreme left. These are distant environmental architecture, not a foreground overlay. Keep the RIGHT half of this source, especially x1000..1253, simple continuous warm ivory courtyard stone below and pale mint cloud/mist above. No object, decorative border, fence post, hard shadow or diagonal stone joint crosses the inner RIGHT join edge at x1107."
    else:
        input_text = "Image1 is the ACTUAL LEFT candidate, the primary continuity input. Image2 is user-selected world-map STYLE only. Image3 is the old unaccepted board01 CAMERA/ENVIRONMENT only."
        specific = "RIGHT half, continuing Image1 to the RIGHT: match the exact elevation, scale, daylight, stone value and atmospheric colors. The LEFT inner edge at x147 must naturally continue the LEFT image's RIGHT inner edge at x1107, with the same height of the pale mist band and same quiet ivory stone below. Keep source x0..320 simple and low contrast. Move all unique architecture and foliage to the far RIGHT edge only: a restrained jade-roof pavilion corner and round jade foliage on pale distant rock. Do not mirror or repeat Image1's outer-left landmark. Use the left reference as continuity evidence, not as a square composition to reproduce."
    prompt = f"""Use case: stylized-concept
ROLE/PURPOSE: original Daoist chibi card game 灵符对弈, board01 天游道院 BACKGROUND ENVIRONMENT ONLY. Generate one genuine native 1254 x 1254 square PNG painting. This is one {side.upper()}-half tile candidate for a fixed 1920x1080 duel backdrop, NOT a whole centered square board and NOT a walking map.
ACTUAL INPUTS: {input_text} Preserve rounded miniature Chinese Daoist architecture, cloud shapes, painted natural materials and jade/ivory colors from these references. Do not copy source text, UI or world-map geography.
CAMERA: same stable elevated near-orthographic fixed courtyard view as board01, looking toward a soft far environment band at the top. No camera tilt, fisheye or dramatic depth. The camera's principal center belongs to the completed two-half panorama, not the middle of this tile.
SCENE: sunlit Daoist mountain courtyard environment. Upper roughly 17% is restrained pale mint/ivory cloud mist and distant soft jade mountains; the lower roughly 83% is one broad quiet continuous warm ivory limestone courtyard ground plane. Only subtle low-contrast painterly stone variation. Use rounded hand-painted Q-version shapes and clean soft contours; detailed but calm, no photorealism or plastic 3D.
HALF COMPOSITION: {specific}
NATIVE CROP LAYOUT: the central half-open source rectangle [147,87,1107,1167] will be used as exactly 960x1080 pixels at 1:1, without enlargement, to occupy the {side} half of the final wide viewport. Render natural scenery across the full square, no visible guide, border or crop line. Keep key outer landmarks inside this retained rectangle but away from the inner join. The shared center needs a simple uniform pale cloud/stone interface; no complex object should require reconstruction at the join.
LAYER LOCKS: the ornate tabletop and every tabletop rim, gold rail, cloud-carved frame, interactive prop, standing lamp, pot, character and foreground branch are separate assets. This painting contains NONE of them. It is a broad natural court ground with distant environment only, not a table/board object, platform with an outline, framed arena, island map, MMO route, battleground path or level. Do not reproduce the old background's rectangular jade-gold rim or ornamental corner patterns.
LIGHT/PALETTE: bright diffuse daylight from upper-left, warm ivory limestone, low saturation jade/teal greens, pale airy mint cloud shadows, restrained warm honey accents on far outer roofs only. Center stone remains evenly lit and pale. No cast tree shadow across the quiet central court or inner join.
EXCLUDE: people, characters, cards, slots, UI, text, labels, logos, watermark, taiji mark, symbols, magic circles, board grid, modern game references, repeated panels, contact sheet, transparency, empty padded border, letterbox. No coding/drawn mockup. Generate the entire full-resolution opaque painting as AI art.
TECHNICAL REQUEST: genuine native square 1254x1254, full bleed opaque PNG. Requested size is a request; the project records the actual tool-returned native size without upscaling or retouching.
""".rstrip()
    PROMPTS.mkdir(parents=True, exist_ok=True)
    prompt_path = PROMPTS / f"{side}-v1.txt"
    if prompt_path.exists():
        raise FileExistsError(prompt_path)
    prompt_path.write_text(prompt + "\n", encoding="utf-8")
    parameters = {"prompt": prompt, "referenced_image_paths": [r["absolutePath"] for r in refs], "transparent_background": False}
    invocation = {
        "schema": "lingfu-duiyi.board01-native-tile-invocation.v1", "side": side,
        "preparedAt": now(), "tool": "image_gen.imagegen", "route": "builtin", "art_source": "host_image",
        "prompt": rel(prompt_path), "promptFileSha256": digest(prompt_path),
        "submittedParameters": parameters, "references": refs,
        "requestedNativeSize": [1254, 1254], "actualModel": None, "actualQuality": None,
        "hostSelectors": {"nativeSizeAvailable": False, "modelAvailable": False, "qualityAvailable": False},
        "maxNetworkAttempts": 2, "plannedCropHalfOpen": CROP, "plannedScale": [1, 1],
        "status": "prepared_not_generated", "userReviewConfirmed": False,
        "noAcceptedSameCategoryReference": "Existing board backgrounds have no passed native-size/user acceptance. User style source plus unaccepted camera candidate used explicitly.",
        "prohibitedRoutes": ["paid_api", "cli_generation", "api_key_inspection", "gui", "computer_use", "git"],
    }
    write_new(RECORDS / f"{side}-v1-invocation.json", invocation)
    write_new(RECORDS / f"{side}-v1-references.json", refs)
    print(json.dumps(parameters, ensure_ascii=False))


def adopt(side, host_path, receipt):
    source = Path(host_path)
    if not source.is_file() or source.suffix.lower() != ".png":
        raise FileNotFoundError(f"Returned source is not an existing PNG: {source}")
    generated_root = Path(r"C:\Users\luyua\.codex\generated_images").resolve()
    if not source.resolve().is_relative_to(generated_root):
        raise ValueError(f"Returned image is outside the built-in generated_images cache: {source}")
    ART.mkdir(parents=True, exist_ok=True)
    dest = ART / f"{side}-v1.png"
    if dest.exists():
        raise FileExistsError(dest)
    shutil.copy2(source, dest)  # first operation after result; preserve exact native bytes
    invocation = json.loads((RECORDS / f"{side}-v1-invocation.json").read_text(encoding="utf-8"))
    receipt_path = RECORDS / f"{side}-v1-tool-receipt.json"
    write_new(receipt_path, receipt)
    with Image.open(dest) as im:
        im.load()
        size, mode, fmt = list(im.size), im.mode, im.format
        metadata_keys = list(im.info)
        alpha_extrema = list(im.getchannel("A").getextrema()) if "A" in im.getbands() else None
    fits = size[0] >= CROP[2] and size[1] >= CROP[3]
    record = {
        **invocation,
        "schema": "lingfu-duiyi.board01-native-tile-generation.v1",
        "file": rel(dest), "sha256": digest(dest), "recordedAt": now(),
        "nativeSize": size, "mode": mode, "format": fmt, "imageMetadataKeys": metadata_keys,
        "alphaExtrema": alpha_extrema, "isOpaque": alpha_extrema is None or alpha_extrema == [255, 255],
        "requestedNativeSizeMet": size == [1254, 1254], "plannedCropFitsActualNative": fits,
        "actualModel": None, "actualQuality": None,
        "nativePixelsUnscaled": True, "sourceByteCopy": digest(source) == digest(dest),
        "sourceManipulation": "none; byte copy only; no resize, crop, paint, seam blend, blur, recolor or padding",
        "returnedNativePath": str(source), "resultId": source.stem,
        "hostOriginalPreserved": source.is_file(), "receipt": rel(receipt_path),
        "status": "candidate_pending_visual_and_user_review", "userReviewConfirmed": False,
        "colorEncoding": {"verified": False, "note": "No runtime color/display validation"},
        "whole1920SingleSourceNativeClaim": False,
        "deliveryScope": "One raw tile candidate only; not a formal background replacement or a complete board package",
    }
    write_new(Path(str(dest) + ".generation.json"), record)
    print(json.dumps({"saved": str(dest), "nativeSize": size, "mode": mode, "isOpaque": record["isOpaque"], "sha256": record["sha256"], "cropFits": fits}, ensure_ascii=False))


def review():
    items = []
    for side, offset in (("left", [0, 0]), ("right", [960, 0])):
        path = ART / f"{side}-v1.png"
        gen = json.loads(Path(str(path) + ".generation.json").read_text(encoding="utf-8"))
        if digest(path) != gen["sha256"]:
            raise ValueError(f"Source changed: {path}")
        items.append({"side": side, "source": rel(path), "absoluteSource": str(path), "sha256": gen["sha256"], "actualNativeSize": gen["nativeSize"], "cropHalfOpen": CROP, "outputRegion": [offset[0], offset[1], offset[0] + 960, 1080], "scale": [1, 1], "cropFits": gen["plannedCropFitsActualNative"], "generationRecord": rel(Path(str(path) + ".generation.json")), "references": gen["references"]})
    numerical = {"status": "not_computed_crop_out_of_bounds"}
    if all(i["cropFits"] for i in items):
        with Image.open(ART / "left-v1.png") as a, Image.open(ART / "right-v1.png") as b:
            # Read-only measurement. Never export, adjust or blend these pixels.
            ap = a.convert("RGB").load()
            bp = b.convert("RGB").load()
            row_delta = [sum(abs(ap[CROP[2] - 1, y][c] - bp[CROP[0], y][c]) for c in range(3)) / 3 for y in range(CROP[1], CROP[3])]
        numerical = {"status": "measurement_only_not_visual_acceptance", "edgeMeanAbsoluteRgbDifference": sum(row_delta) / len(row_delta), "edgeMaximumRowMeanDifference": max(row_delta), "rows": len(row_delta), "leftEdgeX": CROP[2] - 1, "rightEdgeX": CROP[0], "sourceYHalfOpen": [CROP[1], CROP[3]], "threshold": None}
    layout = {
        "schema": "lingfu-duiyi.board01-native-tile-layout.v1", "recordedAt": now(),
        "canvas": [1920, 1080], "origin": "top-left", "units": "native_source_pixels", "items": items,
        "compositionOperation": "Two separate CSS crop windows only; exact 1:1. No final1920 PNG is generated.",
        "backgroundOnly": True, "noSourcePixelModification": True,
        "formalBackgroundReplaced": False, "inventoryModified": False, "contractModified": False,
        "status": "candidate_pending_visual_and_user_review", "userReviewConfirmed": False,
        "single1920NativeImage": False, "seamContinuityAccepted": False,
    }
    write_new(RECORDS / "layout-v1.json", layout)
    write_new(QA / "technical-v1.json", {
        "schema": "lingfu-duiyi.board01-native-tile-technical.v1", "checkedAt": now(),
        "nativeCropValidity": all(i["cropFits"] for i in items), "files": items,
        "seamMetrics": numerical, "sourcePixelModification": "none",
        "visualReview": "pending", "userReviewConfirmed": False,
        "warnings": ["Two generated tiles do not constitute one native1920x1080 single-source painting.", "Matching size and numerical seam metrics do not prove a continuous horizon, material or composition.", "User review and integration with independent tabletop/props/foreground remain pending.", "Unity/native game slot and color encoding are untested."],
        "gitReadOrWriteByThisScript": False,
    })
    PREVIEW.mkdir(parents=True, exist_ok=True)
    html = '''<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><title>board01 native tile candidates — 1:1 review</title>
<style>body{margin:20px;background:#24292b;color:#f4f1e8;font:16px/1.5 system-ui}a{color:#99dac9}button{font:inherit;margin:0 6px 16px 0} .viewport{position:relative;width:1920px;height:1080px;display:flex}.tile{position:relative;width:960px;height:1080px;overflow:hidden;flex:none}.tile img{position:absolute;left:-147px;top:-87px;max-width:none;max-height:none;transform:none}.join{display:none;position:absolute;left:959px;top:0;bottom:0;width:2px;background:#f447be;pointer-events:none}.show .join{display:block}code{color:#c4e5da}</style>
<h1>board01 两块原生背景候选 — 待验收</h1>
<p>1 CSS px = 1 source px；视窗 1920×1080，可横向滚动。每张保留 [147,87,1107,1167) 的 960×1080 原生区。未绘制接缝、未模糊、未调色、未放大；未输出正式 1920 PNG。两块独立 AI 源图不能称为单张原生 1920 成图。</p>
<button onclick="document.querySelector('.viewport').classList.toggle('show')">显示/隐藏中心接缝标线</button>
<p><a href="../../../records/continuation-20261127/board01-native-tiles/layout-v1.json">逐图参考与布局记录</a> · <a href="../../../qa/continuation-20261127/board01-native-tiles/technical-v1.json">技术记录</a></p>
<div class="viewport"><div class="tile"><img src="../../../art/scenes/board-01-native-tiles/left-v1.png" alt="left raw candidate"></div><div class="tile"><img src="../../../art/scenes/board-01-native-tiles/right-v1.png" alt="right raw candidate"></div><div class="join"></div></div>
</html>'''
    preview_path = PREVIEW / "index-v1.html"
    if preview_path.exists():
        raise FileExistsError(preview_path)
    preview_path.write_text(html, encoding="utf-8")
    owned = [Path(__file__), *ART.glob("*-v1.png*"), *PROMPTS.glob("*"), *RECORDS.glob("*"), *QA.glob("*"), *PREVIEW.glob("*")]
    owned_path = RECORDS / "owned-files-v1.json"
    write_new(owned_path, {"project": str(ROOT), "owner": "board01_native_tile_candidates", "recordedAt": now(), "files": sorted([rel(p) for p in owned] + [rel(owned_path)]), "scope": "two raw native tile candidates plus provenance/layout/technical records only", "gitOperationsPerformed": False})
    print(json.dumps({"layout": str(RECORDS / "layout-v1.json"), "preview": str(preview_path), "technical": str(QA / "technical-v1.json"), "ownedFiles": str(owned_path), "seamMetrics": numerical}, ensure_ascii=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["prepare", "adopt", "review"])
    p.add_argument("--side", choices=["left", "right"])
    p.add_argument("--source")
    p.add_argument("--receipt-json")
    a = p.parse_args()
    if a.mode == "prepare":
        prepare(a.side)
    elif a.mode == "adopt":
        adopt(a.side, a.source, json.loads(a.receipt_json))
    else:
        review()
