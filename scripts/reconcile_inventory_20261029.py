"""One authorized, evidence-based inventory reconciliation. Never edits images."""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import argparse, hashlib, json, os
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
NOW = os.environ.get("LINGFU_AUDIT_TIMESTAMP") or datetime.now(timezone.utc).isoformat()
SHA = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def read(path): return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))
def rel(path): return path.relative_to(ROOT).as_posix()
def info(path):
    path = ROOT / path if not isinstance(path, Path) else path
    with Image.open(path) as im:
        result = {"file":rel(path),"sha256":SHA(path),"canvas":[im.width,im.height],"mode":im.mode,"format":im.format}
        if "A" in im.getbands(): result["alphaExtrema"] = list(im.getchannel("A").getextrema())
    return result
def sidecars(path):
    path = ROOT / path if not isinstance(path, Path) else path
    return [p for p in [Path(str(path)+".generation.json"),Path(str(path)+".processing.json")] if p.is_file()]
def provenance(path,seen=None):
    seen = set() if seen is None else seen
    path = ROOT / path if not isinstance(path, Path) else path
    if str(path) in seen: return []
    seen.add(str(path))
    if not path.is_file() or not path.is_relative_to(ROOT): return []
    result=[]
    for record in sidecars(path):
        data=json.loads(record.read_text(encoding="utf-8-sig"))
        is_copy_record="copy" in str(data.get("operation", "")).lower() and bool(data.get("derivedFrom"))
        if record.name.endswith(".generation.json") and not is_copy_record:
            result.append({"file":rel(path),"generationRecord":rel(record),"sha256":SHA(path),"nativeCanvas":info(path)["canvas"],"actualModel":data.get("actualModel"),"actualQuality":data.get("actualQuality")})
        parents=data.get("derivedFrom",[])
        if isinstance(parents,dict): parents=[parents]
        for parent in parents:
            source=parent.get("file",parent.get("path")) if isinstance(parent,dict) else parent
            if source:
                source_path=Path(source)
                if not source_path.is_absolute(): source_path=ROOT / source.replace("\\","/")
                result.extend(provenance(source_path,seen))
    return result

parser=argparse.ArgumentParser();parser.add_argument("--apply",action="store_true");args=parser.parse_args()
marker=ROOT / "records/inventory-reconciliation-20261029.json"
if args.apply and marker.exists(): raise SystemExit("Authorized one-time reconciliation already applied; do not overwrite newer inventory.")
inventory_path=ROOT / "records/art-inventory.json"
before_hash=SHA(inventory_path)
inventory=read("records/art-inventory.json")
rows={row["id"]:row for row in inventory["items"]}
changed=set(); observations=[]

def bind(row,variant,path,source=None,acceptance="in_review",production="generated",qa=None,scope=None,formal_exists=None):
    facts=info(path); records=sidecars(path); origins=provenance(path)
    variant.update({"production":production,"artAcceptance":acceptance,"unityValidation":"not_started","actualOutputPath":facts["file"],"actualCanvas":facts["canvas"],"sha256":facts["sha256"],"mode":facts["mode"],"generationRecord":origins[0]["generationRecord"] if len(origins)==1 else None,"generationRecords":[o["generationRecord"] for o in origins],"processingRecord":next((rel(p) for p in records if p.name.endswith(".processing.json")),None),"actualModel":None,"actualQuality":None,"modelQualityEvidence":"宿主管理返回未披露；加工文件仅追溯来源，不冒称新生成。","formalFileExists":bool(formal_exists if formal_exists is not None else (ROOT / variant["outputPath"]).is_file()),"updatedAt":NOW})
    if "alphaExtrema" in facts: variant["alphaExtrema"]=facts["alphaExtrema"]
    if qa: variant["qaEvidence"]=qa if isinstance(qa,list) else [qa]
    if scope: variant["scopeLimit"]=scope
    if source: row["sourceDesignPath"]=source
    row["specification"]["actualNativeCanvas"]=origins[0]["nativeCanvas"] if len(origins)==1 else None
    if origins: row["specification"]["actualNativeSourceCanvases"]=[o["nativeCanvas"] for o in origins]
    row["actualOutputCanvas"]=facts["canvas"]
    row["sha256"]=facts["sha256"]
    row["generationRecord"]=variant["generationRecord"]
    row["generationRecords"]=variant["generationRecords"]
    row["processingRecord"]=variant["processingRecord"]
    row["unityValidation"]="not_started"
    row["updatedAt"]=NOW
    if qa: row["qaEvidence"]=variant["qaEvidence"]
    changed.add(row["id"])
    return facts

