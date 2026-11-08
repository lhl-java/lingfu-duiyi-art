"""Read current rules and record their hashes before one new image call."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, hashlib, json

root = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser()
p.add_argument("--id", required=True)
args = p.parse_args()
paths = [root.parent / "AGENTS.md", root.parent / "docs/IMAGE_MODEL_POLICY.md", root / "config/image-generation.json"]
files = []
for path in paths:
    content = path.read_text(encoding="utf-8-sig")
    files.append({"path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "charactersRead": len(content)})
record = {"schema": "lingfu-duiyi.pre-generation-read.v1", "at": datetime.now(timezone.utc).isoformat(), "assetId": args.id, "files": files, "configuration": json.loads(paths[2].read_text(encoding="utf-8-sig")), "scopeNote": "Only this independent project writable. Background plate; no inherited MMO tile/map production contract."}
(root / f"records/{args.id}-preflight.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"assetId": args.id, "read": files, "configuration": record["configuration"]}, ensure_ascii=True))
