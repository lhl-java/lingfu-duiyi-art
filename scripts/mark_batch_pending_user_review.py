"""Apply the user's new requirement: this batch needs their visual review."""
from copy import deepcopy
from pathlib import Path
import hashlib
import json
import subprocess
from continue_card_production import ROOT, read, write, sha, stamp

now = stamp()
instruction = '用户要求不要Computer Use或其他GUI自动化；尺寸、Alpha及来源检查继续，视觉审核交用户确认。新候选不能计作用户通过，既有历史通过项保留。'
inv_path = ROOT / 'records/art-inventory.json'
contract_path = ROOT / 'animations/action-contract.json'
inventory, contract = read(inv_path), read(contract_path)
baseline = json.loads(subprocess.run(['git', 'show', 'HEAD:animations/action-contract.json'], cwd=ROOT,
                                    check=True, capture_output=True).stdout.decode('utf-8-sig'))
base_actions = {a['id']: a for a in baseline['actions']}
for number in range(2, 7):
    entity_id = f'collectible-f01-minion-{number:02d}'
    row = next(r for r in inventory['items'] if r['id'] == 'master-' + entity_id)
    generation_path = ROOT / row['generationRecord']
    generation = read(generation_path)
    if generation.get('visualReview'):
        generation['internalVisualReview'] = generation.pop('visualReview')
    generation.update(acceptance='candidate_pending_user_review', acceptanceScope='candidate_only',
                      userVisualReview={'status': 'pending', 'instruction': instruction, 'recordedAt': now})
    write(generation_path, generation)
    processing_path = ROOT / row['processingRecord']
    processing = read(processing_path)
    if processing.get('visualReview'):
        processing['internalVisualReview'] = processing.pop('visualReview')
    processing.update(artAcceptance='in_review', acceptanceScope='candidate_only',
                      userVisualReview={'status': 'pending', 'instruction': instruction, 'recordedAt': now})
    processing['derivedFrom'][0]['generationRecordSha256'] = sha(generation_path)
    write(processing_path, processing)
    qa_path = ROOT / processing['qaRecord']
    qa = read(qa_path)
    if qa.get('visualReview'):
        qa['internalVisualReview'] = qa.pop('visualReview')
    qa.update(artAcceptance='in_review', acceptanceScope='candidate_only', candidate=processing,
              userVisualReview={'status': 'pending', 'instruction': instruction, 'recordedAt': now},
              totalsRefreshed=False)
    write(qa_path, qa)
    if row.get('visualReview'):
        row['internalVisualReview'] = row.pop('visualReview')
    row.update(artAcceptance='in_review', acceptanceScope='candidate_only',
               userVisualReview={'status': 'pending', 'instruction': instruction, 'recordedAt': now})
    row['gaps'] = list(dict.fromkeys(['本批新母图待用户视觉审核确认', *row['gaps']]))
    row['variants'][0].update(artAcceptance='in_review', acceptanceScope='candidate_only', userVisualReviewPending=True)
    entity = next(e for e in contract['entities'] if e['id'] == entity_id)
    candidate = entity.pop('approvedMaster')
    candidate.update(acceptanceScope='candidate_only', generationRecordSha256=sha(generation_path))
    entity.update(candidateMaster=candidate, masterStatus='candidate_pending_user_review')
    for action in contract['actions']:
        if action['entityId'] == entity_id:
            prior = base_actions[action['id']]
            if 'approvedMaster' in prior:
                action['approvedMaster'] = deepcopy(prior['approvedMaster'])
            else:
                action.pop('approvedMaster', None)
            action['blockers'] = deepcopy(prior['blockers'])

review_path = ROOT / 'records/ui-native-replacements-accepted.json'
reviews = read(review_path)
prod_path = ROOT / 'records/ui-play-entry-state-production.json'
production = read(prod_path)
ui = next(r for r in inventory['items'] if r['id'] == 'ui-028')
for v in ui['variants']:
    v.update(artAcceptance='in_review', nativeReplacementVisualReviewPending=True, userVisualReviewPending=True)
    reviews['reviews'].pop(v['id'], None)
    output = next(o for o in production['outputs'] if o['id'] == v['id'])
    output.update(acceptance='in_review', artAcceptance='in_review', nativeReplacementVisualReviewPending=True,
                  userVisualReviewPending=True)
    p = ROOT / v['processingRecord']
    data = read(p)
    if data.get('visualReview'):
        data['internalVisualReview'] = data.pop('visualReview')
    data.update(artAcceptance='pending_user_static_UI_review', nativeReplacementVisualReviewPending=True,
                userVisualReview={'status': 'pending', 'instruction': instruction, 'recordedAt': now})
    write(p, data)
    write(Path(str(ROOT / data['sourceComposition']) + '.processing.json'), data)
ui.update(artAcceptance='in_review', gaps=['已修正真实依赖，四状态待用户视觉审核确认', '待Unity实际布局、输入、文字和业务接入验证'])

for relative, key in [('qa/ui/state-layout-acceptance.json', 'states'), ('delivery/ui/screen-manifest.json', 'screens')]:
    p = ROOT / relative
    data = read(p)
    old = json.loads(subprocess.run(['git', 'show', 'HEAD:' + relative], cwd=ROOT, check=True,
                                    capture_output=True).stdout.decode('utf-8-sig'))
    old_by_id = {s['id']: s for s in old[key]}
    for state in data[key]:
        if state['id'].startswith('ui-028::'):
            state.update(artAcceptance='in_review', nativeReplacementVisualReviewPending=True, userVisualReviewPending=True)
        elif 'qaEvidence' not in old_by_id[state['id']]:
            state.pop('qaEvidence', None)
    if 'finalArtReadyStates' in data:
        data['finalArtReadyStates'] = 181
        data['finalArtReadyScreens'] = 35
    write(p, data)
inventory['updatedAt'], contract['updatedAt'] = now, now
for path, data in [(inv_path, inventory), (contract_path, contract), (review_path, reviews), (prod_path, production)]:
    write(path, data)
write(ROOT / 'records/continuation-20261111/user-review-policy.json', {
    'recordedAt': now, 'instruction': instruction, 'computerUseUsed': False,
    'newMastersPendingUserReview': [f'collectible-f01-minion-{n:02d}' for n in range(2, 7)],
    'newUIReviewStates': [v['id'] for v in ui['variants']], 'historicalAcceptedMasters': 13,
    'historicalAcceptedUIStates': 181, 'allGameArtComplete': False,
    'note': 'Internal model inspection is retained as opinion and never presented as user acceptance.'})
print({'newMastersPending': 5, 'uiStatesPending': 4, 'historicalAcceptancesPreserved': True})