# Cards: use each worker's actual review evidence, not only its total.
alchemy=read("records/card-batch-f03-neutral.json")
alchemy_by_id={item["cardId"]:item for item in alchemy["items"]}
card_details=[]
for row in inventory["items"]:
    if row["category"]!="card-art": continue
    card=row["card"]["cardId"]; source=f"art/cards/{card}-v1.png"; formal=row["formalOutputPath"]
    if not (ROOT / source).is_file(): continue
    assert (ROOT / formal).is_file(),formal
    gen=read(source+".generation.json")
    assert SHA(ROOT / source)==gen["sha256"]==SHA(ROOT / formal),card
    if row["card"]["factionId"]=="f03":
        review=alchemy_by_id[card]; approved=review["artAcceptance"]=="accepted_card_art"
        note=review.get("visualReviewNote","");qa="records/card-batch-f03-neutral.json"
    elif row["card"]["factionId"]=="f02":
        review=gen["visualReview"];approved=review["status"]=="passed_visual";note=review["observation"];qa="qa/cards-motion-worker-batch.json"
    else:
        approved=gen.get("acceptance")=="passed_static_card_art_review_pending_unity";note=gen.get("visualReview",{}).get("note","");qa=source+".generation.json"
    art_status="accepted" if approved else "needs_revision"
    variant=row["variants"][0]
    bind(row,variant,formal,source,art_status,"generated",qa,"仅独立卡面插画；透明战场肖像及动作另计。")
    row.update({"production":"generated","artAcceptance":art_status,"gaps":["待Unity下一阶段接入验证"] if approved else [note,"待返修后重新美术验收","待Unity下一阶段接入验证"],"visualReviewNote":note,"outputKind":{"source":"model_generated_standalone_card_art","formal":"byte_identical_copy"},"relatedPortraitStatus":"not_completed_by_card_art","relatedAnimationStatus":"not_completed_by_card_art"})
    card_details.append({"cardId":card,"name":row["name"],"status":art_status,"native":info(source)["canvas"],"sha256":row["sha256"]})
assert len(card_details)==28 and sum(c["status"]=="accepted" for c in card_details)==27

# Approved hero masters: explicitly correct the initial recommendation to the authorized 1024 minimum.
hero_batch=read("qa/hero-master-batch.json")
for hero in hero_batch["assets"]:
    row=rows["master-"+hero["entityId"]];qa=read(hero["qa"])
    assert qa["masterAcceptance"]=="passed" and SHA(ROOT / hero["source"])==hero["sha256"]
    assert info(hero["source"])["canvas"]==[1254,1254]
    spec=row["specification"]
    spec["initialRecommendedCanvas"]=[1536,1536];spec["requestedCanvas"]=[1024,1024];spec["minimumNativeCanvas"]=[1024,1024];spec["minNative"]=1024
    spec["revision"]={"date":NOW,"reason":"协调者确认最初制作授权为1024方；清单建立时1536方为后加推荐，不是用户硬性最低规格。现显式修订为原生最少1024方，实际1254方无放大；不称1536原生。","authorizedBy":"root coordination instruction 2026-10-29"}
    bind(row,row["variants"][0],hero["formal"],hero["source"],"accepted","generated",hero["qa"],"仅角色母图身份与静态边缘通过；头像、方向和动作不自动通过。")
    row.update({"production":"generated","artAcceptance":"accepted","previewPath":f"previews/{hero['entityId']}-master-light-dark.png","gaps":["待Unity下一阶段接入验证","动作与透明肖像各自独立制作验收"],"outputKind":{"source":"generated_original_master_still","formal":"byte_identical_copy"}})
    if "attack" not in row["actions"]: row["actions"].insert(row["actions"].index("cast"),"attack")

