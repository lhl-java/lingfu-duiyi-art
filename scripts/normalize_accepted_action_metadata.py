"""Repair stale aliases in already human-approved action metadata, never pixels."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from accept_continuation_master import apply_changes, json_bytes
from action_review_metadata import pending_aliases, synchronize_review_aliases
from motion_review_utils import media_path, sequence_digest
from review_batch_utils import ROOT, read, rel, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--snapshot', required=True, help='New project-local records directory for before bytes and audit.')
    args = parser.parse_args()
    snapshot = (ROOT / args.snapshot).resolve()
    assert snapshot.is_relative_to(ROOT / 'records') and not snapshot.exists()
    contract_name = 'animations/action-contract.json'
    contract = read(contract_name)
    accepted = [action for action in contract['actions']
                if action.get('acceptanceStatus', '').startswith('passed_')]
    originals, changes, generation_hashes, media, actions, legacy = {}, {}, {}, {}, [], []

    def queue(name, value):
        path = (ROOT / name).resolve()
        assert path.is_relative_to(ROOT) and path.suffix == '.json'
        original = path.read_bytes()
        payload = json_bytes(value, original)
        if payload != original:
            if path in changes:
                assert changes[path] == payload, 'Conflicting changes to a shared record.'
            originals[path], changes[path] = original, payload
        return hashlib.sha256(payload).hexdigest()

    def pin_image(name, expected=None):
        path = media_path(name[0], name[1]) if isinstance(name, tuple) else ROOT / name
        assert path.suffix.lower() in {'.png', '.gif', '.jpg', '.jpeg', '.webp'}
        value = sha(path)
        if expected:
            assert value == expected, rel(path)
        media[rel(path)] = value

    def verified_review(review):
        assert review['status'] == 'confirmed' and review['reviewerType'] == 'human_user'
        assert review['source'] == 'user_message_in_current_chat' and review['scope']
        assert sha(review['evidence']) == review['evidenceSha256']
        evidence = read(review['evidence'])
        assert evidence['decision'] == 'approved' and evidence['reviewerType'] == 'human_user'
        assert evidence['explicitUserConfirmation'] is True
        assert evidence['source'] == 'user_message_in_current_chat'
        return review

    for action in accepted:
        name = (action.get('acceptedPackage') or {}).get('animation') or action['outputDirectory'] + '/animation.json'
        manifest = read(name)
        review = manifest.get('userReview') or action.get('userReview')
        sidecars = [rel(path) for path in (ROOT / name).parent.rglob('*.processing.json')]
        source_records = sorted({frame['source']['generationRecord'] for frame in manifest['frames']
                                if frame.get('source', {}).get('generationRecord')})
        if not review:
            assert not pending_aliases(manifest)
            assert all(not pending_aliases(read(path)) for path in source_records + sidecars)
            legacy.append(action['id'])
            continue
        verified_review(review)
        digest = sequence_digest(name, manifest)
        assert digest == review['reviewedSequenceSha256']
        pin_image(review['candidate']['path'], review['candidate']['sha256'])
        for frame in manifest['frames']:
            pin_image((name, frame['file']), frame['sha256'])
            pin_image(frame['source']['path'], frame['source']['sha256'])
        for path in (ROOT / name).parent.rglob('*'):
            if path.suffix.lower() in {'.png', '.gif'}:
                pin_image(rel(path))
        for source_name in source_records:
            generation = read(source_name)
            own_review = generation.get('userReview') or review
            verified_review(own_review)
            assert sha(generation['file']) == generation['sha256']
            updated = synchronize_review_aliases(deepcopy(generation), own_review)
            generation_hashes[source_name] = queue(source_name, updated)
        actions.append(dict(action=action, name=name, manifest=manifest, review=review,
                            digest=digest, sidecars=sidecars))

    def rebind_generation_hashes(value):
        if isinstance(value, dict):
            name = value.get('generationRecord')
            if name in generation_hashes and 'generationRecordSha256' in value:
                value['generationRecordSha256'] = generation_hashes[name]
            for child in value.values():
                rebind_generation_hashes(child)
        elif isinstance(value, list):
            for child in value:
                rebind_generation_hashes(child)

    rebound = []
    for item in actions:
        action, name, review = item['action'], item['name'], item['review']
        for path in item['sidecars']:
            value = read(path)
            updated = synchronize_review_aliases(deepcopy(value), value.get('userReview') or review)
            rebind_generation_hashes(updated)
            queue(path, updated)
        manifest = synchronize_review_aliases(deepcopy(item['manifest']), review)
        rebind_generation_hashes(manifest)
        assert sequence_digest(name, manifest) == item['digest']
        before_sha, after_sha = sha(name), queue(name, manifest)
        assert action['acceptedPackage']['sha256'] == before_sha
        if after_sha != before_sha:
            action['acceptedPackage']['sha256'] = after_sha
            qa_name = action['acceptanceRecord']
            qa = synchronize_review_aliases(deepcopy(read(qa_name)), review)
            assert qa['animation'] == name and qa['animationSha256'] == before_sha
            qa['animationSha256'] = after_sha
            queue(qa_name, qa)
            rebound.append(dict(actionId=action['id'], animation=name,
                manifestSha256Before=before_sha, manifestSha256After=after_sha,
                reviewedSequenceSha256Unchanged=item['digest'], humanReviewEvidence=review['evidence']))
    queue(contract_name, contract)
    assert len([action for action in contract['actions']
                if action.get('acceptanceStatus', '').startswith('passed_')]) == len(accepted)
    for name, value in media.items():
        assert sha(name) == value, 'A rendered file changed during metadata checks: ' + name
    summary = dict(existingHumanAcceptedActions=len(accepted), canonicalActionsChecked=len(actions),
        legacyActionsPreservedWithoutChanges=legacy, changedJSONRecords=len(changes),
        reboundActionManifests=len(rebound), renderedFilesPinned=len(media), newApprovals=0,
        pixelsOrTimingChanged=False, forcePushUsed=False, gitIndexOrRefsModified=False,
        dryRun=not args.apply)
    if not args.apply:
        print(json.dumps(summary, ensure_ascii=False))
        return
    assert changes
    snapshot.mkdir(parents=True)
    (snapshot / 'before').mkdir()
    archived = []
    for path, original in originals.items():
        name = rel(path)
        archive = snapshot / 'before' / (hashlib.sha256(name.encode()).hexdigest() + '.json')
        archive.write_bytes(original)
        archived.append(dict(path=name, before=rel(archive), sha256Before=hashlib.sha256(original).hexdigest(),
            sha256After=hashlib.sha256(changes[path]).hexdigest()))
    apply_changes(changes, originals)
    for name, value in media.items():
        assert sha(name) == value, 'Rendered bytes changed: ' + name
    for item in actions:
        manifest = read(item['name'])
        assert sequence_digest(item['name'], manifest) == item['digest']
        assert not pending_aliases(manifest)
        for frame in manifest['frames']:
            generation_name = frame['source']['generationRecord']
            assert sha(generation_name) == frame['source']['generationRecordSha256']
            assert not pending_aliases(read(generation_name))
        assert all(not pending_aliases(read(path)) for path in item['sidecars'])
    report = dict(observedAtUTC=datetime.now(timezone.utc).isoformat(),
        scope='Technical repair of stale current review aliases using existing verified human approvals; no new review decision,artwork,frame,event,timing orUnity validation.',
        summary={**summary, 'dryRun':False}, aliasesArchive=archived, reboundActions=rebound,
        unchangedRenderedFiles=[dict(path=name,sha256=value) for name,value in sorted(media.items())],
        historicalTechnicalSnapshotsPreserved=True, unityValidation='not_started', wholeGameArtComplete=False)
    (snapshot / 'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({**summary, 'dryRun':False, 'audit':rel(snapshot / 'report.json')},ensure_ascii=False))


if __name__ == '__main__':
    main()
