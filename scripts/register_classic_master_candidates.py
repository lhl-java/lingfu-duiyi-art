"""Validate nine independent classic master packages and normalize review links.

Default: check original files and write only this task's bridge/QA/reference/
overview artifacts. --apply additionally registers exact candidates as in_review
in the two shared tables. --build-review explicitly builds the common pending
queue after registration. No image generation, acceptance, GUI, Git or old
card-dependent stage/accept helper is invoked.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from html import escape
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image
from review_batch_utils import ROOT, read, rel, sha, stamp, within, write, master_entry
from stage_character_master import alpha_measure, prepare_image


GROUP = "classic-literature-01"
BASE = "classic-expansion-20261129"
RECORDS = "records/continuation-20261127"
BRIDGES = RECORDS + "/classic-master-bridges"
QA = "qa/continuation-20261127"
INVENTORY = "records/art-inventory.json"
CONTRACT = "animations/action-contract.json"
OVERVIEW = "previews/continuation-20261127/classic-master-overview.html"
OVERVIEW_RECORD = RECORDS + "/classic-master-overview.json"
REFERENCE_JSON = RECORDS + "/classic-master-actual-reference-inputs.json"
REFERENCE_MD = "docs/classic-character-references-20261129.md"
AUDIT = RECORDS + "/classic-master-registration-audit.json"
ROSTER = [
    ("guanyu", "classic-sanguo-guanyu", "关羽", "三国"),
    ("zhangfei", "classic-sanguo-zhangfei", "张飞", "三国"),
    ("zhugeliang", "classic-sanguo-zhugeliang", "诸葛亮", "三国"),
    ("linchong", "classic-shuihu-linchong", "林冲", "水浒"),
    ("wusong", "classic-shuihu-wusong", "武松", "水浒"),
    ("luzhishen", "classic-shuihu-luzhishen", "鲁智深", "水浒"),
    ("sunwukong", "classic-xiyou-sunwukong", "孙悟空", "西游"),
    ("zhubajie", "classic-xiyou-zhubajie", "猪八戒", "西游"),
    ("tangsanzang", "classic-xiyou-tangsanzang", "唐僧", "西游"),
]
IDS = {entry[1] for entry in ROSTER}
ACTIONS = ["enter", "idle", "attack", "hurt", "exit"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def first_record_time(path, field, bindings):
    """Keep hash-bound bridge artifacts stable across repeat checks/registration."""
    if within(path).is_file():
        existing = read(path)
        for key, expected in bindings.items():
            require(existing.get(key) == expected, f"Existing artifact binds different bytes; resolve/version it explicitly: {path}")
        return existing.get(field) or stamp()
    return stamp()


def package_path(package, value):
    """Package metadata uses local paths; manifest.files uses root-relative paths."""
    value = Path(value)
    if value.is_absolute():
        result = within(value)
    else:
        direct, local = within(value), within(Path(package) / value)
        candidates = list(dict.fromkeys(p for p in (direct, local) if p.is_file()))
        require(len(candidates) == 1, f"Missing or ambiguous package path {package}: {value}")
        result = candidates[0]
    require(result.is_relative_to(within(package)), f"Package pointer escapes its own package: {value}")
    return rel(result)


def normalize_reference(package, reference, accepted_files):
    value = reference["path"]
    path = rel(value) if Path(value).is_absolute() else package_path(package, value)
    require(sha(path) == reference["sha256"], f"Reference SHA changed: {path}")
    require(reference.get("viewedBeforeGeneration") is True and reference.get("inputToGeneration") is True,
            f"Reference is only planned, not recorded as viewed/submitted: {path}")
    require(bool(reference.get("purpose")), f"Reference purpose missing: {path}")
    require(not any(word in path.lower() for word in ("三国志11", "san11", "rotk11")),
            "Excluded 三国志11 reference path found.")
    result = deepcopy(reference)
    result["path"] = path
    if reference.get("generationRecord") or reference.get("role") == "edit_target":
        record = (package_path(package, reference["generationRecord"]) if reference.get("generationRecord")
                  else package_path(package, str(within(path)) + ".generation.json"))
        result["generationRecord"] = record
        if reference.get("generationRecordSha256"):
            require(sha(record) == reference["generationRecordSha256"], f"Reference generation record changed: {record}")
        result["generationRecordSha256"] = sha(record)
        require(read(record)["sha256"] == reference["sha256"], "Edit-target source lineage mismatch.")
        result["approvedProjectMasterVerified"] = False
    else:
        require(accepted_files.get(path) == reference["sha256"], f"Style reference is not an original approved master: {path}")
        result["approvedProjectMasterVerified"] = True
    return result


def check_generation(package, generation_name, accepted_files, history=False):
    generation = read(generation_name)
    source = package_path(package, generation["file"])
    require(sha(source) == generation["sha256"], f"Native source SHA mismatch: {source}")
    prompt = package_path(package, generation.get("promptFile") or generation["prompt"])
    suffix = "-v1" if history else ""
    invocation_name = package_path(package, f"invocation{suffix}.json")
    references_name = package_path(package, generation["referencesFile"])
    receipt_name = package_path(package, generation.get("receipt", f"generation-receipt{suffix}.json"))
    invocation, references, receipt = read(invocation_name), read(references_name), read(receipt_name)
    prompt_text = within(prompt).read_text(encoding="utf-8-sig")
    require(prompt_text.rstrip("\r\n") == invocation["prompt"].rstrip("\r\n"), f"Prompt differs from invocation: {prompt}")
    require(generation["submittedParameters"] == invocation, f"Recorded invocation differs: {generation_name}")
    require(invocation.get("transparent_background") is True, "Transparent generation was not requested.")
    require(receipt.get("status") == "succeeded" and receipt.get("tool") == generation.get("tool") == "image_gen.imagegen",
            f"Successful built-in tool receipt missing: {receipt_name}")
    require(package_path(package, receipt["sourceCopy"]) == source, "Receipt names another source.")
    require(receipt.get("actualModel") == generation.get("actualModel")
            and receipt.get("actualQuality") == generation.get("actualQuality"), "Model/quality evidence mismatch.")
    require(references.get("referenceCollage") is None, "Unexpected reference collage requires explicit lineage handling.")
    normalized_refs = [normalize_reference(package, ref, accepted_files) for ref in generation["references"]]
    report_refs = [normalize_reference(package, ref, accepted_files) for ref in references["references"]]
    require(normalized_refs == report_refs, f"Generation/reference record differs: {references_name}")
    submitted_paths = [rel(value) for value in invocation["referenced_image_paths"]]
    require(submitted_paths == [r["path"] for r in normalized_refs], f"Actual ordered image inputs differ: {invocation_name}")
    for name, expected in generation.get("inputRecordHashes", {}).items():
        require(sha(package_path(package, name)) == expected, f"Input-record SHA changed: {name}")
    with Image.open(within(source)) as image:
        image.load()
        require(image.format == "PNG" and image.mode == "RGBA" and image.size == (1254, 1254), f"Native source must be 1254 RGBA PNG: {source}")
        require(image.getchannel("A").getextrema() == (0, 255), f"Source lacks real variable alpha: {source}")
        require(generation["originalNativeSize"] == list(image.size) and generation["mode"] == image.mode,
                f"Native size/mode sidecar mismatch: {source}")
    for dependency in generation.get("derivedFrom", []):
        dep = package_path(package, dependency["path"])
        dep_record = package_path(package, dependency["generationRecord"])
        require(sha(dep) == dependency["sha256"] and sha(dep_record) == dependency["generationRecordSha256"],
                "Edited source's original dependency changed.")
        require(read(dep_record)["sha256"] == dependency["sha256"], "Edited source dependency/hash mismatch.")
    return dict(generation=generation, source=source, sourceSha256=sha(source),
                generationRecord=generation_name, generationRecordSha256=sha(generation_name),
                prompt=prompt, promptSha256=sha(prompt), references=normalized_refs,
                referencesRecord=references_name, referencesRecordSha256=sha(references_name),
                invocation=invocation_name, invocationSha256=sha(invocation_name),
                receipt=receipt_name, receiptSha256=sha(receipt_name), history=history)


def inspect_package(short, eid, name, group, accepted_files):
    package = f"{BASE}/{short}-master-v1"
    manifest_name = package + "/package-manifest.json"
    manifest = read(manifest_name)
    require(manifest["entityId"] == eid and manifest["packageRootRelative"] == package, "Package belongs to another entity.")
    file_hashes = {}
    for entry in manifest["files"]:
        path = within(entry["path"])
        require(path.is_relative_to(within(package)), "Manifest file escapes its package.")
        relative = rel(path)
        require(relative not in file_hashes, f"Duplicate manifest file: {relative}")
        require(path.stat().st_size == entry["bytes"] and sha(path) == entry["sha256"], f"Package manifest file changed: {relative}")
        file_hashes[relative] = entry["sha256"]
    for filename in ("source.png", "source.png.generation.json", "master.png", "master.png.processing.json",
                     "qa.json", "prompt.txt", "invocation.json", "generation-receipt.json", "references.json"):
        require(package + "/" + filename in file_hashes, f"Required source-chain file is absent from manifest: {filename}")
    for local, expected in manifest["sourceChain"].items():
        require(sha(package_path(package, local)) == expected, f"Package sourceChain changed: {local}")
    qa_name, process_name = package + "/qa.json", package + "/master.png.processing.json"
    require(sha(qa_name) == manifest["qaSha256"], f"Package QA changed: {qa_name}")
    native = check_generation(package, package + "/source.png.generation.json", accepted_files)
    require(native["generation"]["entityId"] == eid, "Native generation identity mismatch.")
    stages = []
    if short == "tangsanzang":
        initial = check_generation(package, package + "/source-v1.png.generation.json", accepted_files, history=True)
        require(initial["generation"]["entityId"] == eid, "Initial Tang Sanzang identity mismatch.")
        require(native["references"][0]["path"] == initial["source"] and native["references"][0]["sha256"] == initial["sourceSha256"],
                "Tang Sanzang v2 edit does not bind the retained v1.")
        stages.append(initial)
    stages.append(native)
    processing, qa = read(process_name), read(qa_name)
    formal = package_path(package, processing["file"])
    require(formal == package + "/master.png" and sha(formal) == processing["sha256"], "Candidate processing/file mismatch.")
    dependency = processing["derivedFrom"][0]
    require(package_path(package, dependency["path"]) == native["source"] and dependency["sha256"] == native["sourceSha256"],
            "Padded candidate does not bind this native source.")
    require(package_path(package, dependency["generationRecord"]) == native["generationRecord"], "Processing names another generation record.")
    if dependency.get("generationRecordSha256"):
        require(dependency["generationRecordSha256"] == native["generationRecordSha256"], "Processing's native generation-record SHA changed.")
    require(processing["sourceNativeSize"] == [1254, 1254] and processing["canvas"] == [1344, 1344]
            and processing["sourceOffset"] == [45, 45] and processing["sourceScale"] == 1
            and processing["upscaled"] is False and processing["cropped"] is False
            and processing["alphaCleanup"] == {"enabled": False, "changedPixelCount": 0}, "Unexpected source transform or alpha cleanup.")
    with Image.open(within(native["source"])) as source, Image.open(within(formal)) as output:
        source.load(); output.load()
        expected, offset, source_alpha, changed = prepare_image(source, False)
        require(output.format == "PNG" and output.mode == "RGBA" and output.size == (1344, 1344), "Output is not 1344 RGBA PNG.")
        require(expected.tobytes() == output.tobytes() and offset == [45, 45] and changed == 0,
                f"Native pixels or transparent padding differ: {formal}")
        require(source_alpha == processing["sourceAlpha"] and alpha_measure(output) == processing["alpha"], "Recorded alpha measurements differ.")
        require(alpha_measure(output, 8) == processing["visibleAlphaAbove8"], "Visible-alpha measurements differ.")
    previews = []
    for size in (512, 256):
        preview = package + f"/light-dark-{size}.png"
        require(preview in file_hashes, f"Missing preview in manifest: {preview}")
        preview_record = read(preview + ".processing.json")
        require(package_path(package, preview_record["file"]) == preview and sha(preview) == preview_record["sha256"], "Preview SHA differs.")
        require(package_path(package, preview_record["source"]) == formal and preview_record["sourceSha256"] == sha(formal), "Preview belongs to another candidate.")
        require(preview_record["cellSize"] == [size, size] and preview_record["formalAsset"] is False, "Preview scale/formal status mismatch.")
        with Image.open(within(preview)) as image:
            image.load()
            require(image.format == "PNG" and image.size == (size * 2, size), "Unexpected light/dark preview layout.")
        previews.append(preview)
    qa_refs = [normalize_reference(package, ref, accepted_files) for ref in qa["referencesActuallyViewedAndSubmitted"]]
    require(qa_refs == native["references"], "Package QA lists another actual reference invocation.")
    warnings = list(dict.fromkeys([*processing.get("warnings", []), *qa.get("warnings", [])]))
    return dict(entityId=eid, name=name, sourceGroup=group, package=package,
                packageManifest=manifest_name, packageManifestSha256=sha(manifest_name),
                packageFiles=file_hashes, originalProcessingRecord=process_name,
                originalProcessingRecordSha256=sha(process_name), originalQaRecord=qa_name,
                originalQaRecordSha256=sha(qa_name), originalProcessing=processing,
                native=native, stages=stages, file=formal, sha256=sha(formal),
                previews=previews, warnings=warnings,
                originalAssistantVisualObservations=deepcopy(qa.get("assistantVisualObservations", {})))


def write_bridges(candidate):
    eid, native = candidate["entityId"], candidate["native"]
    generation_name, process_name = f"{BRIDGES}/{eid}-source-link.json", f"{BRIDGES}/{eid}-processing.json"
    qa_name = f"{QA}/{eid}-master.json"
    normalized_at = first_record_time(generation_name, "normalizedAt", {
        "originalGenerationRecordSha256": native["generationRecordSha256"],
        "originalPackageManifestSha256": candidate["packageManifestSha256"]})
    generation = dict(schemaVersion=1, entityId=eid, scopeGroupId=GROUP,
        operation="original_generation_metadata_path_normalization_only",
        file=native["source"], sha256=native["sourceSha256"], prompt=native["prompt"],
        promptFile=native["prompt"], promptSha256=native["promptSha256"],
        references=deepcopy(native["references"]),
        originalGenerationRecord=native["generationRecord"], originalGenerationRecordSha256=native["generationRecordSha256"],
        originalPackageManifest=candidate["packageManifest"], originalPackageManifestSha256=candidate["packageManifestSha256"],
        originalReferencesRecord=native["referencesRecord"], originalReferencesRecordSha256=native["referencesRecordSha256"],
        originalInvocation=native["invocation"], originalInvocationSha256=native["invocationSha256"],
        originalReceipt=native["receipt"], originalReceiptSha256=native["receiptSha256"],
        originalNativeSize=[1254, 1254], mode="RGBA", tool=native["generation"]["tool"],
        route=native["generation"].get("route"), actualModel=native["generation"].get("actualModel"),
        actualQuality=native["generation"].get("actualQuality"),
        modelQualityReason=native["generation"].get("modelQualityReason", "Host did not disclose actual model/quality."),
        generationRecordedAt=native["generation"].get("recordedAt"), normalizedAt=normalized_at,
        artAcceptance="pending_user_review", userVisualReviewStatus="pending", unityValidation="not_started",
        note="A path bridge to original metadata, not another generation. Submitted parameters and complete edit history remain bound by original-record SHA.")
    if len(candidate["stages"]) > 1:
        generation["priorGenerationRecords"] = [dict(path=s["generationRecord"], sha256=s["generationRecordSha256"], source=s["source"],
                                                    sourceSha256=s["sourceSha256"], status="unaccepted_superseded_initial_candidate") for s in candidate["stages"][:-1]]
    write(generation_name, generation)
    processing = deepcopy(candidate["originalProcessing"])
    processing.update(file=candidate["file"], source=native["source"], generationRecord=generation_name,
        previews=candidate["previews"], warnings=candidate["warnings"],
        originalProcessingRecord=candidate["originalProcessingRecord"], originalProcessingRecordSha256=candidate["originalProcessingRecordSha256"],
        originalGenerationRecord=native["generationRecord"], originalGenerationRecordSha256=native["generationRecordSha256"],
        originalPackageManifest=candidate["packageManifest"], originalPackageManifestSha256=candidate["packageManifestSha256"],
        pathNormalizationOnly=True, normalizedAt=normalized_at,
        derivedFrom=[dict(path=native["source"], sha256=native["sourceSha256"], generationRecord=generation_name,
                         generationRecordSha256=sha(generation_name),
                         originalGenerationRecord=native["generationRecord"], originalGenerationRecordSha256=native["generationRecordSha256"])])
    write(process_name, processing)
    qa_at = first_record_time(qa_name, "recordedAt", {"originalPackageManifestSha256": candidate["packageManifestSha256"]})
    top_qa = dict(schemaVersion=1, assetId="master-" + eid, entityId=eid, name=candidate["name"], scopeGroupId=GROUP,
        recordedAt=qa_at, status="technical_checked_candidate_pending_user_review", artAcceptance="in_review",
        userVisualReviewStatus="pending", userReviewConfirmed=False, unityValidation="not_started",
        processingRecord=process_name, generationRecord=generation_name,
        originalPackageManifest=candidate["packageManifest"], originalPackageManifestSha256=candidate["packageManifestSha256"],
        originalQaRecord=candidate["originalQaRecord"], originalQaRecordSha256=candidate["originalQaRecordSha256"],
        candidate=dict(file=candidate["file"], sha256=candidate["sha256"], source=native["source"], generationRecord=generation_name,
                       sourceNativeSize=[1254, 1254], canvas=[1344, 1344]),
        technicalChecks=dict(packageManifestFilesChecked=len(candidate["packageFiles"]), sourceMode="RGBA", sourceNativeSize=[1254, 1254],
            canvas=[1344, 1344], sourceOffset=[45, 45], sourceScale=1, upscaled=False, alphaCleanupApplied=False,
            nativePixelsPreserved=True, rgbaTransparentPaddingVerified=True, promptInvocationReferenceChainChecked=True,
            generationInvocationCount=len(candidate["stages"]), previewsChecked=2),
        warnings=candidate["warnings"], inheritedAssistantVisualObservations=candidate["originalAssistantVisualObservations"],
        inheritedObservationScope="Copied from original package QA; not a new visual review or acceptance.",
        noNewGeneration=True, computerUseUsed=False,
        scope="Technical file/hash/padding/provenance checks only; no new visual opinion or user art acceptance.",
        allGameArtComplete=False)
    write(qa_name, top_qa)
    candidate.update(generationRecord=generation_name, processingRecord=process_name, qaRecord=qa_name)


def candidate_registration(inventory, contract, candidates):
    updated_inventory, updated_contract = deepcopy(inventory), deepcopy(contract)
    rows = {r["id"]: r for r in updated_inventory["items"]}
    entities = {e["id"]: e for e in updated_contract["entities"]}
    for candidate in candidates:
        eid, native = candidate["entityId"], candidate["native"]
        row, entity = rows["master-" + eid], entities[eid]
        require(row["artAcceptance"] != "accepted" and entity.get("approvedMaster") is None, f"Refusing to overwrite an accepted classic master: {eid}")
        require(row["scopeGroupId"] == entity["scopeGroupId"] == GROUP and entity["actions"] == ACTIONS, "Independent classic scope mismatch.")
        require(len(row["variants"]) == 1 and row["variants"][0]["artAcceptance"] != "accepted", "Only one unaccepted default master is expected.")
        current = entity.get("candidateMaster")
        require(not current or current.get("sha256") == candidate["sha256"], "Different candidate requires explicit resolution.")
        target = f"delivery/characters/{eid}/master.png"
        require(row["formalOutputPath"] == row["variants"][0]["outputPath"] == target, "Preserve the contracted formal output target.")
        row.update(sourceDesignPath=native["source"], actualOutputPath=candidate["file"], sha256=candidate["sha256"],
            previewPath=candidate["previews"][0], production="processed", artAcceptance="in_review", unityValidation="not_started",
            actualNativeCanvas=[1254, 1254], actualOutputCanvas=[1344, 1344], generationRecord=candidate["generationRecord"],
            processingRecord=candidate["processingRecord"], qaEvidence=[candidate["qaRecord"], candidate["originalQaRecord"]],
            candidateStatus="candidate_pending_user_review", userVisualReviewPending=True,
            actualReferenceInputRecord=REFERENCE_JSON,
            gaps=["9位经典母图已有候选，等待用户逐图视觉验收", "5动作仍缺本角色已验收母图，不能解锁或自动通过",
                  "卡面与玩法定义未纳入本角色美术扩展", "待Unity下一阶段接入验证"])
        row["specification"].update(actualNativeCanvas=[1254, 1254], actualOutputCanvas=[1344, 1344],
            colorSpaceVerified=False, actualColorMetadata=deepcopy(candidate["originalProcessing"].get("colorMetadata", {})))
        row["variants"][0].update(actualOutputPath=candidate["file"], sha256=candidate["sha256"], actualCanvas=[1344, 1344],
            mode="RGBA", production="processed", artAcceptance="in_review", unityValidation="not_started",
            generationRecord=candidate["generationRecord"], processingRecord=candidate["processingRecord"],
            qaEvidence=[candidate["qaRecord"], candidate["originalQaRecord"]],
            formalFileExists=within(target).is_file(), actualFileExists=True,
            candidateStatus="candidate_pending_user_review", userVisualReviewPending=True, candidateBatchDate="20261127")
        entity.update(masterStatus="candidate_pending_user_review",
            candidateMaster=dict(file=candidate["file"], sha256=candidate["sha256"], source=native["source"],
                sourceSha256=native["sourceSha256"], generationRecord=candidate["generationRecord"],
                processingRecord=candidate["processingRecord"], qaRecord=candidate["qaRecord"],
                originalPackageManifest=candidate["packageManifest"], originalPackageManifestSha256=candidate["packageManifestSha256"],
                artAcceptance="pending_user_review", canvas=[1344, 1344], sourceOffset=[45, 45], sourceScale=1))
    original_rows = [r for r in inventory["items"] if r.get("entityId") not in IDS]
    require([r for r in updated_inventory["items"] if r.get("entityId") not in IDS] == original_rows,
            "An original inventory row changed.")
    original_entities = [e for e in contract["entities"] if e["id"] not in IDS]
    require(len(original_entities) == 81 and [e for e in updated_contract["entities"] if e["id"] not in IDS] == original_entities,
            "An original81 entity changed.")
    require(updated_contract["actions"] == contract["actions"], "Action contract entries must remain byte-for-value unchanged.")
    classic_actions = [a for a in updated_contract["actions"] if a["entityId"] in IDS]
    require(len(classic_actions) == 45 and all(a.get("approvedMaster") is None and "approved_character_master_missing" in a["blockers"]
            and a["acceptanceStatus"] == "not_reviewed" for a in classic_actions), "Classic action master blockers must remain.")
    for key in ("characterMastersAccepted", "acceptedRows", "acceptedVariants", "completeActionsAccepted"):
        require(updated_inventory["summary"][key] == inventory["summary"][key], "Registration cannot increment acceptance.")
    summary = updated_inventory["summary"]
    summary["rowsWithAnyObservedOutput"] = sum(any(within(v.get("actualOutputPath", v["outputPath"])).is_file() for v in r["variants"]) for r in updated_inventory["items"])
    summary["observedUseCaseVariants"] = sum(within(v.get("actualOutputPath", v["outputPath"])).is_file() for r in updated_inventory["items"] for v in r["variants"])
    summary.update(wholeGameArtComplete=False, readyForFinalSubmission=False)
    for document in (updated_inventory, updated_contract):
        scope = document["contentScopeGroups"][GROUP]
        scope.update(characterMastersProduced=9, characterMastersPendingUserReview=9, characterMastersAccepted=0)
        document["updatedAt"] = stamp()
    return updated_inventory, updated_contract


def compatibility_check(candidate, inventory):
    rows = {r["id"]: r for r in inventory["items"]}
    entry = master_entry(candidate["qaRecord"], rows)
    require(entry and entry["sha256"] == candidate["sha256"] and len(entry["previews"]) == 2,
            "review_batch_utils.master_entry failed to discover the normalized candidate.")
    processing, generation = read(candidate["processingRecord"]), read(candidate["generationRecord"])
    require(sha(processing["file"]) == entry["sha256"] and sha(processing["source"]) == generation["sha256"], "Generic master source binding failed.")
    require(processing["derivedFrom"][0]["generationRecordSha256"] == sha(processing["generationRecord"]), "Normalized generation-link SHA mismatch.")
    require(sha(generation["prompt"]) == generation["promptSha256"], "Generic prompt check failed.")
    for reference in generation["references"]:
        require(sha(reference["path"]) == reference["sha256"], "Generic reference check failed.")
    return entry


def build_reference_report(candidates):
    assets, md = [], ["# 经典人物母图：实际参考图记录", "",
        "本表逐图核对已落盘原始生成记录、实际提交参数、参考文件和SHA；不是提示词拟定参考。原生成代理记录了每次调用前使用view_image实际打开参考，本登记脚本核对证据链，没有重新生成或补记新的查看事件。", "",
        "统一项目道家Q版绘画风格，经典人物保持身份；唐僧保持佛门身份。未使用《三国志11》游戏立绘、模型或专属造型，未使用参考拼图。9张当前母图均待用户视觉审核。", ""]
    for candidate in candidates:
        stages = []
        md += [f"## {candidate['name']} · `{candidate['entityId']}`", "",
               f"- 当前母图：`{within(candidate['file'])}`；SHA256 `{candidate['sha256']}`。",
               f"- 原包：`{within(candidate['packageManifest'])}`；SHA256 `{candidate['packageManifestSha256']}`。", ""]
        for stage in candidate["stages"]:
            label = "v1初次生成（未通过，已由v2替代）" if stage["history"] else ("v2真实背景编辑（当前候选）" if len(candidate["stages"]) > 1 else "初次真实生成（当前候选）")
            refs = []
            md += [f"### {label}", "", f"原生图：`{within(stage['source'])}`；SHA256 `{stage['sourceSha256']}`。",
                   f"实际提示词：`{within(stage['prompt'])}`；SHA256 `{stage['promptSha256']}`。", ""]
            for index, reference in enumerate(stage["references"], 1):
                record = deepcopy(reference)
                record.update(inputImageIndex=index, absolutePath=str(within(reference["path"])))
                refs.append(record)
                md.append(f"- 输入图{index}：`{record['absolutePath']}`。用途：{reference['purpose']} SHA256 `{reference['sha256']}`。")
            md += ["", f"提交参数：`{within(stage['invocation'])}`；原生成记录：`{within(stage['generationRecord'])}`。", ""]
            stages.append(dict(label=label, operation="targeted_background_edit" if len(candidate["stages"]) > 1 and not stage["history"] else "initial_generation",
                source=stage["source"], sourceAbsolutePath=str(within(stage["source"])), sourceSha256=stage["sourceSha256"],
                prompt=stage["prompt"], promptAbsolutePath=str(within(stage["prompt"])), promptSha256=stage["promptSha256"],
                generationRecord=stage["generationRecord"], generationRecordSha256=stage["generationRecordSha256"],
                invocation=stage["invocation"], invocationSha256=stage["invocationSha256"],
                receipt=stage["receipt"], receiptSha256=stage["receiptSha256"],
                referencesRecord=stage["referencesRecord"], referencesRecordSha256=stage["referencesRecordSha256"],
                actualReferences=refs, referenceCollage=None, sourceSuperseded=stage["history"]))
        assets.append(dict(entityId=candidate["entityId"], name=candidate["name"], sourceGroup=candidate["sourceGroup"],
            file=candidate["file"], absolutePath=str(within(candidate["file"])), sha256=candidate["sha256"],
            packageManifest=candidate["packageManifest"], packageManifestSha256=candidate["packageManifestSha256"],
            generationStages=stages, artAcceptance="pending_user_review"))
    recorded_at = first_record_time(REFERENCE_JSON, "recordedAt", {"assets": assets})
    report = dict(schemaVersion=1, recordedAt=recorded_at, assets=assets, currentMasterCount=9,
        actualGenerationInvocationCount=sum(len(a["generationStages"]) for a in assets), referenceCollageUsed=False,
        referenceAuthority="Original package invocation+generation+reference records, all hashes rechecked; no proposed-input lists promoted into actual-use claims.",
        imagesGeneratedByRegistrationScript=0, computerUseUsed=False, allGameArtComplete=False)
    write(REFERENCE_JSON, report)
    within(REFERENCE_MD).parent.mkdir(parents=True, exist_ok=True)
    within(REFERENCE_MD).write_text("\n".join(md), encoding="utf-8")


def build_overview(candidates, entries):
    sections, snapshots = [], []
    for candidate, entry in zip(candidates, entries):
        sections += [f"<article><h2>{escape(candidate['name'])}<small>{escape(candidate['sourceGroup'])} · 待用户审核</small></h2>",
            f"<p><code>{escape(candidate['entityId'])}</code><br>原生1254×1254 RGBA → 1344×1344透明补边；每边45px，像素尺度1。</p>"]
        for preview in entry["previews"]:
            sections.append(f'<a href="../../{escape(preview["file"])}"><img loading="lazy" src="../../{escape(preview["file"])}" alt="{escape(candidate["name"])} 明暗预览"></a>')
        links = [(candidate["file"], "1344母图"), (candidate["native"]["source"], "1254源图"),
                 (candidate["qaRecord"], "技术核对"), (candidate["package"] + "/preview.html", "原包预览")]
        sections.append("<p>" + " · ".join(f'<a href="../../{escape(path)}">{escape(label)}</a>' for path, label in links) + "</p>")
        sections.append(f'<p class="hash">SHA256 {escape(candidate["sha256"])}</p>')
        sections += [f'<p class="warning">{escape(str(warning))}</p>' for warning in candidate["warnings"]]
        observation = candidate["originalAssistantVisualObservations"]
        sections.append('<details><summary>原包制作代理的观察记录（未获用户验收）</summary><ul>')
        sections += [f'<li>{escape(str(note))}</li>' for note in [*observation.get("observed", []), *observation.get("limitations", [])]]
        sections.append('</ul></details>')
        sections.append("</article>")
        snapshots.append(dict(entityId=candidate["entityId"], name=candidate["name"], sourceGroup=candidate["sourceGroup"],
            file=candidate["file"], sha256=candidate["sha256"], source=candidate["native"]["source"], sourceSha256=candidate["native"]["sourceSha256"],
            generationRecord=candidate["generationRecord"], generationRecordSha256=sha(candidate["generationRecord"]),
            processingRecord=candidate["processingRecord"], processingRecordSha256=sha(candidate["processingRecord"]),
            qaRecord=candidate["qaRecord"], qaRecordSha256=sha(candidate["qaRecord"]),
            originalPackageManifest=candidate["packageManifest"], originalPackageManifestSha256=candidate["packageManifestSha256"],
            previews=entry["previews"], warnings=candidate["warnings"], status="candidate_pending_user_review"))
    html = '''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>灵符对弈 · 经典人物九张母图待审核</title><style>body{margin:0;background:#eee6d4;color:#163e35;font:16px/1.7 system-ui,sans-serif}main{max-width:1200px;padding:28px;margin:auto}h1{font-size:30px}h2{font-size:25px}small{display:block;font-size:15px;font-weight:400}article{background:#fffdf7;border:1px solid #c9b37a;border-radius:12px;margin:24px 0;padding:22px}img{display:block;max-width:100%;height:auto;margin:14px auto}a{color:#116451}.notice{padding:20px;background:#173e35;color:#fff8e7;border-radius:12px}.warning{color:#854b22}.hash{font-size:12px;overflow-wrap:anywhere}code{overflow-wrap:anywhere}</style>
<main><h1>经典人物 · 九张母图待审核</h1><div class="notice">三国／水浒／西游新增独立角色组；原81位已通过角色保留。此页9图均为待审核候选，技术文件核对不代表用户视觉通过。新增45段动作、卡面和Unity接入均未由母图候选完成。</div>
<p>请逐角色检查脸部、服饰、持械连接、手脚、完整轮廓和明暗透明边缘。唐僧保留佛门身份；当前图经过一次真实背景编辑，初稿与编辑参考链完整保留。</p>
<p><a href="../../docs/classic-character-references-20261129.md">逐图实际参考绝对路径与用途</a> · <a href="../../records/continuation-20261127/classic-master-actual-reference-inputs.json">实际输入机器记录</a></p>
''' + "\n".join(sections) + "</main></html>\n"
    within(OVERVIEW).parent.mkdir(parents=True, exist_ok=True)
    within(OVERVIEW).write_text(html, encoding="utf-8")
    prepared_at = stamp()
    if within(OVERVIEW_RECORD).is_file():
        existing_overview = read(OVERVIEW_RECORD)
        binding_keys = ("entityId", "file", "sha256", "source", "sourceSha256", "originalPackageManifestSha256")
        binding = lambda masters: [{key: master[key] for key in binding_keys} for master in masters]
        require(binding(existing_overview["masters"]) == binding(snapshots), "Overview already binds different candidate image bytes.")
        prepared_at = existing_overview["preparedAt"]
    write(OVERVIEW_RECORD, dict(schemaVersion=1, preparedAt=prepared_at, page=OVERVIEW, pageSha256=sha(OVERVIEW),
        scopeGroupId=GROUP, masters=snapshots, candidateMasterCount=9, newAcceptedMasters=0,
        referenceInputs=REFERENCE_JSON, referenceInputsSha256=sha(REFERENCE_JSON),
        referenceDoc=REFERENCE_MD, referenceDocSha256=sha(REFERENCE_MD),
        userVisualReviewStatus="pending", allGameArtComplete=False, computerUseUsed=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Register exact 9 candidates in the shared inventory/contract as in_review; never accept.")
    parser.add_argument("--build-review", action="store_true", help="After registration, explicitly run prepare_user_review.py for the common 20261127 pending queue.")
    args = parser.parse_args()
    inventory, contract = read(INVENTORY), read(CONTRACT)
    source_hashes = {INVENTORY: sha(INVENTORY), CONTRACT: sha(CONTRACT)}
    require(len(inventory["items"]) == 487 and len(contract["entities"]) == 90 and len(contract["actions"]) == 456,
            "Expected the already applied 487/90/456 scope.")
    original_masters = [r for r in inventory["items"] if r["category"] == "character-master" and r.get("entityId") not in IDS]
    require(len(original_masters) == 81 and all(r["artAcceptance"] == "accepted" for r in original_masters), "Original81 master acceptance changed.")
    accepted_files = {}
    for entity in contract["entities"]:
        if entity["id"] in IDS:
            continue
        approved = entity.get("approvedMaster")
        require(approved and sha(approved["file"]) == approved["sha256"], f"Original81 approved bytes changed: {entity['id']}")
        accepted_files[approved["file"]] = approved["sha256"]
    candidates = [inspect_package(*entry, accepted_files) for entry in ROSTER]
    for candidate in candidates:
        write_bridges(candidate)
    registered_inventory, registered_contract = candidate_registration(inventory, contract, candidates)
    entries = [compatibility_check(candidate, registered_inventory) for candidate in candidates]
    build_reference_report(candidates)
    build_overview(candidates, entries)
    # Protect original packages and moving shared input from this task's own writes.
    for candidate in candidates:
        require(sha(candidate["packageManifest"]) == candidate["packageManifestSha256"], "Original package manifest changed during checking.")
        for path, expected in candidate["packageFiles"].items():
            require(sha(path) == expected, f"Original package file changed during checking: {path}")
    for path, expected in source_hashes.items():
        require(sha(path) == expected, f"Shared file moved during checking; rerun before applying: {path}")
    if args.apply:
        write(INVENTORY, registered_inventory)
        write(CONTRACT, registered_contract)
    if args.build_review:
        live_entities = {e["id"]: e for e in read(CONTRACT)["entities"]}
        require(all((live_entities[eid].get("candidateMaster") or {}).get("sha256") == c["sha256"]
                    for eid, c in ((c["entityId"], c) for c in candidates)),
                "Register candidates with --apply before building the common review queue.")
        subprocess.run([sys.executable, str(ROOT / "scripts/prepare_user_review.py"), "--batch-date", "20261127"], cwd=ROOT, check=True)
    owned_files = [rel(Path(__file__)), OVERVIEW, OVERVIEW_RECORD, REFERENCE_JSON, REFERENCE_MD]
    owned_files += [c[key] for c in candidates for key in ("generationRecord", "processingRecord", "qaRecord")]
    write(AUDIT, dict(schemaVersion=1, checkedAt=stamp(), scopeGroupId=GROUP,
        mode="registered_candidates_pending_user_review" if args.apply else "technical_check_only_shared_tables_unchanged",
        candidateMasterCount=9, packageManifestFilesChecked=sum(len(c["packageFiles"]) for c in candidates),
        sourceNativeSize=[1254, 1254], outputCanvas=[1344, 1344], sourceOffset=[45, 45], sourceScale=1,
        alphaCleanupApplied=False, canonicalMasterEntriesChecked=9, original81MasterRowsPreserved=True,
        original81ActionEntitiesPreserved=True, all456ActionEntriesUnchanged=True,
        classic45ActionsStillMissingApprovedMaster=True, newAcceptedMasters=0, newAcceptedActions=0,
        sharedFilesModified=args.apply, sourceSharedFileHashes=source_hashes,
        resultSharedFileHashes={INVENTORY: sha(INVENTORY), CONTRACT: sha(CONTRACT)},
        overview=OVERVIEW, overviewRecord=OVERVIEW_RECORD, actualReferenceInputs=REFERENCE_JSON, referenceDoc=REFERENCE_MD,
        commonReviewBuilt=args.build_review, computerUseUsed=False, imagesGenerated=0, gitUsed=False,
        ownedOutputFilesExcludingThisAudit=[dict(path=path, sha256=sha(path)) for path in owned_files],
        warnings=[dict(entityId=c["entityId"], warnings=c["warnings"]) for c in candidates],
        limitations=["File/hash/padding/provenance checks are not user visual acceptance.",
                     "Native tool-cache identity remains an original-generation-record claim; this script reads only project files.",
                     "Generic check_user_review_batch.py also compares scope with Git HEAD; coordinate a normal scope checkpoint first if HEAD has only 411 actions."]))
    print(json.dumps(dict(status="registered_pending" if args.apply else "technically_checked_pending",
        candidates=9, canonicalMasterEntriesChecked=9, original81Preserved=True, actionEntriesUnchanged=456,
        sharedFilesModified=args.apply, newAcceptances=0, overview=str(within(OVERVIEW)), audit=str(within(AUDIT))), ensure_ascii=False))


if __name__ == "__main__":
    main()