# Branding aliases are use cases, not independent generated originals.
logo_qa="qa/logo/logo-acceptance-clean-v1.json";assert read(logo_qa)["status"]=="passed_static_game_art_review_pending_unity_validation"
branding={"brand-001":"delivery/branding/logo-horizontal-light.png","brand-002":"delivery/branding/logo-horizontal-dark.png","brand-003":"delivery/branding/logo-compact-light.png","brand-004":"delivery/branding/logo-compact-dark.png","brand-005":"delivery/branding/logo-wordmark.png","brand-006":"delivery/branding/logo-wordmark.png","brand-007":"delivery/branding/logo-emblem.png","brand-008":"delivery/branding/logo-emblem.png"}
for identity,path in branding.items():
    row=rows[identity];old=row["formalOutputPath"]
    if old!=path:
        row["originalRequestedFormalOutputPath"]=old;row["formalOutputPath"]=path;row["variants"][0]["originalRequestedOutputPath"]=row["variants"][0]["outputPath"];row["variants"][0]["outputPath"]=path
        row["sharedArtworkUseCase"]="同一真实透明文件已通过深浅底检查，共用引用；不虚增独立字标/标志原画。"
    origins=provenance(path)
    bind(row,row["variants"][0],path,origins[0]["file"] if len(origins)==1 else None,"accepted","processed",logo_qa,"静态Logo/适配版；非完整启动登录加载画面，不代表Unity验证。")
    row.update({"production":"processed","artAcceptance":"accepted","gaps":["待Unity导入、过滤压缩和实际设备显示验证"],"outputKind":"processed_from_model_generated_branding_components","nativeGenerationCountClaim":False,"sourceDesignPaths":[o["file"] for o in origins]})
    if identity in ("brand-001","brand-002"): row["transparentPreferredOutputPath"]="delivery/branding/logo-horizontal.png"
    if identity in ("brand-003","brand-004"): row["transparentPreferredOutputPath"]="delivery/branding/logo-compact.png"
    if "transparentPreferredOutputPath" in row:
        row["alphaRequirementSatisfiedBy"]=row["transparentPreferredOutputPath"]
        row["backgroundAdaptationNote"]="本行深浅底文件为不透明适配展示；真实Alpha组合图另用transparentPreferredOutputPath，不将底色板冒充透明PNG。"
for number,name in [(10,"startup"),(11,"login"),(12,"loading")]:
    row=rows[f"brand-{number:03d}"];path=f"qa/logo/logo-placement-{name}-v1.png"
    if (ROOT / path).is_file():
        bind(row,row["variants"][0],path,None,"in_review","processed_design_only",logo_qa,"现存摆放示意；待最终启动/登录/加载背景落定，不是完整UI。",False)
        row.update({"production":"processed_design_only","artAcceptance":"in_review","previewPath":path,"gaps":["待最终完整画面摆放验收","正式目标文件尚未导出","待Unity验证"]})

# Reused control variants retain historical pixel/model evidence; no new AI generation claim.
reuse=read("records/ui-reuse.json");assert len(reuse["outputs"])==27
for output in reuse["outputs"]:
    row=rows[output["assetId"]];variant=next(v for v in row["variants"] if v["id"]==output["variantId"])
    assert SHA(ROOT / output["file"])==output["sha256"]
    bind(row,variant,output["file"],None,"visual_pass_pending_nineslice_size_review","processed","qa/ui-controls-reuse-contact.jpg","已实际查看复用控件联系表；未做本项目全尺寸拉伸、全部Border和Unity运行验收。")
    variant["sourcePixelCanvas"]=output["sourcePixelSize"];variant["processingOperation"]=output["operation"];variant["nineSliceBorderLBRTPixels"]=output["borderLeftBottomRightTop"]
    row["specification"]["nineSliceBorderLBRTPixels"]=output["borderLeftBottomRightTop"]
    row["specification"]["sourcePixelCanvas"]=output["sourcePixelSize"]
    row["sourceDesignPaths"]=[p["path"] for p in output["derivedFrom"]]
    row["sourceDesignPath"]=row["sourceDesignPaths"][0]
    row["outputKind"]="reference_pixel_reuse_and_tone_state_derivative"
    row["reviewEvidence"]={"kind":"coordinator_actual_contact_review_report","file":"qa/ui-controls-reuse-contact.jpg","scope":"27现存变体静态可读与风格已看；尺寸/九宫格/Unity仍待验证"}
    row["gaps"]=["待本项目目标尺寸与九宫格拉伸验收","尚无文件的其他状态继续未制作","待Unity下一阶段验证"]
