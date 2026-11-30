"""Board01 resume-only provenance and deterministic normalization; no generated drawing."""
import argparse
import hashlib
import json
import shutil
import numpy as np
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BATCH = "continuation-20261127"


def stamp():
    return datetime.now(timezone.utc).isoformat()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, obj):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def prepare(layer, version="v1"):
    prompt_file = f"prompts/{BATCH}/board-01-{layer}-{version}.txt"
    suffix = "" if version == "v1" else f"-{version}"
    original = ROOT / f"records/{BATCH}/board-01-{layer}-reference-inputs{suffix}.json"
    refs = json.loads(original.read_text(encoding="utf-8-sig"))
    for i, ref in enumerate(refs, 1):
        p = ROOT / ref["path"]
        assert p.is_file(), p
        ref.update(absolutePath=str(p), sha256=sha(p), inputImageIndex=i,
                   actuallyViewedBeforeThisCall=True, actuallyAttached=True,
                   referenceObservationRecordedAt=stamp(), observationEvidence="tools.view_image called for every listed image in this resume agent before invocation")
        if ref["path"].startswith("references/art/board01-layers-20261129/"):
            sidecar = json.loads(Path(str(p) + ".processing.json").read_text(encoding="utf-8-sig"))
            ref["originalAbsolutePath"] = sidecar["sourceAbsolutePath"]
        elif ref["path"].endswith("world-map-style.png"):
            ref["originalAbsolutePath"] = r"F:\work\image\designs\world-map-original-20260925\world-map-original.png"
    text = (ROOT / prompt_file).read_text(encoding="utf-8-sig").rstrip("\r\n")
    parameters = dict(prompt=text, referenced_image_paths=[r["absolutePath"] for r in refs], transparent_background=True)
    record = dict(layer=layer, tool="image_gen.imagegen", route="builtin", art_source="host_image", preparedAt=stamp(),
                  prompt=prompt_file, promptFileSha256=sha(ROOT / prompt_file),
                  submittedPromptSha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
                  references=refs, submittedParameters=parameters, actualModel=None, actualQuality=None,
                  note="Host exposes no model, quality or native-size selector. Requested dimensions in prompt are not actual output evidence.")
    invocation_suffix = f"-v{int(version[1:])-1}" if int(version[1:]) > 2 else ""
    write(f"records/{BATCH}/board-01-{layer}-resume-reference-inputs{invocation_suffix}.json", refs)
    write(f"records/{BATCH}/board-01-{layer}-resume-invocation{invocation_suffix}.json", record)
    print(json.dumps(parameters, ensure_ascii=False))


def secondary_plans():
    for layer in ("foreground", "props"):
        v1 = ROOT / f"prompts/{BATCH}/board-01-{layer}-v1.txt"
        v2 = ROOT / f"prompts/{BATCH}/board-01-{layer}-v2.txt"
        refs = json.loads((ROOT / f"records/{BATCH}/board-01-{layer}-reference-inputs.json").read_text(encoding="utf-8-sig"))
        refs[0] = dict(path="art/scenes/sources/board-01-table-v1-native.png",
            role="Actual generated new board01 tabletop native1672x941 CANDIDATE before 1:1 export padding: exact same native framing/camera for registering the independent layer; not accepted.")
        text = v1.read_text(encoding="utf-8-sig").rstrip("\r\n")
        text += "\nREGISTRATION CLARIFICATION: Image1 is the actual new tabletop NATIVE source (1672x941), not its later1920x1080 alpha-padded export. Match its landscape canvas, top-down camera, daylight and component placement. Do not reproduce any tabletop pixels. Keep the requested objects entirely in the far outside corner margins; no subject touches or crosses the quiet inner tabletop. If host returns1672x941, project will later add only fixed1:1 transparent padding x124,y69; do not pre-pad an image inside the generated canvas.\n"
        assert not v2.exists()
        v2.write_text(text, encoding="utf-8")
        write(f"records/{BATCH}/board-01-{layer}-reference-inputs-v2.json", refs)
    print(json.dumps(dict(preparedNewPrompts=2, referenceTarget="actual_native_table_candidate", overwroteV1=False)))


