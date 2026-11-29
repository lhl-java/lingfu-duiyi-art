"""Stage an unaccepted character master for manual review; never accept it.

Run from this repository, for example:
  py scripts/stage_character_master.py collectible-f01-minion-02 art/characters/collectible-f01-minion-02-master-v1.png
The source needs a matching .generation.json provenance sidecar. No inventory,
action contract or acceptance index is written by this script.
"""

import argparse
import hashlib
import json
import re
import struct
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, PngImagePlugin


ROOT = Path(__file__).resolve().parents[1]
QA_DIR = ROOT / "qa/continuation-20261111"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def within(value):
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError(f"Path must stay within this repository: {value}")
    return path


def rel(path):
    return path.relative_to(ROOT).as_posix()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def alpha_measure(image, threshold=0):
    alpha = image.getchannel("A")
    histogram = alpha.histogram()
    mask = alpha if threshold == 0 else alpha.point(lambda value: 255 if value > threshold else 0)
    bbox = mask.getbbox()
    margins = None if bbox is None else [bbox[0], bbox[1], image.width - bbox[2], image.height - bbox[3]]
    return {
        "thresholdExclusive": threshold,
        "extrema": list(alpha.getextrema()),
        "fullyTransparentPixels": histogram[0],
        "fullyOpaquePixels": histogram[255],
        "partiallyTransparentPixels": sum(histogram[1:255]),
        "bboxLTRBExclusive": list(bbox) if bbox else None,
        "marginsLTRBPixels": margins,
    }


def color_metadata(info):
    icc = info.get("icc_profile")
    return {
        "sRGBChunkPresent": "srgb" in info,
        "sRGBRenderingIntent": info.get("srgb"),
        "iccProfilePresent": bool(icc),
        "iccProfileBytes": len(icc) if icc else 0,
        "iccProfileSha256": hashlib.sha256(icc).hexdigest() if icc else None,
        "gamma": info.get("gamma"),
        "chromaticity": list(info["chromaticity"]) if "chromaticity" in info else None,
        "colorSpaceVerified": False,
        "note": "Metadata presence only; no color conversion or profile verification was performed.",
    }


def png_save_options(info):
    """Retain available color metadata without inventing an sRGB declaration."""
    chunks = PngImagePlugin.PngInfo()
    if "srgb" in info:
        chunks.add(b"sRGB", bytes([int(info["srgb"])]))
    if "gamma" in info:
        chunks.add(b"gAMA", struct.pack(">I", round(info["gamma"] * 100000)))
    if "chromaticity" in info:
        chunks.add(b"cHRM", struct.pack(">8I", *(round(value * 100000) for value in info["chromaticity"])))
    options = {"pnginfo": chunks}
    if info.get("icc_profile"):
        options["icc_profile"] = info["icc_profile"]
    if "dpi" in info:
        options["dpi"] = info["dpi"]
    return options