for identity in {o["assetId"] for o in reuse["outputs"]}:
    row=rows[identity];n=sum(v["production"]!="not_started" for v in row["variants"])
    row["production"]="processed" if n==len(row["variants"]) else "partial_processed";row["artAcceptance"]="visual_pass_pending_nineslice_size_review"

# Three normal card frames: padded export is not native detail, and other states stay open.
for number,kind in [(1,"minion"),(2,"spell"),(3,"relic")]:
    row=rows[f"card-frame-{number:02d}"];source=f"art/cards/card-frame-{kind}-v1.png";formal=f"delivery/cards/components/frame-{kind}.png"
    variant=next(v for v in row["variants"] if v["state"]=="normal")
    variant["originalRequestedOutputPath"]=variant["outputPath"];variant["outputPath"]=formal
    bind(row,variant,formal,source,"visual_pass_pending_card_embed_review","processed",[f"qa/card-frame-{kind}-light.png",f"qa/card-frame-{kind}-dark.png"],"仅常态静态卡框；实际卡图嵌入、动态文字和其余状态未验收。")
    assert info(source)["canvas"]==[1088,1445] and info(formal)["canvas"]==[1200,1600]
    row.update({"production":"partial_processed","artAcceptance":"visual_pass_pending_card_embed_review","outputKind":"generated_frame_alpha_cleanup_and_transparent_padding","gaps":["待实际卡图嵌入和文字区域核对","selected/unplayable/targeted/locked四状态未制作","待Unity验证"]})
    row["specification"]["actualNativeCanvas"]=[1088,1445];row["specification"]["actualExportCanvas"]=[1200,1600]

# UI design outputs only: do not copy them into delivery or mark unmade states complete.
for identity,path,state in [("ui-008","art/ui/ui-008-main-lobby-v1.png","default"),("ui-021","art/ui/ui-021-battle-v1.png","player_turn")]:
    row=rows[identity];variant=next(v for v in row["variants"] if v["state"]==state)
    bind(row,variant,path,path,"pending_spec_and_flow_review","generated_design_only",path+".generation.json","1672×941整屏效果稿；未完成1920规格、全状态、独立控件/文本和流程验收。",False)
    row.update({"production":"partial_generated_design_only","artAcceptance":"pending_spec_and_flow_review","previewPath":path,"gaps":["待1920×1080规格验收或取得足够原生图","待全流程和其余状态","正式独立资源未由整屏图替代","待Unity验证"]})
composed_paths=sorted((ROOT / "art/ui/composed").glob("*.png"))
assert len(composed_paths)==11
composed_rows=set()
for path in composed_paths:
    identity,state=path.stem.split("--",1);row=rows[identity];variant=next(v for v in row["variants"] if v["state"]==state)
    bind(row,variant,rel(path),rel(path),"pending_spec_and_flow_review","processed_design_only",rel(path)+".processing.json","现有素材与原生文字的设计合成；不是新模型整屏或正式UI全流程通过。",False)
    row.update({"artAcceptance":"pending_spec_and_flow_review","previewPath":"previews/boot-ui-gallery.html" if (ROOT / "previews/boot-ui-gallery.html").exists() else rel(path),"gaps":["待1920规格与业务流程/交互验收","正式目标文件未由设计合成稿替代","待Unity验证"]})
    composed_rows.add(identity)
for identity in composed_rows:
    row=rows[identity];n=sum(v["production"]!="not_started" for v in row["variants"])
    row["production"]="processed_design_only" if n==len(row["variants"]) else "partial_processed_design_only"

# Six source background plates; no whole board package or missing layers claimed.
for number in range(1,7):
    row=rows[f"board-{number:02d}-background"];source=f"art/scenes/board-{number:02d}-background-v1.png"
    bind(row,row["variants"][0],source,source,"pending_native_resolution_and_layers","generated","qa/board-backgrounds-v1.json","仅不透明背景源图；1920原生、完整卡牌叠放及桌面/前景/道具分层待完成。",False)
    row.update({"production":"generated","artAcceptance":"pending_native_resolution_and_layers","previewPath":source,"gaps":["实际原生1672×941低于1920×1080目标，未放大","table/foreground/props独立资源未制作","待14灵侍+上下英雄及完整HUD叠放","正式分层棋盘包未验收","待Unity验证"]})

