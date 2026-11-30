"""Prepare an unapplied, guarded 9-character art-contract patch.

This script writes only its patch and companion note. It never edits the shared
inventory/action contract, generates images, grants acceptance, or invokes Git.
Use --check to validate the saved patch against the current files without writes.
"""
from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INVENTORY = "records/art-inventory.json"
CONTRACT = "animations/action-contract.json"
PROPOSAL = "records/continuation-20261127/classic-character-expansion-proposal.json"
AUTHORIZATION = "records/user-reviews/20261129/classic-character-roster-append.json"
PATCH = "records/continuation-20261127/classic-expansion-contract-patch.json"
NOTE = "records/continuation-20261127/classic-expansion-contract-patch.md"
GROUP = "classic-literature-01"
VIEW = "portrait-front-three-quarter"
ACTIONS = ["enter", "idle", "attack", "hurt", "exit"]
EXPECTED_IDS = [
    "classic-sanguo-guanyu", "classic-sanguo-zhangfei",
    "classic-sanguo-zhugeliang", "classic-shuihu-linchong",
    "classic-shuihu-wusong", "classic-shuihu-luzhishen",
    "classic-xiyou-sunwukong", "classic-xiyou-zhubajie",
    "classic-xiyou-tangsanzang",
]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_digest(value: object) -> str:
    return digest(json.dumps(value, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":")).encode("utf-8"))


def read(relative: str) -> tuple[dict, str]:
    raw = (ROOT / relative).read_bytes()
    return json.loads(raw.decode("utf-8-sig")), digest(raw)


def safe_file(relative: str) -> Path:
    path = (ROOT / relative).resolve()
    require(path.is_relative_to(ROOT), f"Path escapes project: {relative}")
    return path


def original_master_snapshot(inventory: dict, contract: dict) -> list[dict]:
    masters = {r["entityId"]: r for r in inventory["items"]
               if r["category"] == "character-master"}
    require(len(masters) == 81 and len(contract["entities"]) == 81,
            "Expected the untouched original 81-character scope; do not reapply.")
    require(len(contract["actions"]) == 411, "Original action scope is no longer 411.")
    snapshots = []
    for entity in contract["entities"]:
        row = masters[entity["id"]]
        approved = entity.get("approvedMaster")
        require(row["artAcceptance"] == "accepted" and approved,
                f"Original approved master missing: {entity['id']}")
        variant = row["variants"][0]
        require(variant["artAcceptance"] == "accepted",
                f"Original master variant is not accepted: {entity['id']}")
        file = safe_file(approved["file"])
        require(file.is_file(), f"Original approved file missing: {file}")
        actual = digest(file.read_bytes())
        require(actual == approved["sha256"] == variant["sha256"],
                f"Original approved file/hash mismatch: {entity['id']}")
        snapshots.append({
            "entityId": entity["id"], "masterAssetId": row["id"],
            "file": approved["file"], "sha256": actual,
            "production": row["production"],
            "artAcceptance": row["artAcceptance"],
            "variantArtAcceptance": variant["artAcceptance"],
            "masterStatus": entity["masterStatus"],
            "inventoryRowCanonicalSha256": canonical_digest(row),
            "actionEntityCanonicalSha256": canonical_digest(entity),
        })
    return snapshots


