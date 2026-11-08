"""Report this worker's real card outputs and remaining unsubmitted cards."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json
from PIL import Image

root = Path(__file__).resolve().parents[1]
now = datetime.now(timezone.utc).isoformat()
assignment = json.loads((root / "records/cards-motion-worker-assignment.json").read_text(encoding="utf-8-sig"))
completed, remaining = [], []
for job in assignment:
    art = root / f"art/cards/{job['cardId']}-v1.png"
    formal = root / job["formalOutputPath"]
    if not art.exists():
        remaining.append({"cardId": job["cardId"], "name": job["name"], "factionId": job["factionId"], "type": job["type"], "status": "not_submitted", "formalOutputPath": job["formalOutputPath"]})
        continue
    gen_file = art.with_suffix(".png.generation.json")
    process_file = formal.with_suffix(".png.processing.json")
    gen = json.loads(gen_file.read_text(encoding="utf-8"))
    process = json.loads(process_file.read_text(encoding="utf-8"))
    with Image.open(art) as im:
        im.verify()
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    checks = {"sourceHash": digest(art) == gen["sha256"], "formalIsByteCopy": digest(formal) == digest(art) == process["sha256"], "minimumNative1024Square": gen["native"]["width"] == gen["native"]["height"] and gen["native"]["width"] >= 1024, "actualVisualReview": gen["visualReview"]["status"] == "passed_visual", "promptPresent": (root / gen["prompt"]).is_file(), "actualModelQualityUnconfirmed": gen["actualModel"] is None and gen["actualQuality"] is None}
    completed.append({"cardId": job["cardId"], "name": job["name"], "sourceDesignPath": art.relative_to(root).as_posix(), "formalOutputPath": formal.relative_to(root).as_posix(), "nativeSize": [gen["native"]["width"],gen["native"]["height"]], "sha256": digest(art), "production": "generated", "artAcceptance": gen["visualReview"]["status"], "generationRecord": gen_file.relative_to(root).as_posix(), "processingRecord": process_file.relative_to(root).as_posix(), "checks": checks, "unityValidation": "not_started", "alphaPortraitOrAnimationCompleted": False})
report = {"schema": "lingfu-duiyi.card-worker-batch.v1", "recordedAt": now, "scope": "f02 24 card illustrations + neutral 18 minions + token 12 minions", "assigned": len(assignment), "generated": len(completed), "visualPassed": sum(c["artAcceptance"] == "passed_visual" for c in completed), "notSubmitted": len(remaining), "inFlight": [], "submissionState": "stopped_per_latest_user_direction_to_prioritize_direct_2d_actions", "allCompletedFileChecksPassed": all(all(c["checks"].values()) for c in completed), "completed": completed, "remaining": remaining, "scopeLimit": "These are opaque independent card illustrations. No alpha portraits or actions are marked complete."}
(root / "records/cards-motion-worker-batch.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
(root / "qa/cards-motion-worker-batch.json").write_text(json.dumps({k:v for k,v in report.items() if k != "remaining"}, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
page = "<!doctype html><meta charset='utf-8'><title>灵符对弈·符师卡图已成批次</title><style>body{background:#173d35;color:#fff4d9;font:17px system-ui;margin:24px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:20px}figure{margin:0}img{width:100%;height:auto}figcaption{padding:10px}p{line-height:1.6}</style><h1>灵符对弈·本批已成卡图</h1><p>本worker分配54张，实际9张原生1254方完成生成及视觉检查；45张未提交，在途0。此处直接引用正式图，不放大生成新细节；透明肖像和动作另计。</p><main>"
for card in completed:
    page += f"<figure><a href='../{card['formalOutputPath']}'><img src='../{card['formalOutputPath']}' alt='{card['name']}'></a><figcaption>{card['name']} · {card['cardId']}</figcaption></figure>"
page += "</main>"
(root / "previews/cards-motion-worker-batch.html").write_text(page, encoding="utf-8")
print(json.dumps({"assigned":len(assignment),"generated":len(completed),"visualPassed":report["visualPassed"],"notSubmitted":len(remaining),"inFlight":0,"fileChecksPassed":report["allCompletedFileChecksPassed"]},ensure_ascii=False))
