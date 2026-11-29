"""Read-only inventory audit and an offline catalogue of adopted art.

Writes only its own QA/record/preview outputs. Does not change acceptance,
invent reference inputs, generate images, or run Git. Existing output sets are
retained by selecting a new common -vN suffix unless --replace-owned is passed.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import hashlib
import html
import json
import os
from pathlib import Path
import re
from urllib.parse import quote, unquote

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
STAMP = "continuation-20261127"
CACHE = {}
CACHE_DIGESTS = {}


def read(path):
    p = resolve(path)
    if p not in CACHE:
        raw = p.read_bytes()
        CACHE[p] = json.loads(raw.decode("utf-8-sig"))
        CACHE_DIGESTS[p] = hashlib.sha256(raw).hexdigest()
    return CACHE[p]


def resolve(path, base=None):
    p = Path(str(path))
    if p.is_absolute():
        return p
    if (ROOT / p).exists():
        return ROOT / p
    return (base or ROOT) / p


def sha(path):
    p = resolve(path)
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None


def info(path, base=None):
    if not path:
        return None
    p = resolve(path, base)
    out = {"recordedPath": str(path), "absolutePath": str(p), "exists": p.is_file()}
    if p.is_file():
        out["bytes"] = p.stat().st_size
        if p.suffix.lower() in {".png", ".gif", ".jpg", ".jpeg", ".webp"}:
            try:
                with Image.open(p) as im:
                    out.update(canvas=list(im.size), mode=im.mode, format=im.format)
            except Exception as exc:
                out["imageReadError"] = str(exc)
    return out


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)
    elif isinstance(value, dict):
        for v in value.values():
            yield from strings(v)


def generation_records(value):
    return sorted({s for s in strings(value) if s.endswith(".generation.json")})


def unique(values):
    return list(dict.fromkeys(v for v in values if v))


def generation_entry(record):
    result = {"record": info(record)}
    if not result["record"]["exists"]:
        result["referenceStatus"] = "生成记录缺失；实际输入参考未记录"
        return result
    d = read(record)
    result["source"] = info(d.get("file") or str(record).removesuffix(".generation.json"))
    result["nativeCanvasRecorded"] = [d.get("width"), d.get("height")]
    result["prompt"] = info(d.get("prompt"))
    result["actualModel"] = d.get("actualModel")
    result["actualQuality"] = d.get("actualQuality")
    params = d.get("submittedParameters", {})
    submitted = params.get("referenced_image_paths", []) if isinstance(params, dict) else []
    if not isinstance(submitted, list):
        submitted = []
    refs = d.get("references", [])
    if not isinstance(refs, list):
        refs = []
    result["references"] = []
    used_submitted = set()
    for index, ref in enumerate(refs):
        if isinstance(ref, str):
            ref = {"path": ref}
        if not isinstance(ref, dict):
            continue
        recorded = ref.get("absolutePath") or ref.get("path") or ref.get("file")
        project = ref.get("path") or ref.get("file") or recorded
        actual = None
        # Keep the original absolute submitted input when a project has moved.
        if len(submitted) == len(refs):
            actual = submitted[index]
            used_submitted.add(index)
        else:
            for si, candidate in enumerate(submitted):
                if si not in used_submitted and Path(candidate).name == Path(str(project)).name:
                    actual = candidate
                    used_submitted.add(si)
                    break
        actual = actual or recorded
        local = info(project)
        actual_info = info(actual)
        entry = {
            "actualInputAbsolutePath": str(resolve(actual)) if actual else None,
            "actualInputPathExistsNow": bool(actual_info and actual_info["exists"]),
            "currentProjectReference": local,
            "purpose": ref.get("role") or ref.get("purpose") or ref.get("usage") or "用途未记录",
            "recordedSha256": ref.get("sha256"),
            "actuallyViewedBeforeCall": ref.get("actuallyViewedBeforeCall", "未记录"),
            "actuallyAttached": ref.get("actuallyAttached", "存在 submittedParameters 输入记录" if submitted else "未单独记录"),
            "rawReferenceRecord": ref,
        }
        entry["currentProjectHashMatchesRecord"] = (sha(project) == ref["sha256"]) if local and local["exists"] and ref.get("sha256") else None
        collage = bool(re.search(r"collage|montage|拼图", str(project), re.I))
        entry["referenceCollage"] = collage
        if collage:
            entry["collageOriginalsRecord"] = {k: v for k, v in ref.items() if k in {"sources", "originals", "sourceImages", "originalImages", "contains", "constituents"}}
            if not entry["collageOriginalsRecord"]:
                entry["collageOriginalsStatus"] = "所含原图未记录，不推测"
        result["references"].append(entry)
    for si, actual in enumerate(submitted):
        if si in used_submitted:
            continue
        result["references"].append({
            "actualInputAbsolutePath": str(resolve(actual)),
            "actualInputPathExistsNow": resolve(actual).is_file(),
            "currentProjectReference": info(actual), "purpose": "用途未记录",
            "actuallyViewedBeforeCall": "未记录", "actuallyAttached": "存在 submittedParameters 输入记录",
        })
    result["referenceStatus"] = "逐图实际输入由生成记录读取" if result["references"] else "实际输入参考未记录；不推测"
    return result


def adopted_entries(inv, contract):
    groups = {"masters": [], "fx": [], "actions": [], "npc": [], "packs": []}
    names = {x["id"]: x.get("name", x["id"]) for x in contract["entities"]}
    for r in inv["items"]:
        group = ("masters" if r["category"] == "character-master" else
                 "fx" if r["category"] == "fx-sequence" else
                 "npc" if r["category"] == "portrait" and r.get("entityId", "").startswith("npc-") else
                 "packs" if r["category"] == "prop" and r["id"].startswith("pack-") else None)
        if group is None:
            continue
        for v in r.get("variants", []):
            if v.get("artAcceptance") != "accepted":
                continue
            media = unique([v.get("actualOutputPath"), v.get("outputPath")]) or [r.get("formalOutputPath")]
            manifest_path = r.get("animation", {}).get("manifestPath") if group == "fx" else None
            manifest = read(manifest_path) if manifest_path and resolve(manifest_path).is_file() else {}
            if group == "fx":
                legacy = r.get("animation", {}).get("previewPath")
                media = unique(list(strings(manifest.get("preview", {}))) + ([legacy] if legacy and resolve(legacy).is_file() else []) + media)
            records = generation_records([v.get("generationRecord"), v.get("generationRecords", [])])
            if group == "fx":
                records = generation_records(manifest.get("source")) or records
            if not records:
                records = generation_records([r.get("generationRecord"), r.get("generationRecords", [])])
            entry = {"id": v["id"], "name": r["name"], "state": v.get("state"),
                     "acceptance": v.get("artAcceptance"), "manifest": info(manifest_path),
                     "media": [info(p, resolve(manifest_path).parent if manifest_path else ROOT) for p in media],
                     "generation": [generation_entry(p) for p in records],
                     "acceptanceEvidence": [info(p) for p in unique(v.get("qaEvidence", []) + r.get("qaEvidence", []))],
                     "unityValidation": v.get("unityValidation", r.get("unityValidation")),
                     "durationsMs": manifest.get("durationsMs"), "loop": manifest.get("loop")}
            if not entry["generation"]:
                entry["referenceStatus"] = "生成记录与实际参考未记录，不推测"
            groups[group].append(entry)
    for action in contract["actions"]:
        if not str(action.get("acceptanceStatus", "")).startswith("passed_"):
            continue
        directory = resolve(action["outputDirectory"])
        mp = directory / "animation.json"
        manifest = read(mp) if mp.is_file() else {}
        # Historic hero01 attack uses nested atlas.image and source.file;
        # hurt uses atlas:string and source.path; both are read recursively.
        preview_paths = unique([action.get("playbackPreview")] + [str(p) for p in sorted((directory / "previews").glob("*.gif"))])
        atlas = manifest.get("atlas")
        atlas_path = (atlas.get("image") if isinstance(atlas, dict) else atlas) or action.get("atlas")
        groups["actions"].append({
            "id": action["id"], "name": f"{names.get(action['entityId'], action['entityId'])} · {action['actionId']}",
            "state": action["actionId"], "acceptance": action.get("acceptanceStatus"),
            "manifest": info(mp), "media": [info(p, directory) for p in preview_paths + ([atlas_path] if atlas_path else [])],
            "frames": [info(f.get("file") or f.get("path"), directory) for f in manifest.get("frames", [])],
            "generation": [generation_entry(p) for p in generation_records([f.get("source") for f in manifest.get("frames", [])])],
            "acceptanceEvidence": [info(action.get("acceptanceRecord")), info(action.get("userReview", {}).get("evidence"))],
            "unityValidation": action.get("unityValidation"), "durationsMs": manifest.get("durationsMs"),
            "loop": manifest.get("loop"),
        })
    return groups


def source_pairs(value):
    if isinstance(value, dict):
        p = value.get("path") or value.get("file")
        h = value.get("sha256")
        if p and h:
            yield str(resolve(p)).lower(), h
        for v in value.values():
            yield from source_pairs(v)
    elif isinstance(value, list):
        for v in value:
            yield from source_pairs(v)


def dependencies_for(v, index):
    processing = v.get("processingRecord")
    pdoc = read(processing) if processing and resolve(processing).is_file() else {}
    pairs = set(source_pairs(pdoc.get("derivedFrom", [])))
    out = []
    for depid in v.get("nativeArtDependencies", []):
        dep = index.get(depid)
        accepted = bool(dep and dep.get("artAcceptance") == "accepted")
        variants = dep.get("variants", []) if dep else []
        sources = [info(x.get("actualOutputPath") or x.get("outputPath")) for x in variants if x.get("artAcceptance") == "accepted"]
        current = [(p, sha(p["absolutePath"])) for p in sources if p and p["exists"]]
        adopted = any((p["absolutePath"].lower(), h) in pairs for p, h in current)
        out.append({"id": depid, "name": dep.get("name") if dep else None,
                    "dependencyAcceptance": dep.get("artAcceptance") if dep else "未找到清单行",
                    "acceptedNow": accepted, "acceptedVariantFiles": sources,
                    "currentAcceptedDependencyHashInScreenProcessing": adopted,
                    "listedUncompletedByInventory": depid in v.get("uncompletedNativeArtDependencies", []),
                    "listedUnadoptedByInventory": depid in v.get("unadoptedNativeArtDependencies", []),
                    "workKind": "native_asset_missing_or_unaccepted" if not accepted else "already_embedded_pending_screen_review" if adopted else "accepted_asset_needs_adoption_or_evidence"})
    return out


def remaining_audit(inv, contract):
    index = {r["id"]: r for r in inv["items"]}
    rows, variants, native_short = [], [], []
    for r in inv["items"]:
        missing = [v for v in r.get("variants", []) if v.get("artAcceptance") != "accepted"]
        if not missing or r["category"] == "fx-sequence":
            continue
        source_paths = unique([r.get("sourceDesignPath")] + r.get("sourceDesignPaths", []))
        sources = [info(p) for p in source_paths]
        minimum = r["specification"].get("minimumNativeCanvas") or r["specification"].get("nativeSourceMinimum") or r["specification"].get("requestedCanvas")
        short = [p for p in sources if p.get("canvas") and minimum and any(a < b for a, b in zip(p["canvas"], minimum))]
        if short and r["category"] != "ui-screen":
            native_short.append({"id": r["id"], "requiredNativeCanvas": minimum, "sourcesBelowMinimum": short})
        candidates = []
        if r["category"] in {"character-master", "board-layer"}:
            pattern = (r.get("entityId") or r["id"]) + ("-master" if r["category"] == "character-master" else "")
            for base in [ROOT / "art/characters", ROOT / "art/scenes", ROOT / f"qa/{STAMP}"]:
                candidates.extend(info(str(p)) for p in sorted(base.glob(pattern + "*")) if p.is_file())
        vr = []
        for v in missing:
            deps = dependencies_for(v, index) if r["category"] == "ui-screen" else []
            actual = info(v.get("actualOutputPath"))
            formal = info(v.get("outputPath"))
            if r["category"] == "ui-screen":
                kind = "blocked_by_native_asset" if any(not x["acceptedNow"] for x in deps) else "existing_art_needs_adoption" if any(not x["currentAcceptedDependencyHashInScreenProcessing"] for x in deps) else "embedded_art_pending_screen_user_review"
            else:
                kind = "native_resolution_and_layer_review" if short else "file_exists_unaccepted" if actual and actual["exists"] or formal and formal["exists"] else "not_produced"
            item = {"rowId": r["id"], "variantId": v["id"], "name": r["name"], "category": r["category"],
                    "state": v["state"], "production": v.get("production"), "artAcceptance": v.get("artAcceptance"),
                    "specification": r["specification"], "formalOutput": formal, "observedOutput": actual,
                    "sourceImages": sources, "workKind": kind, "dependencies": deps,
                    "layoutAcceptance": v.get("layoutAcceptance"),
                    "nativeReplacementVisualReviewPending": v.get("nativeReplacementVisualReviewPending"),
                    "userVisualReviewPending": v.get("userVisualReviewPending"),
                    "qaEvidence": [info(p) for p in v.get("qaEvidence", [])], "gaps": r.get("gaps", [])}
            vr.append(item)
            variants.append(item)
        rows.append({"id": r["id"], "name": r["name"], "category": r["category"],
                     "entityId": r.get("entityId"), "artAcceptance": r.get("artAcceptance"),
                     "specification": r["specification"], "usage": r.get("usage"),
                     "gaps": r.get("gaps", []), "variants": vr,
                     "recoverableCandidateFilesNotAutomaticallyAccepted": candidates})
    ui = [v for v in variants if v["category"] == "ui-screen"]
    bydep = {}
    for v in ui:
        for dep in v["dependencies"]:
            group = bydep.setdefault(dep["id"], {"id": dep["id"], "name": dep["name"], "acceptedNow": dep["acceptedNow"], "affectedUIStates": [], "staleListedUncompletedStates": [], "alreadyEmbeddedCurrentHashStates": []})
            group["affectedUIStates"].append(v["variantId"])
            if dep["listedUncompletedByInventory"] and dep["acceptedNow"]:
                group["staleListedUncompletedStates"].append(v["variantId"])
            if dep["currentAcceptedDependencyHashInScreenProcessing"]:
                group["alreadyEmbeddedCurrentHashStates"].append(v["variantId"])
    summary = {"unacceptedStaticRows": len(rows), "unacceptedStaticUseCaseVariants": len(variants),
               "unacceptedByCategory": dict(collections.Counter(v["category"] for v in variants)),
               "workKindCounts": dict(collections.Counter(v["workKind"] for v in variants)),
               "uiUnacceptedSystems": len({v["rowId"] for v in ui}), "uiUnacceptedStates": len(ui),
               "uiStateWorkKindCounts": dict(collections.Counter(v["workKind"] for v in ui)),
               "unacceptedVariantsWithoutFormalOutputFile": sum(not v["formalOutput"] or not v["formalOutput"]["exists"] for v in variants),
               "unacceptedVariantsWithoutAnyRecordedObservedImage": sum(not any(p and p["exists"] for p in [v["formalOutput"], v["observedOutput"]] + v["sourceImages"]) for v in variants),
               "recordedNativeSourcesBelowRequestedMinimumRows": len(native_short),
               "acceptedMasters": sum(r["category"] == "character-master" and r.get("artAcceptance") == "accepted" for r in inv["items"]),
               "acceptedFX": sum(r["category"] == "fx-sequence" and r.get("artAcceptance") == "accepted" for r in inv["items"]),
               "acceptedActions": sum(str(a.get("acceptanceStatus", "")).startswith("passed_") for a in contract["actions"]),
               "requiredActions": len(contract["actions"]), "remainingActions": sum(not str(a.get("acceptanceStatus", "")).startswith("passed_") for a in contract["actions"])}
    return {"summary": summary, "rows": rows, "uiDependencyImpact": list(bydep.values()), "nativeDimensionDeficits": native_short}


def recommended_references():
    refs = [
        ("references/art/mail-ui.png", "已存本项目通用层级、青玉/米白/暖金配色和手绘材质"),
        ("references/art/team-ui.png", "已存本项目面板、圆润控件、布料与玉石材质"),
        ("references/art/world-map.png", "地图画法和环境色；先核实副本是否存在"),
        ("F:/work/image/designs/world-map-original-20260925/world-map-original.png", "公共环境参考：六棋盘和教学路线环境画法"),
        ("F:/work/image/designs/equipment-ui-20261009/tooltip-paper-source.png", "公共纸张参考：教学节点、纸质提示层"),
        ("E:/work/image/Forge_道家卡牌美术_20261029_021828/references/art/character-calligrapher-style.png", "公共人物参考：道家Q版比例及服饰；优先同项目验收角色"),
        ("delivery/characters/hero-01/master.png", "项目已验收Q版角色全身比例、服饰与透明轮廓"),
        ("delivery/cards/art/collectible-f03-minion-11.png", "醉葫芦仙母图身份、葫芦、服饰和持械侧"),
        ("delivery/cards/art/collectible-f03-minion-13.png", "九转炉君母图身份、丹炉、服饰和轮廓"),
    ]
    return [{"reference": info(p), "purpose": purpose, "status": "建议参考；本次只审计，未打开作为生成输入、未调用图像工具"} for p, purpose in refs]


def write_markdown(path, report):
    s = report["summary"]
    out = ["# 剩余静态美术及接续工作", "", f"核对时间：{report['recordedAt']}。项目：`{ROOT}`。", "",
           "这是盘上清单、生成记录、图片尺寸和UI加工依赖的静态快照；没有生成/编辑图片，没有改变验收或共享清单。清单统计仍是建议首发范围，游戏源码和Unity接入未验证。", "",
           f"剩余 **{s['unacceptedStaticRows']}行 / {s['unacceptedStaticUseCaseVariants']}个静态用途**；动作独立计为 **{s['acceptedActions']}/{s['requiredActions']}**，尚余{s['remainingActions']}项。", "",
           "|类别|未验收用途|", "|---|---:|"]
    out += [f"|{k}|{v}|" for k, v in s["unacceptedByCategory"].items()]
    out += ["", "|UI接续性质|状态数|", "|---|---:|"]
    out += [f"|{k}|{v}|" for k, v in s["uiStateWorkKindCounts"].items()]
    out += ["", "`existing_art_needs_adoption`是已有通过素材尚未在加工记录中确认使用当前文件；`embedded_art_pending_screen_user_review`是已嵌入当前素材但整屏用户审查仍待完成。两类均不能通过素材存在自动验收。", "",
            f"{s['recordedNativeSourcesBelowRequestedMinimumRows']}行的已记录原生来源不足目标。正式目标文件不存在的未验收用途：{s['unacceptedVariantsWithoutFormalOutputFile']}；连已记录来源/实际图都不存在：{s['unacceptedVariantsWithoutAnyRecordedObservedImage']}。残留正式文件和候选图不等于当前验收完成。", "",
            "## 可独立开工顺序", "",
            "1. UI采用与复审：先处理已通过的pack-01对14个商店/商品/购买/仓库状态的替换证据，教学详情4状态已嵌母图，推进整屏用户复审；开包4状态还依赖scene-05。不要重新生成已通过牌包。",
            "2. 第一棋盘：board-01的4层共同解除21个UI状态依赖；背景v1/v2均只有1672×941，低于1920×1080，不可放大冒充原生。补齐桌面、前景、交互道具，进行14灵侍+双方英雄+HUD叠放检查。",
            "3. 独立展示背景可并行：scene-03关联7个UI状态、scene-06关联6个、scene-01关联5个、scene-05关联4个、scene-02关联3个；每张均1920×1080原生，不烘焙动态文案。",
            "4. 教学路线：scene-04加lesson-prop-01四状态及其他5个道具用途，共1张底图+9个道具用途，关联教学地图3状态。各PNG保持独立，节点/路径/锁印/完成印/光环/奖励箱分别检查。",
            "5. 其余五棋盘可按包独立制作：每包background/table/foreground/props共4层，保持一致槽位；现有5张背景均需原生尺寸补足。",
            f"6. 未过母图（若仍列在下表）由当前负责者继续修复；静态通过后再解锁该实体动作。全体{s['remainingActions']}项剩余动作另按action-contract执行，不包含在{s['unacceptedStaticUseCaseVariants']}个静态用途内。", "",
            "## UI依赖影响（按实际表）", "", "|依赖|名称|素材现在通过|影响UI状态|仍被旧字段列未完成|已嵌当前SHA|", "|---|---|---|---:|---:|---:|"]
    for d in report["uiDependencyImpact"]:
        out.append(f"|{d['id']}|{d['name']}|{d['acceptedNow']}|{len(d['affectedUIStates'])}|{len(d['staleListedUncompletedStates'])}|{len(d['alreadyEmbeddedCurrentHashStates'])}|")
    out += ["", "## 所有未验收静态用途", "", "规格、源图、正式/实际路径、缺失、候选文件及每项QA完整信息见同批JSON。以下路径均是清单目标；缺失标记不会生成虚假可点击链接。", "", "|ID / 名称|状态|目标尺寸/Alpha|制作/验收|正式文件|实际文件|接续性质|", "|---|---|---|---|---|---|---|"]
    for r in report["rows"]:
        for v in r["variants"]:
            spec = v["specification"]
            formal = v["formalOutput"]
            actual = v["observedOutput"]
            out.append(f"|{r['id']} · {r['name']}|{v['state']}|{spec.get('requestedCanvas')} / {spec.get('alphaRequired')}|{v['production']} / {v['artAcceptance']}|`{formal['absolutePath'] if formal else '未记录'}` ({'存在' if formal and formal['exists'] else '缺失'})|`{actual['absolutePath'] if actual else '未记录'}` ({'存在' if actual and actual['exists'] else '缺失/未记录'})|{v['workKind']}|")
    out += ["", "## 建议参考图（不是本次实际生成输入）", "", "本次没有生成或编辑图片。以下仅为下一步建议，执行者仍须每次实际打开并作为图片输入；先选本项目已验收同类资源。公共原路径未挂载时需先找到并核对副本，不能宣称已经使用。", ""]
    for r in report["recommendedReferences"]:
        p = r["reference"]
        out.append(f"- `{p['absolutePath']}`：{r['purpose']}。当前{'存在' if p['exists'] else '未找到'}；{r['status']}。")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def render_catalogue(path, groups, report, report_path):
    labels = {"masters": "完整角色母图", "fx": "特效序列", "actions": "角色动作", "npc": "NPC表情", "packs": "牌包状态"}
    verified_links = set()
    missing = []

    def link(p, label=None):
        if not p:
            return "<span class=muted>未记录</span>"
        target = Path(p["absolutePath"])
        caption = label or str(target)
        if not target.is_file():
            missing.append(str(target))
            return f"<span class=missing>{html.escape(caption)}（当前缺失，不生成链接）</span>"
        href = quote(os.path.relpath(target, path.parent).replace("\\", "/"), safe="/:")
        verified_links.add(str(target))
        return f'<a href="{href}" target="_blank" rel="noopener">{html.escape(caption)}</a>'

    def image(p, caption):
        if not p or not Path(p["absolutePath"]).is_file():
            return ""
        verified_links.add(p["absolutePath"])
        src = quote(os.path.relpath(p["absolutePath"], path.parent).replace("\\", "/"), safe="/:")
        return f'<figure><a href="{src}" target="_blank"><img loading="lazy" src="{src}" alt="{html.escape(caption)}"></a><figcaption>{html.escape(caption)}</figcaption></figure>'

    blocks = []
    for group, entries in groups.items():
        cards = []
        for e in entries:
            media = [p for p in e["media"] if p and p["exists"] and Path(p["absolutePath"]).suffix.lower() in {".png", ".gif"}]
            gifs = [p for p in media if p["format"] == "GIF"]
            chosen = [next((p for p in gifs if "light-512" in p["absolutePath"] or "light-256" in p["absolutePath"] or "light.gif" in p["absolutePath"]), gifs[0])] if gifs else []
            if gifs:
                dark = next((p for p in gifs if "dark-512" in p["absolutePath"] or "dark-256" in p["absolutePath"] or "dark.gif" in p["absolutePath"]), None)
                if dark and dark not in chosen:
                    chosen.append(dark)
            else:
                chosen = media[:1]
            visuals = "".join(image(p, " · ".join([Path(p["absolutePath"]).name, str(p.get("canvas"))])) for p in chosen)
            files = "".join(f"<li>{link(p)}</li>" for p in e["media"] if p)
            refs = []
            for gen in e["generation"]:
                genrefs = []
                for r in gen.get("references", []):
                    actual = r.get("actualInputAbsolutePath") or "未记录"
                    local = r.get("currentProjectReference")
                    genrefs.append(f"<li><b>实际输入绝对路径：</b><code>{html.escape(actual)}</code><br><b>用途：</b>{html.escape(r['purpose'])}<br><b>当前副本：</b>{link(local)}<br>原输入路径现在存在：{r.get('actualInputPathExistsNow')}；当前副本SHA吻合记录：{r.get('currentProjectHashMatchesRecord', '未记录')}；打开证据：{html.escape(str(r.get('actuallyViewedBeforeCall')))}<details><summary>原始参考记录 / 拼图所含原图</summary><pre>{html.escape(json.dumps(r.get('rawReferenceRecord', r), ensure_ascii=False, indent=2))}</pre></details></li>")
                refs.append(f"<details><summary>源图 {html.escape(Path(gen['source']['absolutePath']).name) if gen.get('source') else '未记录'} · 参考 {len(gen.get('references', []))}</summary><p>source：{link(gen.get('source'))}<br>generation：{link(gen.get('record'))}<br>提示词：{link(gen.get('prompt'))}</p><p>{html.escape(gen.get('referenceStatus', '实际输入参考未记录'))}</p><ol>{''.join(genrefs)}</ol></details>")
            frames = f"<details><summary>实际序列帧 {len(e.get('frames', []))}</summary><ol>{''.join('<li>'+link(p)+'</li>' for p in e.get('frames', []) if p)}</ol></details>" if e.get("frames") else ""
            evidence = "".join("<li>" + link(p) + "</li>" for p in e.get("acceptanceEvidence", []) if p)
            cards.append(f'<article data-search="{html.escape((e["id"]+" "+e["name"]).lower(), quote=True)}"><h3>{html.escape(e["name"])}</h3><p><code>{html.escape(e["id"])}</code><br>{html.escape(str(e["acceptance"]))}</p><div class="media">{visuals}</div><p>durationsMs：{html.escape(str(e.get("durationsMs")))} · loop：{e.get("loop")} · Unity：{html.escape(str(e.get("unityValidation")))}</p><details><summary>交付PNG/GIF / manifest</summary><ul>{files}<li>{link(e.get("manifest"))}</li></ul></details>{frames}<details><summary>逐图 source / generation / 参考图（{len(e["generation"])}源图）</summary>{"".join(refs) or "未记录，不能推测"}</details><details><summary>验收证据</summary><ul>{evidence}</ul></details></article>')
        blocks.append(f'<section id="{group}"><h2>{labels[group]} · {len(entries)}</h2><div class="grid">{"".join(cards)}</div></section>')
    nav = " ".join(f'<a href="#{k}">{labels[k]} {len(v)}</a>' for k, v in groups.items())
    page = '''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>灵符对弈 · 已采用美术目录</title><style>
    :root{color-scheme:light}*{box-sizing:border-box}body{margin:0;background:#f2eee4;color:#203b35;font:15px/1.6 system-ui,"Microsoft YaHei",sans-serif}header{padding:28px 5%;background:#173d35;color:#fff7e7}header p{max-width:1120px}header a{color:#ffe4a8}nav{display:flex;flex-wrap:wrap;gap:16px;margin:16px 0}main{padding:20px 4%}input{width:min(600px,95%);padding:12px;border-radius:8px;border:1px solid #acb7a5}section{margin:30px 0}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:18px}article{background:#fffcf5;border:1px solid #d5c6a4;border-radius:12px;padding:16px;overflow:hidden;min-width:0}article h3{margin:0;color:#1a5444}article p{font-size:12px;overflow-wrap:anywhere}.media{display:flex;gap:5px;background:repeating-conic-gradient(#ddd 0% 25%,#fff 0% 50%) 50%/16px 16px;border-radius:8px}.media figure{margin:0;min-width:0;flex:1}.media img{width:100%;height:260px;object-fit:contain}.media figcaption{padding:3px;background:#eee9dc;font-size:10px;overflow-wrap:anywhere}a{color:#17644f}details{margin-top:8px;border-top:1px solid #ddd2b7;padding-top:6px}summary{cursor:pointer;font-weight:600}li{font-size:12px;margin:8px 0;overflow-wrap:anywhere}code,pre{font-size:11px;overflow-wrap:anywhere;white-space:pre-wrap}.muted{color:#777}.missing{color:#934c31}[hidden]{display:none!important}.note{background:#e8dfc8;padding:14px;border-radius:8px}
    </style><header><h1>灵符对弈 · 已采用美术目录</h1><p>SNAPSHOT</p><p>只展示当前清单/动作合同已通过的母图、FX、动作、NPC表情和牌包状态。状态按记录读取，未替代用户看图验收；Unity未验证，整款游戏美术仍未完成。GIF为实际交付预览；打开“逐图 source / generation / 参考图”查看每张源图的真实输入路径和用途。历史路径原样保留，链接只指向目前存在的文件；未记录内容明确标记。</p><nav>NAV</nav></header><main><p class="note">审计报告：REPORT。此目录未生成或编辑图片，因此没有本次新图参考输入。历史生成参考取自各源图记录，打开证据缺失时不补造。</p><input id="filter" placeholder="按名称、实体或动作ID筛选…">BLOCKS</main><script>document.querySelector('#filter').addEventListener('input',e=>{let q=e.target.value.toLowerCase().trim();document.querySelectorAll('article').forEach(a=>a.hidden=!a.dataset.search.includes(q));document.querySelectorAll('section').forEach(s=>s.hidden=![...s.querySelectorAll('article')].some(a=>!a.hidden))})</script></html>'''
    page = page.replace("SNAPSHOT", html.escape(report["recordedAt"])).replace("NAV", nav).replace("REPORT", link(info(report_path), "剩余静态依赖 JSON")).replace("BLOCKS", "".join(blocks))
    path.write_text(page, encoding="utf-8")
    # Validate every actual generated file link and image src, not just card data.
    failures = []
    for url in re.findall(r'(?:href|src)="([^"]+)"', page):
        if url.startswith("#"):
            continue
        target = path.parent / unquote(url)
        if not target.is_file():
            failures.append(str(target))
    if failures:
        raise RuntimeError("Broken catalogue links: " + repr(failures))
    return {"uniqueExistingLinkTargets": len(verified_links), "brokenLinks": failures,
            "missingRecordedPathsRenderedAsText": sorted(set(missing))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replace-owned", action="store_true", help="Refresh only this script's existing output set")
    args = parser.parse_args()
    bases = [ROOT / f"qa/{STAMP}/remaining-static-dependencies.json", ROOT / f"records/{STAMP}/remaining-static-work.md", ROOT / f"previews/{STAMP}/adopted-art-catalogue.html", ROOT / f"records/{STAMP}/adopted-art-catalogue.json"]
    suffix = ""
    if not args.replace_owned and any(p.exists() for p in bases):
        version = 2
        while any(p.with_stem(p.stem + f"-v{version}").exists() for p in bases):
            version += 1
        suffix = f"-v{version}"
    outputs = [p.with_stem(p.stem + suffix) for p in bases]
    for p in outputs:
        p.parent.mkdir(parents=True, exist_ok=True)
    inventory_path = "records/art-inventory.json"
    contract_path = "animations/action-contract.json"
    inv, contract = read(inventory_path), read(contract_path)
    audit = remaining_audit(inv, contract)
    groups = adopted_entries(inv, contract)
    report = {"schema": "lingfu-duiyi.remaining-static-dependencies.v1", "recordedAt": dt.datetime.now(dt.timezone.utc).isoformat(),
              "projectDirectory": str(ROOT), "auditOnly": True, "newImagesGenerated": 0, "acceptanceChanged": False,
              "inputs": [{"file": info(p), "sha256": CACHE_DIGESTS.get(resolve(p)) or sha(p)} for p in [inventory_path, contract_path, "records/ui-native-replacements-accepted.json"]],
              "scopeLimit": "Inventory first-release assumptions; no game-source or Unity verification; no GUI or new visual approval performed.",
              **audit, "recommendedReferences": recommended_references(),
              "catalogueCounts": {k: len(v) for k, v in groups.items()}}
    outputs[0].write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_markdown(outputs[1], report)
    links = render_catalogue(outputs[2], groups, report, outputs[0])
    data = {"schema": "lingfu-duiyi.adopted-art-catalogue.v1", "recordedAt": report["recordedAt"], "projectDirectory": str(ROOT),
            "counts": report["catalogueCounts"], "linkValidation": links, "groups": groups,
            "sourceInventorySha256": report["inputs"][0]["sha256"], "sourceActionContractSha256": report["inputs"][1]["sha256"]}
    outputs[3].write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"outputs": [str(p) for p in outputs], "summary": report["summary"], "catalogueCounts": report["catalogueCounts"], "linkValidation": {k: v for k, v in links.items() if k != "missingRecordedPathsRenderedAsText"}, "missingRecordedPathsRenderedAsTextCount": len(links["missingRecordedPathsRenderedAsText"])}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