def master_row(character: dict) -> dict:
    eid = character["id"]
    rid = "master-" + eid
    target = f"delivery/characters/{eid}/master.png"
    return {
        "id": rid, "name": character["name"] + "·经典人物扩展母图",
        "system": "characters/classic-literature", "category": "character-master",
        "entityId": eid, "scopeGroupId": GROUP,
        "sourceGroup": character["sourceGroup"],
        "basis": "authorized_append_independent_character_art_group",
        "evidence": [AUTHORIZATION, PROPOSAL, PATCH], "quantity": 1,
        "usage": "独立完整透明角色母图；统一项目道家Q版画风，保留经典人物身份。卡面和动作另行制作验收。",
        "identityMotifs": character["identityMotifs"],
        "specification": {
            "requestedCanvas": [1344, 1344], "actualNativeCanvas": None,
            "actualOutputCanvas": None, "nativeSourceMinimum": [1024, 1024],
            "format": "PNG", "colorSpace": "sRGB", "alphaRequired": True,
            "noUpscaleClaim": True, "exportCanvasMayUsePaddingWithoutUpscale": True,
            "unitySpriteType": "Single", "pivotNormalized": [0.5, 0.5],
            "ppuSuggested": 100, "filterSuggested": "Bilinear",
            "wrapSuggested": "Clamp", "mipmapsSuggested": False,
            "nineSliceBorderLBRTPixels": None,
            "basisNote": "延续既有完整母图规格建议；实际原生尺寸、脚面/锚点和正式尺寸生成后记录，不预填实测值。",
        },
        "sourceDesignPath": None, "formalOutputPath": target,
        "previewPath": f"previews/characters/{eid}-master.png",
        "production": "not_started", "artAcceptance": "not_reviewed",
        "unityValidation": "not_started",
        "variants": [{
            "id": rid + "::default", "state": "default", "outputPath": target,
            "production": "not_started", "artAcceptance": "not_reviewed",
            "unityValidation": "not_started", "actualCanvas": None,
            "sha256": None, "generationRecord": None, "formalFileExists": False,
        }],
        "directions": [VIEW], "actions": list(ACTIONS),
        "gaps": ["尚未生成独立完整透明母图", "每次出图前须实际打开并输入匹配参考图",
                 "母图通过后方可按同一身份制作5动作", "卡面与玩法定义未纳入本角色美术扩展补丁",
                 "待Unity下一阶段接入验证"],
        "plannedSourceDesignPath": f"art/characters/{eid}-master-v1.png",
        "actualReferenceInputRecord": None,
        "isProducedByBattlefieldPortraitCrop": False,
        "gameplayCardStatus": "not_defined_by_character_art_authorization",
    }


def action_entity(character: dict) -> dict:
    eid = character["id"]
    return {
        "id": eid, "name": character["name"], "role": "classic_character",
        "scopeGroupId": GROUP, "sourceGroup": character["sourceGroup"],
        "identity": character["identityMotifs"],
        "actions": list(ACTIONS), "viewIds": [VIEW],
        "masterStatus": "pending_master_review", "approvedMaster": None,
        "mirrorAllowed": False, "masterAssetId": "master-" + eid,
        "requiredMasterFile": f"delivery/characters/{eid}/master.png",
        "actionTemplateBasis": "existing_collectible_minion_art_contract_only",
        "gameplayRole": None, "factionId": None, "collectible": None,
        "gameplayDefinitionStatus": "not_specified_by_user",
    }


def action_rows(character: dict, templates: dict) -> list[dict]:
    eid = character["id"]
    rows = []
    for action in ACTIONS:
        rows.append({
            "id": f"anim-{eid}-portrait-{action}",
            "entityId": eid, "entityName": character["name"],
            "scopeGroupId": GROUP, "viewId": VIEW, "actionId": action,
            "status": "pending_direct_2d_keyframes", "acceptanceStatus": "not_reviewed",
            "motionSource": "direct_ai_drawn_2d_keyframes",
            "designSpecification": deepcopy(templates[action]),
            "actualFrames": None, "actualDurationMs": None,
            "actualSourceCanvas": None, "actualOutputCanvas": None,
            "actualAnchor": None, "actualFps": None,
            "approvedMaster": None, "masterAssetId": "master-" + eid,
            "generatedClip": None,
            "outputDirectory": f"delivery/animations/{eid}/front3q/{action}",
            "workingSourceDirectory": f"animations/{eid}/front3q/{action}/source",
            "rgbaSequence": None, "atlas": None, "sliceMap": None,
            "playbackPreview": None, "generationRecord": None,
            "model": None, "quality": None,
            "blockers": ["approved_character_master_missing", "direct_2d_keyframes_not_yet_generated"],
            "unityValidation": "not_started", "actualReferenceInputRecord": None,
            "coordinateSpecificationStatus": "full_body_anchor_pending_measurement_after_master",
        })
    return rows


def simulate(document: dict, operations: list[dict]) -> dict:
    """The small RFC 6902 subset emitted here; operates only on a deep copy."""
    result = deepcopy(document)
    for operation in operations:
        parts = [part.replace("~1", "/").replace("~0", "~")
                 for part in operation["path"].split("/")[1:]]
        parent = result
        for part in parts[:-1]:
            parent = parent[int(part)] if isinstance(parent, list) else parent[part]
        key = parts[-1]
        if operation["op"] == "test":
            actual = parent[int(key)] if isinstance(parent, list) else parent[key]
            require(actual == operation["value"], f"JSON Patch test failed: {operation['path']}")
        elif isinstance(parent, list):
            require(operation["op"] == "add" and key == "-", "Only append arrays are permitted.")
            parent.append(deepcopy(operation["value"]))
        else:
            require(operation["op"] in {"add", "replace"}, "Unsupported patch operation.")
            if operation["op"] == "replace":
                require(key in parent, f"Cannot replace absent key: {operation['path']}")
            parent[key] = deepcopy(operation["value"])
    return result


