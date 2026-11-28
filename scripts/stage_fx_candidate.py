"""Adopt host-generated FX sheets and package candidates; never accept or refresh shared tables."""
import argparse
import hashlib
import json
import shutil
from datetime import datetime, timezone
from html import escape
from pathlib import Path

from PIL import Image, ImageDraw
from review_batch_utils import ROOT, batch_date, read, rel, sha, stamp, within, write

TIMINGS = {"fx-001": [90, 110, 140, 160], "fx-002": [80, 100, 120, 180], "fx-003": [50, 70, 90, 130],
    "fx-004": [40, 60, 80, 100], "fx-005": [70, 90, 110, 150], "fx-007": [40, 60, 80, 120],
    "fx-009": [240, 240, 240, 240], "fx-010": [90, 110, 130, 170], "fx-011": [80, 100, 120, 160],
    "fx-012": [260, 260, 260, 260], "fx-013": [220, 220, 220, 220], "fx-014": [70, 90, 110, 150],
    "fx-015": [80, 100, 130, 170], "fx-016": [80, 100, 120, 160], "fx-017": [70, 90, 110, 150],
    "fx-018": [80, 100, 120, 160], "fx-019": [70, 90, 110, 150], "fx-020": [250, 250, 250, 250],
    "fx-021": [220, 220, 220, 220], "fx-022": [80, 100, 140, 180], "fx-023": [80, 100, 120, 180],
    "fx-024": [100, 140, 180, 220], "fx-025": [100, 140, 180, 220], "fx-026": [80, 110, 140, 190],
    "fx-027": [70, 90, 120, 160], "fx-028": [40, 60, 80, 100], "fx-029": [200, 200, 200, 200],
    "fx-030": [400, 400, 400, 400]}
LOOP_PROPOSALS = {"fx-009", "fx-012", "fx-013", "fx-020", "fx-021", "fx-029", "fx-030"}
PHASES = {"fx-001": ["coiled_cloud_bud", "unfurling_plume", "open_expanded_plume", "dissipating_wisps"],
    "fx-002": ["gathering_ring", "rising_cloud_gate", "open_summoning_bloom", "settling_wisps"],
    "fx-003": ["sword_qi_contact", "cutting_flash", "splitting_arc", "fading_sparks"],
    "fx-004": ["thunder_contact", "branching_bolt_peak", "breaking_electric_arcs", "fading_electric_specks"],
    "fx-005": ["alchemical_ember", "flame_bloom", "curling_fire_tongues", "fading_embers"],
    "fx-007": ["hurt_contact_point", "localized_hurt_flash", "broken_afterglow_ring", "fading_hurt_specks"],
    "fx-009": ["shield_orbit_quarter0", "shield_orbit_quarter1", "shield_orbit_quarter2", "shield_orbit_quarter3"],
    "fx-010": ["buff_gathering_seed", "buff_rising_streams", "buff_open_bloom", "buff_fading_sparks"],
    "fx-011": ["debuff_gathering_motes", "debuff_coiling_puff", "debuff_breaking_curls", "debuff_fading_motes"],
    "fx-012": ["freeze_glint_quarter0", "freeze_glint_quarter1", "freeze_glint_quarter2", "freeze_glint_quarter3"],
    "fx-013": ["poison_flow_quarter0", "poison_flow_quarter1", "poison_flow_quarter2", "poison_flow_quarter3"],
    "fx-014": ["sealing_seed", "sealing_wrap", "sealing_lock_pulse", "sealing_fading_fragments"],
    "fx-015": ["exit_cloud_gather", "exit_cloud_unfold", "exit_lifting_wisps", "exit_fading_motes"],
    "fx-016": ["token_summon_seed", "token_cloud_petals", "token_summon_opening", "token_fading_sparks"],
    "fx-017": ["hero_power_gather", "hero_power_release", "hero_power_open_ripple", "hero_power_afterglow"],
    "fx-018": ["resource_motes_gather", "resource_inward_streams", "resource_restored_bead", "resource_settling_sparks"],
    "fx-019": ["turn_cloud_lead", "turn_sweep_cross", "turn_open_ripple", "turn_trailing_wisps"],
    "fx-020": ["countdown_glint_quarter0", "countdown_glint_quarter1", "countdown_glint_quarter2", "countdown_glint_quarter3"],
    "fx-021": ["target_glint_quarter0", "target_glint_quarter1", "target_glint_quarter2", "target_glint_quarter3"],
    "fx-022": ["rare_gather", "rare_light_unseal", "rare_open_rays", "rare_fading_motes"],
    "fx-023": ["pack_energy_gather", "pack_energy_split", "pack_burst_open", "pack_settling_fragments"],
    "fx-024": ["victory_light_seed", "victory_cloud_fan", "victory_open_crown", "victory_lifted_sparks"],
    "fx-025": ["defeat_cloud_coil", "defeat_cloud_slacken", "defeat_falling_fragments", "defeat_dim_wisps"],
    "fx-026": ["rank_gather", "rank_lower_tier", "rank_upper_tiers", "rank_lifted_afterglow"],
    "fx-027": ["reward_motes_gather", "reward_curl_open", "reward_cloud_splay", "reward_settling_sparks"],
    "fx-028": ["tap_contact", "tap_ring_open", "tap_ring_break", "tap_fading_specks"],
    "fx-029": ["loading_orbit_quarter0", "loading_orbit_quarter1", "loading_orbit_quarter2", "loading_orbit_quarter3"],
    "fx-030": ["ambient_flow_quarter0", "ambient_flow_quarter1", "ambient_flow_quarter2", "ambient_flow_quarter3"]}