inventory["statusSemantics"].update({"processed":"复制/裁切/补边/合成/色调派生已落盘；不是新模型生成","partial_processed":"仅部分要求变体已加工，剩余状态仍未制作","generated_design_only":"模型生成的设计效果稿；不代表正式独立资源或流程验收","processed_design_only":"现存素材和文字合成的设计状态稿；不代表新模型生成或正式UI","partial_generated_design_only":"仅部分UI状态有模型设计稿","partial_processed_design_only":"仅部分UI状态有合成设计稿","needs_revision":"文件已生成但美术检查不通过，不能计入验收完成","visual_pass_pending_nineslice_size_review":"静态控件看图通过；目标尺寸和九宫格仍待验收","visual_pass_pending_card_embed_review":"静态卡框看图可用；卡图嵌入与文字区域仍待验收","pending_spec_and_flow_review":"设计稿存在；规格和流程/状态未验收","pending_native_resolution_and_layers":"背景存在；原生尺寸及完整分层/叠放未通过"})
all_variants=[v for row in inventory["items"] for v in row["variants"]]
inventory["updatedAt"]=NOW
inventory["summary"].update({"resourceRows":len(rows),"requiredVariantOutputs":len(all_variants),"acceptedRows":sum(row["artAcceptance"]=="accepted" for row in rows.values()),"acceptedVariants":sum(v["artAcceptance"]=="accepted" for v in all_variants),"rowsWithAnyObservedOutput":sum(any(v.get("actualOutputPath") for v in row["variants"]) for row in rows.values()),"observedUseCaseVariants":sum(bool(v.get("actualOutputPath")) for v in all_variants),"unityValidatedRows":0,"cardArtGenerated":28,"cardArtAccepted":27,"cardArtNeedsRevision":1,"heroMastersAccepted":3,"uiGeneratedDesignImages":2,"uiComposedDesignStates":11,"reusedControlVariants":27,"cardFrameNormalVariants":3,"backgroundPlatesGenerated":6,"completeBoardPackagesAccepted":0,"requiredActions":411,"completeActionsAccepted":0})
inventory["reconciliation"]={"at":NOW,"method":"按实际文件、SHA、原生/加工尺寸及worker/协调者有限验收证据原位更新；未运行build_inventory.py、未重置未制作项","updatedRowIds":sorted(changed),"notes":["同一透明字标/标志用于深浅背景的引用是两个用途，不是两次独立生图。","卡图不等于透明肖像或动作。","UI整屏/合成状态稿不等于正式全套UI。","动作411项由独立合同维护，当前首个普通攻击在制，整动作未验收。"],"factAudit":"qa/inventory-reconciliation-20261029.json","sourceSidecarAudit":"qa/image-source-sidecar-audit-20261029.json"}

# Read-only image audit of this independent project; report gaps instead of inventing history.
image_paths=sorted(p for p in ROOT.rglob("*") if p.is_file() and p.suffix.lower() in (".png",".jpg",".jpeg") and ".git" not in p.parts)
missing=[];mismatches=[];invalid=[];all_file_facts=[]
for path in image_paths:
    try: facts=info(path)
    except Exception as e:
        invalid.append({"file":rel(path),"error":str(e)});continue
    records=sidecars(path)
    if not records:
        missing.append({"file":rel(path),"sha256":facts["sha256"],"canvas":facts["canvas"],"role":"copied_reference" if rel(path).startswith("references/") else "preview_or_qa" if rel(path).startswith(("previews/","qa/")) else "unclassified_image","gap":"缺少相邻.generation.json或.processing.json；不能据文件存在补猜型号或加工历史。"})
    for record in records:
        data=json.loads(record.read_text(encoding="utf-8-sig"))
        declared=data.get("sha256")
        if declared and declared.lower()!=facts["sha256"].lower(): mismatches.append({"file":rel(path),"record":rel(record),"expected":declared,"actual":facts["sha256"]})
    all_file_facts.append({**facts,"sidecars":[rel(p) for p in records]})
