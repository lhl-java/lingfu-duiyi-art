"""Package only six real qingzhu-exit exit poses; never approve art.

Inputs are immutable host-generated RGBA sources and a separately observed manual
root record. This script only pads, packs and produces review previews. It does
not synthesize motion, scale/fit individual frames, access GUI/API services, or
alter accepted idle/cast/hurt or other-action packages. Run exit only after all six actual
source images and generation records have been adopted into this repository.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import html
import json
import os
from pathlib import Path
import re
from urllib.parse import quote, unquote

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
PLAN = "records/continuation-20261127/qingzhu-exit-generation-plan-v1.json"
REVIEW_ITEMS = "records/continuation-20261127/review-qingzhu-exit-items.json"
ALLOWED_ACTIONS = ("exit",)
ACTION_LABELS = {"exit": "退场"}
NATIVE_MASTER = "art/characters/collectible-f01-minion-02-master-v1.png"
ACCEPTED_GUARD = 'animations/collectible-f01-minion-02/front3q/attack/source/frame-06-v1.png'
NATIVE = (1254, 1254)
CANVAS = (1344, 1344)
ATLAS = (4096, 2736)
OFFSET = (45, 45)
STATUS = "candidate_pending_user_review"


def stamp():
    return datetime.now(timezone.utc).isoformat()


def within(value):
    path = (ROOT / value).resolve()
    path.relative_to(ROOT)
    return path


def rel(value):
    return within(value).relative_to(ROOT).as_posix()


def sha(value):
    return hashlib.sha256(within(value).read_bytes()).hexdigest()


def read(value):
    return json.loads(within(value).read_text(encoding="utf-8-sig"))


def write(value, data):
    path = within(value)
    path.parent.mkdir(parents=True, exist_ok=True)
    pending = path.with_name(path.name + ".tmp")
    pending.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(pending, path)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def normalized_paths(values):
    return [within(value).as_posix().casefold() for value in values]


def composite(image, color, size):
    background = Image.new("RGBA", CANVAS, color)
    background.alpha_composite(image)
    return background.convert("RGB").resize((size, size), Image.Resampling.LANCZOS)


def source_preflight(action, action_plan, master):
    planned = action_plan["frames"]
    require(len(planned) == 6, "Exactly six independently generated source frames are required")
    require([f["frame"] for f in planned] == list(range(1, 7)), "Plan frame order must be 1..6")
    sources, frames, warnings, ref_entries = [], [], [], []
    expected_root = within(f"animations/collectible-f01-minion-02/front3q/{action}/source")
    for specification in planned:
        index, phase = specification["frame"], specification["phase"]
        path = within(specification["source"])
        path.relative_to(expected_root)
        generation_path = Path(str(path) + ".generation.json")
        require(path.is_file() and generation_path.is_file(), f"Missing source or generation record: {path}")
        generation = read(generation_path)
        require(generation["sha256"] == sha(path), f"Stale source hash: {path}")
        require(generation["frame"] == index and generation["phase"] == phase, f"Frame/phase mismatch: {path}")
        require(generation.get("entityId", "collectible-f01-minion-02") == "collectible-f01-minion-02", "Source entity mismatch")
        require(generation.get("actionId", action) == action, "Source action mismatch")
        require("actualModel" in generation and generation["actualModel"] is None, "Actual model must remain undisclosed/null")
        require("actualQuality" in generation and generation["actualQuality"] is None, "Actual quality must remain undisclosed/null")
        require(generation.get("tool") == "image_gen.imagegen", "Source must identify the actual built-in image tool")
        require(generation.get("route") == "builtin", "Only the actual built-in route is permitted")
        require(generation.get("artAcceptance") == STATUS and generation.get("userReviewConfirmed") is False,
                "Source must remain a pending candidate without claimed user approval")
        require(generation.get("motionSource", "direct_ai_drawn_2d_keyframes") == "direct_ai_drawn_2d_keyframes", "Unexpected source route")
        planned_refs = specification.get("references", action_plan.get("references", []))
        require(planned_refs, "Per-frame reference plan is required")
        actual_refs = generation["references"]
        require(normalized_paths([r["path"] for r in actual_refs]) == normalized_paths([r["path"] for r in planned_refs]), f"Reference order differs from frame plan: {path}")
        expected_paths = [NATIVE_MASTER, ACCEPTED_GUARD]
        require(normalized_paths([r['path'] for r in actual_refs]) == normalized_paths(expected_paths),
                f'Frame{index} must retain the actual accepted native-master/accepted-attack06 reference chain')
        identity_paths = {within(master), within(NATIVE_MASTER)}
        require(any(within(r["path"]) in identity_paths for r in actual_refs),
                "The approved padded or native qingzhu-exit master must be a real identity input")
        for input_index, (record, expected) in enumerate(zip(actual_refs, planned_refs), 1):
            require(within(record["path"]).is_file() and sha(record["path"]) == record["sha256"], f"Reference bytes changed: {record['path']}")
            require(sha(expected["path"]) == record["sha256"], "Planned reference and actual reference bytes differ")
            if "sha256" in expected:
                require(expected["sha256"] == record["sha256"], "Planned reference SHA differs from the actual recorded SHA")
            require(Path(record["absolutePath"]).is_absolute(), "Reference must record an absolute path")
            require(Path(record["absolutePath"]).resolve() == within(record["path"]), "Recorded absolute reference differs from attached project path")
            require(record.get("actuallyViewedBeforeCall") is True and record.get("actuallyAttached") is True, "Reference open/attach evidence is required")
            purpose = record.get("role") or record.get("purpose")
            require(isinstance(purpose, str) and purpose.strip(), "Each input needs its actual purpose")
            expected_purpose = expected.get("role") or expected.get("purpose")
            require(isinstance(expected_purpose, str) and expected_purpose.strip(), "Planned input purpose is required")
            require(purpose == expected_purpose, "Reference purpose differs from the per-frame plan")
            require(record.get("inputImageIndex") == input_index, "Input image index mismatch")
        require(within(generation["prompt"]) == within(specification["prompt"]), "Prompt path differs from frame plan")
        require(sha(generation["prompt"]) == generation["promptSha256"], "Prompt bytes changed")
        submitted = generation.get("submittedParameters", {})
        require(isinstance(submitted.get("prompt"), str), "Actual submitted prompt is required")
        require(submitted["prompt"].strip() == within(generation["prompt"]).read_text(encoding="utf-8-sig").strip(), "Submitted prompt differs from the saved actual prompt")
        require(isinstance(submitted.get("referenced_image_paths"), list), "Actual submitted reference parameters are required")
        require(normalized_paths(submitted["referenced_image_paths"]) == normalized_paths([r["path"] for r in actual_refs]), "Submitted image parameters differ from references")
        require(submitted.get("transparent_background") is True, "Real transparency must have been requested")
        with Image.open(path) as opened:
            opened.load()
            require(opened.size == NATIVE and opened.mode == "RGBA" and opened.format == "PNG", f"Source must be native1254 RGBA PNG: {path}")
            image = opened.copy()
            source_pixel_sha = hashlib.sha256(image.tobytes()).hexdigest()
            if "sourcePixelSha256" in generation:
                require(generation["sourcePixelSha256"] == source_pixel_sha, "Native source decoded pixels differ from generation record")
            if not opened.info.get("icc_profile") and "srgb" not in opened.info:
                warnings.append({"id": "source_color_profile_unverified", "frame": index, "file": rel(path),
                                 "detail": "Source has no recorded ICC or sRGB chunk; color encoding remains unverified."})
        alpha = image.getchannel("A")
        hist = alpha.histogram()
        require(hist[0] > 0 and hist[255] > 0, "Source must include real transparency and opaque character pixels")
        visible = alpha.point(lambda value: 255 if value > 8 else 0).getbbox()
        require(visible is not None, "Source contains no visible character")
        margins = [visible[0], visible[1], NATIVE[0] - visible[2], NATIVE[1] - visible[3]]
        require(min(margins) >= 4, f"Visible source clearance below4px requires redraw, not padding: frame{index}, margins={margins}")
        if min(margins) < 24:
            warnings.append({"id": "source_requested24px_clearance_not_met", "frame": index, "visibleMarginsLTRBPixels": margins, "detail": "Actual native silhouette is complete but has less than the requested24px margin; retained without per-frame shrinking, crop or recentering."})
        raw = alpha.getbbox()
        if min(raw[0], raw[1], NATIVE[0] - raw[2], NATIVE[1] - raw[3]) == 0:
            warnings.append({"id": "faint_native_edge_alpha", "frame": index, "file": rel(path),
                             "detail": "Raw alpha touches a native edge; source remains unchanged and delivered alpha<=8 is cleared."})
        # Uniform finishing only; the complete source canvas stays at native scale.
        # Bboxes are diagnostics only and never used for fitting or registration.
        image.putalpha(alpha.point(lambda value: 0 if value <= 8 else value))
        cleaned_pixel_sha = hashlib.sha256(image.tobytes()).hexdigest()
        padded = Image.new("RGBA", CANVAS)
        padded.paste(image, OFFSET)
        require(padded.crop((45, 45, 1299, 1299)).tobytes() == image.tobytes(),
                "Uniform transparent padding altered cleaned source pixels")
        frames.append(padded)
        source = {"path": rel(path), "sha256": sha(path), "generationRecord": rel(generation_path),
                  "generationRecordSha256": sha(generation_path), "phase": phase,
                  "sourcePixelSha256": source_pixel_sha,
                  "cleanedSourcePixelSha256": cleaned_pixel_sha,
                  "sourcePixelsPreservedExceptDeclaredAlphaLE8Cleanup": True,
                  "visibleAlphaAbove8BBox": list(visible), "visibleMarginsLTRBPixels": margins,
                  "alphaCleanupChangedPixelCount": sum(hist[1:9]), "nativeCanvas": list(NATIVE),
                  "actualModel": None, "actualQuality": None}
        sources.append(source)
        ref_entries.append({"frame": index, "phase": phase, "source": source,
                            "prompt": generation["prompt"], "promptSha256": generation["promptSha256"],
                            "references": actual_refs})
    require(len({s["sha256"] for s in sources}) == 6, "Source PNGs must be distinct")
    require(len({hashlib.sha256(f.tobytes()).hexdigest() for f in frames}) == 6, "Decoded delivered poses must be distinct")
    return sources, frames, warnings, ref_entries


def html_page(output, action, durations, events, refs):
    page = output / "previews/index.html"
    title = f"青竹剑客 · {ACTION_LABELS[action]}候选"
    total = sum(durations)

    def link(value, label):
        target = within(value)
        require(target.is_file(), f"Missing HTML link target: {target}")
        url = quote(os.path.relpath(target, page.parent).replace("\\", "/"), safe="/:")
        return f'<a href="{url}" target="_blank">{html.escape(label)}</a>'

    ref_html = []
    for frame in refs:
        inputs = "".join(f"<li><code>{html.escape(r['absolutePath'])}</code><br>用途：{html.escape(r.get('role') or r.get('purpose'))}<br>SHA256：<code>{r['sha256']}</code></li>" for r in frame["references"])
        source = frame["source"]
        ref_html.append(f"<details><summary>帧{frame['frame']} · {html.escape(frame['phase'])} · 实际参考图</summary><p>{link(source['path'], '原生源图')} · {link(source['generationRecord'], '生成记录')} · {link(frame['prompt'], '实际提示词')}</p><ol>{inputs}</ol></details>")
    images = "".join(f'<div class="cell"><img width="512" src="{action}-{theme}-512.gif" alt="{theme}原速GIF"></div>' for theme in ["light", "dark"])
    small = "".join(f'<img width="128" height="128" src="{action}-{theme}-128.gif" alt="{theme}128原速GIF">' for theme in ["light", "dark"])
    data = {"durations": durations, "events": events, "total": total,
            "paths": [f"../frames/frame-{i:02d}.png" for i in range(6)]}
    doc = '''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>TITLE</title><style>body{margin:24px;background:#eee6d4;color:#123c36;font:17px/1.6 system-ui,"Microsoft YaHei",sans-serif}.row{display:flex;gap:16px;flex-wrap:wrap}.cell img{width:min(512px,44vw);max-width:100%}.small img{width:128px;height:128px}#single{width:min(512px,90vw);background:#123c36}button{font:inherit;padding:8px;margin:8px}#contact{max-width:100%}code{font-size:12px;overflow-wrap:anywhere}li{margin:10px 0}summary{cursor:pointer}details{margin-top:12px}</style><h1>TITLE · 待用户审核</h1><p>六张独立重绘关键姿势；逐帧时长 DURATIONS ms，共 TOTAL ms，单次动作。每帧1254方原生RGBA，以同一(45,45)透明补边至1344方；没有逐帧裁切、配准平移或缩放。GIF以实际毫秒时序重复，单次播放器在最后一帧停止。技术核对不代表用户视觉通过，Unity未验证。</p><p>候选事件：EVENTS（设计时序标记；尚未验证游戏业务触发）。</p><div class="row">IMAGES</div><p>128像素实际显示大小：</p><div class="small">SMALL</div><p><button id="play">播放单次 TOTAL ms</button><button id="stop">暂停并回第一帧</button><span id="readout"></span><br>事件：<span id="events">尚未播放</span></p><img id="single" src="../frames/frame-00.png" alt="单次动作播放器"><p>请检查脸部和服饰、双手握剑次序与单剑、动作阶段、脚点和体积、透明边及实速节奏。退场为独立完整候选动作。</p><img id="contact" src="contact-light-dark.png" alt="六帧明暗联系表"><h2>逐帧实际参考图</h2>REFS<script>const clip=DATA;clip.paths.forEach(p=>{const i=new Image();i.src=p});let token=0;document.querySelector('#play').onclick=()=>{const id=++token,start=performance.now();function tick(now){if(id!==token)return;const elapsed=now-start;let sum=0,index=5;for(let i=0;i<clip.durations.length;i++){sum+=clip.durations[i];if(elapsed<sum){index=i;break}}document.querySelector('#single').src=clip.paths[index];document.querySelector('#readout').textContent='帧'+(index+1)+' · '+Math.min(clip.total,Math.round(elapsed))+'ms';document.querySelector('#events').textContent=clip.events.filter(e=>elapsed>=e.atMs).map(e=>e.name+'@'+e.atMs+'ms').join(' / ')||'无';if(elapsed<clip.total)requestAnimationFrame(tick)}requestAnimationFrame(tick)};document.querySelector('#stop').onclick=()=>{token++;document.querySelector('#single').src=clip.paths[0];document.querySelector('#readout').textContent='已暂停';document.querySelector('#events').textContent='尚未播放'};</script></html>'''
    for key, value in {"TITLE": html.escape(title), "DURATIONS": html.escape(str(durations)),
                       "TOTAL": str(total), "EVENTS": html.escape(json.dumps(events, ensure_ascii=False)),
                       "IMAGES": images, "SMALL": small, "REFS": "".join(ref_html),
                       "DATA": json.dumps(data, ensure_ascii=False).replace("</", "<\\/")}.items():
        doc = doc.replace(key, value)
    page.write_text(doc, encoding="utf-8")
    targets = re.findall(r'(?:href|src)="([^"]+)"', doc)
    require(all((page.parent / unquote(value)).is_file() for value in targets), "Review page has a missing link")
    return len(targets)


def package(action, registration_value):
    require(action in ALLOWED_ACTIONS, "Only the qingzhu-exit exit may be packaged")
    plan = read(PLAN)
    require(plan["entityId"] == "collectible-f01-minion-02", "Plan is not for qingzhu-exit")
    master = rel(plan["master"])
    require(master == "delivery/characters/collectible-f01-minion-02/master.png", "Use the approved qingzhu-exit master")
    specification = plan["actions"][action]
    durations = specification["durationsMs"]
    require(durations == [80, 80, 80, 80, 80, 160], "Exit timings must retain80/80/80/80/80/160ms")
    require(len(durations) == 6 and all(type(value) is int and value > 0 and value % 10 == 0 for value in durations), "Six positive integer centisecond-compatible durations are required")
    total = sum(durations)
    events = specification["events"]
    require(events == [{"name": "custom:leave", "atMs": 400}], "Ordinary exit must retain custom:leave@400ms")
    require(isinstance(events, list) and events, "Use the nonempty action-specific event contract from the plan")
    for event in events:
        require(isinstance(event.get("name"), str) and event["name"], "Event needs a name")
        require(type(event.get("atMs")) is int and 0 <= event["atMs"] <= total, "Event time is outside the clip")
    registration_path = within(registration_value)
    registration = read(registration_path)
    require(registration["entityId"] == "collectible-f01-minion-02" and registration["actionId"] == action, "Registration belongs to another action")
    require(registration["masterSha256"] == sha(master), "Manual root observation uses a stale master")
    require(registration["sourceToOutputOffset"] == list(OFFSET) and registration["sourceScale"] == 1, "All frames must use identical scale1 and padding45")
    anchor = registration["anchorTopLeft"]
    require(len(anchor) == 2 and all(type(x) in [int, float] for x in anchor) and 0 <= anchor[0] < CANVAS[0] and 0 <= anchor[1] < CANVAS[1], "Invalid observed output root")
    require(registration.get("observations"), "Manual root/feet observations must be recorded before packaging")
    output = within(f"delivery/animations/collectible-f01-minion-02/front3q/{action}")
    qa_path = within("qa/continuation-20261127/qingzhu-exit-candidate.json")
    require(not output.exists(), "Refuse to overwrite an existing action package")
    require(not qa_path.exists(), "Refuse to overwrite an existing candidate QA record")
    existing = read(REVIEW_ITEMS) if within(REVIEW_ITEMS).is_file() else {"actions": []}
    require(isinstance(existing.get("actions"), list), "Existing independent review list has unexpected schema")
    actions = {item["id"]: item for item in existing["actions"]}
    require(f"anim-collectible-f01-minion-02-portrait-{action}" not in actions, "Refuse to replace an already prepared review item")
    sources, frames, warnings, refs = source_preflight(action, specification, master)
    warnings += registration.get("warnings", [])
    pivot = [anchor[0] / CANVAS[0], 1 - anchor[1] / CANVAS[1]]
    (output / "frames").mkdir(parents=True)
    atlas = Image.new("RGBA", ATLAS)
    entries = []
    for index, (frame, source, duration) in enumerate(zip(frames, sources, durations)):
        path = output / f"frames/frame-{index:02d}.png"
        frame.save(path)
        with Image.open(path) as check_frame:
            check_frame.load()
            require(check_frame.mode == "RGBA" and check_frame.size == CANVAS,
                    "Reopened delivery PNG has an unexpected mode or canvas")
            require(check_frame.tobytes() == frame.tobytes(), "Delivery PNG re-encoding changed frame pixels")
            require(hashlib.sha256(check_frame.crop((45, 45, 1299, 1299)).tobytes()).hexdigest() == source["cleanedSourcePixelSha256"],
                    "Delivery PNG center differs from only-alphaLE8-cleaned native source")
        x, y = 8 + index % 3 * 1360, 8 + index // 3 * 1360
        atlas.paste(frame, (x, y))
        entry = {"frameIndex": index, "file": f"frames/frame-{index:02d}.png", "sha256": sha(path),
                 "phase": source["phase"], "durationMs": duration, "startMs": sum(durations[:index]),
                 "atlasRectTopLeft": [x, y, *CANVAS], "atlasRectBottomLeft": [x, ATLAS[1] - y - CANVAS[1], *CANVAS],
                 "source": source, "registration": {"sourceOffset": list(OFFSET), "sourceScale": 1,
                     "perFrameTranslation": [0, 0], "anchorTopLeft": anchor, "pivotNormalizedBottomLeft": pivot}}
        entries.append(entry)
        write(str(path) + ".processing.json", {"file": rel(path), "sha256": entry["sha256"],
              "operation": "alpha_le8_cleanup_then_uniform45px_padding_no_scaling_no_perframe_registration",
              "derivedFrom": [source], "alphaCleanupChangedPixelCount": source["alphaCleanupChangedPixelCount"],
              "sourceOffset": list(OFFSET), "sourceScale": 1, "upscaled": False, "canvas": list(CANVAS),
              "actualModel": None, "actualQuality": None, "artAcceptance": STATUS, "userReviewConfirmed": False})
    atlas_path = output / "atlas.png"
    atlas.save(atlas_path)
    with Image.open(atlas_path) as check:
        for frame, entry in zip(frames, entries):
            x, y, w, h = entry["atlasRectTopLeft"]
            require(check.crop((x, y, x + w, y + h)).tobytes() == frame.tobytes(), "Atlas failed exact frame reconstruction")
    write(output / "atlas.json", {"file": "atlas.png", "sha256": sha(atlas_path), "canvas": list(ATLAS),
          "coordinateOrigin": "top-left", "units": "pixels", "rotation": False, "trim": False,
          "outerPaddingPixels": 8, "innerGapPixels": 16, "extrusionPixels": 0,
          "frames": [{"frameIndex": f["frameIndex"], "rect": f["atlasRectTopLeft"],
                      "unityRectBottomLeft": f["atlasRectBottomLeft"], "pivotNormalizedBottomLeft": pivot} for f in entries]})
    derived_frames = [{"path": rel(output / f["file"]), "sha256": f["sha256"]} for f in entries]
    write(str(atlas_path) + ".processing.json", {"file": rel(atlas_path), "sha256": sha(atlas_path),
          "operation": "3x2_fixed_canvas_rgba_atlas_no_trim_no_rotation_no_scaling", "derivedFrom": derived_frames,
          "actualModel": None, "actualQuality": None, "artAcceptance": STATUS, "userReviewConfirmed": False})
    previews = output / "previews"
    previews.mkdir()
    gifs = []
    contact = Image.new("RGB", (1536, 2200))
    for theme, color, top in [("light", "#eee6d4", 0), ("dark", "#123c36", 1100)]:
        contact.paste(color, (0, top, 1536, top + 1100))
        for size in [512, 128]:
            visible = [composite(frame, color, size) for frame in frames]
            path = previews / f"{action}-{theme}-{size}.gif"
            visible[0].save(path, save_all=True, append_images=visible[1:], duration=durations, loop=0, disposal=2, optimize=False)
            observed = []
            with Image.open(path) as check:
                require(check.n_frames == 6 and check.size == (size, size), "GIF frame count or canvas differs")
                for index in range(6):
                    check.seek(index)
                    observed.append(check.info["duration"])
            require(observed == durations, "Encoded GIF duration differs from frame contract")
            record = {"file": rel(path), "sha256": sha(path), "canvas": [size, size], "frames": 6,
                      "durationsMs": observed, "totalDurationMs": sum(observed), "previewRepeats": True, "clipLoop": False}
            gifs.append(record)
            write(str(path) + ".processing.json", {**record,
                  "operation": "actual_duration_gif_light_dark_composite_and_lanczos_downsample_preview_only",
                  "derivedFrom": derived_frames, "actualModel": None, "actualQuality": None,
                  "artAcceptance": STATUS, "userReviewConfirmed": False})
            if size == 512:
                for index, image in enumerate(visible):
                    x, y = 512 * (index % 3), top + 550 * (index // 3)
                    contact.paste(image, (x, y))
                    ImageDraw.Draw(contact).text((x + 8, y + 518), f"{index + 1} {sources[index]['phase']} {durations[index]}ms",
                                                fill="#eee6d4" if theme == "dark" else "#123c36")
    ImageDraw.Draw(contact).text((8, 2180), "Candidate pending user review / Unity not verified", fill="#eee6d4")
    contact_path = previews / "contact-light-dark.png"
    contact.save(contact_path)
    write(str(contact_path) + ".processing.json", {"file": rel(contact_path), "sha256": sha(contact_path),
          "operation": "sixpose_light_dark_contact_composite_downsample_labels_preview_only", "derivedFrom": derived_frames,
          "actualModel": None, "actualQuality": None, "artAcceptance": STATUS, "userReviewConfirmed": False})
    manifest_path = output / "animation.json"
    manifest = {"entityId": "collectible-f01-minion-02", "entityName": "青竹剑客", "actionId": action,
                "contractActionId": f"anim-collectible-f01-minion-02-portrait-{action}", "view": "front3q",
                "presentation": "full_body_direct_2d_keyframe_candidate", "motionSource": "direct_ai_drawn_2d_keyframes",
                "sourceNativeCanvas": list(NATIVE), "exportCanvasSize": list(CANVAS), "anchorTopLeft": anchor,
                "pivotNormalizedBottomLeft": pivot, "registrationObservation": rel(registration_path),
                "frameCount": 6, "durationsMs": durations, "totalDurationMs": total, "loop": False,
                "timingMode": "variable_integer_frame_durations", "events": events,
                "eventNote": "Action-specific planned event markers are retained; gameplay triggers and Unity integration remain unverified.",
                "frames": entries, "atlas": "atlas.png", "sliceMap": "atlas.json",
                "approvedMaster": {"file": master, "sha256": sha(master)}, "generationPlan": PLAN,
                "generationPlanSha256": sha(PLAN), "actualModel": None, "actualQuality": None,
                "status": STATUS,
                "referenceList": "records/continuation-20261127/qingzhu-exit-reference-list.json",
                "referenceListMarkdown": "records/continuation-20261127/qingzhu-exit-reference-list.md",
                "artAcceptance": STATUS, "userReviewConfirmed": False, "unityValidation": "not_started",
                "warnings": warnings, "qaRecord": rel(qa_path)}
    write(manifest_path, manifest)
    html_link_count = html_page(output, action, durations, events, refs)
    preview_paths = [g["file"] for g in gifs] + [rel(contact_path), rel(previews / "index.html")]
    report = {"id": manifest["contractActionId"], "entityId": "collectible-f01-minion-02", "entityName": "青竹剑客", "actionId": action,
              "recordedAt": stamp(), "animation": rel(manifest_path), "animationSha256": sha(manifest_path),
              "artAcceptance": STATUS, "status": STATUS, "userReviewConfirmed": False, "internalChecksOnly": True,
              "sourceCount": 6, "frameCount": 6, "durationsMs": durations, "totalDurationMs": total, "events": events,
              "contactSheet": rel(contact_path), "contactSheetSHA256": sha(contact_path), "playbackPreview": rel(previews / f"{action}-light-512.gif"),
              "previews": preview_paths, "gifTechnicalChecks": gifs, "registrationObservation": rel(registration_path),
              "perFrameActualInputs": refs, "technicalChecks": {"sixRealGenerationRecords": True,
                  "sixDistinctSourceHashes": True, "sixDistinctDecodedFramePixels": True, "perFrameReferencesAndPromptsHashVerified": True,
                  "allFrames1254SourceAnd1344Output": True, "scaleOneUniformPadding45": True, "noPerFrameTranslation": True,
                  "noPerFrameBBoxFit": True, "atlasSlicesByteIdentical": True, "allFourGifsHaveExactDurations": True,
                  "sourceDecodedPixelSHA256Verified": True, "sourcePixelsExceptDeclaredAlphaLE8Preserved": True,
                  "reopenedDeliveryPngPixelsVerified": True, "approvedNativeOrPaddedIdentityInputActuallyAttached": True,
                  "nativeMasterInputForEveryFrameVerified": True, "acceptedAttack06InputForEveryFrameVerified": True,
                  "nativeVisibleSilhouetteMinimum4pxMargin": True, "reviewHTMLLinksExist": True},
              "verifiedHTMLLinkCount": html_link_count, "warnings": warnings,
              "visualReview": "Technical packaging only. Identity, actual pose redrawing, sword grip order and ownership, feet/scale, alpha and real-speed playback still require the user's visual review. No GUI or browser automation performed.",
              "actualModel": None, "actualQuality": None, "remaining": ["Whole-action human visual approval", "Unity import and runtime behavior"],
              "sharedInventoryModified": False, "actionContractModified": False, "unityValidation": "not_started", "allGameArtComplete": False}
    write(qa_path, report)
    entry = {"id": manifest["contractActionId"], "entityId": "collectible-f01-minion-02", "actionId": action,
             "manifest": rel(manifest_path), "animation": rel(manifest_path), "animationSha256": sha(manifest_path),
             "file": rel(atlas_path), "sha256": sha(atlas_path), "qaRecord": rel(qa_path),
             "previews": preview_paths, "playbackPreview": report["playbackPreview"], "contactSheet": rel(contact_path), "contactSheetSHA256": sha(contact_path),
             "status": STATUS, "artAcceptance": STATUS, "userReviewConfirmed": False,
             "frameCount": 6, "durationsMs": durations, "totalDurationMs": total, "events": events,
             "exportCanvasSize": list(CANVAS), "loop": False, "unityValidation": "not_started"}
    entry.update(referenceList=manifest["referenceList"], referenceListMarkdown=manifest["referenceListMarkdown"])
    actions[entry["id"]] = entry
    existing.update(recordedAt=stamp(), entityId="collectible-f01-minion-02", artAcceptance=STATUS,
                    scope="Only qingzhu-exit exit candidate; independent list, no shared acceptance mutation",
                    actions=sorted(actions.values(), key=lambda item: ALLOWED_ACTIONS.index(item["actionId"])),
                    newImagesGeneratedByPackager=0, sharedInventoryModified=False, actionContractModified=False)
    write(REVIEW_ITEMS, existing)
    return {"animation": rel(manifest_path), "qaRecord": rel(qa_path), "reviewItems": REVIEW_ITEMS,
            "action": action, "frames": 6, "durationMs": total, "status": STATUS, "warnings": warnings}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--action", required=True, choices=ALLOWED_ACTIONS)
    parser.add_argument("--registration", required=True, help="Repository-local JSON with the observed root and uniform transform")
    args = parser.parse_args()
    print(json.dumps(package(args.action, args.registration), ensure_ascii=False, indent=2))
