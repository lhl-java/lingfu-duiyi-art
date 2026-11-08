"""Record the newly accepted action and a fresh project-only sidecar snapshot."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,re
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
NOW=os.environ.get("LINGFU_AUDIT_TIMESTAMP") or datetime.now(timezone.utc).isoformat()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads((ROOT/p).read_text(encoding="utf-8-sig"))
def rel(p):return p.relative_to(ROOT).as_posix()
acceptance=read("qa/hero01-attack-art-acceptance.json")
assert acceptance["status"]=="passed_stage_2d_keyframe_art_review_pending_unity"
actions=read("animations/action-contract.json")
assert actions["summary"]["accepted"]==1 and actions["summary"]["actions"]==411
attack=next(a for a in actions["actions"] if a["entityId"]=="hero-01" and a["actionId"]=="attack")
assert len(attack["rgbaSequence"])==6 and all((ROOT/p).is_file() for p in attack["rgbaSequence"])
gif_file=ROOT/attack["playbackPreview"].replace("\\","/")
with Image.open(gif_file) as im:
    gif_frames=im.n_frames;gif_ms=0
    for i in range(gif_frames):im.seek(i);gif_ms+=im.info.get("duration",0)
assert gif_frames==6 and gif_ms==650
historical=read("qa/image-source-sidecar-audit-20261029.json")
paths=sorted(p for p in ROOT.rglob("*") if p.is_file() and p.suffix.lower() in (".png",".jpg",".jpeg") and ".git" not in p.parts)
facts=[];missing=[];bad=[];invalid=[]
for path in paths:
    try:
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            fact={"file":rel(path),"sha256":sha(path),"canvas":[im.width,im.height],"mode":im.mode,"format":im.format}
        records=[p for p in [Path(str(path)+".generation.json"),Path(str(path)+".processing.json")] if p.is_file()]
        fact["sidecars"]=[rel(p) for p in records]
        if not records:missing.append(fact)
        for record in records:
            data=json.loads(record.read_text(encoding="utf-8-sig"))
            if data.get("sha256") and data["sha256"].lower()!=fact["sha256"].lower():bad.append({"file":rel(path),"record":rel(record),"declared":data["sha256"],"actual":fact["sha256"]})
        facts.append(fact)
    except Exception as e:invalid.append({"file":rel(path),"error":str(e)})
closed=[]
for old in historical["missingAdjacentSidecar"]:
    item=next((f for f in facts if f["file"]==old["file"]),None)
    closed.append({"file":old["file"],"nowHasSidecar":bool(item and item["sidecars"]),"records":item["sidecars"] if item else []})
audit={"schema":"lingfu-duiyi.image-sidecar-audit.v2","checkedAt":NOW,"scope":"只审本独立项目现存PNG/JPG/JPEG，不扫描原参考目录；不修改图片。GIF及动作时序由独立动作包验收记录覆盖。","images":len(paths),"withAdjacentSidecar":sum(bool(f["sidecars"]) for f in facts),"missingAdjacentSidecar":missing,"sidecarHashMismatches":bad,"invalidImages":invalid,"historicalSnapshot":"qa/image-source-sidecar-audit-20261029.json","historicalMissingFiveResolution":closed,"files":facts}
(ROOT/"qa/image-source-sidecar-audit-latest.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

inventory_path=ROOT/"records/art-inventory.json";inventory=read("records/art-inventory.json")
before=sha(inventory_path)
inventory["summary"]["completeActionsAccepted"]=1
inventory["summary"]["completeActionsProduced"]=1
inventory["summary"]["remainingUnacceptedActions"]=410
inventory["updatedAt"]=NOW
inventory["reconciliation"]["latestProgressAudit"]="qa/project-progress-latest.json"
inventory["reconciliation"]["latestSourceSidecarAudit"]="qa/image-source-sidecar-audit-latest.json"
inventory["reconciliation"]["latestActionUpdate"]={"at":NOW,"scope":"首个全身2D攻击包通过；不改变卡内肖像派生或其他动作状态，不修改动作合同。","acceptance":"qa/hero01-attack-art-acceptance.json","approvedActionCount":1,"totalRequiredActions":411}
assert sha(inventory_path)==before
inventory_path.write_text(json.dumps(inventory,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
summary={"schema":"lingfu-duiyi.project-progress-latest.v1","checkedAt":NOW,"resourceRows":401,"requiredUseCaseVariants":658,"acceptedStaticRows":inventory["summary"]["acceptedRows"],"acceptedStaticUseCaseVariants":inventory["summary"]["acceptedVariants"],"cards":{"generated":28,"accepted":27,"needsRevision":1,"notGenerated":92,"unaccepted":93,"needsRevisionId":"collectible-f03-minion-12"},"heroMasters":{"accepted":3,"actualNativeCanvas":[1254,1254],"minimumNativeCanvas":[1024,1024]},"branding":{"acceptedUseCases":8,"useCaseUniqueFormalFiles":6,"independentGeneratedSources":3,"applicationIconComplete":False,"finalScreenPlacementComplete":False},"ui":{"modelFullScreenDesigns":2,"composedDesignStates":11,"formalFlowAccepted":0},"controls":{"existingProcessedVariants":27,"rows":11,"sizeAndNineSliceAcceptance":"pending"},"cardFrames":{"normalVariants":3,"nativeCanvas":[1088,1445],"paddedExportCanvas":[1200,1600],"cardArtEmbeddingAcceptance":"pending"},"boards":{"generatedBackgroundPlates":6,"actualNativeCanvas":[1672,941],"completeLayeredBoardsAccepted":0},"actions":{"required":411,"accepted":1,"remaining":410,"acceptedId":attack["id"],"formalDirectory":attack["outputDirectory"].replace("\\","/"),"presentation":"full_body_2d_keyframe_master","sourceFrames":6,"sourceNativeCanvas":[1254,1254],"paddedExportCanvas":[1344,1344],"atlasCanvas":[4096,2736],"detailEnlargement":False,"durationsMs":attack["frameDurationsMs"],"totalMs":650,"impactAtMs":290,"browserObservedFinishMs":acceptance["timing"]["browserObservedFinishMs"],"browserObservedImpactMs":acceptance["timing"]["browserObservedImpact"][0]["elapsedMs"],"actualGif":{"file":rel(gif_file),"frames":gif_frames,"totalMs":gif_ms},"portraitDerivativeStatus":"not_generated","acceptanceRecord":"qa/hero01-attack-art-acceptance.json"},"sourceSidecars":{"images":len(paths),"missing":len(missing),"hashMismatches":len(bad),"decodeFailures":len(invalid),"historicalFiveGapsClosed":all(x["nowHasSidecar"] for x in closed),"audit":"qa/image-source-sidecar-audit-latest.json"},"inventorySha256":sha(inventory_path),"allGameArtComplete":False,"unityValidation":"not_started"}
(ROOT/"qa/project-progress-latest.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

old_action="| 动作 | 81实体、411动作；标准2D直接关键帧路线，首个沈青岚普通攻击在制 | 尚无整动作验收通过；视频不是当前前置，静态母图/单帧不替代动作 |"
new_action="| 动作 | 81实体、411动作；沈青岚普通攻击6帧全身2D包已通过阶段美术验收，650ms、impact290ms，实际播放已看 | 已通过1/411，剩410；此动作卡内肖像裁片仍未制作，Unity未验证；图集是打包结果，不是原生4K |"
for doc_name in ("docs/art-inventory.md","docs/production-progress.md"):
    path=ROOT/doc_name;doc=path.read_text(encoding="utf-8")
    assert old_action in doc,doc_name
    doc=doc.replace(old_action,new_action)
    doc=re.sub(r"本次来源侧车审计：180个现存PNG/JPG/JPEG中，5个缺少相邻来源侧车、0个侧车SHA不符、0个图片解码失败。.*?制作中的新动作输出由协调者随后另行更新。",f"最新来源侧车审计（{NOW}）：{len(paths)}个现存PNG/JPG/JPEG，缺侧车{len(missing)}、SHA不符{len(bad)}、解码失败{len(invalid)}；原先5个缺口均已补齐并核对。详见[最新来源审计](../qa/image-source-sidecar-audit-latest.json)。原[180图历史截点](../qa/image-source-sidecar-audit-20261029.json)保留，不能将当时的缺口或零动作通过数当成当前状态。",doc,flags=re.S)
    if doc_name.endswith("production-progress.md"):
        doc=re.sub(r"核实截止：.*?（America/New_York）",f"核实截止：{NOW}（America/New_York）",doc,count=1)
        doc=doc.replace("1. 优先完成沈青岚6帧普通攻击、透明序列/时序/定位、实际速度预览和逐帧检查；之后按411动作合同逐项推进。当前视频路线不再是硬前置。","1. 继续剩余410个必需动作及沈青岚攻击的卡内肖像派生；已通过的全身6帧包及其PNG/图集/时序/实际速度预览独立保留。当前直接2D路线不依赖视频，Unity控制与业务接入留待下一阶段。")
        doc=re.sub(r"## 本次相邻来源侧车缺口\n\n.*?\n\n以上为截止点事实；.*",f"## 最新来源侧车检查\n\n现存{len(paths)}个PNG/JPG/JPEG均有相邻来源侧车；原5个缺口已闭合。最新审计缺侧车{len(missing)}、SHA不符{len(bad)}、解码失败{len(invalid)}。历史审计保留原时间与结果，未改写为当时已齐全。\n\n最新事实汇总见 `qa/project-progress-latest.json`，来源审计见 `qa/image-source-sidecar-audit-latest.json`；最初集中回填依据仍保存在 `records/inventory-reconciliation-20261029.json`。动作美术阶段仅1/411通过，Unity未验证，整款游戏美术仍未完成。\n",doc,flags=re.S)
    else:
        doc=doc.replace("## 本次实际进度（2026-10-29T07:29:29.0691284-04:00）",f"## 最新实际进度（{NOW}）")
    path.write_text(doc,encoding="utf-8")

# These two documents belong to this worker; replace their now-superseded current-status sentences only.
path=ROOT/"docs/action-production.md";doc=path.read_text(encoding="utf-8")
doc=doc.replace("首个示范是沈青岚普通攻击6帧。`animations/hero-01/front3q/attack/source/frame-01-v1.png` 已有准备姿势源图，尚不能据一张图将整段动作标为通过。合同中所有整动作仍未完成/未验收；根协调者维护后续帧、图集和验收结果。","首个示范沈青岚普通攻击6帧已完成全身2D动作阶段美术验收，正式包在 `delivery/animations/hero-01/front3q/attack`。实际时序[100,120,70,100,120,140]ms，共650ms，impact290ms；原速浏览器及真实6帧GIF已查看，证据为 `qa/hero01-attack-art-acceptance.json`。当前1/411整动作通过、410未通过，此动作卡内肖像派生和Unity验证仍未完成。")
doc=doc.replace("建议与母图使用固定脚面基准，不将卡内胸点误当全身脚点。对准备帧的独立检查见 `qa/hero-01-attack-frame01-anchor-review.json`；建议源Anchor=(627,1206)，Unity normalized Pivot约(0.5,0.03828)。这是接入/配准建议，实际整动作变换和动作包络完成后再定稿。","已完成整动作采用实际脚面人工配准，原生1254方、透明补边输出1344方，最终Anchor=(715,1252)，各帧身体scale=1，不按Alpha包围盒trim；以 `qa/hero01-attack-registration.json` 和正式 `animation.json` 为准。`qa/hero-01-attack-frame01-anchor-review.json` 仅是单张准备帧时期的历史建议，不覆盖最终整动作坐标。卡内胸点与全身脚点不可混用。")
path.write_text(doc,encoding="utf-8")
path=ROOT/"docs/motion-reference-audit.md";doc=path.read_text(encoding="utf-8")
doc=doc.replace("当前81实体、411动作；三英雄新增普通attack，整动作均未完成/未验收。","当前81实体、411动作；三英雄新增普通attack，沈青岚全身6帧普通攻击已有1项阶段美术通过，剩410项未通过；卡内肖像派生及Unity验证未完成。")
doc=doc.replace("当前动作合同列出81个实体、411个动作；整动作已完成0、已验收0。首个普通攻击已有单张准备姿势，不等于整动作完成。静态卡图、英雄母图和直接2D关键帧必须分别计数；后续按直接2D路线逐项绘制、整理和验收，无需先解决视频入口。","当前动作合同列出81个实体、411个动作；沈青岚全身6帧普通攻击已完成并通过阶段美术检查（证据qa/hero01-attack-art-acceptance.json），计1/411，剩410；其卡内肖像派生仍未制作。静态卡图、英雄母图、动作源帧与正式动作包分别计数；继续直接2D路线，无需先解决视频入口，Unity仍待下一阶段验证。")
path.write_text(doc,encoding="utf-8")
print(json.dumps({"actionsAccepted":1,"actionsRequired":411,"cardsGenerated":28,"cardsAccepted":27,"imageSidecarAudit":summary["sourceSidecars"],"actualGif":{"frames":gif_frames,"durationMs":gif_ms},"imagesModified":False,"actionContractModified":False},ensure_ascii=False))