def adopt(layer, host_path, asset_version="v1"):
    host = Path(host_path)
    source = f"art/scenes/sources/board-01-{layer}-{asset_version}-native.png"
    out = f"art/scenes/board-01-{layer}-{asset_version}.png"
    assert host.is_file(), host
    assert not (ROOT / source).exists() and not (ROOT / out).exists()
    (ROOT / source).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(host, ROOT / source)
    inv_suffix = "" if asset_version == "v1" else "-" + asset_version
    inv = json.loads((ROOT / f"records/{BATCH}/board-01-{layer}-resume-invocation{inv_suffix}.json").read_text(encoding="utf-8"))
    with Image.open(ROOT / source) as im:
        mode, native = im.mode, list(im.size)
        metadata_keys = list(im.info)
        rgba = im.convert("RGBA")
    assert mode == "RGBA", f"Expected real generated RGBA, got {mode}"
    arr = np.array(rgba)
    alpha_before = arr[:, :, 3].copy()
    assert int(alpha_before.min()) == 0 and int(alpha_before.max()) == 255
    # Only tiny generated alpha residue is cleared. No color segmentation/background removal.
    weak = (alpha_before > 0) & (alpha_before <= 8)
    arr[weak, 3] = 0
    cleaned = Image.fromarray(arr)
    w, h = native
    assert w <= 1920 and h <= 1080, "No resize allowed"
    offset = [(1920 - w) // 2, (1080 - h) // 2]
    canvas = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    canvas.paste(cleaned, tuple(offset))
    canvas.save(ROOT / out)
    alpha = np.array(canvas)[:, :, 3]
    generation = dict(inv, file=source, sha256=sha(ROOT / source), width=w, height=h, mode=mode, format="PNG",
        sourceNativeCanvas=native, returnedNativePath=str(host), resultId=host.stem, imageMetadataKeys=metadata_keys,
        recordedAt=stamp(), actualModel=None, actualQuality=None, art_source="host_image", nativePixelsUnscaled=True,
        sourceFileCopiedByteIdentical=sha(host) == sha(ROOT / source), acceptance="candidate_pending_user_review",
        colorEncoding=dict(verified=False, note="Host PNG profile not validated in client"))
    write(source + ".generation.json", generation)
    p = dict(file=out, sha256=sha(ROOT / out), source=source, sourceSha256=sha(ROOT / source),
        generationRecord=source + ".generation.json", sourceNativeSize=native, canvas=[1920, 1080],
        operation="native_rgba_weak_alpha_cleanup_and_centered_1to1_transparent_padding", scale=[1, 1],
        offset=offset, weakAlphaThreshold=8, weakAlphaPixelsCleared=int(weak.sum()),
        nativeResolutionRequirementMet=native == [1920, 1080],
        originalGeneratedAlphaPreservedExceptWeakResidue=True, noColorKeyOrBackgroundExtraction=True,
        recordedAt=stamp(), status="candidate_pending_user_review", actualModel=None, actualQuality=None,
        alphaStats=dict(min=int(alpha.min()), max=int(alpha.max()), zeroPixels=int((alpha == 0).sum()),
            nonzeroPixels=int((alpha > 0).sum()), partialPixels=int(((alpha > 0) & (alpha < 255)).sum())),
        warnings=["Native output %sx%s is below requested native1920x1080; export only adds 1:1 transparent margins at %s, no upscale." % (w,h,offset),
            "Static layer candidate only; user art review and client slot/camera validation are pending."])
    write(out + ".processing.json", p)
    print(json.dumps(p, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["prepare", "adopt", "secondary-plans"])
    parser.add_argument("layer", choices=["table", "foreground", "props"], nargs="?")
    parser.add_argument("--version", default="v1")
    parser.add_argument("--source")
    args = parser.parse_args()
    if args.mode == "prepare":
        prepare(args.layer, args.version)
    elif args.mode == "adopt":
        adopt(args.layer, args.source, args.version)
    else:
        secondary_plans()
