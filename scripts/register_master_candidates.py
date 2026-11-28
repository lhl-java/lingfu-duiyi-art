"""Register one batch's staged masters as candidates; refuse identity conflicts."""
import argparse
from review_batch_utils import ROOT, DEFAULT_BATCH_DATE, batch_date, master_entry, read, rel, sha, stamp, write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch-date", default=DEFAULT_BATCH_DATE, type=batch_date)
    parser.add_argument('--exclude-entity', action='append', default=[], help='Keep a known repair in progress out of this registration pass')
    args = parser.parse_args()
    inventory = read("records/art-inventory.json")
    contract = read("animations/action-contract.json")
    rows = {row["id"]: row for row in inventory["items"]}
    entities = {entity["id"]: entity for entity in contract["entities"]}
    registered, reused, skipped = [], [], []
    for qa_path in sorted((ROOT / f"qa/continuation-{args.batch_date}").glob("*-master.json")):
        qa = read(qa_path)
        if qa['entityId'] in args.exclude_entity:
            continue
        row = rows[qa["assetId"]]
        if row.get("artAcceptance") == "accepted":
            skipped.append(row["entityId"])
            continue
        entry = master_entry(qa_path, rows)
        if not entry:
            continue
        candidate = read(qa["processingRecord"])
        generation = read(candidate["generationRecord"])
        if candidate["sourceScale"] != 1 or candidate.get("upscaled"):
            raise ValueError(f"Master candidate was scaled: {entry['entityId']}")
        for reference in generation.get("references", []):
            if sha(reference["path"]) != reference["sha256"]:
                raise ValueError(f"Reference changed for {entry['entityId']}")
        entity = entities[entry["entityId"]]
        prior = entity.get("candidateMaster")
        if entity.get("approvedMaster"):
            raise ValueError(f"Refusing to replace an approved master: {entry['entityId']}")
        prior_hash = (prior or {}).get("sha256") or row.get("sha256")
        if prior_hash and prior_hash != candidate["sha256"]:
            raise ValueError(f"Same entity has a different current candidate; preserve both and resolve explicitly: {entry['entityId']}")
        if prior and prior.get("qaRecord") and prior["qaRecord"] != rel(qa_path):
            reused.append(entry["entityId"])
            continue
        evidence = [rel(qa_path), *candidate.get("previews", [])]
        row.update(production="processed", artAcceptance="in_review", acceptanceScope="candidate_only",
            sourceDesignPath=candidate["source"], actualNativeCanvas=candidate["sourceNativeSize"],
            actualOutputCanvas=candidate["canvas"], previewPath=next(iter(candidate.get("previews", [])), None),
            sha256=candidate["sha256"], generationRecord=candidate["generationRecord"], processingRecord=qa["processingRecord"],
            qaEvidence=evidence, warnings=candidate.get("warnings", []), userVisualReviewPending=True, candidateBatchDate=args.batch_date,
            gaps=["已生成完整透明母图候选，待用户视觉审核确认", "动作仍需独立关键帧、锚点及实际速度审核",
                *candidate.get("warnings", []), "待Unity接入验证"])
        row["specification"].update(actualNativeCanvas=candidate["sourceNativeSize"], actualOutputCanvas=candidate["canvas"],
            basisNote="保留原生像素与实际画布；静态候选待用户确认，不能计通过。")
        row["variants"][0].update(production="processed", artAcceptance="in_review", acceptanceScope="candidate_only",
            actualOutputPath=candidate["file"], actualCanvas=candidate["canvas"], mode="RGBA", formalFileExists=True,
            sha256=candidate["sha256"], generationRecord=candidate["generationRecord"], processingRecord=qa["processingRecord"],
            qaEvidence=evidence, userVisualReviewPending=True, warnings=candidate.get("warnings", []), candidateBatchDate=args.batch_date)
        if "identity" in entity and "internalIdentityObservations" not in entity:
            entity["internalIdentityObservations"] = entity["identity"]
        entity["identity"] = "以关联卡图为身份参考的完整透明母图候选已生成；用户视觉审核尚未确认。"
        entity.update(masterStatus="candidate_pending_user_review", candidateMaster=dict(
            file=candidate["file"], sha256=candidate["sha256"], canvas=candidate["canvas"],
            sourceNativeSize=candidate["sourceNativeSize"], sourceOffset=candidate["sourceOffset"], sourceScale=1,
            generationRecord=candidate["generationRecord"], generationRecordSha256=sha(candidate["generationRecord"]),
            qaRecord=rel(qa_path), batchDate=args.batch_date, acceptanceScope="candidate_only", userVisualReviewPending=True,
            pivotNormalized=[0.5, 0.5], actionRoot=None, actionRootMeasured=False))
        for action in contract["actions"]:
            if action["entityId"] == entry["entityId"] and action.get("approvedMaster"):
                raise ValueError(f"Unexpected approved action master: {action['id']}")
        registered.append(entry["entityId"])
    if registered:
        inventory["updatedAt"] = contract["updatedAt"] = stamp()
        write("records/art-inventory.json", inventory)
        write("animations/action-contract.json", contract)
    print(dict(registeredCandidates=registered, reusedOldCandidate=reused, skippedAccepted=skipped, newAcceptedMasters=0, newAcceptedActions=0))


if __name__ == "__main__":
    main()