def make_patch() -> dict:
    inventory, inventory_sha = read(INVENTORY)
    contract, contract_sha = read(CONTRACT)
    proposal, proposal_sha = read(PROPOSAL)
    authorization, authorization_sha = read(AUTHORIZATION)
    require(authorization.get("source") == "actual_user_reply_in_current_chat"
            and authorization.get("userQuote") == "追加独立角色组，保留已通过的81位"
            and authorization.get("artApprovalGranted") is False,
            "Expected the recorded user roster authorization without visual art approval.")
    require(inventory["schemaVersion"] == 1, "Unsupported inventory schema.")
    require(contract["schema"] == "lingfu-duiyi.action-contract.v2", "Unsupported action schema.")
    snapshot = original_master_snapshot(inventory, contract)
    characters = proposal["proposedFirstGroup"]
    require([c["id"] for c in characters] == EXPECTED_IDS, "Proposal differs from the nine reviewed IDs.")
    require(authorization.get("proposedFirstGroupIds") == EXPECTED_IDS,
            "Authorization first-group IDs differ from the proposal.")
    existing_ids = {row["id"] for row in inventory["items"]} | {e["id"] for e in contract["entities"]}
    require(not any(eid in existing_ids or "master-" + eid in existing_ids for eid in EXPECTED_IDS),
            "Classic IDs already exist; stop rather than duplicate or overwrite.")
    require(not any("classic" in name for name in inventory.get("contentScopeGroups", {})),
            "An existing classic content group requires manual reconciliation.")
    templates = {}
    for action in ACTIONS:
        candidates = [a for a in contract["actions"]
                      if a["entityId"].startswith("collectible-") and a["actionId"] == action]
        require(bool(candidates), f"No existing collectible template for {action}")
        templates[action] = deepcopy(candidates[0]["designSpecification"])
    rows = [master_row(c) for c in characters]
    entities = [action_entity(c) for c in characters]
    actions = [a for c in characters for a in action_rows(c, templates)]
    for row in rows:
        require(not safe_file(row["formalOutputPath"]).exists(),
                f"Unregistered classic output already exists: {row['formalOutputPath']}")
    inventory_summary = deepcopy(inventory["summary"])
    for key, delta in {
        "resourceRows": 9, "requiredVariantOutputs": 9,
        "unacceptedRows": 9, "unacceptedVariants": 9,
        "characterMastersRequired": 9, "characterMastersUnaccepted": 9,
        "requiredActions": 45, "remainingUnacceptedActions": 45,
    }.items():
        inventory_summary[key] += delta
    inventory_summary["byCategory"]["character-master"] += 9
    inventory_summary.update(wholeGameArtComplete=False, readyForFinalSubmission=False)
    action_summary = deepcopy(contract["summary"])
    action_summary.update(entities=len(contract["entities"]) + 9,
                          actions=len(contract["actions"]) + 45,
                          classicCharacters=9, classicCharacterActions=45)
    group_summary = {
        "original": {
            "entityIds": [e["id"] for e in contract["entities"]],
            "characterMastersRequired": 81, "characterMastersAccepted": 81,
            "requiredActions": 411, "acceptedActions": contract["summary"]["accepted"],
        },
        GROUP: {
            "label": "经典人物独立扩展首组", "entityIds": EXPECTED_IDS,
            "characterMastersRequired": 9, "characterMastersAccepted": 0,
            "requiredActions": 45, "acceptedActions": 0,
            "suggestedKeyframes": sum(t["targetFrames"] for t in templates.values()) * 9,
            "cardArtRowsIncluded": 0,
        },
    }
    source_hashes = {INVENTORY: inventory_sha, CONTRACT: contract_sha,
                     PROPOSAL: proposal_sha, AUTHORIZATION: authorization_sha}
    now = datetime.now(timezone.utc).isoformat()
    documents = []
    for relative, source, summary, arrays in [
        (INVENTORY, inventory, inventory_summary, {"items": rows}),
        (CONTRACT, contract, action_summary, {"entities": entities, "actions": actions}),
    ]:
        groups = deepcopy(source.get("contentScopeGroups", {}))
        require(not any(key in groups for key in group_summary), "Content group collision.")
        groups.update(deepcopy(group_summary))
        operations = [{"op": "test", "path": "/summary", "value": deepcopy(source["summary"])}]
        operations += [{"op": "add", "path": f"/{key}/-", "value": entry}
                       for key, entries in arrays.items() for entry in entries]
        operations += [{"op": "replace", "path": "/summary", "value": summary},
                       {"op": "add", "path": "/contentScopeGroups", "value": groups},
                       {"op": "replace", "path": "/updatedAt", "value": now}]
        documents.append({"path": relative, "baseFileSha256": source_hashes[relative],
                          "patchFormat": "RFC6902", "operations": operations})
    patch = {
        "schema": "lingfu-duiyi.classic-expansion-contract-patch.v1",
        "createdAt": now, "status": "prepared_unapplied", "applied": False,
        "authority": {
            "scope": "用户已确认追加独立角色组、保留已通过81位；本次9位为建议首组，不是经典人物全集。",
            "authorizationRecord": AUTHORIZATION,
            "userQuote": authorization["userQuote"],
            "handoffBasis": "root delegation to classic_roster_schema in the current chat",
            "proposalRecordStatusAtRead": proposal.get("status"),
            "artApprovalGranted": False,
            "gameplayOrCardApprovalInferred": False,
        },
        "scopeGroupId": GROUP, "sourceFiles": source_hashes,
        "applicationInstructions": [
            "Regenerate this patch immediately before applying if any source-file SHA differs.",
            "Verify every sourceFiles SHA and original81Masters file SHA before applying.",
            "Apply both documents.operations to copies using RFC 6902, then validate all invariants before writing either shared file.",
            "Never skip test operations or apply only one document; no automatic overwrite or merge is authorized by this script.",
            "Preserve every pre-existing item/entity/action exactly, including status, hashes and evidence; only appended rows and top-level summaries/groups/updatedAt change.",
            "After a separate coordinated application, refresh coverage/indexes with scope-aware tooling; do not run legacy card-dependent master rebuild/acceptance against this group.",
        ],
        "original81Masters": snapshot,
        "originalScopeFingerprints": {
            "inventoryItems": canonical_digest(inventory["items"]),
            "actionEntities": canonical_digest(contract["entities"]),
            "actions": canonical_digest(contract["actions"]),
        },
        "styleAndReferences": {
            "direction": proposal["style"],
            "excludedReference": proposal["explicitlyExcludedReference"],
            "identityRule": "统一项目道家Q版美术语言；三国、水浒、西游人物保留各自经典身份，不把画风统一误写成宗教/剧情身份改变。",
            "referencePlanOnly": deepcopy(proposal["referencePlanOnly"]),
            "actuallyOpenedImagesThisTask": [], "actualImageInputsThisTask": [],
            "referenceCollageUsed": False,
            "futureGenerationRequirements": [
                "每次生成或编辑前实际打开与该图匹配的参考图，优先沿用项目已验收同类资源。",
                "将实际选中的参考图作为该次图像输入；不能仅写路径或声称沿用风格。",
                "逐成图记录参考绝对路径、SHA256和用途；参考拼图还须记录拼图路径及所含原图。",
                "不得使用三国志11的游戏立绘、模型或专属设计作为本组参考。",
                "动作必须输入本角色已验收母图；不能只靠其他人物风格参考生产动作。",
            ],
        },
        "cardArtProposal": {
            "status": "separate_recommendation_not_included_in_patch",
            "reason": "现有可收集灵侍的无框卡面原画、完整透明母图、卡内静态肖像和动作独立交付；用户本次仅确定追加人物组。",
            "ifUsedAsCollectibleCards": "建议后续另增9幅无框卡面原画及所需卡内肖像，再确定所属阵营、卡池及规则；当前不填collectible=true、不虚构玩法。",
            "optionalCardArtCount": 9,
            "optionalEntityIds": EXPECTED_IDS,
            "optionalFormalOutputPattern": "delivery/cards/art/{entityId}.png",
            "existingCardArtCountUnchanged": sum(r["category"] == "card-art" for r in inventory["items"]),
        },
        "scopeAccounting": group_summary,
        "expectedTotalsIfApplied": {
            "inventoryResourceRows": len(inventory["items"]) + 9,
            "inventoryRequiredVariants": sum(len(r["variants"]) for r in inventory["items"]) + 9,
            "characterMastersRequired": 90, "characterMastersAccepted": 81,
            "extensionCharacterMastersRequired": 9, "extensionCharacterMastersAccepted": 0,
            "actionEntities": 90, "requiredActions": 456,
            "acceptedActions": contract["summary"]["accepted"],
            "extensionRequiredActions": 45, "extensionAcceptedActions": 0,
            "extensionSuggestedKeyframes": group_summary[GROUP]["suggestedKeyframes"],
            "cardArtRequired": sum(r["category"] == "card-art" for r in inventory["items"]),
            "newImagesProducedByThisTask": 0,
        },
        "directoryConvention": {
            "masterSource": "art/characters/{entityId}-master-v1.png",
            "masterFormal": "delivery/characters/{entityId}/master.png",
            "actionStableId": "anim-{entityId}-portrait-{action}",
            "actionViewId": VIEW,
            "actionSource": "animations/{entityId}/front3q/{action}/source",
            "actionFormal": "delivery/animations/{entityId}/front3q/{action}",
            "note": "稳定portrait标识沿用既有合同；front3q目录沿用当前完整2D生产惯例。全身脚面锚点生成后测量，不能复制旧胸点规格为实测值。",
        },
        "documents": documents,
        "limitations": [
            "No image generated, opened or submitted in this schema-only task; reference paths are plans, not actual inputs.",
            "The new role classic_character is an independent art-contract group; existing minion/token/hero counts remain unchanged.",
            "The proposed nine are a first group, not all characters of the three literary works or proof of whole-game completion.",
            "Accepted master art does not imply accepted animation, card art, or Unity integration.",
        ],
    }
    validate_patch(patch)
    return patch


