#!/usr/bin/env python3
"""Package the selected six independently drawn hero-01 attack frames.

This is image processing and metadata export, never image generation or Unity integration.
Only writes this project's hero-01 attack outputs. Sources are always read-only.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

PROJECT = Path(__file__).resolve().parents[1]
ACTION_REL = Path('animations/hero-01/front3q/attack')
ACTION = (PROJECT / ACTION_REL).resolve()
SOURCE = (ACTION / 'source').resolve()
DEFAULT_REGISTRATION = PROJECT / 'qa/hero01-attack-registration.json'
NATIVE = (1254, 1254)
CANVAS = (1344, 1344)
PADDING = {'left': 45, 'top': 45, 'right': 45, 'bottom': 45}
COMMON_SHIFT = (0, 33)
MANUAL_FOOT_DY = [34, 21, 32, 39, 33, 6]
ROOT_POINT = (715, 1252)
PIVOT = (715 / 1344, 1 - 1252 / 1344)
DURATIONS = [100, 120, 70, 100, 120, 140]
STARTS = [sum(DURATIONS[:i]) for i in range(6)]
ATLAS_SIZE = (4096, 2736)
ATLAS_STRIDE = 1360
ALPHA_CLEAR_MAX = 8
LIGHT = (244, 239, 222, 255)
DARK = (18, 47, 43, 255)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rel(path: Path) -> str:
    return path.resolve().relative_to(PROJECT).as_posix()


def inside(path: Path) -> Path:
    resolved = path.resolve()
    resolved.relative_to(PROJECT)
    return resolved


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding='utf-8-sig'))


def save_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def alpha_clean(image: Image.Image) -> Image.Image:
    """Only alpha <= 8 becomes zero; RGB and alpha > 8 are unchanged."""
    result = image.copy()
    result.putalpha(image.getchannel('A').point([0 if i <= ALPHA_CLEAR_MAX else i for i in range(256)]))
    return result


def canonical_pose_hash(image: Image.Image) -> str:
    """Validation only: catches exact translated copies, never crops output frames."""
    box = image.getchannel('A').getbbox()
    if box is None:
        return 'empty'
    cropped = image.crop(box)
    data = bytearray(cropped.tobytes())
    for i in range(0, len(data), 4):
        if data[i + 3] == 0:
            data[i:i + 4] = bytes(4)
    return hashlib.sha256(str(cropped.size).encode('ascii') + data).hexdigest()


def registered_frame(image: Image.Image, dx: int, dy: int) -> tuple[Image.Image, dict[str, Any]]:
    clean = alpha_clean(image)
    offset = (PADDING['left'] + dx, PADDING['top'] + dy)
    x, y = offset
    # The full 1254 source is placed directly in the 1344 output. No intermediate 1254 crop.
    source_box = (max(0, -x), max(0, -y), min(NATIVE[0], CANVAS[0] - x), min(NATIVE[1], CANVAS[1] - y))
    alpha = clean.getchannel('A')
    visible_count = sum(alpha.histogram()[1:])
    retained_count = 0
    if source_box[2] > source_box[0] and source_box[3] > source_box[1]:
        retained_count = sum(alpha.crop(source_box).histogram()[1:])
    lost = visible_count - retained_count
    if lost:
        raise ValueError(f'Transform {offset} would clip {lost} visible source pixels; do not crop/scale automatically.')
    out = Image.new('RGBA', CANVAS, (0, 0, 0, 0))
    # Unmasked paste copies RGBA bytes; alpha_composite would alter source edge RGB.
    out.paste(clean, offset)
    original_alpha = image.getchannel('A').histogram()
    return out, {
        'scale': 1,
        'registrationShiftTopLeft': [dx, dy],
        'canvasPaddingLBRTPixels': [45, 45, 45, 45],
        'directSourcePasteOffsetTopLeft': list(offset),
        'alphaOperation': 'set alpha <= 8 to 0; preserve RGB and all alpha > 8',
        'alphaPixelsCleared': sum(original_alpha[1:9]),
        'visiblePixelsClipped': lost,
        'sourceNativeSize': list(NATIVE),
        'exportCanvasSize': list(CANVAS),
        'detailUpscaled': False,
        'trimmedToAlphaBounds': False,
    }


def preview_frames(frames: list[Image.Image], background: tuple[int, int, int, int]) -> list[Image.Image]:
    previews = []
    for frame in frames:
        canvas = Image.new('RGBA', CANVAS, background)
        canvas.alpha_composite(frame)
        # Uniform full-canvas scale for preview only. Source/PNG frames remain scale 1.
        previews.append(canvas.convert('RGB').resize((512, 512), Image.Resampling.LANCZOS))
    return previews


def write_gif(path: Path, previews: list[Image.Image]) -> dict[str, Any]:
    palette_source = Image.new('RGB', (1536, 1024))
    for i, frame in enumerate(previews):
        palette_source.paste(frame, ((i % 3) * 512, (i // 3) * 512))
    palette = palette_source.quantize(colors=256, dither=Image.Dither.NONE)
    indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in previews]
    indexed[0].save(path, save_all=True, append_images=indexed[1:], duration=DURATIONS, loop=0, disposal=2, optimize=False)
    actual_durations = []
    with Image.open(path) as check:
        count = check.n_frames
        for i in range(count):
            check.seek(i)
            actual_durations.append(check.info.get('duration'))
        actual_loop = check.info.get('loop')
    if count != 6 or actual_durations != DURATIONS:
        raise ValueError(f'GIF timing differs: count={count}, durations={actual_durations}')
    return {'frameCount': count, 'durationsMs': actual_durations, 'totalMs': sum(actual_durations), 'loop': actual_loop, 'loopIsPreviewOnly': True}


def write_contact(path: Path, previews: list[Image.Image], background: tuple[int, int, int, int]) -> None:
    sheet = Image.new('RGB', (1536, 1080), background[:3])
    draw = ImageDraw.Draw(sheet)
    text_color = (28, 68, 57) if background == LIGHT else (244, 239, 222)
    for i, frame in enumerate(previews):
        x, y = (i % 3) * 512, (i // 3) * 540
        sheet.paste(frame, (x, y))
        label = f'frame-{i:02} | {DURATIONS[i]} ms | t={STARTS[i]} ms' + (' | IMPACT' if i == 3 else '')
        draw.text((x + 12, y + 516), label, fill=text_color)
    sheet.save(path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--registration', type=Path, default=DEFAULT_REGISTRATION,
                        help='Project-local registration JSON; default qa/hero01-attack-registration.json')
    parser.add_argument('--check-only', action='store_true', help='Read and validate inputs; write no output files')
    parser.add_argument('--overwrite', action='store_true', help='Replace only the exact named derived outputs of this script')
    args = parser.parse_args()
    registration_path = args.registration if args.registration.is_absolute() else PROJECT / args.registration
    registration_path = inside(registration_path)
    registered = registration_path.is_file()
    errors: list[str] = []
    registration: dict[str, Any] = {}
    if registered:
        try:
            registration = load_json(registration_path)
        except Exception as exc:
            errors.append(f'Cannot read registration: {exc}')
    else:
        errors.append('Registration file is missing: using zero shifts for draft only; technical QA cannot pass.')
    default_sources = [(ACTION_REL / 'source' / f'frame-{i:02}-v1.png').as_posix() for i in range(1, 7)]
    selected = registration.get('selectedSources', default_sources)
    if not isinstance(selected, list) or len(selected) != 6 or not all(isinstance(s, str) for s in selected):
        errors.append('selectedSources must contain exactly six explicit project-relative PNG paths.')
        selected = default_sources
    offsets = registration.get('frameOffsets', [{'dx': 0, 'dy': 0} for _ in range(6)])
    if not isinstance(offsets, list) or len(offsets) != 6:
        errors.append('frameOffsets must contain six {dx,dy} objects.')
        offsets = [{'dx': 0, 'dy': 0} for _ in range(6)]
    for i, value in enumerate(offsets):
        if not isinstance(value, dict) or type(value.get('dx')) is not int or type(value.get('dy')) is not int:
            errors.append(f'frameOffsets[{i}] dx/dy must be integers.')
            offsets[i] = {'dx': 0, 'dy': 0}
    shifts = [(v['dx'], v['dy']) for v in offsets]
    mode = registration.get('mode', registration.get('registrationMode', 'common_segment_shift'))
    manual_evidence: list[dict[str, Any]] = []
    manual_measurements: list[dict[str, Any]] = []
    if mode == 'manual_foot_registration':
        if shifts != [(0, y) for y in MANUAL_FOOT_DY]:
            errors.append('Manual foot mode currently requires dx=0 and explicit dy=[34,21,32,39,33,6].')
        evidence_paths = [PROJECT / 'qa/hero01-attack-source-measurements.json', PROJECT / 'qa/hero01-attack-source-contact.jpg']
        for evidence_path in evidence_paths:
            if not evidence_path.is_file():
                errors.append('Manual foot evidence is missing: ' + rel(evidence_path))
            else:
                manual_evidence.append({'file': rel(evidence_path), 'sha256': sha(evidence_path)})
        if evidence_paths[0].is_file():
            try:
                manual_measurements = load_json(evidence_paths[0])
                if not isinstance(manual_measurements, list) or len(manual_measurements) != 6:
                    errors.append('Manual foot measurements must contain six explicit source measurements.')
                    manual_measurements = []
            except Exception as exc:
                errors.append('Cannot read manual foot measurements: ' + str(exc))
    elif mode == 'common_segment_shift':
        if len(set(shifts)) != 1:
            errors.append('Common segment mode must use one transform for all frames.')
        if registered and any(shift != COMMON_SHIFT for shift in shifts):
            errors.append('Common segment contract requires dx=0, dy=+33.')
    else:
        errors.append('Unknown registration mode; use common_segment_shift or manual_foot_registration.')
    if registered and registration.get('commonCanvasPadding') != PADDING:
        errors.append('commonCanvasPadding must be left/top/right/bottom=45.')
    if registered and registration.get('rootTopLeft') != list(ROOT_POINT):
        errors.append('rootTopLeft must be [715,1252] on the 1344 export canvas.')

    sources: list[dict[str, Any]] = []
    input_images: list[Image.Image] = []
    output_frames: list[Image.Image] = []
    transforms: list[dict[str, Any]] = []
    fatal = False
    for i, selected_source in enumerate(selected):
        try:
            if Path(selected_source).is_absolute():
                raise ValueError('Selected sources must be project-relative.')
            path = inside(PROJECT / selected_source)
            if path.parent != SOURCE:
                raise ValueError('Source must be inside this action source directory.')
            if not re.fullmatch(rf'frame-{i+1:02}-v\d+\.png', path.name):
                raise ValueError('Selected source order must match frame-01 through frame-06, with explicit version.')
            if not path.is_file():
                raise ValueError('Source does not exist.')
            with Image.open(path) as opened:
                opened.load()
                if opened.size != NATIVE or opened.mode != 'RGBA' or opened.format != 'PNG':
                    raise ValueError(f'Expected 1254-square true RGBA PNG, got {opened.size}/{opened.mode}/{opened.format}.')
                image = opened.copy()
            histogram = image.getchannel('A').histogram()
            if not histogram[0] or sum(histogram[1:]) == 0:
                raise ValueError('Source is not a non-empty transparent RGBA asset.')
            generation_path = path.with_suffix(path.suffix + '.generation.json')
            generation: dict[str, Any] = {}
            if not generation_path.is_file():
                errors.append(f'{selected_source}: generation record missing; provenance QA cannot pass.')
            else:
                generation = load_json(generation_path)
                if generation.get('sha256') != sha(path):
                    errors.append(f'{selected_source}: generation-record source hash mismatch.')
            out, transform = registered_frame(image, *shifts[i])
            clean = alpha_clean(image)
            sources.append({
                'frameIndex': i, 'file': rel(path), 'sha256': sha(path),
                'decodedRgbaSha256': hashlib.sha256(image.tobytes()).hexdigest(),
                'positionIndependentVisiblePoseSha256': canonical_pose_hash(clean),
                'generationRecord': rel(generation_path) if generation_path.is_file() else None,
                'generationRecordSha256': sha(generation_path) if generation_path.is_file() else None,
                'actualModel': generation.get('actualModel'), 'actualQuality': generation.get('actualQuality'),
                'configSnapshot': generation.get('configSnapshot'),
                'modelQualityEvidence': 'Inherited from exact source generation record; packaging is not a model call.',
                'rawAlphaExtrema': list(image.getchannel('A').getextrema()),
            })
            input_images.append(image)
            output_frames.append(out)
            transforms.append(transform)
        except Exception as exc:
            errors.append(f'frame {i}: {selected_source}: {exc}')
            fatal = True
    if len(sources) == 6:
        for field in ('sha256', 'decodedRgbaSha256', 'positionIndependentVisiblePoseSha256'):
            if len({s[field] for s in sources}) != 6:
                errors.append(f'Source poses are not all independent: duplicate {field}; static/translated clones are not acceptable.')
                fatal = True
    else:
        fatal = True
    foot_checks = []
    if mode == 'manual_foot_registration' and len(sources) == 6 and len(manual_measurements) == 6:
        for i, (source_record, measurement) in enumerate(zip(sources, manual_measurements)):
            if measurement.get('frame') != i or measurement.get('file') != source_record['file'] or measurement.get('sha256') != source_record['sha256']:
                errors.append(f'Manual foot evidence does not match selected source/hash at frame {i}.')
            soles = [measurement.get('leftSoleY'), measurement.get('rightSoleY')]
            if not all(type(value) is int for value in soles):
                errors.append(f'Manual left/right sole measurements are missing at frame {i}.')
                continue
            registered_soles = [value + shifts[i][1] for value in soles]
            exported_soles = [value + 45 for value in registered_soles]
            max_error = max(abs(value - ROOT_POINT[1]) for value in exported_soles)
            foot_checks.append({'frameIndex': i, 'sourceSolesY': soles, 'registeredSolesY': registered_soles,
                                'exportedSolesY': exported_soles, 'targetExportContactLineY': ROOT_POINT[1],
                                'maxDistanceFromTargetPixels': max_error,
                                'basis': 'explicit human-labeled boot soles, not whole alpha bbox'})
            if max_error > 3:
                errors.append(f'Foot registration exceeds 3px target tolerance at frame {i}.')
    technical_pass = not errors
    qa: dict[str, Any] = {
        'schema': 'lingfu-duiyi.hero01-attack-export-qa.v1',
        'recordedAt': datetime.now(timezone.utc).isoformat(),
        'status': 'technical_pass_visual_pending' if technical_pass else 'failed',
        'technicalChecksPassed': technical_pass,
        'artAcceptance': 'not_accepted_requires_actual_contact_sheet_and_speed_review',
        'unityValidation': 'not_started', 'errors': errors,
        'registrationFile': rel(registration_path),
        'registrationPresent': registered,
        'registrationMode': mode, 'manualRegistrationEvidence': manual_evidence,
        'manualSoleContactChecks': foot_checks,
        'registrationSha256': sha(registration_path) if registered else None,
        'sources': sources, 'transforms': transforms,
        'manualReviewRequired': ['identity/clothes/weapon consistency', 'new poses and coherent attack arc',
                                 'foot contact and actual drift', 'anticipation/impact/recovery',
                                 'light/dark alpha edges', 'real-speed playback and non-loop runtime behavior'],
        'noImageGenerationOrUnityExecution': True,
    }
    if args.check_only:
        print(json.dumps(qa, ensure_ascii=False, indent=2))
        return 0 if technical_pass else 2
    qa_rel = Path('qa/hero01-attack-export.json')
    if fatal:
        save_json(inside(PROJECT / qa_rel), qa)
        print(json.dumps({'status': qa['status'], 'errors': errors, 'qa': qa_rel.as_posix()}, ensure_ascii=False))
        return 2

    names = ([Path(f'frames/frame-{i:02}.png') for i in range(6)] +
             [Path('atlas.png'), Path('animation.json'), Path('atlas.json'),
              Path('previews/attack-light-512.gif'), Path('previews/attack-dark-512.gif'),
              Path('previews/contact-light.png'), Path('previews/contact-dark.png')])
    targets = [inside(ACTION / name) for name in names]
    targets += [p.with_suffix(p.suffix + '.processing.json') for p in targets]
    targets += [inside(PROJECT / qa_rel), inside(PROJECT / (str(qa_rel) + '.processing.json'))]
    if not args.overwrite:
        existing = [rel(path) for path in targets if path.exists()]
        if existing:
            raise FileExistsError('Derived output exists; use --overwrite only to replace these exact files: ' + ', '.join(existing))
    ACTION.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.package-hero01-', dir=ACTION) as temp:
        stage = Path(temp).resolve()
        stage.relative_to(ACTION)  # Verify recursive TemporaryDirectory cleanup stays in this action directory.
        staged: list[tuple[Path, Path]] = []
        exported: list[dict[str, Any]] = []
        def staged_path(name: Path) -> Path:
            path = stage / name
            path.parent.mkdir(parents=True, exist_ok=True)
            return path
        def finish(path: Path, final: Path, operation: Any, derived: Any = None) -> None:
            data = {'file': rel(final), 'sha256': sha(path), 'processedAt': datetime.now(timezone.utc).isoformat(),
                    'operation': operation, 'derivedFrom': derived if derived is not None else sources,
                    'sourceNativeSize': list(NATIVE), 'exportFrameCanvas': list(CANVAS),
                    'notNewModelGeneration': True,
                    'registration': {'file': rel(registration_path), 'sha256': sha(registration_path) if registered else None,
                                     'mode': mode, 'manualEvidence': manual_evidence},
                    'actualModel': None, 'actualQuality': None,
                    'modelQualityNote': 'No model call here. See each derivedFrom source actualModel/actualQuality and evidence.'}
            sidecar = path.with_suffix(path.suffix + '.processing.json')
            save_json(sidecar, data)
            staged.extend([(path, final), (sidecar, final.with_suffix(final.suffix + '.processing.json'))])
        for i, frame in enumerate(output_frames):
            name = Path(f'frames/frame-{i:02}.png');path = staged_path(name);frame.save(path)
            finish(path, ACTION / name, transforms[i], [sources[i]])
            exported.append({'frameIndex': i, 'file': name.as_posix(), 'sha256': sha(path),
                             'durationMs': DURATIONS[i], 'startMs': STARTS[i],
                             'source': sources[i], 'transform': transforms[i]})
        atlas = Image.new('RGBA', ATLAS_SIZE, (0, 0, 0, 0))
        entries = []
        for i, frame in enumerate(output_frames):
            x, y = 16 + (i % 3) * ATLAS_STRIDE, 16 + (i // 3) * ATLAS_STRIDE
            atlas.paste(frame, (x, y))
            if atlas.crop((x, y, x + CANVAS[0], y + CANVAS[1])).tobytes() != frame.tobytes():
                raise ValueError('Atlas packing changed frame pixels.')
            entries.append({'frameIndex': i, 'file': exported[i]['file'],
                            'rectTopLeft': [x, y, 1344, 1344],
                            'rectUnityBottomLeft': [x, ATLAS_SIZE[1] - y - 1344, 1344, 1344],
                            'pivotNormalizedUnityBottomLeft': list(PIVOT), 'durationMs': DURATIONS[i]})
        atlas_path = staged_path(Path('atlas.png'));atlas.save(atlas_path)
        finish(atlas_path, ACTION / 'atlas.png', {'type': 'unscaled_RGBA_atlas_pack', 'canvas': list(ATLAS_SIZE),
               'columns': 3, 'rows': 2, 'stride': 1360, 'cellPaddingEachSide': 8, 'outerMargin': 8, 'rotation': False})
        atlas_mapping = {'schema': 'lingfu-duiyi.atlas.v1', 'image': 'atlas.png', 'sha256': sha(atlas_path),
                         'size': list(ATLAS_SIZE), 'origin': 'top-left pixels', 'frames': entries,
                         'frameCanvas': list(CANVAS), 'noTrim': True, 'noRotation': True}
        metadata = {
            'schema': 'lingfu-duiyi.animation.v1', 'entityId': 'hero-01', 'action': 'attack', 'direction': 'front3q',
            'attackDirection': 'screen-left', 'loop': False, 'durationsMs': DURATIONS, 'totalDurationMs': 650,
            'events': [{'name': 'impact', 'frameIndex': 3, 'timeMs': 290}],
            'nativeArtworkSize': list(NATIVE), 'exportCanvasSize': list(CANVAS),
            'canvasOperation': '1254 native artwork padded to 1344 with transparent pixels; no detail enlargement',
            'commonCanvasPadding': PADDING, 'registrationMode': mode,
            'commonRegistrationShiftTopLeft': list(shifts[0]) if len(set(shifts)) == 1 else None,
            'frameRegistrationShiftsTopLeft': [list(value) for value in shifts],
            'registeredSourceRootTopLeft': [670, 1207], 'rootTopLeft': list(ROOT_POINT),
            'pivotNormalizedUnityBottomLeft': list(PIVOT), 'pixelsPerUnitSuggested': 100,
            'origin': 'top-left pixels; +x right, +y down', 'scale': 1,
            'frames': exported, 'atlas': atlas_mapping,
            'registration': {'file': rel(registration_path), 'sha256': sha(registration_path) if registered else None,
                             'mode': mode, 'manualEvidence': manual_evidence, 'manualSoleChecks': foot_checks},
            'deliveryStatus': 'technical_export_visual_review_pending' if technical_pass else 'draft_not_accepted',
            'artAcceptance': 'pending_actual_visual_review', 'unityValidation': 'not_started',
            'actualModel': None, 'actualQuality': None,
            'provenance': 'Processing only; actual model/quality belong to the six exact source records.',
            'gifPreviewLoopDoesNotChangeRuntimeNonLoop': True,
        }
        for name, data in [(Path('animation.json'), metadata), (Path('atlas.json'), atlas_mapping)]:
            path = staged_path(name);save_json(path, data);finish(path, ACTION / name, 'animation/atlas metadata assembly; no new art')
        gif_checks = {}
        for label, background in [('light', LIGHT), ('dark', DARK)]:
            previews = preview_frames(output_frames, background)
            gif_name = Path(f'previews/attack-{label}-512.gif');gif_path = staged_path(gif_name)
            gif_checks[label] = write_gif(gif_path, previews)
            finish(gif_path, ACTION / gif_name, {'type': 'full_canvas_composite_and_uniform_preview_downsample',
                   'previewCanvas': [512, 512], 'durationsMs': DURATIONS, 'loop': 'preview only', 'backgroundRgba': list(background)})
            contact_name = Path(f'previews/contact-{label}.png');contact_path = staged_path(contact_name)
            write_contact(contact_path, previews, background)
            finish(contact_path, ACTION / contact_name, {'type': 'six-frame review contact sheet; fixed 512 whole-canvas thumbnails',
                   'size': [1536, 1080], 'backgroundRgba': list(background), 'labelsOutsideArt': True})
        qa['gifTimingChecks'] = gif_checks
        qa['atlasPixelCopiesExact'] = True
        qa['exportedFrames'] = [{'file': e['file'], 'sha256': e['sha256']} for e in exported]
        qa['sourceAndFrameCanvasDistinguished'] = True
        qa_stage = staged_path(Path('qa-export.json'));save_json(qa_stage, qa)
        finish(qa_stage, PROJECT / qa_rel, 'deterministic technical export checks only; visual acceptance pending')
        for source_path, destination in staged:
            destination = inside(destination)
            destination.parent.mkdir(parents=True, exist_ok=True)
            os.replace(source_path, destination)
    print(json.dumps({'status': qa['status'], 'technicalChecksPassed': technical_pass,
                      'artAcceptance': 'pending_visual_review', 'outputs': rel(ACTION),
                      'qa': qa_rel.as_posix(), 'errors': errors}, ensure_ascii=False, indent=2))
    return 0 if technical_pass else 2


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f'Export refused: {exc}', file=sys.stderr)
        raise SystemExit(2)