audit={"schema":"lingfu-duiyi.image-sidecar-audit.v1","checkedAt":NOW,"scope":"本独立项目全部现存PNG/JPG/JPEG；不读取上级仓库图片，不写入任何图片；动作文件仍可能在制，后续输出不属于本次截止点","images":len(image_paths),"withAdjacentSidecar":sum(bool(f["sidecars"]) for f in all_file_facts),"missingAdjacentSidecar":missing,"sidecarHashMismatches":mismatches,"invalidImages":invalid,"files":all_file_facts}
original=read("records/art-inventory.json")
original_by_id={r["id"]:r for r in original["items"]}
assert set(rows)==set(original_by_id)
assert all(rows[i]==original_by_id[i] for i in rows if i not in changed)
assert sum(len(r["variants"]) for r in original["items"])==len(all_variants)==658
assert all((ROOT / v["actualOutputPath"]).is_file() and v["formalFileExists"] for v in all_variants if v["artAcceptance"]=="accepted")
summary={"schema":"lingfu-duiyi.inventory-reconciliation.v1","checkedAt":NOW,"inputInventorySha256":before_hash,"rowsUpdated":sorted(changed),"facts":inventory["summary"],"validationChecks":{"all401IdsPreserved":True,"all658VariantsPreserved":True,"untouchedRowsPreserved":True,"acceptedVariantsHaveActualFormalFiles":True,"cardCountsVerifiedAgainstWorkerEvidence":True},"cards":card_details,"reusedControls":{"variants":27,"rows":len({o["assetId"] for o in reuse["outputs"]}),"independentNewGeneration":False},"branding":{"acceptedUseCases":8,"acceptedUseCaseUniqueFiles":len(set(branding.values())),"independentGeneratedSources":3,"review":logo_qa},"ui":{"modelDesigns":2,"composedStates":11,"fullWorkflowAccepted":0},"sourceAudit":{"images":len(image_paths),"missingAdjacentSidecars":len(missing),"hashMismatches":len(mismatches),"invalidImages":len(invalid)},"allGameArtComplete":False,"unityValidated":False}
(ROOT / "qa/image-source-sidecar-audit-20261029.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
(ROOT / "qa/inventory-reconciliation-20261029.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

if args.apply:
    assert SHA(inventory_path)==before_hash,"Inventory changed during audit; stop instead of overwriting concurrent update"
    inventory_path.write_text(json.dumps(inventory,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    summary["outputInventorySha256"]=SHA(inventory_path)
    marker.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    doc_path=ROOT / "docs/art-inventory.md";doc=doc_path.read_text(encoding="utf-8")
    intro=doc.split("## 逐项资源",1)[0]
    intro=intro.replace("当前建立时全部待制作；本文件的初始统计不代表后续状态，验收以机器清单逐行证据为准。",f"本次于{NOW}核对实际文件后集中回填；当前{inventory['summary']['acceptedRows']}行/{inventory['summary']['acceptedVariants']}个用途变体通过各自静态美术范围检查，Unity均未验证。图像生成与加工、UI设计稿与正式资源严格分开，不能据此宣布全游戏完成。")
    progress=f'''## 本次实际进度（{NOW}）

| 范围 | 已取得事实 | 尚未完成或未通过 |
|---|---|---|
| 卡图 | 实际28张1254方：剑修6、符师9、丹修13；其中27张静态卡图通过 | 云顶丹鹤`collectible-f03-minion-12`物种识别不符待返修；92张尚未生成，透明肖像/动作另计 |
| 英雄母图 | 3张原生1254方、真实RGBA及身份检查通过 | 原清单1536方为后加推荐；按最初授权显式修订最低1024方，未放大，不能称1536原生；头像和动作不自动通过 |
| Logo | 8个静态用途通过，使用6个适配/通用正式文件；3次独立模型原画 | 通用字标/标志引用同时适用于深浅背景，不虚增原画；应用图标和最终整屏摆放仍未完成，Unity待验证 |
| UI | 2张内置整屏设计＋11张素材/文字合成状态稿，均1672×941 | 1920规格、全流程、其他状态及正式独立资源未全验收；合成稿不是新模型生成 |
| 通用控件 | 27个复用/色调派生变体，11类控件；静态联系表已看 | 尺寸、九宫格拉伸和Unity验证未完成，未有文件的其他状态仍未制作 |
| 卡框 | 灵侍/法术/法器各常态1张，源1088×1445，透明补边输出1200×1600 | 不是1200×1600原生细节；待实际卡图嵌入、动态文字与其余12个状态 |
| 棋盘 | 6张内置静态背景，原生1672×941 | 1920原生规格、完整卡牌叠放及table/foreground/props独立分层未通过，完整棋盘包0 |
| 动作 | 81实体、411动作；标准2D直接关键帧路线，首个沈青岚普通攻击在制 | 尚无整动作验收通过；视频不是当前前置，静态母图/单帧不替代动作 |

本次来源侧车审计：{len(image_paths)}个现存PNG/JPG/JPEG中，{len(missing)}个缺少相邻来源侧车、{len(mismatches)}个侧车SHA不符、{len(invalid)}个图片解码失败。具体路径见[来源侧车审计](../qa/image-source-sidecar-audit-20261029.json)。审计不凭空补写历史，制作中的新动作输出由协调者随后另行更新。

## 逐项资源

| ID | 名称 | 系统/类别 | 变体数 | 正式目标/共用引用路径 | 制作 / 美术 / Unity |
|---|---|---|---:|---|---|
'''
    table="".join(f"| {r['id']} | {r['name']} | {r['system']} / {r['category']} | {len(r['variants'])} | `{r['formalOutputPath']}` | {r['production']} / {r['artAcceptance']} / {r['unityValidation']} |\n" for r in inventory["items"])
    doc_path.write_text(intro+progress+table,encoding="utf-8")
    gap_lines="\n".join(f"- `{g['file']}`（{g['role']}）" for g in missing) or "- 无相邻侧车缺失。"
    production_doc=f'''# 《灵符对弈》制作进度与接续

核实截止：{NOW}（America/New_York）。正式游戏名为《灵符对弈》，按用户授权的常规双人回合制构筑卡牌范围制作。功能源码未提供，实现状态未核实；当前没有Git提交/推送要求，也没有Unity程序接入。

## 已核实批次

{progress.split('## 逐项资源')[0].split('）\n',1)[-1]}

总机器表有401个资源行、658个要求用途变体，静态范围通过{inventory['summary']['acceptedRows']}行/{inventory['summary']['acceptedVariants']}用途变体，全部Unity验证仍为未开始。用途变体与独立原画数不同，通用Logo引用、复用控件和合成UI不能重复算生图。

## 下一步

1. 优先完成沈青岚6帧普通攻击、透明序列/时序/定位、实际速度预览和逐帧检查；之后按411动作合同逐项推进。当前视频路线不再是硬前置。
2. 修正云顶丹鹤的长细喙、颈部与可识别鹤体态，保持当前待返修稿，不把技术解码通过当美术通过。
3. 继续补齐剩余卡图、教学敌手母图与适用肖像、UI全系统/状态和独立切片，完成棋盘分层与原生尺寸问题，再补图标、法器、VFX等未制项。
4. 处理本次侧车缺口，复核其对应来源与加工事实；不能填入猜测的实际模型/质量。来源记录和配置位于本项目，原参考目录继续只读。
5. 所有图片、控件、动作与地图达到本阶段验收后，再开展Unity导入、压缩采样、Pivot/PPU、帧时序和运行联调；当前不得宣称引擎验收。

## 本次相邻来源侧车缺口

{gap_lines}

以上为截止点事实；动作仍在制作中的文件可能随后落盘。完整文件哈希、尺寸和侧车核对在 `qa/image-source-sidecar-audit-20261029.json`，回填依据在 `records/inventory-reconciliation-20261029.json`。不适用项继续按功能合同说明，未生成、暂缓和待返修项保持未完成。
'''
    (ROOT / "docs/production-progress.md").write_text(production_doc,encoding="utf-8")
print(json.dumps({"applied":args.apply,"summary":inventory["summary"],"sourceAudit":summary["sourceAudit"],"missingPaths":[g["file"] for g in missing]},ensure_ascii=False))
