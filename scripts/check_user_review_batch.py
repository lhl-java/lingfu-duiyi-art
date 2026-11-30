"""Check a versioned review queue technically, preserving prior acceptance; no GUI."""
import argparse
import json
import subprocess
from pathlib import Path

from PIL import Image
from stage_character_master import prepare_image
from review_batch_utils import (ROOT, DEFAULT_BATCH_DATE, batch_date, latest_batch_record,
    read, sha, stamp, fresh_path, write, within, rel)
from motion_review_utils import sequence_digest


def at_head(path):
    result = subprocess.run(["git", "show", "HEAD:" + path], cwd=ROOT, check=True, capture_output=True)
    return json.loads(result.stdout.decode("utf-8-sig"))


def frame_path(manifest_name, value):
    direct = within(value)
    local = within(Path(manifest_name).parent / value)
    choices = [path for path in (direct, local) if path.is_file()]
    if not choices:
        raise ValueError(f"Manifest frame is missing: {value}")
    return choices[0]


def check_source_binding(source):
    if sha(source['path']) != source['sha256']:
        raise ValueError(f"Native animation source changed: {source['path']}")
    generation_name = source['generationRecord']
    if source.get('generationRecordSha256') and sha(generation_name) != source['generationRecordSha256']:
        raise ValueError(f"Native animation generation record changed: {generation_name}")
    generation = read(generation_name)
    if generation['sha256'] != source['sha256']:
        raise ValueError('Animation native source/generation hash mismatch')
    if generation.get('promptSha256') and sha(generation['prompt']) != generation['promptSha256']:
        raise ValueError('Animation source prompt changed')
    for reference in generation.get('references', []):
        if sha(reference['path']) != reference['sha256']:
            raise ValueError('Animation source input image changed')


