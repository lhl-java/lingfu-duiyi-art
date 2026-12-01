"""Project-local multi-batch pending-review helpers; no acceptance or GUI."""
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BATCH_DATE = "20261111"


def batch_date(value):
    if not re.fullmatch(r"\d{8}", value):
        raise ValueError("batch date must be YYYYMMDD")
    datetime.strptime(value, "%Y%m%d")
    return value


def within(value):
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError(f"Path escapes this project: {value}")
    return path


def rel(value):
    return within(value).relative_to(ROOT).as_posix()


def read(value):
    return json.loads(within(value).read_text(encoding="utf-8-sig"))


def sha(value):
    return hashlib.sha256(within(value).read_bytes()).hexdigest()


def stamp():
    return datetime.now(timezone.utc).isoformat()


def write(value, data):
    path = within(value)
    original = path.read_bytes() if path.exists() else b""
    crlf = original.count(b"\r\n")
    ending = "\r\n" if crlf > original.count(b"\n") - crlf else "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + "\n").replace("\n", ending).encode("utf-8"))


def fresh_path(value):
    """Existing review pages/logs are immutable; allocate a sibling revision."""
    path = within(value)
    if not path.exists():
        return path
    for number in range(2, 10000):
        versioned = path.with_name(f"{path.stem}-v{number}{path.suffix}")
        if not versioned.exists():
            return versioned
    raise ValueError(f"Too many review revisions for {path}")


def date_from_path(value):
    match = re.search(r"(?:^|/)continuation-(\d{8})(?:/|$)", rel(value))
    return match[1] if match else None


def is_pending(value):
    excluded = ('accepted', 'rejected', 'superseded', 'rejected_technical', 'rejected_for_revision')
    return (value.get("artAcceptance") not in excluded and value.get("status") not in excluded
        and not str(value.get("acceptanceStatus", "")).startswith("passed_")
        and not str(value.get("status", "")).startswith("passed_"))


def existing_paths(value):
    if isinstance(value, str):
        try:
            return [rel(value)] if within(value).is_file() else []
        except (ValueError, OSError):
            return []
    if isinstance(value, list):
        return list(dict.fromkeys(path for item in value for path in existing_paths(item)))
    if isinstance(value, dict):
        return existing_paths(value.get("file") or value.get("path") or [])
    return []


def master_entry(qa_name, rows):
    report = read(qa_name)
    candidate = report.get("candidate", {})
    entity_id = report.get("entityId") or candidate.get("entityId")
    row = rows.get(report.get("assetId", "master-" + str(entity_id)))
    if not row or row.get("category") != "character-master" or not is_pending(row):
        return None
    processing_name = report.get("processingRecord")
    if processing_name:
        candidate = read(processing_name)
    required = ("file", "sha256", "source", "generationRecord", "sourceNativeSize", "canvas")
    if not all(candidate.get(key) for key in required):
        return None
    generation = read(candidate["generationRecord"])
    if sha(candidate["file"]) != candidate["sha256"] or sha(candidate["source"]) != generation["sha256"]:
        raise ValueError(f"Stale or conflicting candidate bytes: {qa_name}")
    return dict(entityId=entity_id, name=row["name"], qaRecord=rel(qa_name), processingRecord=processing_name,
        file=candidate["file"], sha256=candidate["sha256"], source=candidate["source"],
        sourceSha256=generation["sha256"], sourceNativeSize=candidate["sourceNativeSize"],
        outputCanvas=candidate["canvas"], previews=[dict(file=p, sha256=sha(p)) for p in existing_paths(candidate.get("previews", []))],
        warnings=candidate.get("warnings", []), status="candidate_pending_user_review", batchDate=date_from_path(qa_name),
        actualModel=generation.get("actualModel"), actualQuality=generation.get("actualQuality"),
        referenceCardArt=(row.get("referenceCardArt") or {}).get("file"))


