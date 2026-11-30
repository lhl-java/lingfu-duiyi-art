"""Adopt the nine classic static masters ONLY after a real human-user approval.

Requires --human-review PATH. The default is a read-only dry run; --apply is an
explicit second step. This script never records a batch approval, generates or
moves pixels, accepts actions, uses GUI/Git, or edits the immutable original
packages. See accept_classic_master_candidates.md for the receipt schema.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime
import hashlib
import json
from pathlib import Path
import uuid

from accept_continuation_master import json_bytes
import register_classic_master_candidates as registry
from review_batch_utils import ROOT, read, rel, sha, stamp, within


SCOPE = "static_character_master_identity_and_silhouette_only"
SCHEMA = "lingfu-duiyi.human-classic-master-batch-review.v1"
TIMESTAMP_EVIDENCE = "recorded_observation_time_not_message_service_time"
IDS = registry.IDS
HISTORY_NOTE = (
    "Original classic-expansion-20261129 packages and reviewed overview are "
    "immutable pre-approval historical snapshots. Their pending statuses are "
    "preserved; current acceptance exists only in canonical bridge/QA/index "
    "metadata and SHA-bound human evidence. No original package bytes changed."
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def observed_time(value):
    require(isinstance(value, str), "observedAt must be an ISO timezone-aware string")
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(result.tzinfo is not None and result.utcoffset() is not None,
            "observedAt requires a timezone; do not invent a message-service timestamp")
    return result


class ReadSet:
    """Pin all dependencies; apply rechecks every one before its first write."""

    def __init__(self):
        self.hashes = {}

    def pin(self, name):
        path = within(name)
        value = sha(path)
        require(self.hashes.setdefault(path, value) == value,
                f"Dependency changed during preflight: {rel(path)}")
        return value

    def load(self, name):
        path = within(name)
        payload = path.read_bytes()
        require(self.hashes.setdefault(path, digest(payload)) == digest(payload),
                f"Dependency changed during preflight: {rel(path)}")
        return json.loads(payload.decode("utf-8-sig"))

    def verify(self):
        for path, expected in self.hashes.items():
            require(sha(path) == expected, f"Dependency changed since preflight: {rel(path)}")


def validate_receipt(receipt, overview, overview_sha):
    """Validate only a RECEIVED receipt; this function never invents approval.

    Authenticity is the recording operator's responsibility: userQuote and
    questionItemId must come from the actual current-chat approval exchange.
    JSON schema checks cannot establish that a user really sent a message.
    """
    require(isinstance(receipt, dict), "Human review receipt must be a JSON object")
    require(receipt.get("schema") == SCHEMA, "Unexpected real human-review receipt schema")
    require(receipt.get("source") == "user_message_in_current_chat",
            "Approval must come from an actual received user message in this chat")
    require(receipt.get("reviewerType") == "human_user"
            and receipt.get("decision") == "approved_all_nine_static_masters"
            and receipt.get("explicitUserConfirmation") is True,
            "The user has not explicitly approved all nine static masters")
    require(receipt.get("scope") == SCOPE, "Receipt cannot accept actions, cards or the whole game")
    for key in ("userQuote", "questionItemId", "userQuestion"):
        require(isinstance(receipt.get(key), str) and bool(receipt[key].strip()),
                f"Real current-chat {key} is required; do not invent it")
    require(receipt.get("timestampEvidence") == TIMESTAMP_EVIDENCE,
            "The receipt time must be identified as observation time")
    require(observed_time(receipt.get("observedAt")) >= observed_time(overview["preparedAt"]),
            "Human approval observation predates this reviewed snapshot")
    require(receipt.get("reviewedOverview") == {
        "path": registry.OVERVIEW_RECORD, "sha256": overview_sha},
        "Receipt must bind the exact nine-image overview snapshot path and SHA256")
    require(receipt.get("reviewedPage") == overview["page"]
            and receipt.get("reviewedPageSha256") == overview["pageSha256"],
            "Receipt must bind the exact reviewed HTML page and SHA256")
    expected = [{key: entry[key] for key in ("entityId", "file", "sha256")}
                for entry in overview["masters"]]
    candidates = receipt.get("candidates")
    require(isinstance(candidates, list) and len(candidates) == 9
            and all(isinstance(entry, dict) for entry in candidates),
            "Receipt must explicitly identify exactly nine candidates")
    require(sorted(candidates, key=lambda entry: str(entry.get("entityId")))
            == sorted(expected, key=lambda entry: entry["entityId"]),
            "Receipt has missing, duplicate, extra, changed or unreviewed candidate bindings")
    return receipt


def load_context():
    """Read-only source, pixel, provenance, snapshot and current-index preflight."""
    dependencies = ReadSet()
    inventory = dependencies.load(registry.INVENTORY)
    contract = dependencies.load(registry.CONTRACT)
    require(len(inventory["items"]) == 487 and len(contract["entities"]) == 90
            and len(contract["actions"]) == 456, "Expected the authorized 487-row/90-entity/456-action scope")
    for values, kind in ((inventory["items"], "inventory"), (contract["entities"], "entity"),
                         (contract["actions"], "action")):
        require(len({item["id"] for item in values}) == len(values), f"Duplicate {kind} IDs")
    rows = {row["id"]: row for row in inventory["items"]}
    entities = {entity["id"]: entity for entity in contract["entities"]}
    # Reject even same-SHA reapplication clearly, before old pending bridge SHAs
    # are compared. No existing acceptance, evidence or differing hash is overwritten.
    for eid in IDS:
        row, entity = rows["master-" + eid], entities[eid]
        require(row.get("artAcceptance") != "accepted" and not entity.get("approvedMaster")
                and all(v.get("artAcceptance") != "accepted" for v in row["variants"]),
                f"Already accepted or partially accepted; refusing to overwrite review: {eid}")
    accepted_files = {}
    original_masters = [row for row in inventory["items"]
                        if row.get("category") == "character-master" and row.get("entityId") not in IDS]
    require(len(original_masters) == 81 and all(row["artAcceptance"] == "accepted" for row in original_masters),
            "All original 81 accepted master rows must remain present")
    original_entities = [entity for entity in contract["entities"] if entity["id"] not in IDS]
    require(len(original_entities) == 81, "All original 81 entities must remain present")
    for entity in original_entities:
        approved = entity.get("approvedMaster")
        require(approved and dependencies.pin(approved["file"]) == approved["sha256"],
                f"Original approved master bytes changed: {entity['id']}")
        accepted_files[approved["file"]] = approved["sha256"]
    # Preserve all original package files, including files outside manifest.files.
    package_files = []
    for short, _, _, _ in registry.ROSTER:
        directory = within(f"{registry.BASE}/{short}-master-v1")
        for path in sorted(directory.rglob("*")):
            if path.is_file():
                dependencies.pin(path)
                package_files.append(rel(path))
    candidates = [registry.inspect_package(*entry, accepted_files) for entry in registry.ROSTER]
    overview = dependencies.load(registry.OVERVIEW_RECORD)
    require(overview["scopeGroupId"] == registry.GROUP and overview["candidateMasterCount"] == 9
            and len(overview["masters"]) == 9 and {m["entityId"] for m in overview["masters"]} == IDS,
            "Overview does not contain exactly this authorized nine-image batch")
    require(overview["page"] == registry.OVERVIEW and dependencies.pin(overview["page"]) == overview["pageSha256"],
            "Reviewed HTML page changed")
    for key in ("referenceInputs", "referenceDoc"):
        require(dependencies.pin(overview[key]) == overview[key + "Sha256"],
                f"Overview's {key} evidence changed")
    snapshots = {entry["entityId"]: entry for entry in overview["masters"]}
    for candidate in candidates:
        eid, native = candidate["entityId"], candidate["native"]
        entry = snapshots[eid]
        for key, expected in (("file", candidate["file"]), ("sha256", candidate["sha256"]),
                              ("source", native["source"]), ("sourceSha256", native["sourceSha256"]),
                              ("originalPackageManifest", candidate["packageManifest"]),
                              ("originalPackageManifestSha256", candidate["packageManifestSha256"])):
            require(entry[key] == expected, f"Reviewed candidate {key} differs: {eid}")
        require(entry["status"] == "candidate_pending_user_review", "Snapshot must retain its original pending state")
        for key, expected_path in (("generationRecord", f"{registry.BRIDGES}/{eid}-source-link.json"),
                                    ("processingRecord", f"{registry.BRIDGES}/{eid}-processing.json"),
                                    ("qaRecord", f"{registry.QA}/{eid}-master.json")):
            require(entry[key] == expected_path and dependencies.pin(entry[key]) == entry[key + "Sha256"],
                    f"Reviewed {key} changed: {eid}")
            candidate[key] = entry[key]
        processing = dependencies.load(candidate["processingRecord"])
        generation = dependencies.load(candidate["generationRecord"])
        qa = dependencies.load(candidate["qaRecord"])
        require(processing["file"] == candidate["file"] and processing["sha256"] == candidate["sha256"]
                and processing["source"] == native["source"]
                and processing["generationRecord"] == candidate["generationRecord"], "Canonical processing binding differs")
        for key in ("sourceNativeSize", "canvas", "sourceOffset", "sourceScale", "upscaled", "cropped",
                    "alphaCleanup", "sourceAlpha", "alpha", "visibleAlphaAbove8", "colorMetadata", "pivotNormalized", "actionRoot"):
            require(processing.get(key) == candidate["originalProcessing"].get(key),
                    f"Canonical processing differs from verified original {key}: {eid}")
        require(processing["derivedFrom"][0]["generationRecordSha256"] == dependencies.pin(candidate["generationRecord"]),
                "Canonical processing generation-record SHA mismatch")
        require(processing["derivedFrom"][0]["path"] == native["source"]
                and processing["derivedFrom"][0]["sha256"] == native["sourceSha256"]
                and processing["derivedFrom"][0]["generationRecord"] == candidate["generationRecord"],
                "Canonical processing points to a different native source/generation")
        require(generation["file"] == native["source"] and generation["sha256"] == native["sourceSha256"]
                and generation["originalGenerationRecordSha256"] == native["generationRecordSha256"]
                and generation["originalPackageManifestSha256"] == candidate["packageManifestSha256"],
                "Canonical source bridge no longer binds the original generation/package")
        require(generation.get("actualModel") is None and generation.get("actualQuality") is None,
                "Undisclosed model/quality must remain null")
        require(all(stage["generation"].get("actualModel") is None
                    and stage["generation"].get("actualQuality") is None for stage in candidate["stages"]),
                "Original generation's undisclosed model/quality must remain null")
        require(generation["promptSha256"] == dependencies.pin(generation["prompt"])
                and generation["references"] == native["references"], "Canonical prompt/reference chain differs")
        for reference in generation["references"]:
            require(dependencies.pin(reference["path"]) == reference["sha256"], "Actual input reference changed")
            if reference.get("generationRecord"):
                require(dependencies.pin(reference["generationRecord"]) == reference["generationRecordSha256"],
                        "Edited input reference generation record changed")
        require(qa["assetId"] == "master-" + eid and qa["entityId"] == eid
                and qa["processingRecord"] == candidate["processingRecord"]
                and qa["generationRecord"] == candidate["generationRecord"]
                and qa["candidate"]["sha256"] == candidate["sha256"], "Canonical top-level QA binding differs")
        require(processing["artAcceptance"] == "pending_user_review" and qa["artAcceptance"] == "in_review",
                "Canonical metadata is no longer the reviewed pending candidate")
        row, entity = rows["master-" + eid], entities[eid]
        require(row["scopeGroupId"] == entity["scopeGroupId"] == registry.GROUP
                and row["category"] == "character-master" and row["entityId"] == eid
                and len(row["variants"]) == 1 and row["variants"][0]["state"] == "default",
                "Classic row/entity scope or variant mismatch")
        require(row["artAcceptance"] == row["variants"][0]["artAcceptance"] == "in_review"
                and row["actualOutputPath"] == row["variants"][0]["actualOutputPath"] == candidate["file"]
                and row["sha256"] == row["variants"][0]["sha256"] == candidate["sha256"]
                and entity["candidateMaster"]["file"] == candidate["file"]
                and entity["candidateMaster"]["sha256"] == candidate["sha256"],
                "Registered candidate differs from reviewed file/hash")
        expected_target = f"delivery/characters/{eid}/master.png"
        require(row["formalOutputPath"] == row["variants"][0]["outputPath"] == expected_target,
                "Unexpected original contracted output target")
        actions = [action for action in contract["actions"] if action["entityId"] == eid]
        require(entity["actions"] == registry.ACTIONS and len(actions) == 5
                and {action["actionId"] for action in actions} == set(registry.ACTIONS), "Expected five existing classic actions")
        require(all(action.get("approvedMaster") is None and action.get("blockers", []).count("approved_character_master_missing") == 1
                    and not str(action.get("acceptanceStatus", "")).startswith("passed_") for action in actions),
                "Classic action master linkage/status must still be pending")
        candidate.update(processing=processing, generation=generation, qa=qa)
    dependencies.verify()
    return inventory, contract, overview, candidates, dependencies, package_files


def build_changes(human_review):
    require(bool(human_review), "--human-review PATH is mandatory; no real approval receipt means no adoption")
    receipt_path = within(human_review)
    # Require an already existing real receipt. There is no receipt creation path.
    require(receipt_path.is_file(), "Real human approval receipt does not exist")
    inventory, contract, overview, candidates, dependencies, package_files = load_context()
    receipt = dependencies.load(receipt_path)
    receipt_sha = dependencies.pin(receipt_path)
    validate_receipt(receipt, overview, dependencies.pin(registry.OVERVIEW_RECORD))
    for candidate in candidates:
        require(observed_time(receipt["observedAt"]) >= observed_time(candidate["qa"]["recordedAt"]),
                "Human approval observation predates a reviewed candidate")
    updated_inventory, updated_contract = deepcopy(inventory), deepcopy(contract)
    rows = {row["id"]: row for row in updated_inventory["items"]}
    entities = {entity["id"]: entity for entity in updated_contract["entities"]}
    changes, originals = {}, {}

    def plan(name, value, new=False):
        path = within(name)
        require(path not in changes, f"Duplicate planned write: {rel(path)}")
        require(not path.is_relative_to(within(registry.BASE)), "Immutable original package must never be a write target")
        if new:
            require(not path.exists(), f"Evidence already exists; refusing to overwrite: {rel(path)}")
            original = None
        else:
            require(path in dependencies.hashes, f"Unverified write target: {rel(path)}")
            original = path.read_bytes()
            require(digest(original) == dependencies.hashes[path], "Write target changed after validation")
        payload = json_bytes(value, original or b"")
        originals[path] = original
        changes[path] = payload
        return digest(payload)

    at = stamp()
    evidence_names = []
    for candidate in candidates:
        eid = candidate["entityId"]
        evidence_name = f"records/user-reviews/classic-master-adoption/{receipt_sha[:16]}/{eid}.json"
        evidence = dict(schema="lingfu-duiyi.human-master-review.v1", entityId=eid, scope=SCOPE,
            reviewerType="human_user", decision="approved", explicitUserConfirmation=True,
            source=receipt["source"], userQuote=receipt["userQuote"], userQuestion=receipt["userQuestion"],
            questionItemId=receipt["questionItemId"], messageId=receipt.get("messageId"),
            observedAt=receipt["observedAt"], timestampEvidence=receipt["timestampEvidence"],
            reviewedOverview=deepcopy(receipt["reviewedOverview"]), reviewedPage=receipt["reviewedPage"],
            reviewedPageSha256=receipt["reviewedPageSha256"],
            receivedBatchReceipt=rel(receipt_path), receivedBatchReceiptSha256=receipt_sha,
            candidate=dict(path=candidate["file"], sha256=candidate["sha256"]),
            derivation="Exact per-image binding derived from the received human approval of all nine static masters; no additional approval inferred.")
        evidence_sha = plan(evidence_name, evidence, new=True)
        evidence_names.append(evidence_name)
        human = dict(status="confirmed", reviewerType="human_user", evidence=evidence_name,
            evidenceSha256=evidence_sha, source=receipt["source"], quote=receipt["userQuote"],
            questionItemId=receipt["questionItemId"], observedAt=receipt["observedAt"],
            timestampEvidence=receipt["timestampEvidence"], candidate=deepcopy(evidence["candidate"]))
        review = dict(at=at, scope=SCOPE, humanReview=deepcopy(human),
            method="Exact-nine human-user receipt, exact candidate SHA256 and independent original-package technical checks",
            animationAccepted=False, colorSpaceVerified=False, unityValidated=False)
        common = dict(artAcceptance="accepted", acceptanceScope=SCOPE, userReview=deepcopy(human),
            userVisualReview=deepcopy(human), userVisualReviewPending=False, userVisualReviewStatus="confirmed",
            visualReview=deepcopy(review), originalPackageIsPreApprovalHistoricalSnapshot=True,
            originalPackageStatusNote=HISTORY_NOTE)
        generation, processing, qa = deepcopy(candidate["generation"]), deepcopy(candidate["processing"]), deepcopy(candidate["qa"])
        generation.update(deepcopy(common), acceptance="accepted_static_master_visual_scope",
                          acceptanceMetadataOnly=True, actualModel=None, actualQuality=None)
        generation_sha = plan(candidate["generationRecord"], generation)
        processing.update(deepcopy(common), generationRecordSha256=generation_sha,
                          actualModel=None, actualQuality=None, actionRoot=None, actionRootMeasured=False)
        processing["derivedFrom"][0]["generationRecordSha256"] = generation_sha
        processing_sha = plan(candidate["processingRecord"], processing)
        qa.update(deepcopy(common), status="accepted_static_master_identity", userReviewConfirmed=True,
                  candidate=deepcopy(processing), generationRecordSha256=generation_sha,
                  processingRecordSha256=processing_sha, sharedIndexesModified=True,
                  actionCompletionChanged=False, allGameArtComplete=False,
                  sharedIndexUpdateScope="Exactly nine master rows/default variants and nine entities; only approvedMaster and missing-master blocker changed in the 45 existing actions")
        plan(candidate["qaRecord"], qa)
        row, entity = rows["master-" + eid], entities[eid]
        original_target = row["formalOutputPath"]
        row.update(deepcopy(common), production="processed", formalOutputPath=candidate["file"],
                   actualOutputPath=candidate["file"], actualFileExists=True, formalFileExists=True,
                   candidateStatus="accepted_static_master_identity", generationRecordSha256=generation_sha,
                   processingRecordSha256=processing_sha, sourceScale=1, pivotNormalized=[0.5, 0.5], actionRoot=None)
        row["originalFormalOutputPath"] = original_target
        row["gaps"] = [gap for gap in row.get("gaps", []) if gap not in {
            "9位经典母图已有候选，等待用户逐图视觉验收", "5动作仍缺本角色已验收母图，不能解锁或自动通过"}]
        row["gaps"].append("5动作仍需独立绘制关键帧、实测动画根点和用户速度验收")
        row["specification"].update(sourceScale=1, colorSpaceVerified=False,
            basisNote="用户已审核此确切SHA的静态母图；1254原生RGBA像素保持1:1，每边45px透明补边成1344。动作、色彩编码和Unity另验。")
        variant = row["variants"][0]
        variant["originalOutputPath"] = variant["outputPath"]
        variant.update(deepcopy(common), outputPath=candidate["file"], actualOutputPath=candidate["file"],
                       formalFileExists=True, actualFileExists=True, production="processed",
                       candidateStatus="accepted_static_master_identity", generationRecordSha256=generation_sha,
                       processingRecordSha256=processing_sha, sourceScale=1, pivotNormalized=[0.5, 0.5], actionRoot=None)
        approved = dict(file=candidate["file"], sha256=candidate["sha256"], source=candidate["native"]["source"],
            sourceSha256=candidate["native"]["sourceSha256"], generationRecord=candidate["generationRecord"],
            generationRecordSha256=generation_sha, processingRecord=candidate["processingRecord"],
            processingRecordSha256=processing_sha, qaRecord=candidate["qaRecord"],
            originalPackageManifest=candidate["packageManifest"], originalPackageManifestSha256=candidate["packageManifestSha256"],
            originalPackageIsPreApprovalHistoricalSnapshot=True, canvas=[1344, 1344], sourceNativeSize=[1254, 1254],
            sourceOffset=[45, 45], sourceScale=1, pivotNormalized=[0.5, 0.5], pivotScope="static_master_center_only",
            actionRoot=None, actionRootMeasured=False, acceptanceScope=SCOPE, userReview=deepcopy(human),
            warnings=deepcopy(candidate["warnings"]), unityValidation="not_started")
        entity["reviewedCandidate"] = entity.pop("candidateMaster")
        entity.update(masterStatus="accepted_master_identity", approvedMaster=deepcopy(approved),
                      identityEvidence=candidate["qaRecord"])
        for action in updated_contract["actions"]:
            if action["entityId"] == eid:
                action["approvedMaster"] = deepcopy(approved)
                action["blockers"] = [b for b in action["blockers"] if b != "approved_character_master_missing"]
    # Preserve original rows/entities and every action field except the two
    # explicitly allowed master-link fields in the 45 newly unblocked actions.
    require([row for row in updated_inventory["items"] if row.get("entityId") not in IDS]
            == [row for row in inventory["items"] if row.get("entityId") not in IDS], "An original inventory row changed")
    require([entity for entity in updated_contract["entities"] if entity["id"] not in IDS]
            == [entity for entity in contract["entities"] if entity["id"] not in IDS], "An original entity changed")
    for old, current in zip(contract["actions"], updated_contract["actions"]):
        allowed = {"approvedMaster", "blockers"} if old["entityId"] in IDS else set()
        require({k: v for k, v in old.items() if k not in allowed}
                == {k: v for k, v in current.items() if k not in allowed},
                f"Existing action completion or other fields changed: {old['id']}")
    summary = updated_inventory["summary"]
    summary["acceptedRows"] = sum(row["artAcceptance"] == "accepted" for row in updated_inventory["items"])
    summary["acceptedVariants"] = sum(v["artAcceptance"] == "accepted" for row in updated_inventory["items"] for v in row["variants"])
    summary["unacceptedRows"] = len(updated_inventory["items"]) - summary["acceptedRows"]
    summary["unacceptedVariants"] = sum(len(row["variants"]) for row in updated_inventory["items"]) - summary["acceptedVariants"]
    summary.update(characterMastersAccepted=90, characterMastersUnaccepted=0,
                   wholeGameArtComplete=False, readyForFinalSubmission=False)
    for document in (updated_inventory, updated_contract):
        document["updatedAt"] = at
        document["contentScopeGroups"][registry.GROUP].update(characterMastersAccepted=9, characterMastersPendingUserReview=0)
    plan(registry.INVENTORY, updated_inventory)
    plan(registry.CONTRACT, updated_contract)
    require(updated_contract["summary"] == contract["summary"], "Static adoption cannot change action totals/completion")
    require(all(path.suffix == ".json" for path in changes), "Only canonical JSON metadata and human evidence may be written")
    dependencies.verify()
    return changes, originals, dependencies, dict(
        status="validated_dry_run", newAcceptedStaticMasters=9, masterLinkedActions=45,
        actionCompletionChanged=False, existingPassedActionsPreserved=sum(str(a.get("acceptanceStatus", "")).startswith("passed_") for a in contract["actions"]),
        original81MastersPreserved=True, originalPackageFilesPinned=len(package_files),
        originalPackageBytesChanged=False, renderedBytesChanged=False, actualModel=None, actualQuality=None,
        reviewedOverview=deepcopy(receipt["reviewedOverview"]), humanReceipt=rel(receipt_path),
        humanReceiptSha256=receipt_sha, perImageEvidence=evidence_names,
        plannedWriteCount=len(changes), allGameArtComplete=False)


def apply_changes(changes, originals, dependencies):
    """Preflight ALL reads and writes, stage bytes, then replace with rollback.

    Extends accept_continuation_master.apply_changes for new per-image evidence.
    No file is replaced until every staged payload and dependency is ready.
    """
    require(set(changes) == set(originals), "Write set differs from verified originals")
    temporaries, replaced, created_directories = {}, [], []
    try:
        dependencies.verify()
        for path, payload in changes.items():
            pending = []
            directory = path.parent
            while not directory.exists():
                pending.append(directory)
                directory = directory.parent
            for directory in reversed(pending):
                directory.mkdir()
                created_directories.append(directory)
            temporary = within(str(path) + f".accept-{uuid.uuid4().hex}.tmp")
            temporaries[path] = temporary
            temporary.write_bytes(payload)
            require(temporary.read_bytes() == payload, f"Staged payload differs: {rel(path)}")
        dependencies.verify()
        for path, original in originals.items():
            require((not path.exists()) if original is None else (path.is_file() and path.read_bytes() == original),
                    f"Write target changed during acceptance: {rel(path)}")
        for path, temporary in temporaries.items():
            temporary.replace(path)
            replaced.append(path)
    except Exception:
        for path in reversed(replaced):
            if originals[path] is None:
                path.unlink(missing_ok=True)
            else:
                path.write_bytes(originals[path])
        raise
    finally:
        for temporary in temporaries.values():
            temporary.unlink(missing_ok=True)
        for directory in reversed(created_directories):
            if directory.is_dir() and not any(directory.iterdir()):
                directory.rmdir()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--human-review", required=True, help="Existing REAL current-chat human approval receipt; never an assistant-created assertion")
    parser.add_argument("--apply", action="store_true", help="Explicitly write the fully preflighted adoption; default is read-only dry run")
    args = parser.parse_args()
    try:
        changes, originals, dependencies, result = build_changes(args.human_review)
        if args.apply:
            apply_changes(changes, originals, dependencies)
            result["status"] = "applied_static_master_adoption"
        result["written"] = args.apply
    except (ValueError, OSError, KeyError, TypeError, json.JSONDecodeError) as error:
        parser.exit(1, f"error: {error}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