def prepare_image(source, clean_alpha_le8=False):
    if source.mode != "RGBA" or min(source.size) < 1024:
        raise ValueError("Source must be native RGBA with both dimensions at least 1024 pixels")
    before = alpha_measure(source)
    if before["fullyTransparentPixels"] == 0 or alpha_measure(source, 8)["bboxLTRBExclusive"] is None:
        raise ValueError("Source must contain both transparent space and visible artwork")
    image = source.copy()
    changed = 0
    if clean_alpha_le8:
        histogram = image.getchannel("A").histogram()
        changed = sum(histogram[1:9])
        image.putalpha(image.getchannel("A").point(lambda value: 0 if value <= 8 else value))
    if image.getchannel("A").getbbox() is None:
        raise ValueError("Alpha cleanup removed all visible artwork")
    if max(image.size) <= 1344:
        output = Image.new("RGBA", (1344, 1344), (0, 0, 0, 0))
        offset = [(1344 - image.width) // 2, (1344 - image.height) // 2]
        # Paste without a mask: preserve exact straight RGBA bytes, including alpha.
        output.paste(image, tuple(offset))
    else:
        output = image
        offset = [0, 0]
    return output, offset, before, changed


def preview(image, size, entity_id):
    # Resize in premultiplied alpha to avoid color fringes in review-only previews.
    ratio = min(size / image.width, size / image.height, 1)
    dimensions = (max(1, round(image.width * ratio)), max(1, round(image.height * ratio)))
    thumb = image.convert("RGBa").resize(dimensions, Image.Resampling.LANCZOS).convert("RGBA")
    contact = Image.new("RGB", (size * 2, size + 44), "#eee6d4")
    contact.paste("#123c36", (size, 0, size * 2, size + 44))
    draw = ImageDraw.Draw(contact)
    for column, text_color in ((0, "#214d42"), (1, "#f4e9d6")):
        position = (column * size + (size - thumb.width) // 2, (size - thumb.height) // 2)
        contact.paste(thumb, position, thumb.getchannel("A"))
        draw.text((column * size + 8, size + 7), entity_id, fill=text_color)
        draw.text((column * size + 8, size + 23), f"{size}px / pending user review", fill=text_color)
    return contact


def stage(entity_id, source_value, clean_alpha_le8=False, qa_dir=None, candidate_version=1):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", entity_id):
        raise ValueError("entityId must be a lowercase hyphenated project ID")
    inventory_path = ROOT / "records/art-inventory.json"
    inventory = read_json(inventory_path)
    matches = [row for row in inventory["items"] if row.get("id") == "master-" + entity_id]
    if len(matches) != 1 or matches[0].get("category") != "character-master":
        raise ValueError(f"No unique character-master inventory row for {entity_id}")
    row = matches[0]
    if row.get("entityId") != entity_id or row.get("artAcceptance") == "accepted":
        raise ValueError("Only an unaccepted master for the same entity can be staged")
    if any(variant.get("artAcceptance") == "accepted" for variant in row.get("variants", [])):
        raise ValueError("Refusing to stage over an accepted variant")
    source_path = within(source_value)
    generation_path = within(str(source_path) + ".generation.json")
    generation = read_json(generation_path)
    source_hash = sha(source_path)
    if generation.get("sha256") != source_hash:
        raise ValueError("Source SHA256 does not match its generation record")
    formal_path = within(row["formalOutputPath"])
    expected_path = ROOT / f"delivery/characters/{entity_id}/master.png"
    if formal_path != expected_path.resolve():
        raise ValueError("Inventory formal output does not match this entity's master path")
    if not isinstance(candidate_version,int) or candidate_version < 1:
        raise ValueError('Candidate version must be a positive integer')
    if candidate_version > 1:
        formal_path = within(expected_path.with_name(f'master-v{candidate_version}.png'))
    processing_path = Path(str(formal_path) + ".processing.json")
    batch_qa_dir = within(qa_dir) if qa_dir is not None else QA_DIR
    report_path = within(batch_qa_dir / f"{entity_id}-master.json")
    preview_stem = f'{entity_id}-master' + (f'-v{candidate_version}' if candidate_version > 1 else '')
    contact_path = within(batch_qa_dir / f"{preview_stem}-light-dark.png")
    small_path = within(batch_qa_dir / f"{preview_stem}-256-light-dark.png")
    destinations = [formal_path, processing_path, report_path, contact_path, small_path]
    destinations += [Path(str(path) + ".processing.json") for path in (contact_path, small_path)]
    if any(path.exists() for path in destinations):
        raise ValueError("Refusing to overwrite existing candidate or review files")
    with Image.open(source_path) as opened:
        if opened.format != "PNG":
            raise ValueError("Source must decode as PNG")
        opened.load()
        source_info = dict(opened.info)
        native_size = list(opened.size)
        output, offset, original_alpha, changed = prepare_image(opened, clean_alpha_le8)
    color = color_metadata(source_info)
    warnings = []
    if not color["sRGBChunkPresent"] and not color["iccProfilePresent"]:
        warnings.append("Source has neither an sRGB chunk nor an ICC profile; sRGB encoding is unverified.")
    measured_alpha = alpha_measure(output)
    visible_alpha = alpha_measure(output, 8)
    if min(measured_alpha["marginsLTRBPixels"]) == 0:
        warnings.append("Nonzero source alpha touches an outer edge; inspect for clipping or faint residue.")
    if min(visible_alpha["marginsLTRBPixels"]) < 4:
        warnings.append("Alpha above 8 has less than 4px edge margin; inspect clipping before acceptance.")
    if max(native_size) > 1344:
        warnings.append("Source exceeds 1344px; formal output keeps its full native canvas without scaling.")
    formal_path.parent.mkdir(parents=True, exist_ok=True)
    batch_qa_dir.mkdir(parents=True, exist_ok=True)
    output.save(formal_path, **png_save_options(source_info))
    preview(output, 512, entity_id).save(contact_path)
    preview(output, 256, entity_id).save(small_path)
    recorded_at = datetime.now(timezone.utc).isoformat()
    source_chain = [{"path": rel(source_path), "sha256": source_hash, "generationRecord": rel(generation_path),
                     "generationRecordSha256": sha(generation_path)}]
    processing = {
        "schema": "lingfu-duiyi.character-master-stage.v1", "entityId": entity_id,
        "name": row["name"], "recordedAt": recorded_at,
        "file": rel(formal_path), "sha256": sha(formal_path),
        "source": rel(source_path), "generationRecord": rel(generation_path),
        "derivedFrom": source_chain, "sourceNativeSize": native_size,
        "canvas": list(output.size), "actualOutputCanvas": list(output.size),
        "sourceOffset": offset, "sourceScale": 1, "upscaled": False,
        "operation": "native_rgba_preserved_and_centered_transparent_padding" if offset != [0, 0] else "native_rgba_preserved_without_resizing",
        "alphaCleanup": {"enabled": clean_alpha_le8, "rule": "set alpha <= 8 to 0" if clean_alpha_le8 else None,
                         "changedPixelCount": changed, "rgbPreserved": True},
        "alpha": measured_alpha, "visibleAlphaAbove8": visible_alpha, "sourceAlpha": original_alpha,
        "colorMetadata": color, "pivotNormalized": [0.5, 0.5],
        "pivotOrigin": "bottom-left; static master center only",
        "actionRoot": None, "actionRootTodo": "Measure this entity's torso and foot registration before animation; do not reuse another entity's root.",
        "artAcceptance": "candidate_pending_user_review", "visualReview": None,
        "userReview": {"status": "not_confirmed", "reviewerType": None, "evidence": None},
        "unityValidation": "not_started", "warnings": warnings,
        "qaRecord": rel(report_path), "previews": [rel(contact_path), rel(small_path)],
        "inventoryReadOnlyEvidence": {"path": rel(inventory_path), "sha256": sha(inventory_path)},
    }
    write_json(processing_path, processing)
    for path, size in ((contact_path, 512), (small_path, 256)):
        write_json(Path(str(path) + ".processing.json"), {
            "file": rel(path), "sha256": sha(path), "formalAsset": False,
            "operation": "premultiplied_alpha_downsample_light_dark_review_contact",
            "previewCellSize": [size, size], "derivedFrom": [{"path": rel(formal_path), "sha256": processing["sha256"]}],
            "artAcceptance": "candidate_pending_user_review",
        })
    write_json(report_path, {
        "stagedAt": recorded_at, "entityId": entity_id, "assetId": row["id"],
        "artAcceptance": "candidate_pending_user_review", "visualReview": None,
        "userReview": {"status": "not_confirmed", "reviewerType": None, "evidence": None},
        "candidate": processing, "processingRecord": rel(processing_path),
        "reviewChecklist": ["View native source and both light/dark previews", "Compare identity and hand ownership with approved card art",
                            "Inspect anatomy, complete silhouette, alpha edges and 256px readability", "Measure a per-entity animation root separately"],
        "sharedIndexesModified": False, "allGameArtComplete": False,
    })
    return {"entityId": entity_id, "formalCandidate": rel(formal_path), "qaRecord": rel(report_path),
            "canvas": list(output.size), "sourceScale": 1, "artAcceptance": "candidate_pending_user_review", "warnings": warnings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entityId")
    parser.add_argument("source", help="Source PNG path inside this repository")
    parser.add_argument("--clean-alpha-le8", action="store_true", help="Explicitly set source alpha values <= 8 to 0; default preserves alpha")
    from review_batch_utils import batch_date
    parser.add_argument("--batch-date", default="20261111", type=batch_date)
    parser.add_argument('--candidate-version', type=int, default=1, help='Preserve older candidate pixels and allocate a versioned formal filename')
    args = parser.parse_args()
    try:
        result = stage(args.entityId, args.source, args.clean_alpha_le8, ROOT / f"qa/continuation-{args.batch_date}", args.candidate_version)
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as error:
        parser.exit(1, f"error: {error}\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
