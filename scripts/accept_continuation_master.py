"""Record an explicitly confirmed HUMAN USER review of one staged static master.

This does not accept animation, verify a color profile, or refresh total indexes.
Use --check-only to validate the prospective change without writing anything.
An agent observation or operator note is not approval. --human-review must point
to a real user's approval evidence, never an agent-created approval assertion.
"""

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import re
from pathlib import Path
import uuid

from PIL import Image

from stage_character_master import ROOT, QA_DIR, alpha_measure, color_metadata, prepare_image, read_json, rel, sha, within


SCOPE = "static_character_master_identity_and_silhouette_only"
MISSING_MASTER_GAPS = {
    "尚未生成独立完整透明母图",
    "生成前实际查看卡图，确定全身、脸部、服饰、法器和持械侧",
    "母图验收后才能制作该角色动作",
    "已生成完整透明母图候选，待用户视觉审核确认",
    "本批新母图待用户视觉审核确认",
}


def json_bytes(data, original=b''):
    crlf = original.count(b'\r\n')
    ending = '\r\n' if crlf > original.count(b'\n') - crlf else '\n'
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").replace('\n', ending).encode("utf-8")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def identity_input_reachable(references, identity, depth=0, visited=None):
    """A real edit may carry identity through its exact image input and source chain."""
    if depth > 8:
        return False
    visited = set() if visited is None else visited
    for reference in references:
        name = reference['path']
        require(sha(within(name)) == reference['sha256'], 'Identity input source bytes changed')
        if name == identity['file'] and reference['sha256'] == identity['sha256']:
            return True
        if name in visited:
            continue
        visited.add(name)
        sidecar = within(name + '.generation.json')
        if sidecar.is_file():
            generation = read_json(sidecar)
            require(generation['file'] == name and generation['sha256'] == reference['sha256'], 'Edited identity source generation mismatch')
            require(sha(within(generation['prompt'])) == generation['promptSha256'], 'Edited identity source prompt changed')
            if identity_input_reachable(generation.get('references', []), identity, depth+1, visited):
                return True
    return False


def check_png(path, expected_hash, expected_size=None):
    require(sha(path) == expected_hash, f"PNG SHA256 mismatch: {rel(path)}")
    with Image.open(path) as opened:
        require(opened.format == "PNG", f"Not PNG: {rel(path)}")
        opened.load()
        if expected_size is not None:
            require(opened.mode == "RGBA" and list(opened.size) == expected_size,
                    f"RGBA canvas mismatch: {rel(path)}")
        return opened.copy()


def validate_human_review(entity_id, value, candidate, source_path, formal_path):
    """Bind a received human user's verbatim approval to the exact candidate.

    Evidence schema: lingfu-duiyi.human-master-review.v1; reviewerType=human_user;
    decision=approved; explicitUserConfirmation=true; scope=SCOPE;
    source=user_message_in_current_chat; userQuote is the received user's exact
    confirmation. observedAt is a timezone-aware RECORDING time, not an invented
    message-service timestamp. candidate binds the formal file path and SHA256.
    Root may record an actual received user reply; users need not supply IDs,
    transcripts or hashes. messageId may be unknown/null. Never invent approval.
    """
    require(bool(value), "Human-user approval evidence is required; agent inspection is insufficient")
    path = within(value)
    evidence = read_json(path)
    require(evidence.get("schema") == "lingfu-duiyi.human-master-review.v1", "Unexpected human review schema")
    require(evidence.get("entityId") == entity_id and evidence.get("scope") == SCOPE, "Human approval entity/scope mismatch")
    require(evidence.get("reviewerType") == "human_user" and evidence.get("decision") == "approved"
            and evidence.get("explicitUserConfirmation") is True, "No explicit human-user approval recorded")
    require(evidence.get("source") == "user_message_in_current_chat", "Approval must be a received user message in the current chat")
    require(isinstance(evidence.get("userQuote"), str) and bool(evidence["userQuote"].strip()), "User's verbatim explicit confirmation is missing")
    require(evidence.get("timestampEvidence") == "recorded_observation_time_not_message_service_time", "Timestamp must be identified as observation time")
    observed = datetime.fromisoformat(evidence["observedAt"].replace("Z", "+00:00"))
    require(observed.tzinfo is not None and observed.utcoffset() is not None, "Recorded observation time needs a timezone")
    require(observed >= datetime.fromisoformat(candidate["recordedAt"]), "Recorded approval predates the staged candidate")
    require(evidence.get("candidate") == {"path": rel(formal_path), "sha256": candidate["sha256"]}, "Human approval does not identify this exact candidate SHA256")
    require(sha(formal_path) == evidence["candidate"]["sha256"], "Candidate changed since the human approval was recorded")
    return {"status": "confirmed", "reviewerType": "human_user", "evidence": rel(path), "evidenceSha256": sha(path),
            "source": evidence["source"], "observedAt": evidence["observedAt"], "timestampEvidence": evidence["timestampEvidence"],
            "messageId": evidence.get("messageId"), "quote": evidence["userQuote"], "candidate": deepcopy(evidence["candidate"])}