def adopt(args):
    datetime.fromisoformat(args.started_at.replace('Z', '+00:00'))
    source = Path(args.host_result).resolve()
    if not source.is_file():
        raise ValueError("Returned host image is missing")
    target = within(f"art/fx/{args.asset}-sheet-v{args.source_version}.png")
    record = within(str(target) + ".generation.json")
    receipt_suffix = '' if args.source_version == 1 else f'-v{args.source_version}'
    receipt = within(f"records/continuation-{args.batch_date}/{args.asset}-host-receipt{receipt_suffix}.json")
    if target.exists() or record.exists() or receipt.exists():
        raise ValueError("Refusing to overwrite source or generation evidence")
    prompt = within(args.prompt)
    refs = [within(value) for value in args.reference]
    with Image.open(source) as image:
        image.load()
        if image.format != "PNG" or image.mode != "RGBA":
            raise ValueError("Native host source must be PNG RGBA")
        native, info = list(image.size), dict(image.info)
        alpha = image.getchannel("A")
        alpha_stats = dict(extrema=list(alpha.getextrema()), fullyTransparentPixels=alpha.histogram()[0])
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    metadata = dict(file=rel(target), sha256=sha(target), generatedAt=args.started_at,
        generatedAtEvidence="tool_invocation_start_time_UTC_not_service_completion_time", recordedAt=stamp(),
        width=native[0], height=native[1], mode="RGBA", format="PNG", tool="image_gen.imagegen", route="builtin",
        artSource="host_image", operation=args.operation, actualModel=None, actualQuality=None, actualToolCallId=None,
        localInvocationId=args.invocation_id, configSnapshot=read("config/image-generation.json"),
        submittedParameters=dict(prompt=prompt.read_text(encoding="utf-8-sig").rstrip("\r\n"),
            referenced_image_paths=[str(path) for path in refs], transparent_background=True, model=None, quality=None),
        prompt=rel(prompt), promptSha256=sha(prompt), references=[dict(path=rel(path), absolutePath=str(path),
            sha256=sha(path), role=args.first_reference_role if index == 0 else "supporting accepted FX or binding Daoist style; exact role in prompt")
            for index, path in enumerate(refs)], nativePixelsUnscaled=True, alpha=alpha_stats,
        evidence=dict(returnedNativePath=str(source), outputHint=args.output_hint,
            imageMetadataKeys=list(info), returnedModelOrQuality=False),
        unverifiedReason="Host tool exposes no model/quality selector or disclosed model/quality metadata.",
        artAcceptance="candidate_pending_user_review", userReviewConfirmed=False)
    write(record, metadata)
    write(receipt, dict(recordedAt=stamp(), localInvocationId=args.invocation_id,
        generationRecord=rel(record), file=rel(target), sha256=sha(target), hostOutputPath=str(source),
        outputHint=args.output_hint, toolInvocationStartedAt=args.started_at, actualModel=None, actualQuality=None, nativeCanvas=native))
    print(dict(source=rel(target), generationRecord=rel(record), nativeCanvas=native, actualModel=None, actualQuality=None))


