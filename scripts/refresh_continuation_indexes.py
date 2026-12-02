"""Refresh project-local indexes from explicitly accepted inventory data.

This command never accepts art, edits pixels, contacts a remote, or reads a parent
project. Unchanged accepted file checks are reused by metadata identity; new or
changed accepted entries are decoded and hashed. Visual review and per-asset
warnings remain in their original QA records. Run only after adoption is complete.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import subprocess
import re
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image
from review_batch_utils import batch_date

ROOT = Path(__file__).resolve().parents[1]


def within(value):
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError(f"Path escapes this project: {value}")
    return path


def read(value):
    return json.loads(within(value).read_text(encoding="utf-8-sig"))


def sha(value):
    return hashlib.sha256(within(value).read_bytes()).hexdigest()


def stamp():
    return datetime.now(timezone.utc).isoformat()


def dump(value, data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def write_preserving_line_endings(path, content):
    original = path.read_bytes() if path.exists() else b""
    crlf = original.count(b"\r\n")
    lf = original.count(b"\n") - crlf
    ending = "\r\n" if crlf > lf else "\n"
    normalized = content.replace("\r\n", "\n").replace("\n", ending)
    path.write_bytes(normalized.encode("utf-8"))


def cell(value):
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return "" if value is None else str(value)


def csv_content(rows):
    if not rows:
        raise ValueError("Cannot export an empty contract")
    result = io.StringIO(newline="")
    writer = csv.DictWriter(result, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows({key: cell(value) for key, value in row.items()} for row in rows)
    return "\ufeff" + result.getvalue()


def git_read(*args):
    result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=False)
    return result.stdout.strip() if result.returncode == 0 else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch-date", default="20261111", type=batch_date)
    args = parser.parse_args()
    now = stamp()
    inventory = read("records/art-inventory.json")
    contract = read("animations/action-contract.json")
    audit = read("qa/delivery-file-audit.json")
    if audit.get("errors") or audit.get("warnings"):
        raise ValueError("Resolve existing file-audit errors/warnings before index refresh")
    items = inventory["items"]
    if len({row["id"] for row in items}) != len(items):
        raise ValueError("Duplicate inventory IDs")
    variants = [(row, variant) for row in items for variant in row["variants"]]
    if len({variant["id"] for _, variant in variants}) != len(variants):
        raise ValueError("Duplicate variant IDs")
    old_checks = {entry["id"]: entry for entry in audit["checkedAcceptedFiles"]}
    checked, missing, categories = [], [], {}
    reused, newly_checked = 0, []
    for row in items:
        category = categories.setdefault(row["category"], dict(rows=0, requiredVariants=0,
            acceptedRows=0, acceptedVariants=0, observedVariantFiles=0))
        category["rows"] += 1
        category["requiredVariants"] += len(row["variants"])
        category["acceptedRows"] += row.get("artAcceptance") == "accepted"
        if row.get("artAcceptance") == "accepted" and any(v.get("artAcceptance") != "accepted" for v in row["variants"]):
            raise ValueError(f"Accepted row has an unaccepted variant: {row['id']}")
        for variant in row["variants"]:
            file = variant.get("actualOutputPath", variant["outputPath"])
            exists = within(file).is_file()
            category["observedVariantFiles"] += exists
            if variant.get("artAcceptance") != "accepted":
                missing.append(dict(rowId=row["id"], variantId=variant["id"], name=row["name"],
                    category=row["category"], state=variant["state"], production=variant.get("production"),
                    artAcceptance=variant.get("artAcceptance"), expectedFile=variant["outputPath"],
                    actualFile=file if exists else None, gaps=row.get("gaps", [])))
                continue
            category["acceptedVariants"] += 1
            if not exists:
                raise ValueError(f"Accepted output missing: {file}")
            cached = old_checks.get(variant["id"])
            if cached and all(cached.get(k) == value for k, value in {
                "file": file, "sha256": variant.get("sha256"), "canvas": variant.get("actualCanvas")}.items()):
                checked.append(cached)
                reused += 1
                continue
            digest = sha(file)
            if digest != variant.get("sha256"):
                raise ValueError(f"Accepted output hash mismatch: {variant['id']}")
            size = mode = alpha = None
            if within(file).suffix.lower() == ".png":
                with Image.open(within(file)) as image:
                    image.load()
                    size, mode = list(image.size), image.mode
                    alpha = list(image.getchannel("A").getextrema()) if "A" in image.getbands() else None
                if size != variant.get("actualCanvas"):
                    raise ValueError(f"Accepted output canvas mismatch: {variant['id']}")
            for key in ("processingRecord", "generationRecord", "layoutRecord"):
                if variant.get(key):
                    record = read(variant[key])
                    if key == "processingRecord" and record.get("sha256") not in (None, digest):
                        raise ValueError(f"Processing record hash mismatch: {variant[key]}")
            for evidence in variant.get("qaEvidence", row.get("qaEvidence", [])):
                if not within(evidence).is_file():
                    raise ValueError(f"Missing QA evidence: {evidence}")
            checked.append(dict(id=variant["id"], file=file, sha256=digest, canvas=size,
                mode=mode, alphaExtrema=alpha))
            newly_checked.append(variant["id"])

    ui_rows = [row for row in items if row["category"] == "ui-screen"]
    ui_variants = {v["id"]: v for row in ui_rows for v in row["variants"]}
    ui_keys = ("sha256", "layoutAcceptance", "artAcceptance", "nativeArtDependencies",
        "uncompletedNativeArtDependencies", "unadoptedNativeArtDependencies",
        "nativeReplacementVisualReviewPending")
    ui = read("qa/ui/state-layout-acceptance.json")
    ui_manifest = read("delivery/ui/screen-manifest.json")
    for target, key in ((ui, "states"), (ui_manifest, "screens")):
        if {state["id"] for state in target[key]} != set(ui_variants):
            raise ValueError(f"UI state set differs in {key}")
        for state in target[key]:
            variant = ui_variants[state["id"]]
            state["file"] = variant.get("actualOutputPath", variant["outputPath"])
            state["layout"] = variant.get("layoutRecord")
            for field in ui_keys:
                if field in variant:
                    state[field] = variant[field]
        target["allUIArtComplete"] = all(v.get("artAcceptance") == "accepted" for v in ui_variants.values())
        target["allGameArtComplete"] = False
    ui.update(checkedAt=now, requiredScreens=len(ui_rows), requiredStates=len(ui_variants),
        observedScreens=sum(any(within(v.get("actualOutputPath", v["outputPath"])).is_file() for v in r["variants"]) for r in ui_rows),
        observedStates=sum(within(v.get("actualOutputPath", v["outputPath"])).is_file() for v in ui_variants.values()),
        layoutAcceptedStates=sum(v.get("layoutAcceptance") == "accepted" for v in ui_variants.values()),
        finalArtReadyScreens=sum(all(v.get("artAcceptance") == "accepted" for v in r["variants"]) for r in ui_rows),
        finalArtReadyStates=sum(v.get("artAcceptance") == "accepted" for v in ui_variants.values()))

    spring_index_path = within('records/ui-spring-theme-acceptance.json')
    spring_states = read('records/ui-spring-theme-acceptance.json').get('states', {}) if spring_index_path.is_file() else {}
    assert set(spring_states).issubset(ui_variants), 'Unknown festive UI state'
    for state_id, state in spring_states.items():
        assert state['status'] == 'accepted_festive_composition_art'
        assert sha(state['file']) == state['sha256']
        assert sha(state['evidence']) == state['evidenceSha256']
        proof = read(state['evidence'])
        assert proof['source'] == 'user_message_in_current_chat' and proof['explicitUserConfirmation'] is True
        assert any(s['id'] == state_id and s['file'] == state['file'] and s['sha256'] == state['sha256'] for s in proof['screens'])
    control_variants = {v['id']: v for row in items if row['category'] == 'ui-control' for v in row['variants']}
    control_theme_path = 'records/ui-spring-control-state-acceptance.json'
    control_theme = read(control_theme_path).get('states', {}) if within(control_theme_path).is_file() else {}
    assert set(control_theme).issubset(control_variants), 'Unknown festive control state'
    for state_id, state in control_theme.items():
        assert state['status'] == 'accepted_festive_control_context_art'
        assert sha(state['file']) == state['sha256']
        assert sha(state['evidence']) == state['evidenceSha256']
        proof = read(state['evidence'])
        assert proof['source'] == 'user_message_in_current_chat' and proof['explicitUserConfirmation'] is True
        assert any(s['id'] == state_id and s['file'] == state['file'] and s['sha256'] == state['sha256'] for s in proof['controls'])
    for target, state_key in ((ui, 'states'), (ui_manifest, 'screens')):
        target['springThemeRequiredStates'] = len(ui_variants)
        target['springThemeAcceptedStates'] = len(spring_states)
        target['springControlThemeRequiredStates'] = len(control_variants)
        target['springControlThemeAcceptedStates'] = len(control_theme)
        target['allUIArtComplete'] = (target['allUIArtComplete'] and len(spring_states) == len(ui_variants)
            and len(control_theme) == len(control_variants))
        for state in target[state_key]:
            theme = spring_states.get(state['id'])
            state['springThemeAcceptance'] = 'accepted_festive_composition_art' if theme else 'not_reviewed'
            if theme:
                state['springThemeComposition'] = dict(theme)
            else:
                state.pop('springThemeComposition', None)

    accepted_actions = [a for a in contract["actions"] if a.get("acceptanceStatus", "").startswith("passed_")]
    candidate_actions = [a for a in contract['actions'] if a not in accepted_actions
        and a.get('candidatePackage', {}).get('animation')
        and within(a['candidatePackage']['animation']).is_file()
        and sha(a['candidatePackage']['animation']) == a['candidatePackage']['sha256']]
    missing_actions = [dict(id=a["id"], entityId=a["entityId"], action=a["actionId"],
        acceptanceStatus=a["acceptanceStatus"], blockers=a.get("blockers", []))
        for a in contract["actions"] if a not in accepted_actions]
    accepted = read("delivery/accepted-assets.json")
    accepted_action_outputs={path for action in accepted_actions for path in action.get('rgbaSequence',[])}
    derivative_record=ROOT/'qa/hero01-attack-portrait-acceptance.json'
    if derivative_record.is_file():
        for frame in read('qa/hero01-attack-portrait-acceptance.json').get('acceptedDerivativeFrames',[]):
            if sha(frame['file'])!=frame['sha256']: raise ValueError('Previously accepted portrait animation derivative changed')
            accepted_action_outputs.add(frame['file'])
    fx_manifests = [r["animation"].get("acceptedPackage", {}).get("manifestPath", r["animation"]["manifestPath"]) for r in items
        if r["category"] == "fx-sequence" and r.get("artAcceptance") == "accepted"]
    summary = inventory.get("summary", {}).copy()
    summary.update(resourceRows=len(items), requiredVariantOutputs=len(variants),
        acceptedRows=sum(row.get("artAcceptance") == "accepted" for row in items),
        acceptedVariants=len(checked), unacceptedRows=sum(row.get("artAcceptance") != "accepted" for row in items),
        unacceptedVariants=len(missing), byCategory={key: value["rows"] for key, value in categories.items()},
        rowsWithAnyObservedOutput=sum(any(within(v.get("actualOutputPath", v["outputPath"])).is_file() for v in r["variants"]) for r in items),
        observedUseCaseVariants=sum(value["observedVariantFiles"] for value in categories.values()),
        unityValidatedRows=0, cardArtRequired=categories["card-art"]["rows"],
        cardArtGenerated=categories["card-art"]["observedVariantFiles"], cardArtAccepted=categories["card-art"]["acceptedRows"],
        cardArtNeedsRevision=sum(r["category"] == "card-art" and r.get("artAcceptance") == "needs_revision" for r in items),
        characterMastersRequired=categories["character-master"]["rows"], characterMastersAccepted=categories["character-master"]["acceptedRows"],
        characterMastersUnaccepted=categories["character-master"]["rows"] - categories["character-master"]["acceptedRows"],
        heroMastersAccepted=sum(r["category"] == "character-master" and str(r.get("entityId", "")).startswith("hero-") and r.get("artAcceptance") == "accepted" for r in items),
        uiRequiredSystems=len(ui_rows), uiRequiredStates=len(ui_variants), uiLayoutAcceptedStates=ui["layoutAcceptedStates"],
        uiFinalArtReadySystems=ui["finalArtReadyScreens"], uiFinalArtReadyStates=ui["finalArtReadyStates"],
        uiSpringThemeRequiredStates=len(ui_variants), uiSpringThemeAcceptedStates=len(spring_states),
        uiSpringControlRequiredStates=len(control_variants), uiSpringControlAcceptedStates=len(control_theme),
        acceptedActionNativePoses=sum(a.get("actualFrames", 0) or 0 for a in accepted_actions),
        acceptedActionFrameOutputFiles=len(accepted_action_outputs),
        requiredActions=len(contract["actions"]), completeActionsAccepted=len(accepted_actions),
        completeActionsProduced=len(accepted_actions)+len(candidate_actions),
        completeActionCandidatesProduced=len(candidate_actions), fullActionPackagesOnDisk=len(accepted_actions)+len(candidate_actions),
        actionCountingNote="Produced counts existing complete packages, including candidates; Accepted requires actual human approval. A produced package is not final approval or Unity validation.",
        remainingUnacceptedActions=len(missing_actions), requiredFXSequences=categories["fx-sequence"]["rows"],
        acceptedFXSequences=categories["fx-sequence"]["acceptedRows"], wholeGameArtComplete=False, readyForFinalSubmission=False)
    inventory.update(summary=summary, updatedAt=now)
    masters = {r["entityId"]: r for r in items if r["category"] == "character-master"}
    scope_groups = {}
    for group_id, previous in inventory.get('contentScopeGroups', {}).items():
        group = dict(previous)
        entity_ids = set(group['entityIds'])
        group_masters = [masters[key] for key in entity_ids]
        group_actions = [a for a in contract['actions'] if a['entityId'] in entity_ids]
        group.update(characterMastersRequired=len(group_masters),
            characterMastersAccepted=sum(r.get('artAcceptance') == 'accepted' for r in group_masters),
            characterMastersProduced=sum(bool(r.get('sourceDesignPath')) and within(r['sourceDesignPath']).is_file() for r in group_masters),
            characterMastersPendingUserReview=sum(r.get('artAcceptance') != 'accepted' and bool(r.get('sourceDesignPath')) and within(r['sourceDesignPath']).is_file() for r in group_masters),
            requiredActions=len(group_actions),
            acceptedActions=sum(a.get('acceptanceStatus', '').startswith('passed_') for a in group_actions))
        scope_groups[group_id] = group
    inventory['contentScopeGroups'] = scope_groups
    contract['contentScopeGroups'] = scope_groups
    coverage = read("records/character-master-coverage.json")
    coverage_entities = []
    for entity in contract["entities"]:
        master = masters[entity["id"]]
        approved = bool(entity.get("approvedMaster"))
        if approved != (master.get("artAcceptance") == "accepted"):
            raise ValueError(f"Master/action approval mismatch: {entity['id']}")
        if approved and entity["approvedMaster"]["sha256"] != master["variants"][0]["sha256"]:
            raise ValueError(f"Master/action identity hash mismatch: {entity['id']}")
        coverage_entities.append(dict(entityId=entity["id"], name=entity["name"], role=entity["role"],
            masterAssetId=master["id"], requiredMasterFile=master["formalOutputPath"], artAcceptance=master["artAcceptance"],
            formalFileExists=within(master["formalOutputPath"]).is_file(), approvedForActions=approved,
            directions=entity["viewIds"], requiredActions=entity["actions"], referenceCardArt=entity.get("referenceCardArt")))
    coverage.update(recordedAt=now, requiredEntities=len(coverage_entities), requiredMasters=len(coverage_entities),
        acceptedMasters=sum(e["approvedForActions"] for e in coverage_entities),
        unacceptedMasters=sum(not e["approvedForActions"] for e in coverage_entities), entities=coverage_entities,
        indexRefreshOnly=True)
    coverage['pendingGeneratedMasters'] = sum(r.get('artAcceptance') != 'accepted' and bool(r.get('sourceDesignPath'))
        for r in masters.values())
    coverage['unproducedMasters'] = sum(r.get('artAcceptance') != 'accepted' and not r.get('sourceDesignPath')
        for r in masters.values())

    audit.update(checkedAt=now, resourceRows=len(items), requiredVariants=len(variants), byCategory=categories,
        acceptedVariantsChecked=len(checked), checkedAcceptedFiles=checked, unacceptedVariants=missing,
        allGameArtComplete=False, unityValidated=False, errors=[], warnings=[],
        incrementalRefresh=dict(at=now, unchangedAcceptedChecksReused=reused, newlyCheckedVariantIds=newly_checked,
            scope="File metadata consistency only; per-asset visual warnings and limitations remain in referenced QA."))
    accepted.update(generatedAt=now, partialDelivery=True, wholeGameArtComplete=False, unityValidated=False,
        acceptedInventoryUseCases=checked, acceptedFXManifests=fx_manifests,
        acceptedSpringUICompositions=[dict(id=state_id, **state) for state_id, state in sorted(spring_states.items())],
        acceptedSpringUIControlContexts=[dict(id=state_id, **state) for state_id, state in sorted(control_theme.items())])
    uncompleted = read("delivery/uncompleted-assets.json")
    uncompleted.update(recordedAt=now, staticUseCases=missing, actions=missing_actions, allGameArtComplete=False)
    report = read("qa/current-delivery-audit.json")
    publication = read("docs/PUBLICATION_STATUS.json")
    head, branch = git_read("rev-parse", "HEAD"), git_read("branch", "--show-current")
    git = report.get("git", {}).copy()
    git.update(targetRepository=publication["repository"], localResultsRepositoryInitialized=bool(head),
        committed=bool(head), pushed=None, currentHead=head, currentBranch=branch,
        publishReady=False, pushEvidence="Not inferred by index refresh; consult explicit save/push receipt.",
        partialSaveAuthorized=True)
    report.update(checkedAt=now, projectDirectory=str(ROOT), summary=summary, byCategory=categories,
        acceptedFileAuditErrors=0, acceptedFileAuditWarnings=0, missingStaticUseCaseVariants=missing,
        missingActions=missing_actions, animationReviews=[a["acceptanceRecord"] for a in accepted_actions],
        allGameArtComplete=False, git=git, unityValidation="not_started")
    progress = read("qa/project-progress-latest.json")
    progress.update(checkedAt=now, summary=summary, authoritativeAudit="qa/current-delivery-audit.json", allGameArtComplete=False)

    provenance = read("records/image-provenance-index.json")
    old_links = {entry["variantId"]: entry for entry in provenance["acceptedUseCaseLinks"]}
    source_entries = {entry["record"]: entry for entry in provenance["existingSourceRecords"]}
    changed_source_records = []
    for folder in ("art", "branding", "animations"):
        for path in sorted(within(folder).rglob("*.generation.json")):
            record_name = path.relative_to(ROOT).as_posix()
            digest = sha(record_name)
            if source_entries.get(record_name, {}).get("recordSha256") == digest:
                continue
            data = read(record_name)
            file = data.get("file")
            exists = bool(file and within(file).is_file())
            entry = dict(record=record_name, recordSha256=digest, file=file, fileExists=exists,
                tool=data.get("tool"), route=data.get("route"), operation=data.get("operation"),
                configuredTargetSnapshot=data.get("configSnapshot"), actualSubmittedParameters=data.get("submittedParameters"),
                actualModel=data.get("actualModel"), actualQuality=data.get("actualQuality"),
                generatedAt=data.get("generatedAt"), recordedAt=data.get("recordedAt"),
                timeEvidence=data.get("generatedAtEvidence", data.get("evidence", {}).get("timestampEvidence")),
                evidence=data.get("evidence"), references=data.get("references", []), prompt=data.get("prompt"),
                historicalPromptHashCaptured=bool(data.get("promptSha256")))
            if exists:
                entry["sha256"] = sha(file)
                if data.get("sha256") not in (None, entry["sha256"]):
                    raise ValueError(f"Changed source media hash mismatch: {record_name}")
            if data.get("prompt") and data.get("promptSha256") and sha(data["prompt"]) != data["promptSha256"]:
                raise ValueError(f"Changed prompt hash mismatch: {record_name}")
            source_entries[record_name] = entry
            changed_source_records.append(record_name)
    use_case_links = [dict(variantId=v["id"], file=v.get("actualOutputPath", v["outputPath"]),
            sha256=v["sha256"], processingRecord=v.get("processingRecord"),
            generationRecords=v.get("generationRecords") or ([v["generationRecord"]] if v.get("generationRecord") else []),
            sourceDesignPath=r.get("sourceDesignPath"), qaEvidence=v.get("qaEvidence", r.get("qaEvidence", [])))
            for r, v in variants if v.get("artAcceptance") == "accepted"]
    processing_entries = {entry["record"]: entry for entry in provenance.get("continuationProcessingRecords", [])}
    # Previously indexed continuation records can be demoted to pending user
    # review. Refresh them even when their output is no longer accepted; source
    # evidence survives, while acceptedUseCaseLinks stays filtered by inventory.
    for record, entry in processing_entries.items():
        data = read(record)
        entry.update(recordSha256=sha(record), file=data.get("file", entry.get("file")),
            sha256=data.get("sha256", entry.get("sha256")), operation=data.get("operation"),
            derivedFrom=data.get("derivedFrom"), artAcceptance=data.get("artAcceptance"),
            visualReview=data.get("visualReview"))
        for key in ("userVisualReviewRequired", "userReviewStatus", "reviewAuthority", "userVisualReview"):
            if key in data:
                entry[key] = data[key]
    for link in use_case_links:
        record = link.get("processingRecord")
        if not record:
            continue
        old_link = old_links.get(link["variantId"], {})
        if record not in processing_entries and all(old_link.get(key) == link.get(key)
                for key in ("processingRecord", "file", "sha256")):
            continue
        data = read(record)
        processing_entries[record] = dict(record=record, recordSha256=sha(record), file=link["file"],
            sha256=link["sha256"], operation=data.get("operation"), derivedFrom=data.get("derivedFrom"),
            artAcceptance=data.get("artAcceptance"), visualReview=data.get("visualReview"),
            scope="Continuation processing records; prior evidence remains reachable through acceptedUseCaseLinks.")
    pending_links = []
    for row, variant in variants:
        evidence = variant.get('qaEvidence', row.get('qaEvidence', []))
        if variant.get('artAcceptance') == 'accepted' or not any(re.match(r'^qa/continuation-\d{8}/', p) for p in evidence):
            continue
        record = variant.get('processingRecord')
        if not record or not within(record).is_file():
            continue
        data = read(record)
        processing_entries[record] = dict(record=record, recordSha256=sha(record),
            file=variant.get('actualOutputPath', variant['outputPath']), sha256=variant.get('sha256'),
            operation=data.get('operation'), derivedFrom=data.get('derivedFrom'), artAcceptance=data.get('artAcceptance'),
            userVisualReview=data.get('userVisualReview', data.get('userReview')),
            scope='Candidate source chain only; user visual confirmation pending.')
        pending_links.append(dict(variantId=variant['id'], file=variant.get('actualOutputPath', variant['outputPath']),
            sha256=variant.get('sha256'), processingRecord=record, generationRecord=variant.get('generationRecord'),
            qaEvidence=evidence, userVisualReviewStatus='pending'))
    provenance.update(indexedAt=now, existingSourceRecords=list(source_entries.values()), pendingCandidateUseCaseLinks=pending_links,
        acceptedUseCaseLinks=use_case_links, continuationProcessingRecords=list(processing_entries.values()),
        incrementalRefresh=dict(at=now, batchDate=args.batch_date, changedGenerationRecords=changed_source_records,
            preservedHistoricalEntries=True, parentProjectRead=False))

    flat = [dict(resourceId=r["id"], variantId=v["id"], name=r["name"], system=r["system"], category=r["category"],
        basis=r["basis"], usage=r["usage"], state=v["state"], directions=r["directions"], actions=r["actions"],
        requestedSpecification=r["specification"], actualCanvas=v.get("actualCanvas"), outputPath=v["outputPath"],
        actualOutputPath=v.get("actualOutputPath"), production=v["production"], artAcceptance=v["artAcceptance"],
        layoutAcceptance=v.get("layoutAcceptance"), sha256=v.get("sha256"), sourceDesignPath=r.get("sourceDesignPath"),
        processingRecord=v.get("processingRecord"), generationRecord=v.get("generationRecord"),
        qaEvidence=v.get("qaEvidence", r.get("qaEvidence")), gaps=r["gaps"], unityValidation=v["unityValidation"])
        for r, v in variants]
    ui_flat = []
    for row in ui_rows:
        for variant in row["variants"]:
            layout = read(variant["layoutRecord"])
            ui_flat.append(dict(screenId=row["id"], name=row["name"], variantId=variant["id"], state=variant["state"],
                file=variant["actualOutputPath"], layoutRecord=variant["layoutRecord"], layoutAcceptance=variant["layoutAcceptance"],
                artAcceptance=variant["artAcceptance"], missingNativeArtDependencies=variant.get("uncompletedNativeArtDependencies", []),
                textRegions=layout.get("texts", []), actions=layout["actions"], businessLogicImplemented=False, unityValidated=False))
    action_flat = [dict(id=a["id"], entityId=a["entityId"], entityName=a.get("entityName"), view=a["viewId"], action=a["actionId"],
        masterAssetId=a.get("masterAssetId"), masterFile=(a.get("approvedMaster") or {}).get("file"), targetDesign=a["designSpecification"],
        actualFrames=a["actualFrames"], actualDurationMs=a["actualDurationMs"], durationsMs=a.get("frameDurationsMs"),
        actualCanvas=a["actualOutputCanvas"], actualAnchor=a["actualAnchor"], sequence=a["rgbaSequence"], atlas=a["atlas"],
        sliceMap=a["sliceMap"], preview=a["playbackPreview"], portraitDerivative=a.get("portraitDerivative"),
        acceptanceStatus=a["acceptanceStatus"], generationRecord=a["generationRecord"], blockers=a["blockers"], unityValidation="not_started")
        for a in contract["actions"]]
    outputs = {
        "animations/action-contract.json": contract,
        "records/art-inventory.json": inventory, "records/character-master-coverage.json": coverage,
        "qa/delivery-file-audit.json": audit, "qa/ui/state-layout-acceptance.json": ui,
        "delivery/ui/screen-manifest.json": ui_manifest, "delivery/accepted-assets.json": accepted,
        "delivery/uncompleted-assets.json": uncompleted, "qa/current-delivery-audit.json": report,
        "qa/project-progress-latest.json": progress, "records/image-provenance-index.json": provenance,
    }
    # All checks/serialization precede the first write. Existing unrelated fields
    # and accepted action/derivative package arrays survive through dict updates.
    serialized = {name: dump(name, data) for name, data in outputs.items()}
    serialized.update({"records/art-inventory.csv": csv_content(flat), "records/ui-inventory.csv": csv_content(ui_flat),
        "records/character-actions.csv": csv_content(action_flat)})
    for name, content in serialized.items():
        path = within(name)
        write_preserving_line_endings(path, content)
    print(json.dumps(dict(updatedFiles=list(serialized), acceptedRows=summary["acceptedRows"],
        acceptedVariants=len(checked), characterMastersAccepted=summary["characterMastersAccepted"],
        uiFinalArtReadyStates=summary["uiFinalArtReadyStates"], reusedFileChecks=reused,
        newFileChecks=newly_checked, changedGenerationRecords=changed_source_records), ensure_ascii=False))


if __name__ == "__main__":
    main()
