"""Complete three hero source fields in the same authorized reconciliation."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
file=ROOT/"records/art-inventory.json"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
marker_file=ROOT/"records/inventory-reconciliation-20261029.json"
marker=json.loads(marker_file.read_text(encoding="utf-8"))
if marker.get("heroProvenanceCorrection"):raise SystemExit("Already completed; preserve newer inventory")
assert marker["outputInventorySha256"]==sha(file),"Inventory changed; stop instead of overwriting newer coordination"
data=json.loads(file.read_text(encoding="utf-8"))
for i in range(1,4):
    entity=f"hero-{i:02d}"
    row=next(r for r in data["items"] if r["id"]=="master-"+entity)
    source=f"art/characters/{entity}-master-v1.png"
    formal=f"delivery/characters/{entity}/master.png"
    source_record=source+".generation.json"
    formal_record=formal+".generation.json"
    formal_metadata=json.loads((ROOT/formal_record).read_text(encoding="utf-8"))
    assert formal_metadata["operation"]=="byte_identical_formal_copy"
    assert sha(ROOT/source)==sha(ROOT/formal)==formal_metadata["sha256"]
    row["specification"]["actualNativeCanvas"]=[1254,1254]
    row["specification"]["actualNativeSourceCanvases"]=[[1254,1254]]
    row["generationRecord"]=source_record
    row["generationRecords"]=[source_record]
    row["processingRecord"]=formal_record
    row["processingRecordNamingNote"]="现有正式副本使用.generation.json文件名，但operation明确为byte_identical_formal_copy；仅追溯母图，不计作第二次生图。"
    row["previewPath"]=f"previews/{entity}-master-light-dark.png"
    v=row["variants"][0]
    v["generationRecord"]=source_record;v["generationRecords"]=[source_record];v["processingRecord"]=formal_record
file.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
marker["outputInventorySha256"]=sha(file)
marker["heroProvenanceCorrection"]={"at":datetime.now(timezone.utc).isoformat(),"reason":"正式英雄副本沿用了.generation.json命名但operation为byte copy，去除重复原画计数并填入真实1254方母图来源与预览，不修改图片。","rows":[f"master-hero-{i:02d}" for i in range(1,4)]}
marker_file.write_text(json.dumps(marker,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
qa_path=ROOT/"qa/inventory-reconciliation-20261029.json"
qa=json.loads(qa_path.read_text(encoding="utf-8"));qa["outputInventorySha256"]=sha(file);qa["heroProvenanceCorrection"]=marker["heroProvenanceCorrection"]
qa_path.write_text(json.dumps(qa,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"completedHeroNativeAndSourceFields":3,"actualNativeCanvas":[1254,1254],"formalCopyNotNewGeneration":True}))