def validate_patch(patch: dict) -> None:
    require(patch["applied"] is False, "Saved patch must remain unapplied.")
    sources = {}
    for relative, recorded_sha in patch["sourceFiles"].items():
        sources[relative], current_sha = read(relative)
        require(current_sha == recorded_sha, f"Source changed; regenerate patch: {relative}")
    inventory = sources[INVENTORY]
    contract = sources[CONTRACT]
    require(original_master_snapshot(inventory, contract) == patch["original81Masters"],
            "An original81 master snapshot changed.")
    documents = {d["path"]: d for d in patch["documents"]}
    require(set(documents) == {INVENTORY, CONTRACT}, "Unexpected patch target.")
    after = {}
    for relative, document in documents.items():
        require(document["baseFileSha256"] == patch["sourceFiles"][relative], "Guard hash mismatch.")
        after[relative] = simulate(sources[relative], document["operations"])
    inv_after, contract_after = after[INVENTORY], after[CONTRACT]
    for old, updated, key in [(inventory, inv_after, "items"),
                              (contract, contract_after, "entities"),
                              (contract, contract_after, "actions")]:
        require(updated[key][:len(old[key])] == old[key], f"Existing {key} changed.")
        ids = [entry["id"] for entry in updated[key]]
        require(len(ids) == len(set(ids)), f"Duplicate {key} ID after applying.")
    require(len(inv_after["items"]) == len(inventory["items"]) + 9, "Expected 9 new master rows.")
    require(len(contract_after["entities"]) == 90 and len(contract_after["actions"]) == 456,
            "Expected 90 entities and 456 actions after applying.")
    new_rows = inv_after["items"][len(inventory["items"]):]
    new_entities = contract_after["entities"][81:]
    new_actions = contract_after["actions"][411:]
    require([e["id"] for e in new_entities] == EXPECTED_IDS, "Unexpected expansion roster.")
    require(all(e["role"] == "classic_character" and e["approvedMaster"] is None
                and e["actions"] == ACTIONS for e in new_entities), "Invalid independent entity scope.")
    require(all(r["category"] == "character-master" and r["production"] == "not_started"
                and r["artAcceptance"] == "not_reviewed" and r["sourceDesignPath"] is None
                and r["variants"][0]["sha256"] is None for r in new_rows), "New master falsely claims production/acceptance.")
    for eid in EXPECTED_IDS:
        require([a["actionId"] for a in new_actions if a["entityId"] == eid] == ACTIONS,
                f"Five-action coverage mismatch: {eid}")
    require(all(a["acceptanceStatus"] == "not_reviewed" and a["approvedMaster"] is None
                and a["actualFrames"] is None and a["rgbaSequence"] is None for a in new_actions),
            "New action falsely claims production/acceptance.")
    require(Counter(r["category"] for r in inv_after["items"])["character-master"] == 90,
            "Master inventory total mismatch.")
    for key in ("acceptedRows", "acceptedVariants", "characterMastersAccepted", "cardArtRequired", "cardArtAccepted"):
        require(inv_after["summary"][key] == inventory["summary"][key], f"Existing acceptance/card total changed: {key}")
    for key in ("heroes", "tutorialEnemies", "collectibleMinions", "tokenMinions", "accepted", "completed", "minionAndTokenActions"):
        require(contract_after["summary"][key] == contract["summary"][key], f"Original action-role total changed: {key}")