def check_animation(entry):
    name = entry.get("animation")
    if not name:
        if entry.get('file'):
            if entry.get('sha256') and sha(entry['file']) != entry['sha256']:
                raise ValueError(f"Static candidate file changed: {entry['file']}")
            with Image.open(within(entry['file'])) as image:
                image.verify()
            if '::' in entry.get('id', ''):
                processing = read(entry['file'] + '.processing.json')
                generation = read(processing['generationRecord'])
                if processing['file'] != entry['file'] or processing['sha256'] != sha(entry['file']):
                    raise ValueError('Static processing record no longer matches output')
                if sha(processing['source']) != generation['sha256']:
                    raise ValueError('Static native source changed')
                if generation.get('promptSha256') and sha(generation['prompt']) != generation['promptSha256']:
                    raise ValueError('Static source prompt changed')
                for reference in generation.get('references', []):
                    if sha(reference['path']) != reference['sha256']:
                        raise ValueError('Static source reference changed')
                for dependency in processing.get('derivedFrom', []):
                    if sha(dependency['path']) != dependency['sha256']:
                        raise ValueError('Static output source chain changed')
                    if dependency.get('generationRecordSha256') and sha(dependency['generationRecord']) != dependency['generationRecordSha256']:
                        raise ValueError('Static output generation record changed')
                with Image.open(within(processing['source'])) as source, Image.open(within(entry['file'])) as formal:
                    if list(source.size) != processing['sourceNativeSize'] or list(formal.size) != processing['canvas']:
                        raise ValueError('Static native/output dimensions changed')
                    if source.mode != 'RGBA' or formal.mode != 'RGBA' or formal.getchannel('A').getextrema()[0] != 0:
                        raise ValueError('Static transparent candidate requires RGBA and true clear alpha')
                if processing.get('upscaled') is not False:
                    if (processing.get('scale') != [1, 1]
                            or processing.get('operation') != 'native_rgba_weak_alpha_cleanup_and_centered_1to1_transparent_padding'):
                        raise ValueError('Static candidate must explicitly record no native upscaling')
                    # Board-layer records declare the exact unit scale and
                    # padding operation instead of a duplicate boolean. Verify
                    # every output pixel, including the explicit weak-alpha finish.
                    with Image.open(within(processing['source'])) as source, Image.open(within(entry['file'])) as formal:
                        expected_source = source.copy()
                        threshold = processing.get('weakAlphaThreshold', 0)
                        if threshold:
                            if threshold != 8:
                                raise ValueError('Unknown board alpha finishing threshold')
                            expected_source.putalpha(expected_source.getchannel('A').point(lambda p: 0 if p <= threshold else p))
                        expected = Image.new('RGBA', tuple(processing['canvas']))
                        expected.paste(expected_source, tuple(processing['offset']))
                        if expected.tobytes() != formal.tobytes():
                            raise ValueError('Board native pixels/padding differ from the explicit transform')
        return dict(id=entry.get("id"), scope="static_or_partial_media_only", animationChecked=False)
    if sha(name) != entry["animationSha256"]:
        raise ValueError(f"Animation manifest changed: {name}")
    manifest = read(name)
    frames = manifest.get("frames", [])
    sizes = set()
    frame_images = []
    source_count = 0
    if manifest.get('source', {}).get('generationRecord'):
        check_source_binding(manifest['source'])
        source_count += 1
    for frame in frames:
        path = frame_path(name, frame["file"])
        if frame.get("sha256") and sha(path) != frame["sha256"]:
            raise ValueError(f"Animation frame hash changed: {path}")
        with Image.open(path) as image:
            image.load()
            if image.mode != "RGBA":
                raise ValueError(f"Animation frame must be RGBA: {path}")
            sizes.add(image.size)
            frame_images.append(image.copy())
        if frame.get('source', {}).get('generationRecord'):
            check_source_binding(frame['source'])
            source_count += 1
    if len(sizes) > 1:
        raise ValueError(f"Animation frames do not share a canvas: {name}")
    durations = manifest.get("durationsMs")
    if durations is not None:
        if len(durations) != len(frames) or any(not isinstance(value, int) or value <= 0 for value in durations):
            raise ValueError(f"Invalid per-frame durations: {name}")
        if manifest.get("totalDurationMs") not in (None, sum(durations)):
            raise ValueError(f"Duration sum mismatch: {name}")
    if manifest.get("frameCount") not in (None, len(frames)):
        raise ValueError(f"Frame count mismatch: {name}")
    declared_canvas = manifest.get('exportCanvasSize') or manifest.get('frameCanvas')
    if declared_canvas and sizes != {tuple(declared_canvas)}:
        raise ValueError(f"Animation frame canvas differs from manifest: {name}")
    atlas_checked = False
    if manifest.get('atlas'):
        atlas_name = frame_path(name, manifest['atlas'])
        mapping = read(frame_path(name, manifest['sliceMap']))
        if manifest.get('atlasSha256') and sha(atlas_name) != manifest['atlasSha256']:
            raise ValueError('Animation atlas bytes changed')
        if mapping.get('atlasSha256') and sha(atlas_name) != mapping['atlasSha256']:
            raise ValueError('Animation atlas map no longer matches atlas')
        with Image.open(atlas_name) as atlas:
            atlas.load()
            if atlas.mode != 'RGBA':
                raise ValueError('Animation atlas must be RGBA')
            for frame, image in zip(frames, frame_images):
                x, y, width, height = frame['atlasRectTopLeft']
                if (width, height) != image.size or min(x,y) < 0 or x+width > atlas.width or y+height > atlas.height:
                    raise ValueError('Animation atlas rect is out of bounds or has a different canvas')
                if atlas.crop((x,y,x+width,y+height)).tobytes() != image.tobytes():
                    raise ValueError('Animation atlas slice differs from the actual RGBA frame')
        if len(mapping['frames']) != len(frames):
            raise ValueError('Animation slice map frame count differs from manifest')
        atlas_checked = True
    gifs_checked = 0
    for preview in entry.get('previews', []):
        value = preview['file'] if isinstance(preview,dict) else preview
        if Path(value).suffix.lower() != '.gif':
            continue
        with Image.open(within(value)) as gif:
            gif_durations=[]
            for index in range(gif.n_frames):
                gif.seek(index)
                gif_durations.append(gif.info.get('duration',0))
            if durations is not None and gif_durations != durations:
                raise ValueError(f'GIF timing differs from the animation manifest: {value}')
        gifs_checked += 1
    return dict(id=entry.get("id"), manifest=name, framesChecked=len(frames),
        canvas=list(next(iter(sizes))) if sizes else None, animationChecked=True,
        nativeSourcesChecked=source_count, atlasSlicesChecked=atlas_checked, gifTimingsChecked=gifs_checked,
        userVisualReviewStatus="pending", scope="File/timing consistency only; no real-speed visual acceptance")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch-date", default=DEFAULT_BATCH_DATE, type=batch_date)
    parser.add_argument("--batch-record", help="Optional exact record revision inside this repository")
    args = parser.parse_args()
    inventory = read("records/art-inventory.json")
    contract = read("animations/action-contract.json")
    baseline_inventory, baseline_contract = at_head("records/art-inventory.json"), at_head("animations/action-contract.json")
    accepted = {v["id"] for r in inventory["items"] for v in r["variants"] if v["artAcceptance"] == "accepted"}
    historical = {v["id"] for r in baseline_inventory["items"] for v in r["variants"] if v["artAcceptance"] == "accepted"}
    if not historical.issubset(accepted):
        raise ValueError("A historical accepted variant was removed")
    newly_user_approved = sorted(accepted - historical)
    for row in inventory['items']:
        for variant in row['variants']:
            if variant['id'] not in newly_user_approved:
                continue
            review = variant.get('userReview') or row.get('userReview', {})
            if review.get('status') != 'confirmed' or review.get('reviewerType') != 'human_user':
                raise ValueError(f"New acceptance lacks a real recorded user confirmation: {variant['id']}")
            evidence = read(review['evidence'])
            if sha(review['evidence']) != review['evidenceSha256'] or evidence.get('decision') != 'approved' or evidence.get('source') != 'user_message_in_current_chat':
                raise ValueError(f"User approval evidence changed: {variant['id']}")
            if evidence['candidate'] != {'path':variant['actualOutputPath'], 'sha256':variant['sha256']}:
                raise ValueError(f"User approval does not bind the exact current variant: {variant['id']}")
    old_actions = {a["id"]: a for a in baseline_contract["actions"]}
    newly_human_approved_actions=[]
    scope_additions = {}
    current_action_ids = {a['id'] for a in contract['actions']}
    if len(current_action_ids) != len(contract['actions']):
        raise ValueError('Duplicate action contract IDs')
    if current_action_ids != set(old_actions):
        application = read('records/continuation-20261127/classic-expansion-contract-application.json')
        if sha(application['patch']) != application['patchSha256']:
            raise ValueError('Authorized scope patch changed')
        patch = read(application['patch'])
        authorization = read(patch['authority']['authorizationRecord'])
        if (patch['scopeGroupId'] != 'classic-literature-01'
                or authorization.get('userQuote') != '追加独立角色组，保留已通过的81位'
                or authorization.get('source') != 'actual_user_reply_in_current_chat'
                or authorization.get('artApprovalGranted') is not False):
            raise ValueError('New action scope lacks the exact real user roster authorization')
        appended = {op['value']['id']: op['value'] for document in patch['documents']
            if document['path'] == 'animations/action-contract.json'
            for op in document['operations'] if op['op'] == 'add' and op['path'] == '/actions/-'}
        scope_additions = {key: value for key, value in appended.items() if key not in old_actions}
        if len(appended) != 45 or current_action_ids != set(old_actions) | set(scope_additions):
            raise ValueError('Action contract differs from the exact authorized appended scope')
    for action in contract["actions"]:
        prior = old_actions.get(action["id"], scope_additions.get(action["id"]))
        completion_keys=('acceptanceStatus','actualFrames','actualDurationMs','actualAnchor')
        changed=any(action.get(key)!=prior.get(key) for key in completion_keys)
        if str(prior.get('acceptanceStatus','')).startswith('passed_'):
            if changed: raise ValueError(f"Historical accepted action completion changed: {action['id']}")
            continue
        if str(action.get('acceptanceStatus','')).startswith('passed_'):
            review=action.get('userReview',{})
            if review.get('status')!='confirmed' or review.get('reviewerType')!='human_user':
                raise ValueError('New action acceptance lacks actual human evidence')
            evidence=read(review['evidence'])
            if sha(review['evidence'])!=review['evidenceSha256'] or evidence.get('decision')!='approved' or evidence.get('source')!='user_message_in_current_chat' or evidence.get('actionId')!=action['id']:
                raise ValueError('New action approval evidence changed or belongs to another action')
            package=action['acceptedPackage'];manifest=read(package['animation'])
            if sha(package['animation'])!=package['sha256'] or sequence_digest(package['animation'],manifest)!=evidence['reviewedSequenceSha256']:
                raise ValueError('New action no longer matches the exact user-reviewed rendered sequence')
            if action['actualFrames']!=manifest['frameCount'] or action['actualDurationMs']!=manifest['totalDurationMs'] or action['actualAnchor']!=manifest['anchorTopLeft']:
                raise ValueError('New action completion fields differ from actual package')
            if sha(evidence['candidate']['path'])!=evidence['candidate']['sha256']:
                raise ValueError('User-reviewed action atlas changed')
            check_animation(dict(id=action['id'],animation=package['animation'],animationSha256=package['sha256'],previews=[dict(file=p) for p in package['previews']]))
            newly_human_approved_actions.append(action['id'])
        elif changed:
            raise ValueError(f"Unapproved action completion changed: {action['id']}")
    batch_path = within(args.batch_record) if args.batch_record else latest_batch_record(args.batch_date)
    batch = read(batch_path)
    if sha(batch["page"]) != batch["pageSha256"]:
        raise ValueError("Review page changed")
    checked, warnings, identities = [], [], {}
    rows = {row["id"]: row for row in inventory["items"]}
    entities = {entity["id"]: entity for entity in contract["entities"]}
    for entry in batch.get("masters", []):
        prior_digest = identities.setdefault(entry["entityId"], entry["sha256"])
        if prior_digest != entry["sha256"]:
            raise ValueError(f"Conflicting candidates for one entity require explicit resolution: {entry['entityId']}")
        qa = read(entry["qaRecord"])
        candidate = read(qa["processingRecord"])
        generation = read(candidate["generationRecord"])
        if sha(entry["file"]) != entry["sha256"] or sha(entry["source"]) != entry["sourceSha256"]:
            raise ValueError(f"Master bytes changed: {entry['entityId']}")
        if candidate["sha256"] != entry["sha256"] or generation["sha256"] != entry["sourceSha256"]:
            raise ValueError(f"Master sidecar mismatch: {entry['entityId']}")
        chain = candidate.get("derivedFrom", [])
        if chain and chain[0].get("generationRecordSha256") not in (None, sha(candidate["generationRecord"])):
            raise ValueError(f"Generation record changed: {entry['entityId']}")
        for reference in generation.get("references", []):
            if sha(reference["path"]) != reference["sha256"]:
                raise ValueError(f"Reference changed: {reference['path']}")
        if generation.get("promptSha256") and sha(generation["prompt"]) != generation["promptSha256"]:
            raise ValueError(f"Prompt changed: {entry['entityId']}")
        with Image.open(within(candidate["source"])) as source, Image.open(within(candidate["file"])) as formal:
            source.load(); formal.load()
            if source.format != "PNG" or formal.format != "PNG" or source.mode != "RGBA" or formal.mode != "RGBA":
                raise ValueError("Master source/output must be RGBA PNG")
            expected, offset, _, _ = prepare_image(source, candidate.get("alphaCleanup", {}).get("enabled", False))
            if expected.size != formal.size or list(formal.size) != candidate["canvas"] or expected.tobytes() != formal.tobytes() or offset != candidate["sourceOffset"]:
                raise ValueError(f"Master native pixel/padding mismatch: {entry['entityId']}")
            if source.getchannel("A").getextrema()[0] != 0 or formal.getchannel("A").getextrema()[0] != 0:
                raise ValueError("Master alpha has no transparent pixels")
        for preview in entry.get("previews", []):
            if sha(preview["file"]) != preview["sha256"]:
                raise ValueError("Preview changed")
            with Image.open(within(preview["file"])) as image:
                image.verify()
        row, entity = rows[qa["assetId"]], entities[entry["entityId"]]
        if row["artAcceptance"] == "accepted" or entity.get("approvedMaster"):
            raise ValueError("Pending queue contains an accepted master")
        if (entity.get("candidateMaster") or {}).get("sha256") != entry["sha256"]:
            raise ValueError(f"Candidate must be registered before batch check: {entry['entityId']}")
        checked.append(dict(entityId=entry["entityId"], nativeCanvas=entry["sourceNativeSize"],
            outputCanvas=entry["outputCanvas"], rgbaPixelsPreserved=True, sourceScale=1, sha256=entry["sha256"], userReviewStatus="pending"))
        warnings.extend(dict(entityId=entry["entityId"], warning=message) for message in candidate.get("warnings", []))
    for entry in batch.get("uiStates", []):
        variant = next(v for v in rows[entry["id"].split("::")[0]]["variants"] if v["id"] == entry["id"])
        if sha(entry["file"]) != entry["sha256"] or variant["artAcceptance"] == "accepted":
            raise ValueError("Pending UI hash/status mismatch")
        with Image.open(within(entry["file"])) as image:
            image.load()
            if variant.get('mode') and variant['mode']!=image.mode:
                raise ValueError('UI inventory mode differs from actual full-screen pixels')
            if variant.get('actualCanvas') and variant['actualCanvas']!=list(image.size):
                raise ValueError('UI inventory canvas differs from actual full-screen pixels')
        processing_name=entry.get('processingRecord')
        if processing_name:
            process=read(processing_name)
            if process['sha256']!=entry['sha256'] or process['file']!=entry['file']:
                raise ValueError('UI composition processing record changed')
            for reference in [*process.get('derivedFrom',[]),*process.get('references',[])]:
                if sha(reference['path'])!=reference['sha256']: raise ValueError('UI composition input changed')
            if process.get('layoutSha256') and sha(process['layout'])!=process['layoutSha256']:
                raise ValueError('UI composition layout changed')
    media_checks = {key: [check_animation(entry) for entry in batch.get(key, [])] for key in ("actions", "fx", "boards", "props")}
    for category in ('actions', 'fx', 'boards', 'props'):
        for entry in batch.get(category, []):
            for warning in entry.get('warnings', []):
                warnings.append(dict(category=category, id=entry.get('id'), warning=warning))
    output = fresh_path(f"qa/continuation-{args.batch_date}/batch-file-check.json")
    write(output, dict(checkedAt=stamp(), batchRecord=rel(batch_path), scope="Technical file/data consistency only; no GUI or user visual approval",
        candidateMastersChecked=checked, uiStateFilesChecked=len(batch.get("uiStates", [])), mediaChecks=media_checks,
        errors=[], warnings=warnings, historicalAcceptedVariantIdsPreserved=len(historical), newlyUserApprovedVariantIds=newly_user_approved,
        totalAcceptedVariants=len(accepted), actionContractCount=len(contract["actions"]),
        authorizedAppendedActionIds=sorted(scope_additions),
        actionCompletionPropertiesUnchanged=not newly_human_approved_actions, historicalAcceptedActionCompletionPreserved=True,
        newlyHumanApprovedActions=newly_human_approved_actions,
        computerUseUsed=False, userVisualReviewStatus="pending", allGameArtComplete=False))
    print(dict(report=rel(output), candidateMastersChecked=len(checked), uiStatesChecked=len(batch.get("uiStates", [])),
        mediaCounts={key: len(value) for key, value in media_checks.items()}, technicalErrors=0, warnings=len(warnings), userVisualReviewStatus="pending"))


if __name__ == "__main__":
    main()
