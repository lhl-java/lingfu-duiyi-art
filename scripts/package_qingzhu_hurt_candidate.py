"""Package four real collectible-f01-minion-02 hurt poses without accepting or changing indexes.

Uses only existing project images and a separately recorded manual root observation.
No generation service, GUI, shared inventory or action-contract mutation occurs.
"""

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "animations/collectible-f01-minion-02/front3q/hurt/source"
OUTPUT = ROOT / "delivery/animations/collectible-f01-minion-02/front3q/hurt"
QA = ROOT / "qa/continuation-20261127/collectible-f01-minion-02-hurt-candidate.json"
CANVAS = (1344, 1344)
NATIVE = (1254, 1254)
DURATIONS = [70, 90, 100, 140]
PHASES = ["contact", "recoil", "brace", "regain_guard"]
STATUS = "candidate_pending_user_review"
MASTER = "delivery/characters/collectible-f01-minion-02/master.png"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rel(path):
    return path.resolve().relative_to(ROOT).as_posix()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def composite(image, color, size):
    background = Image.new("RGBA", CANVAS, color)
    background.alpha_composite(image)
    return background.convert("RGB").resize((size, size), Image.Resampling.LANCZOS)


def package(registration_value, selected_value):
    registration_path = (ROOT / registration_value).resolve()
    registration_path.relative_to(ROOT)
    registration = read(registration_path)
    selected_path = (ROOT / selected_value).resolve()
    selected_path.relative_to(ROOT)
    selected = read(selected_path)
    assert selected["entityId"] == "collectible-f01-minion-02" and selected["actionId"] == "hurt"
    assert len(selected["frames"]) == 4
    assert registration["entityId"] == "collectible-f01-minion-02" and registration["actionId"] == "hurt"
    assert registration["masterSha256"] == sha(ROOT / MASTER)
    assert registration["sourceToOutputOffset"] == [45, 45]
    assert registration["sourceScale"] == 1
    anchor = registration["anchorTopLeft"]
    assert len(anchor) == 2 and 0 <= anchor[0] < 1344 and 0 <= anchor[1] < 1344
    assert not OUTPUT.exists(), "Refuse to overwrite any existing action package"
    assert not QA.exists(), "Refuse to overwrite the review record"
    sources = []
    warnings = []
    frames = []
    for index, phase in enumerate(PHASES, 1):
        selection = selected["frames"][index-1]
        assert selection["frame"] == index and selection["phase"] == phase
        path = (ROOT / selection["path"]).resolve()
        assert path.parent == SOURCE.resolve() and sha(path) == selection["sha256"]
        generation_path = Path(str(path) + ".generation.json")
        generation = read(generation_path)
        assert generation["sha256"] == sha(path)
        assert generation["frame"] == index and generation["phase"] == phase
        assert generation["acceptance"] == STATUS
        expected_refs = (["art/characters/collectible-f01-minion-02-master-v1.png"] if index == 1 else ["art/characters/collectible-f01-minion-02-master-v1.png", "animations/collectible-f01-minion-02/front3q/hurt/source/frame-01-v1.png"])
        assert [item["path"] for item in generation["references"]] == expected_refs
        for item in generation["references"]:
            assert sha(ROOT / item["path"]) == item["sha256"]
            assert Path(item["absolutePath"]).is_absolute()
            assert item["actuallyViewedBeforeCall"] and item["actuallyAttached"]
        assert sha(ROOT / generation["prompt"]) == generation["promptSha256"]
        assert generation["actualModel"] is None and generation["actualQuality"] is None
        with Image.open(path) as opened:
            opened.load()
            assert opened.size == NATIVE and opened.mode == "RGBA" and opened.format == "PNG"
            image = opened.copy()
            raw_pixel_sha = hashlib.sha256(image.tobytes()).hexdigest()
            if not opened.info.get("icc_profile") and "srgb" not in opened.info:
                warnings.append({"id": "source_color_profile_unverified", "frame": index,
                    "file": rel(path), "detail": "Source has neither an sRGB chunk nor an ICC profile; sRGB encoding is unverified."})
        alpha = image.getchannel("A")
        histogram = alpha.histogram()
        assert histogram[0] > 0 and histogram[255] > 0
        raw_bbox = alpha.getbbox()
        visible_bbox = alpha.point(lambda value: 255 if value > 8 else 0).getbbox()
        assert visible_bbox
        margins = [visible_bbox[0], visible_bbox[1], NATIVE[0]-visible_bbox[2], NATIVE[1]-visible_bbox[3]]
        assert min(margins) >= 4, "Visible source clipping needs revision, not padding"
        if min(raw_bbox[0], raw_bbox[1], NATIVE[0]-raw_bbox[2], NATIVE[1]-raw_bbox[3]) == 0:
            warnings.append({"id": "faint_alpha_at_native_edge", "frame": index, "file": rel(path),
                "detail": "Nonzero source alpha touches an edge; visible alpha above8 remains inside. Raw sources retained; only alpha<=8 is cleared in delivery frames."})
        # Explicit finishing only: remove very faint native residue; no recoloring,
        # deformation, per-frame bbox fitting, scale correction or motion synthesis.
        image.putalpha(alpha.point(lambda value: 0 if value <= 8 else value))
        output = Image.new("RGBA", CANVAS)
        output.paste(image, (45, 45))
        assert output.crop((45,45,1299,1299)).tobytes() == image.tobytes()
        frames.append(output)
        sources.append({"path": rel(path), "sha256": sha(path), "generationRecord": rel(generation_path),
            "generationRecordSha256": sha(generation_path), "phase": phase,
            "sourcePixelSha256": raw_pixel_sha,
            "cleanedSourcePixelSha256": hashlib.sha256(image.tobytes()).hexdigest(),
            "sourcePixelsPreservedExceptDeclaredAlphaLE8Cleanup": True,
            "visibleAlphaAbove8BBox": list(visible_bbox), "visibleMarginsLTRBPixels": margins,
            "alphaCleanupChangedPixelCount": sum(histogram[1:9])})
    assert len({source["sha256"] for source in sources}) == 4
    assert len({hashlib.sha256(frame.tobytes()).hexdigest() for frame in frames}) == 4
    (OUTPUT / "frames").mkdir(parents=True)
    atlas = Image.new("RGBA", (2720, 2720))
    entries = []
    pivot = [anchor[0]/1344, 1-anchor[1]/1344]
    for index, (frame, source, duration) in enumerate(zip(frames, sources, DURATIONS)):
        destination = OUTPUT / f"frames/frame-{index:02d}.png"
        frame.save(destination)
        with Image.open(destination) as check_frame:
            check_frame.load()
            assert check_frame.tobytes() == frame.tobytes()
            assert hashlib.sha256(check_frame.crop((45,45,1299,1299)).tobytes()).hexdigest() == source["cleanedSourcePixelSha256"]
        x, y = 8 + index % 2 * 1360, 8 + index // 2 * 1360
        atlas.paste(frame, (x, y))
        entry = {"frameIndex": index, "file": f"frames/frame-{index:02d}.png",
            "sha256": sha(destination), "phase": PHASES[index], "durationMs": duration,
            "startMs": sum(DURATIONS[:index]), "atlasRectTopLeft": [x, y, 1344, 1344],
            "atlasRectBottomLeft": [x, 2720-y-1344, 1344, 1344], "source": source,
            "registration": {"sourceOffset": [45, 45], "sourceScale": 1,
                "perFrameTranslation": [0, 0], "anchorTopLeft": anchor, "pivotNormalizedBottomLeft": pivot}}
        entries.append(entry)
        write(Path(str(destination) + ".processing.json"), {"file": rel(destination), "sha256": entry["sha256"],
            "operation": "alpha_le8_cleanup_then_uniform45px_padding_no_scaling_no_perframe_registration",
            "derivedFrom": [source], "alphaCleanupChangedPixelCount": source["alphaCleanupChangedPixelCount"],
            "sourceOffset": [45, 45], "sourceScale": 1, "upscaled": False, "canvas": list(CANVAS),
            "artAcceptance": STATUS, "userReviewConfirmed": False})
    atlas_path = OUTPUT / "atlas.png"
    atlas.save(atlas_path)
    with Image.open(atlas_path) as reopened:
        for frame, entry in zip(frames, entries):
            x, y, w, h = entry["atlasRectTopLeft"]
            assert reopened.crop((x, y, x+w, y+h)).tobytes() == frame.tobytes()
    write(OUTPUT / "atlas.json", {"file": "atlas.png", "sha256": sha(atlas_path), "canvas": [2720,2720],
        "coordinateOrigin": "top-left", "units": "pixels", "rotation": False, "trim": False,
        "outerPaddingPixels": 8, "innerGapPixels": 16, "extrusionPixels": 0,
        "frames": [{"frameIndex": f["frameIndex"], "rect": f["atlasRectTopLeft"],
            "unityRectBottomLeft": f["atlasRectBottomLeft"], "pivotNormalizedBottomLeft": pivot} for f in entries]})
    write(Path(str(atlas_path)+".processing.json"), {"file": rel(atlas_path), "sha256": sha(atlas_path),
        "operation": "2x2_fixed_canvas_rgba_atlas_no_trim_no_rotation_no_scaling",
        "derivedFrom": [{"path": rel(OUTPUT/f["file"]), "sha256": f["sha256"]} for f in entries],
        "artAcceptance": STATUS, "userReviewConfirmed": False})
    previews = OUTPUT / "previews"
    previews.mkdir()
    gif_records = []
    contact = Image.new("RGB", (2048, 1100))
    for theme, color, top in [("light", "#eee6d4", 0), ("dark", "#123c36", 550)]:
        contact.paste(color, (0, top, 2048, top+550))
        for size in (512, 128):
            visible = [composite(frame, color, size) for frame in frames]
            path = previews / f"hurt-{theme}-{size}.gif"
            visible[0].save(path, save_all=True, append_images=visible[1:], duration=DURATIONS,
                loop=0, disposal=2, optimize=False)
            actual_durations = []
            with Image.open(path) as check:
                assert check.n_frames == 4
                for index in range(4):
                    check.seek(index)
                    actual_durations.append(check.info["duration"])
            assert actual_durations == DURATIONS
            record = {"file": rel(path), "sha256": sha(path), "canvas": [size,size], "frames": 4,
                "durationsMs": actual_durations, "totalDurationMs": sum(actual_durations),
                "previewRepeats": True, "clipLoop": False}
            gif_records.append(record)
            write(Path(str(path)+".processing.json"), {**record,
                "operation": "actual_duration_gif_light_dark_composite_and_lanczos_downsample_preview_only",
                "derivedFrom": [{"path": rel(OUTPUT/f["file"]), "sha256": f["sha256"]} for f in entries],
                "artAcceptance": STATUS, "userReviewConfirmed": False})
            if size == 512:
                for index, image in enumerate(visible):
                    contact.paste(image, (512*index, top))
                    ImageDraw.Draw(contact).text((512*index+8, top+518),
                        f"{index+1} {PHASES[index]} {DURATIONS[index]}ms / pending user review",
                        fill="#eee6d4" if theme=="dark" else "#123c36")
    contact_path = previews / "contact-light-dark.png"
    contact.save(contact_path)
    write(Path(str(contact_path)+".processing.json"), {"file": rel(contact_path), "sha256": sha(contact_path),
        "operation": "4pose_light_dark_contact_sheet_composite_downsample_labels_preview_only",
        "derivedFrom": [{"path": rel(OUTPUT/f["file"]), "sha256": f["sha256"]} for f in entries],
        "artAcceptance": STATUS, "userReviewConfirmed": False})
    warnings += registration.get("warnings", [])
    manifest = {"entityId": "collectible-f01-minion-02", "entityName": "青竹剑客", "actionId": "hurt",
        "contractActionId": "anim-collectible-f01-minion-02-portrait-hurt", "view": "front3q",
        "presentation": "full_body_direct_2d_keyframe_candidate", "motionSource": "direct_ai_drawn_2d_keyframes",
        "sourceNativeCanvas": list(NATIVE), "exportCanvasSize": list(CANVAS),
        "anchorTopLeft": anchor, "pivotNormalizedBottomLeft": pivot,
        "registrationObservation": rel(registration_path), "frameCount": 4, "durationsMs": DURATIONS,
        "selectedSources": rel(selected_path), "selectedSourcesSha256": sha(selected_path),
        "totalDurationMs": 400, "loop": False, "timingMode": "variable_integer_frame_durations",
        "events": [{"name": "hurt_start", "atMs": 0}, {"name": "custom:recoil", "atMs": 160}],
        "eventNote": "The contract recoil marker at160ms is retained at the recoil-to-brace boundary; actual recoil pose displays70-160ms. Timing awaits user review.",
        "frames": entries, "atlas": "atlas.png", "sliceMap": "atlas.json",
        "approvedMaster": {"file": MASTER, "sha256": sha(ROOT/MASTER)},
        "artAcceptance": STATUS, "userReviewConfirmed": False, "unityValidation": "not_started",
        "warnings": warnings, "qaRecord": rel(QA)}
    write(OUTPUT / "animation.json", manifest)
    (previews / "index.html").write_text("""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<title>青竹剑客·受击候选</title><style>body{margin:24px;font:18px system-ui;background:#eee6d4;color:#123c36}img{max-width:100%}.row{display:flex;gap:12px;flex-wrap:wrap}.cell{padding:10px}.cell img{width:min(512px,42vw)}button{font:inherit;margin:8px;padding:8px}#single{width:512px;background:#123c36}</style>
<h1>青竹剑客 · 受击候选，待用户审核</h1><p>4张独立重绘姿势，70/90/100/140ms，总400ms，交付单次触发。GIF以原速重复展示。没有GUI代审、没有Unity验证。</p>
<div class="row"><div class="cell"><img src="hurt-light-512.gif" alt="浅底400ms原速GIF"></div><div class="cell"><img src="hurt-dark-512.gif" alt="深底400ms原速GIF"></div></div>
<p>128像素实际显示大小：</p><img src="hurt-light-128.gif" width="128" alt="浅底128"><img src="hurt-dark-128.gif" width="128" alt="深底128">
<p><button id="play">播放单次400ms</button><button id="stop">暂停并回第一帧</button><span id="readout"></span></p><img id="single" src="../frames/frame-00.png" alt="单次动作播放器">
<p>请检查双手剑柄持侧、姿势连贯、脚底/体积漂移、透明边与400ms节奏；内部自检不代表用户通过。</p>
<img src="contact-light-dark.png" alt="四帧明暗联系表"><script>
const durations=[70,90,100,140],paths=[0,1,2,3].map(i=>'../frames/frame-0'+i+'.png');paths.forEach(p=>{const i=new Image();i.src=p});let token=0;
document.querySelector('#play').onclick=()=>{const t=++token,start=performance.now();function tick(now){if(t!==token)return;const elapsed=now-start;let acc=0,index=3;for(let i=0;i<4;i++){acc+=durations[i];if(elapsed<acc){index=i;break}}document.querySelector('#single').src=paths[index];document.querySelector('#readout').textContent='帧'+(index+1)+' · '+Math.min(400,Math.round(elapsed))+'ms';if(elapsed<400)requestAnimationFrame(tick)}requestAnimationFrame(tick)};
document.querySelector('#stop').onclick=()=>{token++;document.querySelector('#single').src=paths[0];document.querySelector('#readout').textContent='已暂停'};
</script></html>""", encoding="utf-8")
    report = {"entityId": "collectible-f01-minion-02", "entityName": "青竹剑客", "actionId": "hurt",
        "id": "anim-collectible-f01-minion-02-portrait-hurt", "recordedAt": datetime.now(timezone.utc).isoformat(),
        "animation": rel(OUTPUT/"animation.json"), "animationSha256": sha(OUTPUT/"animation.json"),
        "artAcceptance": STATUS, "status": STATUS, "userReviewConfirmed": False,
        "internalChecksOnly": True, "sourceCount": 4, "frameCount": 4,
        "durationsMs": DURATIONS, "totalDurationMs": 400,
        "contactSheet": rel(contact_path), "playbackPreview": rel(previews/"hurt-light-512.gif"),
        "previews": [record["file"] for record in gif_records]+[rel(contact_path),rel(previews/"index.html")],
        "gifTechnicalChecks": gif_records, "registrationObservation": rel(registration_path),
        "technicalChecks": {"fourRealGenerationRecords": True, "fourDistinctSourceHashes": True,
            "fourDistinctFramePixels": True, "referencesAndPromptsHashVerified": True,
            "allFrames1254SourceAnd1344Output": True, "scaleOneUniformPadding": True,
            "atlasSlicesByteIdentical": True, "allFourGifsHaveExactDurations": True,
            "sourcePixelsPreservedExceptDeclaredAlphaLE8Cleanup": True,
            "nativeVisibleSilhouetteMinimum4pxMargin": True}, "warnings": warnings,
        "visualReview": "Internal static-file observations only; actual-speed playback and final art approval require user review. No GUI or browser automation was performed.",
        "remaining": ["User review of identity, pose progression, feet/scale drift, alpha and actual400ms playback", "Unity import and runtime behavior"],
        "sharedInventoryModified": False, "actionContractModified": False, "unityValidation": "not_started", "allGameArtComplete": False}
    write(QA, report)
    return {"animation": rel(OUTPUT/"animation.json"), "qaRecord": rel(QA), "frames": 4,
        "durationMs": 400, "status": STATUS, "warnings": warnings}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registration", required=True)
    parser.add_argument("--selected-sources", required=True)
    args = parser.parse_args()
    print(json.dumps(package(args.registration, args.selected_sources), ensure_ascii=False))