def discover_pending():
    inventory = read("records/art-inventory.json")
    contract = read("animations/action-contract.json")
    contract_actions = {action['id']: action for action in contract['actions']}
    accepted_actions = {(action['entityId'], action['actionId']) for action in contract['actions']
        if str(action.get('acceptanceStatus', '')).startswith('passed_')}
    rows = {row["id"]: row for row in inventory["items"]}
    accepted_variants = {v['id'] for row in inventory['items'] for v in row['variants'] if v.get('artAcceptance') == 'accepted'}
    accepted_fx = {row['id'] for row in inventory['items'] if row['category']=='fx-sequence' and row.get('artAcceptance')=='accepted'}
    result = {"masters": [], "uiStates": [], "actions": [], "fx": [], "boards": [], "props": []}
    seen = {key: set() for key in result}
    for qa_dir in sorted((ROOT / "qa").glob("continuation-*")):
        if not re.fullmatch(r"continuation-\d{8}", qa_dir.name):
            continue
        for path in sorted(qa_dir.glob("*-master.json")):
            entry = master_entry(path, rows)
            if entry and (entry["entityId"], entry["sha256"]) not in seen["masters"]:
                seen["masters"].add((entry["entityId"], entry["sha256"]))
                result["masters"].append(entry)
        for path in sorted(qa_dir.glob("ui-*-review.json")):
            report = read(path)
            for state in report.get("states", []):
                row = rows.get(state.get("id", "").split("::")[0])
                variant = next((v for v in row.get("variants", []) if v["id"] == state.get("id")), None) if row else None
                if not variant or not is_pending(variant) or not existing_paths(state.get("file")):
                    continue
                digest = state.get("screenSha256", state.get("sha256"))
                if sha(state["file"]) != digest:
                    raise ValueError(f"Stale UI review: {path}")
                identity = (state["id"], digest)
                if identity not in seen["uiStates"]:
                    seen["uiStates"].add(identity)
                    result["uiStates"].append(dict(id=state["id"], file=state["file"], sha256=digest,
                        nativeArtDependencies=variant.get("nativeArtDependencies", []), qaRecord=rel(path),
                        status="candidate_pending_user_review", batchDate=date_from_path(path)))
        records_dir = ROOT / "records" / qa_dir.name
        explicit = records_dir / "review-items.json"
        sources = [(explicit, read(explicit))] if explicit.is_file() else []
        sources.extend((path, read(path)) for path in sorted(records_dir.glob('review-*-items.json')))
        superseded_animations = {path for _, record in sources
            for entry in record.get('supersededReviewItems', [])
            for path in existing_paths((entry.get('item') or entry).get('animation')
                or (entry.get('item') or entry).get('animationManifest'))}
        # Only records explicitly linking a real animation/manifest qualify.
        # Plain generation sources and missing keys never imply an action exists.
        for path in sorted(qa_dir.rglob("*.json")):
            if 'rejected' in path.relative_to(qa_dir).parts:
                continue
            record = read(path)
            if isinstance(record, dict) and (record.get("animation") or record.get("animationManifest")):
                category = "fx" if record.get("category") == "fx-sequence" else "actions"
                sources.append((path, {category: [record]}))
        for source, record in sources:
            for raw in record.get('uiStates', []):
                if not isinstance(raw,dict) or raw.get('id') in accepted_variants or not is_pending(raw):
                    continue
                row=rows.get(raw.get('id','').split('::')[0])
                variant=next((v for v in row.get('variants',[]) if v['id']==raw.get('id')),None) if row else None
                if not variant or not existing_paths(raw.get('file')): continue
                digest=raw.get('sha256',raw.get('screenSha256'))
                if sha(raw['file'])!=digest: raise ValueError('Explicit UI review bytes changed')
                identity=(raw['id'],digest)
                if identity in seen['uiStates']: continue
                entry=dict(raw)
                entry.update(sha256=digest,batchDate=date_from_path(source),status='candidate_pending_user_review',
                    qaRecord=raw.get('qaRecord',rel(source)),
                    previews=[dict(file=p,sha256=sha(p)) for p in existing_paths(raw.get('previews',[]))])
                seen['uiStates'].add(identity);result['uiStates'].append(entry)
            for category in ("actions", "fx", "boards", "props"):
                for raw in record.get(category, []):
                    if not isinstance(raw, dict) or not is_pending(raw):
                        continue
                    if category == 'props' and raw.get('id') in accepted_variants:
                        continue
                    if category == 'fx' and (raw.get('id') or raw.get('assetId')) in accepted_fx:
                        continue
                    animation = next(iter(existing_paths(raw.get("animation") or raw.get("animationManifest") or raw.get("manifest"))), None)
                    if animation in superseded_animations:
                        continue
                    media = existing_paths([raw.get("file"), raw.get("previews", []), raw.get("contactSheet"), raw.get("playbackPreview")])
                    if not animation and not media:
                        continue
                    entry = dict(raw)
                    entry.update(batchDate=date_from_path(source), qaRecord=raw.get("qaRecord", rel(source)),
                        status="candidate_pending_user_review", previews=[dict(file=p, sha256=sha(p)) for p in media])
                    if animation:
                        entry.update(animation=animation, animationSha256=sha(animation))
                        manifest = read(animation)
                        entry.setdefault("entityId", manifest.get("entityId"))
                        entry.setdefault("actionId", manifest.get("actionId", manifest.get("action")))
                        for key in ("frameCount", "durationsMs", "totalDurationMs", "exportCanvasSize", "loop"):
                            if key in manifest:
                                entry[key] = manifest[key]
                        if category == 'actions':
                            canonical_id = manifest.get('contractActionId')
                            if not canonical_id:
                                matches = [a['id'] for a in contract['actions']
                                    if a['entityId'] == entry.get('entityId') and a['actionId'] == entry.get('actionId')]
                                if len(matches) != 1:
                                    raise ValueError('Motion QA needs one unambiguous contract action')
                                canonical_id = matches[0]
                            action = contract_actions.get(canonical_id)
                            if not action or (action['entityId'], action['actionId']) != (entry.get('entityId'), entry.get('actionId')):
                                raise ValueError('Motion QA conflicts with its real animation manifest')
                            # Plain producer QA can omit id. Bind before dedup so
                            # it cannot duplicate the same explicit review item.
                            entry['id'] = canonical_id
                    if category == 'actions' and (entry.get('entityId'), entry.get('actionId')) in accepted_actions:
                        continue
                    identity = (entry.get("id") or str(entry.get("entityId")) + "::" + str(entry.get("actionId")),
                        animation or tuple(media))
                    if identity not in seen[category]:
                        seen[category].add(identity)
                        result[category].append(entry)
    return result