def render_note(patch: dict) -> str:
    totals = patch["expectedTotalsIfApplied"]
    new_rows = [o["value"] for d in patch["documents"] if d["path"] == INVENTORY
                for o in d["operations"] if o["path"] == "/items/-"]
    lines = [
        "# 经典人物独立扩展合同补丁（尚未应用）", "",
        "用户已确认追加独立角色组并保留已通过81位；本次9位为建议首组，不代表三部作品人物全集。",
        "此脚本只生成本JSON补丁和本说明；未改共享清单、动作合同、docs、README，未出图、未自动验收、未操作Git。", "",
        f"应用前仍是81母图/411动作。应用后：{totals['inventoryResourceRows']}资源行、{totals['inventoryRequiredVariants']}用途变体、90母图/456动作；原81母图仍通过，新增9母图与45动作均未制作/未审核。",
        f"新增动作每人 enter、idle、attack、hurt、exit；沿用既有collectible规格，建议6/4/6/4/6帧，9人共{totals['extensionSuggestedKeyframes']}起始关键帧。原有角色、动作、哈希、状态、证据原样保留。", "",
        "卡面建议：若这组后续作为可收集卡使用，按既有结构另列9幅无框卡面原画及所需卡内静态肖像。当前未确定阵营/规则/可收集玩法，补丁未增卡图行；现有121幅卡图不变。", "",
        "新增role=classic_character、scopeGroupId=classic-literature-01；复用灵侍动作模板仅为美术生产规格，不将新角色归入原60个可收集灵侍。原组与扩展组在contentScopeGroups分别统计。", "",
        "机械应用：协调者先核对sourceFiles全部SHA及81母图SHA；任一变动先重跑脚本。对两个目标文件的副本按RFC6902执行documents[].operations，全部校验成功后协调写入两表。不得跳过test，不得只写其中一表。脚本没有--apply入口。", "",
        "后续登记须采用支持独立经典组的工具：旧complete_character_master_inventory.py假设81实体并依赖每个角色已有卡图，旧accept_continuation_master.py强制referenceCardArt；不能直接用于这组。覆盖表及交付索引在正式应用后由协调者刷新。", "",
        "稳定动作ID继续使用portrait，实际目录采用现行front3q；全身脚面锚点母图后测量，未把旧胸点坐标当成新图实测值。", "",
        "| 角色 | 母图正式目标（未生成） | 动作正式目录（每人5项） |", "| --- | --- | --- |",
    ]
    for row in new_rows:
        lines.append(f"| {row['name']} | `{ROOT / row['formalOutputPath']}` | `{ROOT / ('delivery/animations/' + row['entityId'] + '/front3q')}` |")
    lines += ["", "参考图（仅建议，未实际打开或作为图像输入；本任务只准备合同，没有成图）：", ""]
    for reference in patch["styleAndReferences"]["referencePlanOnly"]:
        lines.append(f"- `{reference['absolutePath']}`：{reference['purpose']}。")
    lines += ["", "未使用参考拼图。后续每次出图前须实际打开匹配参考并将其作为图像输入，逐成图记录实际绝对路径、SHA与用途；优先项目已通过同类资源，明确排除《三国志11》立绘、模型及专属造型。", "",
              "运行：`python scripts/prepare_classic_expansion_patch.py`；只读复核已保存补丁：`python scripts/prepare_classic_expansion_patch.py --check`。", ""]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate saved patch; write nothing.")
    args = parser.parse_args()
    if args.check:
        patch, _ = read(PATCH)
        validate_patch(patch)
    else:
        patch = make_patch()
        # Recheck after simulation; never publish a patch silently based on moving inputs.
        for relative, expected in patch["sourceFiles"].items():
            require(read(relative)[1] == expected, f"Source changed while preparing: {relative}")
        (ROOT / PATCH).write_text(json.dumps(patch, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (ROOT / NOTE).write_text(render_note(patch), encoding="utf-8")
    print(json.dumps({"status": "checked_unapplied" if args.check else "prepared_unapplied",
                      "sharedFilesModified": False, "patch": str(ROOT / PATCH),
                      "note": str(ROOT / NOTE), "expectedTotalsIfApplied": patch["expectedTotalsIfApplied"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
