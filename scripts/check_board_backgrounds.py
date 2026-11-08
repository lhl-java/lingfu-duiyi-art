"""Check six generated native plates and preserve limited visual-review conclusions."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json
from PIL import Image

root = Path(__file__).resolve().parents[1]
observations = {
    "board-01": "日景道院边缘、远山云海、米白大面积静面，无人物文字卡槽。边缘树影存在，中央留白清楚。",
    "board-02": "外围桃花、右上石桥与溪水、中央石面无水体和大物件；低对比石缝与云纹边饰存在。",
    "board-03": "竹林、左上丹炉、右上丹房与瓶罐集中外围；丹炉烟气未进入中央，近边缘有竹叶影。",
    "board-04": "云台、边缘青玉晶簇和道阁、浅青灰石面；无中心雷电或符阵、无夜景。",
    "board-05": "霜松、雪山与边缘剑架、玉绿屋檐；积雪留在外围，中央石地无障碍物。",
    "board-06": "边缘金玉浑仪和葫芦、明亮云海、安静米白中央面；无夜空星河或中心法阵。",
}
entries = []
for i in range(1, 7):
    asset = f"board-{i:02d}"
    path = root / f"art/scenes/{asset}-background-v1.png"
    record_path = path.with_suffix(".png.generation.json")
    record = json.loads(record_path.read_text(encoding="utf-8"))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    with Image.open(path) as image:
        image.verify()
    with Image.open(path) as image:
        width, height = image.size
        mode = image.mode
    visual = {"status": "reviewed_basic_style_and_clearance", "method": "实际查看每次内置工具返回的完整原生成图", "observation": observations[asset], "fullCardOverlayTest": "not_done", "Unity": "not_tested"}
    dimensions_ok = width >= 1920 and height >= 1080
    technical = {"pngDecodable": True, "hashMatchesRecord": digest == record["sha256"], "promptExists": (root / f"prompts/{asset}-background-v1.txt").is_file(), "actualNativeSize": [width, height], "mode": mode, "requestedNativeMinimum": [1920, 1080], "nativeMinimumMet": dimensions_ok, "noUpscale": True}
    status = "pending_native_resolution_and_card_overlay_review" if not dimensions_ok else "pending_card_overlay_review"
    record["acceptance"] = {"technical": technical, "visual": visual, "overall": status}
    record["generatedAtEvidence"] = "在宿主生成完成并复制到项目时记录；宿主没有单独返回精确生成时间字段。"
    record["remaining"] = ["原生输出低于请求1920×1080，未放大；需按最终显示规格决定重绘或验收", "14灵侍及上下英雄/完整HUD叠放待核实", "独立foreground、props和table-layer未交付", "Unity导入及运行未验证"]
    record_path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    entries.append({"assetId": asset + "-background", "name": record["sceneName"], "path": path.relative_to(root).as_posix(), "sha256": digest, "status": status, "technical": technical, "visual": visual, "generationRecord": record_path.relative_to(root).as_posix()})
report = {"schema": "lingfu-duiyi.board-backgrounds-review.v1", "checkedAt": datetime.now(timezone.utc).isoformat(), "generatedBackgrounds": 6, "technicalFileChecksPassed": all(e["technical"]["hashMatchesRecord"] and e["technical"]["pngDecodable"] and e["technical"]["promptExists"] for e in entries), "nativeMinimumPassed": sum(e["technical"]["nativeMinimumMet"] for e in entries), "finalBoardPackagesAccepted": 0, "scope": "opaque static background plates only", "entries": entries}
(root / "qa/board-backgrounds-v1.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
html = "<!doctype html><html lang='zh-CN'><meta charset='utf-8'><meta name='viewport' content='width=device-width'><title>灵符对弈 · 六棋盘背景</title><style>body{background:#142f2b;color:#f4ecd9;font:18px system-ui;margin:28px}main{display:grid;gap:28px}figure{margin:0}img{display:block;max-width:100%;height:auto}figcaption{padding:12px 0}p{max-width:1000px;line-height:1.65}</style><h1>灵符对弈 · 六棋盘背景原生图</h1><p>本页直接显示原生背景，不增加美术像素。六图均为1672×941，低于请求的1920×1080，未放大。已查看画风与基础留白；完整卡牌叠放、独立图层和Unity运行尚未验收。</p><main>"
for entry in entries:
    html += f"<figure><a href='../{entry['path']}'><img src='../{entry['path']}' alt='{entry['name']}'></a><figcaption>{entry['assetId']} · {entry['name']} · 原生1672×941 · 仅静态背景</figcaption></figure>"
html += "</main></html>"
(root / "previews/board-backgrounds-v1.html").write_text(html, encoding="utf-8")
print(json.dumps({"generated": 6, "fileChecksPassed": report["technicalFileChecksPassed"], "nativeMinimumPassed": report["nativeMinimumPassed"], "acceptedFinalBoardPackages": 0}, ensure_ascii=False))
