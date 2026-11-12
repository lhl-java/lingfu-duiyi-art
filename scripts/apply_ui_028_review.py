"""Apply only the four actually reviewed existing lesson-detail states."""
from pathlib import Path
import argparse
from datetime import datetime
from continue_card_production import ROOT, read, write, sha, stamp

REPORT = 'qa/continuation-20261111/ui-028-review.json'
report = read(ROOT / REPORT)
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--human-review', required=True, help='Project-local record of an actual explicit user approval in this chat')
args = parser.parse_args()
human_path = (ROOT / args.human_review).resolve()
assert human_path.is_relative_to(ROOT.resolve()), 'Human review must stay inside this project'
human = read(human_path)
assert human.get('approved') is True and human.get('source') == 'user_message_in_current_chat'
assert human.get('userQuote', '').strip(), 'Record the actual explicit user reply; do not infer approval'
assert datetime.fromisoformat(human['observedAt']).tzinfo is not None
assert human.get('timeEvidence') == 'recorded_observation_time_not_message_service_time'
assert human.get('screenHashes') == {s['id']: s['screenSha256'] for s in report['states']}
for state in report['states']:
    state['artAcceptance'] = 'accepted'
    state['nativeReplacementVisualReviewPending'] = False
    state['userVisualReviewPending'] = False
    state['humanReviewRecord'] = human_path.relative_to(ROOT).as_posix()
    state['humanReviewRecordSha256'] = sha(human_path)
inventory = read(ROOT / 'records/art-inventory.json')
row = next(item for item in inventory['items'] if item['id'] == 'ui-028')
reviews_path = ROOT / 'records/ui-native-replacements-accepted.json'
reviews = read(reviews_path)
production_path = ROOT / 'records/ui-play-entry-state-production.json'
production = read(production_path)
qa_path = ROOT / 'qa/ui/state-layout-acceptance.json'
qa = read(qa_path)
manifest_path = ROOT / 'delivery/ui/screen-manifest.json'
manifest = read(manifest_path)

# Validate the entire small delta before changing any shared record.
for state in report['states']:
    assert state['id'].startswith('ui-028::') and state['artAcceptance'] == 'accepted'
    assert sha(ROOT / state['file']) == state['screenSha256']
    assert sha(ROOT / state['layout']) == state['layoutSha256']
    for key, file in state['dependencyFiles'].items():
        assert sha(ROOT / file) == state['dependencyHashes'][key]
        assert next(item for item in inventory['items'] if item['id'] == key)['artAcceptance'] == 'accepted'

for state in report['states']:
    changes = {key: state[key] for key in ['artAcceptance', 'layoutAcceptance', 'nativeArtDependencies',
               'uncompletedNativeArtDependencies', 'unadoptedNativeArtDependencies', 'nativeReplacementVisualReviewPending']}
    variant = next(v for v in row['variants'] if v['id'] == state['id'])
    variant.update(changes)
    variant['qaEvidence'] = list(dict.fromkeys(variant.get('qaEvidence', []) + [REPORT]))
    for record, list_key in [(qa, 'states'), (manifest, 'screens')]:
        target = next(v for v in record[list_key] if v['id'] == state['id'])
        target.update(changes)
        target['qaEvidence'] = list(dict.fromkeys(target.get('qaEvidence', []) + [REPORT]))
    output = next(v for v in production['outputs'] if v['id'] == state['id'])
    output.update(changes)
    output['acceptance'] = 'accepted'
    reviews['reviews'][state['id']] = {key: state[key] for key in ['screenSha256', 'dependencyHashes', 'reviewedAt', 'reviewNote']}
    reviews['reviews'][state['id']]['qaRecord'] = REPORT
    processing_path = ROOT / state['processingRecord']
    processing = read(processing_path)
    processing.update(changes)
    processing.update({'artAcceptance': 'passed_static_UI_art_review_pending_unity', 'qaRecord': REPORT,
                       'visualReview': reviews['reviews'][state['id']], 'doesNotCompleteAnimationFXOrScenes': True})
    write(processing_path, processing)
    write(Path(str(ROOT / processing['sourceComposition']) + '.processing.json'), processing)

row['artAcceptance'] = 'accepted' if all(v['artAcceptance'] == 'accepted' for v in row['variants']) else 'in_review'
row['uncompletedNativeArtDependencies'] = []
row['gaps'] = ['待Unity实际布局、输入、文字和业务接入验证']
row['qaEvidence'] = list(dict.fromkeys(row.get('qaEvidence', []) + [REPORT]))
ui_rows = [item for item in inventory['items'] if item['category'] == 'ui-screen']
qa.update({'checkedAt': stamp(), 'finalArtReadyStates': sum(v['artAcceptance'] == 'accepted' for item in ui_rows for v in item['variants']),
           'finalArtReadyScreens': sum(item['artAcceptance'] == 'accepted' for item in ui_rows)})
qa['additionalVisualReviews'] = list(dict.fromkeys(qa.get('additionalVisualReviews', []) + [REPORT]))
inventory['updatedAt'] = stamp()
for path, record in [(ROOT / 'records/art-inventory.json', inventory), (reviews_path, reviews),
                     (production_path, production), (qa_path, qa), (manifest_path, manifest)]:
    write(path, record)
report['sharedInventoryUpdated'] = True
report['appliedAt'] = stamp()
write(ROOT / REPORT, report)
print({'appliedUIStates': len(report['states']), 'uiAcceptedStates': qa['finalArtReadyStates'], 'newOriginalImages': 0})