def latest_batch_record(value):
    date = batch_date(value)
    directory = ROOT / f"records/continuation-{date}"
    options = list(directory.glob("user-review-batch*.json")) if directory.is_dir() else []
    if not options:
        raise ValueError(f"No review batch exists for {date}; run prepare_user_review.py first")
    return max(options, key=lambda path: (read(path).get("preparedAt", ""), path.name))


def refresh_pending_index(current_date, record_path):
    batches = []
    current_pending = discover_pending()
    for directory in sorted((ROOT / "records").glob("continuation-*")):
        if not re.fullmatch(r"continuation-\d{8}", directory.name):
            continue
        records = sorted(directory.glob("user-review-batch*.json"))
        if not records:
            continue
        selected = max(records, key=lambda p: (read(p).get("preparedAt", ""), p.name))
        batch = read(selected)
        date = directory.name.removeprefix('continuation-')
        current_counts = {key:sum(e.get('batchDate') == date for e in current_pending[key]) for key in current_pending}
        snapshot_total = sum(len(batch.get(key, [])) for key in current_pending)
        current_total = sum(current_counts.values())
        status = ('resolved' if current_total == 0 else 'partially_resolved' if current_total < snapshot_total else 'pending')
        batches.append(dict(batchDate=date, batchRecord=rel(selected),
            batchRecordSha256=sha(selected), reviewPage=batch["page"], pageSha256=batch["pageSha256"],
            counts={key: len(batch.get(key, [])) for key in ("masters", "uiStates", "actions", "fx", "boards", "props")},
            priorBatchRecords=[rel(p) for p in records if p != selected], currentPendingCounts=current_counts,
            userReviewStatus=status, snapshotUserReviewStatus=batch.get('userReviewStatus', 'pending')))
    write("records/pending-review-index.json", dict(schemaVersion=1, recordedAt=stamp(), currentBatchDate=current_date,
        currentBatchRecord=rel(record_path), batches=batches, allGameArtComplete=False,
        note="Links preserve every earlier review record/page. Counts are review items, not completed game assets."))
