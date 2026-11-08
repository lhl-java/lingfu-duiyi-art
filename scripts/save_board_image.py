"""Copy one built-in generated plate and write truthful per-image provenance."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, hashlib, json, shutil
from PIL import Image

p = argparse.ArgumentParser()
p.add_argument("--source", required=True)
p.add_argument("--id", required=True)
p.add_argument("--name", required=True)
p.add_argument("--receipt", required=True)
args = p.parse_args()
root = Path(__file__).resolve().parents[1]
source = Path(args.source)
destination = root / "art/scenes" / f"{args.id}-background-v1.png"
if destination.exists():
    raise SystemExit("Destination already exists; do not overwrite")
shutil.copy2(source, destination)
digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
with Image.open(destination) as image:
    width, height, mode = image.width, image.height, image.mode
    info_keys = list(image.info.keys())
config = json.loads((root / "config/image-generation.json").read_text(encoding="utf-8-sig"))
refs = []
for file in ("references/art/mail-ui.png", "references/art/team-ui.png"):
    refs.append({"path": file, "sha256": digest(root / file), "role": "style only; no UI, text, characters or night lighting copied"})
record = {
    "schema": "lingfu-duiyi.image-generation.v1", "file": destination.relative_to(root).as_posix(),
    "assetId": args.id + "-background", "sceneName": args.name,
    "sha256": digest(destination), "generatedAt": datetime.now(timezone.utc).isoformat(),
    "native": {"width": width, "height": height, "format": "PNG", "mode": mode},
    "export": {"width": width, "height": height, "operation": "byte copy only; no crop, scale or upscale"},
    "tool": "image_gen.imagegen", "route": "builtin", "art_source": "host_image",
    "configSnapshot": config,
    "submittedParameters": {"model": None, "quality": None, "transparent_background": False, "promptFile": f"prompts/{args.id}-background-v1.txt", "referenced_image_paths": [str(root / r["path"]) for r in refs]},
    "actualModel": None, "actualQuality": None,
    "unverifiedReason": "宿主管理，工具没有model/quality选择器，结果未披露可核实的实际型号和质量。",
    "references": refs,
    "evidence": {"toolReceipt": args.receipt, "builtinOutputPath": str(source), "pngMetadataKeys": info_keys},
    "acceptance": {"technical": "native file copied; dimensions checked", "visual": "pending_review", "Unity": "not_tested"},
    "deliveryScope": "background plate only; foreground, props, interactive table layers and runtime are not supplied by this image",
}
record_path = destination.with_suffix(destination.suffix + ".generation.json")
record_path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"path": str(destination), "width": width, "height": height, "sha256": record["sha256"], "record": str(record_path)}, ensure_ascii=False))