def build_changes(entity_id, visual_note, human_review_value, batch_date=None):
    require(bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", entity_id)), "Invalid entityId")
    require(bool(visual_note.strip()), "A concrete operator visual-review note is required")
    inventory_path = ROOT / "records/art-inventory.json"
    contract_path = ROOT / "animations/action-contract.json"
    if batch_date is not None:
        require(bool(re.fullmatch(r'\d{8}', batch_date)), 'Invalid batch date')
    qa_dir = ROOT / f'qa/continuation-{batch_date}' if batch_date else QA_DIR
    report_path = within(qa_dir / f"{entity_id}-master.json")
    originals = {}

    def read_target(path):
        originals[path] = path.read_bytes()
        return json.loads(originals[path].decode("utf-8-sig"))

    inventory = read_target(inventory_path)
    contract = read_target(contract_path)
    report = read_target(report_path)
    rows = [row for row in inventory["items"] if row.get("id") == "master-" + entity_id]
    require(len(rows) == 1, "Expected one character-master inventory row")
    row = rows[0]
    require(row.get("entityId") == entity_id and row.get("category") == "character-master", "Wrong inventory entity/category")
    require(row.get("artAcceptance") != "accepted", "Master is already accepted; refusing to overwrite its review")
    require(len(row.get("variants", [])) == 1 and row["variants"][0].get("state") == "default", "Expected a single default variant")
    require(row["variants"][0].get("artAcceptance") != "accepted", "Variant is already accepted")
    entities = [entity for entity in contract["entities"] if entity.get("id") == entity_id]
    require(len(entities) == 1, "Expected one action-contract entity")
    entity = entities[0]
    require(not entity.get("approvedMaster"), "Contract already has an approved master")
    actions = [action for action in contract["actions"] if action.get("entityId") == entity_id]
    require(len(actions) == 5 and {action["actionId"] for action in actions} == set(entity["actions"]), "Expected this entity's five existing actions")
    require(all(not action.get("approvedMaster") for action in actions), "An action already has an approved master")
    require(all(action.get("blockers", []).count("approved_character_master_missing") == 1 for action in actions),
            "Each pending action must have exactly one missing-master blocker")
    require(report.get("entityId") == entity_id and report.get("assetId") == row["id"], "Staged QA entity mismatch")
    require(report.get("artAcceptance") in {"needs_visual_review", "candidate_pending_user_review", "in_review"}, "QA is not awaiting user review")
    candidate = report["candidate"]
    processing_path = within(report["processingRecord"])
    processing = read_target(processing_path)
    require(processing == candidate, "Staged QA candidate differs from its processing record")
    require(processing.get("entityId") == entity_id and processing.get("artAcceptance") in {"needs_visual_review", "candidate_pending_user_review", "in_review"}, "Processing is not this pending entity")
    expected_directory = f'delivery/characters/{entity_id}/'
    require(candidate['file'].startswith(expected_directory)
        and bool(re.fullmatch(r'master(?:-v[1-9]\d*)?\.png', candidate['file'][len(expected_directory):])),
        'Unexpected selected master path')
    require(candidate['file'] == row['variants'][0].get('actualOutputPath'), 'Selected master differs from registered candidate')
    formal_path = within(candidate["file"])
    require(processing_path == within(str(formal_path) + ".processing.json"), "Unexpected processing sidecar")
    source_path = within(candidate["source"])
    generation_path = within(candidate["generationRecord"])
    require(generation_path == within(str(source_path) + ".generation.json"), "Unexpected generation sidecar")
    generation = read_target(generation_path)
    source_hash = sha(source_path)
    require(generation.get("file") == rel(source_path) and generation.get("sha256") == source_hash, "Generation/source SHA or path mismatch")
    require(generation.get("nativePixelsUnscaled") is True, "Source lacks native-pixel provenance")
    require(len(candidate.get("derivedFrom", [])) == 1, "Expected one original source")
    source_link = candidate["derivedFrom"][0]
    require(source_link.get("path") == rel(source_path) and source_link.get("sha256") == source_hash,
            "Processing source chain mismatch")
    require(source_link.get("generationRecord") == rel(generation_path) and source_link.get("generationRecordSha256") == sha(generation_path),
            "Generation-record SHA mismatch in processing chain")
    source = check_png(source_path, source_hash, candidate["sourceNativeSize"])
    formal = check_png(formal_path, candidate["sha256"], candidate["canvas"])
    require(min(source.size) >= 1024 and candidate.get("sourceScale") == 1 and candidate.get("upscaled") is False, "Native size or no-scaling contract mismatch")
    require(candidate.get("pivotNormalized") == [0.5, 0.5] and candidate.get("actionRoot") is None, "Static pivot or unmeasured animation root mismatch")
    expected, offset, _, _ = prepare_image(source, candidate.get("alphaCleanup", {}).get("enabled", False))
    require(expected.size == formal.size and expected.tobytes() == formal.tobytes() and offset == candidate["sourceOffset"],
            "Formal pixels do not equal the recorded native source/padding/alpha operation")
    require(candidate.get("colorMetadata") == color_metadata(source.info), "Source color metadata differs from staged evidence")
    require(candidate.get("sourceAlpha") == alpha_measure(source) and candidate.get("alpha") == alpha_measure(formal)
            and candidate.get("visibleAlphaAbove8") == alpha_measure(formal, 8), "Staged alpha metrics differ from actual pixels")
    require(generation.get("width") == source.width and generation.get("height") == source.height and generation.get("mode") == "RGBA",
            "Generation size/mode metadata mismatch")
    prompt = within(generation["prompt"])
    require(sha(prompt) == generation.get("promptSha256"), "Generation prompt SHA mismatch")
    references = generation.get("references", [])
    require(bool(references), "No actual generation references recorded")
    for reference in references:
        require(sha(within(reference["path"])) == reference.get("sha256"), f"Reference SHA mismatch: {reference['path']}")
    identity_reference = row["referenceCardArt"]
    require(sha(within(identity_reference["file"])) == identity_reference["sha256"], "Inventory identity reference SHA mismatch")
    require(identity_input_reachable(references, identity_reference),
            "Approved card identity is absent from the actual generation/edit input chain")
    require(entity.get("referenceCardArt") == identity_reference, "Contract and inventory identity-reference mismatch")
    require(len(candidate.get("previews", [])) == 2, "Expected both 512px and 256px light/dark previews")
    preview_sizes = set()
    for value in candidate["previews"]:
        path = within(value)
        preview_record = read_json(within(str(path) + ".processing.json"))
        check_png(path, preview_record["sha256"])
        require(preview_record.get("file") == value and preview_record.get("formalAsset") is False, "Invalid review-only preview record")
        require(preview_record.get("derivedFrom") == [{"path": candidate["file"], "sha256": candidate["sha256"]}], "Preview source chain mismatch")
        preview_sizes.add(tuple(preview_record["previewCellSize"]))
    require(preview_sizes == {(512, 512), (256, 256)}, "Required review sizes are missing")
    human_review = validate_human_review(entity_id, human_review_value, candidate, source_path, formal_path)

    at = datetime.now(timezone.utc).isoformat()
    review = {
        "at": at, "method": "Human user's verbatim explicit approval is recorded for this exact candidate SHA256; file and source-chain checks are separate",
        "note": visual_note.strip(), "scope": SCOPE,
        "humanReview": deepcopy(human_review),
        "evidence": [rel(report_path), *candidate["previews"]],
        "animationAccepted": False, "colorSpaceVerified": False, "unityValidated": False,
    }
    limitations = list(candidate.get("warnings", []))
    limitations.extend([
        "Static master review does not accept any action frames, motion or timing.",
        "Animation torso/foot root has not been measured; static center pivot is not an action root.",
        "Unity import and runtime display have not been validated.",
    ])
    generation.update({
        "acceptance": "accepted_static_master_visual_scope",
        "acceptanceScope": SCOPE, "visualReview": deepcopy(review), "limitations": limitations,
        "userReview": deepcopy(human_review),
        "userVisualReview": deepcopy(human_review), "userVisualReviewPending": False,
    })
    generation_payload = json_bytes(generation, originals[generation_path])
    generation_hash = hashlib.sha256(generation_payload).hexdigest()
    processing.update({
        "artAcceptance": "accepted", "acceptanceScope": SCOPE, "visualReview": deepcopy(review),
        "limitations": limitations, "actionRoot": None, "actionRootMeasured": False,
        "actualModel": generation.get("actualModel"), "actualQuality": generation.get("actualQuality"),
        "userReview": deepcopy(human_review),
        "userVisualReview": deepcopy(human_review), "userVisualReviewPending": False,
    })
    processing["derivedFrom"][0]["generationRecordSha256"] = generation_hash
    qa_evidence = [rel(report_path), *candidate["previews"]]
    remaining_gaps = [gap for gap in row.get("gaps", []) if gap not in MISSING_MASTER_GAPS]
    for gap in ["该实体动作仍需独立关键帧、动画根点测量和实际速度验收", *candidate.get("warnings", [])]:
        if gap not in remaining_gaps:
            remaining_gaps.append(gap)
    row.update({
        "production": "processed", "artAcceptance": "accepted", "acceptanceScope": SCOPE,
        "sourceDesignPath": rel(source_path), "actualNativeCanvas": candidate["sourceNativeSize"],
        "actualOutputCanvas": candidate["canvas"], "previewPath": candidate["previews"][0],
        "sha256": candidate["sha256"], "generationRecord": rel(generation_path),
        "processingRecord": rel(processing_path), "qaEvidence": qa_evidence,
        "pivotNormalized": [0.5, 0.5], "sourceScale": 1, "actionRoot": None,
        "visualReview": deepcopy(review), "warnings": list(candidate.get("warnings", [])),
        "colorMetadata": deepcopy(candidate["colorMetadata"]), "gaps": remaining_gaps,
        "userReview": deepcopy(human_review),
        "userVisualReview": deepcopy(human_review), "userVisualReviewPending": False,
    })
    if row['formalOutputPath'] != candidate['file']:
        row.setdefault('originalFormalOutputPath', row['formalOutputPath'])
        row['formalOutputPath'] = candidate['file']
        row['variants'][0].setdefault('originalOutputPath', row['variants'][0]['outputPath'])
        row['variants'][0]['outputPath'] = candidate['file']
    row["specification"].update({
        "actualNativeCanvas": candidate["sourceNativeSize"], "actualOutputCanvas": candidate["canvas"],
        "sourceScale": 1, "pivotNormalized": [0.5, 0.5], "colorSpaceVerified": False,
        "actualColorMetadata": deepcopy(candidate["colorMetadata"]),
        "basisNote": "已独立生成并通过静态母图视觉验收；原生像素保持1:1，正式画布及透明补边以加工记录为准。色彩编码和Unity未验证。",
    })
    row["variants"][0].update({
        "production": "processed", "artAcceptance": "accepted", "acceptanceScope": SCOPE,
        "actualOutputPath": candidate["file"], "actualCanvas": candidate["canvas"], "mode": "RGBA",
        "formalFileExists": True, "sha256": candidate["sha256"], "generationRecord": rel(generation_path),
        "processingRecord": rel(processing_path), "qaEvidence": qa_evidence,
        "sourceScale": 1, "pivotNormalized": [0.5, 0.5], "actionRoot": None,
        "warnings": list(candidate.get("warnings", [])),
        "userReview": deepcopy(human_review), "userVisualReviewPending": False,
    })
    approved_master = {
        "file": candidate["file"], "sha256": candidate["sha256"],
        "generationRecord": rel(generation_path), "generationRecordSha256": generation_hash,
        "canvas": candidate["canvas"], "sourceNativeSize": candidate["sourceNativeSize"],
        "sourceOffset": candidate["sourceOffset"], "sourceScale": 1,
        "pivotNormalized": [0.5, 0.5], "pivotScope": "static_master_center_only",
        "actionRoot": None, "actionRootMeasured": False, "actionRootTodo": candidate["actionRootTodo"],
        "acceptanceScope": SCOPE, "qaRecord": rel(report_path),
        "warnings": list(candidate.get("warnings", [])), "unityValidation": "not_started",
    }
    entity.update({"masterStatus": "accepted_master_identity", "approvedMaster": deepcopy(approved_master),
                   "identity": visual_note.strip(), "identityEvidence": rel(report_path)})
    entity.pop('candidateMaster', None)
    for action in actions:
        action["approvedMaster"] = deepcopy(approved_master)
        action["blockers"] = [blocker for blocker in action.get("blockers", []) if blocker != "approved_character_master_missing"]
    inventory["updatedAt"] = at
    contract["updatedAt"] = at
    report.update({
        "artAcceptance": "accepted", "acceptanceScope": SCOPE, "visualReview": deepcopy(review),
        "userReview": deepcopy(human_review),
        "userVisualReview": deepcopy(human_review), "userVisualReviewPending": False,
        "candidate": deepcopy(processing), "sharedIndexesModified": True,
        "sharedIndexUpdateScope": "One inventory master row/default variant and one contract entity plus its five approvedMaster links; only the missing-master blocker removed",
        "actionCompletionChanged": False, "totalsRefreshed": False, "allGameArtComplete": False,
    })
    changes = {
        generation_path: generation_payload, processing_path: json_bytes(processing, originals[processing_path]), report_path: json_bytes(report, originals[report_path]),
        inventory_path: json_bytes(inventory, originals[inventory_path]), contract_path: json_bytes(contract, originals[contract_path]),
    }
    result = {"entityId": entity_id, "acceptedScope": SCOPE, "linkedActions": len(actions),
              "actionCompletionChanged": False, "totalsRefreshed": False,
              "warnings": list(candidate.get("warnings", [])), "qaRecord": rel(report_path)}
    return changes, originals, result


def apply_changes(changes, originals):
    """Stage all bytes first and retain originals for rollback on a write failure."""
    require(set(changes) == set(originals), "Acceptance write set differs from verified original files")
    temporaries = {}
    replaced = []
    try:
        for path, payload in changes.items():
            temporary = within(str(path) + f".accept-{uuid.uuid4().hex}.tmp")
            temporary.write_bytes(payload)
            temporaries[path] = temporary
        for path in changes:
            require(path.read_bytes() == originals[path], f"File changed during acceptance: {rel(path)}")
        for path, temporary in temporaries.items():
            temporary.replace(path)
            replaced.append(path)
    except Exception:
        for path in replaced:
            path.write_bytes(originals[path])
        raise
    finally:
        for temporary in temporaries.values():
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entityId")
    parser.add_argument("visual_note", help="Concrete note from actual native/light/dark/256px visual inspection")
    parser.add_argument("--human-review", required=True, help="Real human-user approval evidence JSON, bound to these exact image hashes")
    parser.add_argument("--check-only", action="store_true", help="Verify inputs and prospective changes without writing")
    parser.add_argument('--batch-date', help='Exact staged QA batch; defaults to the original continuation batch')
    args = parser.parse_args()
    try:
        changes, originals, result = build_changes(args.entityId, args.visual_note, args.human_review, args.batch_date)
        if not args.check_only:
            apply_changes(changes, originals)
        result["written"] = not args.check_only
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as error:
        parser.exit(1, f"error: {error}\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