def alpha_bounds(image, threshold):
    alpha = image.getchannel("A")
    bbox = alpha.point(lambda value: 255 if value > threshold else 0).getbbox()
    return dict(thresholdExclusive=threshold, bboxLTRBExclusive=list(bbox) if bbox else None,
        marginsLTRBPixels=[bbox[0], bbox[1], image.width - bbox[2], image.height - bbox[3]] if bbox else None,
        alphaExtrema=list(alpha.getextrema()))


def resized_rgba(image, size):
    return image.convert("RGBa").resize(size, Image.Resampling.LANCZOS).convert("RGBA")


def stage(args):
    row = next(row for row in read("records/art-inventory.json")["items"] if row["id"] == args.asset)
    if row["artAcceptance"] == "accepted":
        raise ValueError("Refusing to modify a historically accepted FX")
    source_name = f"art/fx/{args.asset}-sheet-v{args.source_version}.png"
    generation_name = source_name + ".generation.json"
    generation = read(generation_name)
    if sha(source_name) != generation["sha256"]:
        raise ValueError("Source generation hash mismatch")
    with Image.open(within(source_name)) as original:
        original.load()
        if original.format != "PNG" or original.mode != "RGBA" or min(original.size) < 1024 or original.width != original.height or original.width % 2 or original.height % 2:
            raise ValueError("Sheet must be a square even-dimension native PNG RGBA of at least1024 each side")
        image = original.copy()
        color = dict(sRGBChunkPresent="srgb" in original.info, iccProfilePresent=bool(original.info.get("icc_profile")), colorSpaceVerified=False)
    cell_size = (image.width // 2, image.height // 2)
    if min(cell_size) < 500:
        raise ValueError("Would require upscaling a native cell")
    cells, spill, invalid_cells = [], [], []
    for index in range(4):
        x, y = index % 2 * cell_size[0], index // 2 * cell_size[1]
        cell = image.crop((x, y, x + cell_size[0], y + cell_size[1]))
        measured = alpha_bounds(cell, 8)
        full = alpha_bounds(cell, 0)
        zero_pixels = cell.getchannel('A').histogram()[0]
        item = dict(frameIndex=index, sourceBox=[x, y, x + cell_size[0], y + cell_size[1]],
            sourceRectXYWH=[x, y, cell_size[0], cell_size[1]], visibleAlphaAbove8=measured, allNonzeroAlpha=full,
            fullyTransparentPixels=zero_pixels)
        spill.append(item)
        if not zero_pixels or not measured["bboxLTRBExclusive"] or min(measured["marginsLTRBPixels"]) < 6:
            invalid_cells.append(index)
        cells.append(cell)
    if invalid_cells:
        failure_suffix = '' if args.source_version == 1 else f'-v{args.source_version}'
        fail = within(f"qa/continuation-{args.batch_date}/{args.asset}-spill-failed{failure_suffix}.json")
        if fail.exists():
            raise ValueError("Existing failed spill evidence must be retained; use a new source version")
        write(fail, dict(assetId=args.asset, recordedAt=stamp(), source=source_name, sourceSha256=sha(source_name),
            error="Native quadrant needs real alpha0 pixels, visible alpha>8 and at least6px clear margin; no slicing/cleanup/publishing performed",
            cells=spill, invalidFrameIndices=invalid_cells, artAcceptance="needs_revision", status="needs_revision",
            userReviewStatus="pending", allGameArtComplete=False))
        generation.update(artAcceptance='needs_revision', stageFailure=rel(fail), userReviewConfirmed=False)
        write(generation_name, generation)
        raise ValueError(f"{args.asset} frames{invalid_cells}: quadrant spill/margin failed; source kept unchanged")
    candidate_version = getattr(args, 'candidate_version', 1)
    candidate_suffix = '' if candidate_version == 1 else f'-v{candidate_version}'
    package = within(row["formalOutputPath"]).parent
    if candidate_suffix:
        package = package.with_name(package.name + candidate_suffix)
    if package.exists():
        raise ValueError("Refusing to overwrite an existing FX package directory")
    qa_path = within(f"qa/continuation-{args.batch_date}/{args.asset}-candidate{candidate_suffix}.json")
    if qa_path.exists():
        raise ValueError("Refusing to overwrite existing QA")
    durations = [args.frame_duration_ms] * 4 if getattr(args, 'frame_duration_ms', None) else TIMINGS[args.asset]
    clip_loop = args.asset in LOOP_PROPOSALS or getattr(args, 'loop_proposal', False)
    phases = [f'draw_flow_quarter{index}' for index in range(4)] if args.asset == 'fx-001' and getattr(args, 'loop_proposal', False) else PHASES[args.asset]
    frames = [resized_rgba(cell, (500, 500)) for cell in cells]
    if len({hashlib.sha256(frame.tobytes()).hexdigest() for frame in frames}) != 4:
        raise ValueError("Repeated identical quadrant frames")
    package.mkdir(parents=True)
    (package / "frames").mkdir()
    (package / "previews").mkdir()
    source_chain = dict(path=source_name, sha256=sha(source_name), generationRecord=generation_name,
        generationRecordSha256=sha(generation_name))
    atlas = Image.new("RGBA", (1024, 1024))
    proof = Image.new("RGB", (1024, 556), "#eee6d4")
    proof.paste("#123c36", (0, 278, 1024, 556))
    light, dark, mapped = [], [], []
    for index, frame in enumerate(frames):
        path = package / "frames" / f"frame-{index+1:02d}.png"
        frame.save(path)
        ax, ay = 8 + index % 2 * 508, 8 + index // 2 * 508
        atlas.paste(frame, (ax, ay))
        entry = dict(file=rel(path), sha256=sha(path), canvas=[500, 500], frameIndex=index,
            phase=phases[index], durationMs=durations[index], atlasRectTopLeft=[ax, ay, 500, 500],
            sourceBox=spill[index]["sourceBox"], sourceRectXYWH=spill[index]['sourceRectXYWH'],
            minimumNativeClearancePx=min(spill[index]["visibleAlphaAbove8"]["marginsLTRBPixels"]))
        mapped.append(entry)
        write(str(path) + ".processing.json", dict(**entry, derivedFrom=[source_chain], upscaled=False,
            operation="fixed_equal_quadrant_slice_and_premultiplied_alpha_uniform_downsample",
            sourceCellCanvas=list(cell_size), alphaCleanup=False, noLargestComponentFiltering=True,
            artAcceptance="candidate_pending_user_review"))
        thumb = resized_rgba(frame, (256, 256))
        for theme, bg, target, top in (("light", "#eee6d4", light, 0), ("dark", "#123c36", dark, 278)):
            preview = Image.new("RGB", (256, 256), bg)
            preview.paste(thumb, (0, 0), thumb.getchannel("A"))
            target.append(preview)
            proof.paste(preview, (index * 256, top))
            ImageDraw.Draw(proof).text((index * 256 + 6, top + 258), f'{index+1}: {durations[index]}ms', fill="#123c36" if top == 0 else "#eee6d4")
    atlas_path = package / "atlas.png"
    atlas.save(atlas_path)
    map_path = package / "atlas.json"
    write(map_path, dict(assetId=args.asset, atlas=rel(atlas_path), atlasSha256=sha(atlas_path),
        canvas=[1024, 1024], coordinateOrigin="top-left", rotation=False, trim=False, padding=8, cellGap=8, frames=mapped))
    contact = package / "previews" / "contact-light-dark.png"
    proof.save(contact)
    gif_checks, preview_paths = [], [rel(contact)]
    for theme, sequence in (("light", light), ("dark", dark)):
        gif_path = package / "previews" / f"{args.asset}-{theme}-256.gif"
        sequence[0].save(gif_path, save_all=True, append_images=sequence[1:], duration=durations, loop=0, disposal=2, optimize=False)
        with Image.open(gif_path) as gif:
            actual = []
            for index in range(gif.n_frames):
                gif.seek(index)
                actual.append(gif.info.get("duration"))
            if gif.n_frames != 4 or actual != durations:
                raise ValueError("GIF serialization changed frame count/timing")
        preview_paths.append(rel(gif_path))
        gif_checks.append(dict(file=rel(gif_path), sha256=sha(gif_path), frames=4, durationsMs=actual,
            totalDurationMs=sum(actual), previewRepeats=True, clipLoop=clip_loop))
    for preview_name in preview_paths:
        write(preview_name + '.processing.json', dict(file=preview_name, sha256=sha(preview_name),
            operation='light_dark_contact_or_actual_duration_repeating_review_GIF',
            derivedFrom=[dict(path=frame['file'], sha256=frame['sha256']) for frame in mapped],
            durationsMs=durations, clipLoop=clip_loop, previewRepeats=preview_name.endswith('.gif'), formalAsset=False,
            artAcceptance='candidate_pending_user_review'))
    warnings = []
    if not color["sRGBChunkPresent"] and not color["iccProfilePresent"]:
        warnings.append("Source has neither an sRGB chunk nor an ICC profile; sRGB encoding is unverified.")
    if row["animation"]["loop"] and not clip_loop:
        warnings.append("Original design requires loop=true; this four-phase proposal is non-looping. Loop contract remains unresolved and unchanged.")
    if clip_loop:
        warnings.append("Four independently painted cyclic phases are proposed; user review of all transitions including phase4-to-phase1 remains pending. No reversed or duplicated frames were added.")
    loop_geometry = None
    if clip_loop:
        boxes = [item['visibleAlphaAbove8']['bboxLTRBExclusive'] for item in spill]
        centers = [[(box[0] + box[2]) / 2, (box[1] + box[3]) / 2] for box in boxes]
        spans = [max(center[axis] for center in centers) - min(center[axis] for center in centers) for axis in (0, 1)]
        areas = [sum(cell.getchannel('A').histogram()[9:]) for cell in cells]
        loop_geometry = dict(visibleAlphaThresholdExclusive=8, envelopeCentersNativePixels=centers,
            envelopeCenterSpanNativePixels=spans, visiblePixelCounts=areas, originalPlacementPreserved=True,
            automaticSmoothnessAcceptance=False, phase4ToPhase1UserReview='pending')
        warnings.append(f"Loop geometry observation: visible-alpha envelope center span is {spans[0]}px horizontally and {spans[1]}px vertically at native-cell scale; original placement is preserved and phase4-to-phase1 motion remains pending user review.")
    for index, item in enumerate(spill):
        if min(item["allNonzeroAlpha"]["marginsLTRBPixels"]) < 6:
            warnings.append(f"Frame{index+1}: alpha<=8 residue has less than6px quadrant margin; raw alpha retained without filtering.")
    manifest_name = rel(package / "animation.json")
    manifest = dict(assetId=args.asset, name=row["name"], category="fx-sequence", artSource="host_image", source=source_chain,
        sourceNativeCanvas=list(image.size), nativeCellCanvas=list(cell_size), atlas=rel(atlas_path), atlasSha256=sha(atlas_path),
        atlasCanvas=[1024, 1024], sliceMap=rel(map_path), frameCanvas=[500, 500], frameCount=4, frames=mapped,
        durationsMs=durations, totalDurationMs=sum(durations), loop=clip_loop, designLoopRequired=row["animation"]["loop"],
        loopDesignFlagMatched=clip_loop == row["animation"]["loop"], loopContractResolved=not row["animation"]["loop"],
        loopSeamUserReview="pending" if clip_loop else "not_applicable", loopGeometryObservation=loop_geometry,
        blend="alpha", pivotNormalized=[.5, .5], coordinateOrigin="top-left",
        preview={"light":preview_paths[1], "dark":preview_paths[2]}, contactSheet=rel(contact), warnings=warnings,
        artAcceptance="candidate_pending_user_review", userReviewConfirmed=False, unityValidation="not_started")
    write(manifest_name, manifest)
    write(str(atlas_path) + ".processing.json", dict(file=rel(atlas_path), sha256=sha(atlas_path),
        operation="fixed500px_frames_packed_in1024px_atlas", derivedFrom=[source_chain], animation=manifest_name,
        artAcceptance="candidate_pending_user_review", upscaled=False))
    html_path = package / "previews" / "index.html"
    playback_note = '下方GIF按四个循环相位原序重复，第四到第一相位的接缝仍待用户审核。' if clip_loop else '下方GIF反复展示一次性候选，不代表循环剪辑通过。'
    html_path.write_text('<!doctype html><meta charset="utf-8"><title>' + escape(row['name']) + '候选</title><style>body{font:18px/1.7 system-ui;background:#eee6d4;color:#163e35;padding:24px}img{max-width:100%}.dark{background:#123c36;padding:12px}</style><h1>' + escape(row['name']) + ' · 待用户审核</h1><p>四帧实际时长：' + str(durations) + ' ms，合计' + str(sum(durations)) + 'ms。' + playback_note + '</p><img src="' + Path(preview_paths[1]).name + '"><img class="dark" src="' + Path(preview_paths[2]).name + '"><img src="contact-light-dark.png"><p>自动文件检查不代替视觉或实速验收；Unity未验证。</p>' + ''.join('<p>' + escape(warning) + '</p>' for warning in warnings), encoding="utf-8")
    preview_paths.append(rel(html_path))
    with Image.open(atlas_path) as packed:
        for entry, frame in zip(mapped, frames):
            x, y, width, height = entry["atlasRectTopLeft"]
            if packed.crop((x, y, x + width, y + height)).tobytes() != frame.tobytes():
                raise ValueError("Atlas frame mapping mismatch")
    qa = dict(id=args.asset, assetId=args.asset, name=row["name"], category="fx-sequence", recordedAt=stamp(),
        source=source_name, sourceSha256=sha(source_name), generationRecord=generation_name,
        animation=manifest_name, animationSha256=sha(manifest_name), atlasMap=rel(map_path),
        artAcceptance="candidate_pending_user_review", status="candidate_pending_user_review", userReviewConfirmed=False,
        loop=clip_loop, designLoopRequired=row['animation']['loop'], loopSeamUserReview='pending' if clip_loop else 'not_applicable',
        fileCompleteCandidatePackage=True, wholeContractComplete=False, quadrantSpill=spill, colorMetadata=color,
        loopGeometryObservation=loop_geometry,
        technicalChecks=dict(realAlpha=True, equalQuadrants=True, visibleAlphaMarginAtLeast6=True,
            distinctFramePixels=True, noUpscaling=True, fixedCanvasAndPivot=True, atlasSlicesPixelIdentical=True,
            gifsHaveExactFrameTiming=True), gifTechnicalChecks=gif_checks, previews=preview_paths, warnings=warnings,
        actualModel=generation.get("actualModel"), actualQuality=generation.get("actualQuality"),
        limits=["User visual and actual-speed review remain pending.", "No Unity runtime/blend/trigger validation.",
            "Automatic checks do not establish motion quality or artistic continuity."],
        computerUseUsed=False, sharedIndexesModified=False, allGameArtComplete=False)
    write(qa_path, qa)
    item_path = within(f"records/continuation-{args.batch_date}/{args.asset}-review-item{candidate_suffix}.json")
    write(item_path, dict(id=args.asset, name=row['name'], category='fx-sequence', animation=manifest_name,
        qaRecord=rel(qa_path), previews=preview_paths, status='candidate_pending_user_review', artAcceptance='candidate_pending_user_review',
        userReviewConfirmed=False, frameCount=4, durationsMs=durations, totalDurationMs=sum(durations), loop=clip_loop,
        designLoopRequired=row['animation']['loop'], loopSeamUserReview='pending' if clip_loop else 'not_applicable', warnings=warnings))
    print(dict(assetId=args.asset, animation=manifest_name, qaRecord=rel(qa_path), reviewItem=rel(item_path),
        fileCompleteCandidatePackage=True, warnings=warnings, accepted=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("adopt", "stage"):
        child = sub.add_parser(command)
        child.add_argument("asset", choices=TIMINGS)
        child.add_argument("--batch-date", default="20261127", type=batch_date)
        child.add_argument('--source-version', type=int, default=1)
        if command == 'stage':
            child.add_argument('--candidate-version', type=int, default=1)
            child.add_argument('--loop-proposal', action='store_true')
            child.add_argument('--frame-duration-ms', type=int)
        if command == "adopt":
            child.add_argument("--host-result", required=True)
            child.add_argument("--prompt", required=True)
            child.add_argument("--reference", action="append", default=[])
            child.add_argument("--started-at", required=True)
            child.add_argument("--invocation-id", required=True)
            child.add_argument("--output-hint", default="")
            child.add_argument('--first-reference-role', default='accepted FX rendering and 2x2 framing')
            child.add_argument('--operation', default='host_image_generation')
    args = parser.parse_args()
    if args.source_version < 1:
        parser.error('--source-version must be positive')
    if args.command == 'stage' and (args.candidate_version < 1 or (args.frame_duration_ms is not None and (args.frame_duration_ms <= 0 or args.frame_duration_ms % 10))):
        parser.error('candidate version must be positive; frame duration must be a positive multiple of10ms')
    adopt(args) if args.command == "adopt" else stage(args)


if __name__ == "__main__":
    main()
