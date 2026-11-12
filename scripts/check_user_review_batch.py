"""Verify candidate files and historical acceptance without visual approval."""
import json
import subprocess
from PIL import Image
from stage_character_master import prepare_image
from continue_card_production import ROOT, read, write, sha, stamp

inventory = read(ROOT / 'records/art-inventory.json')
contract = read(ROOT / 'animations/action-contract.json')
def at_head(path):
    return json.loads(subprocess.run(['git', 'show', 'HEAD:' + path], cwd=ROOT, check=True,
                                    capture_output=True).stdout.decode('utf-8-sig'))
baseline_inventory = at_head('records/art-inventory.json')
baseline_contract = at_head('animations/action-contract.json')
old_accepted = {v['id'] for r in baseline_inventory['items'] for v in r['variants'] if v['artAcceptance'] == 'accepted'}
accepted = {v['id'] for r in inventory['items'] for v in r['variants'] if v['artAcceptance'] == 'accepted'}
assert accepted == old_accepted, 'This pending batch must not change historical acceptance'
old_actions = {a['id']: a for a in baseline_contract['actions']}
assert len(contract['actions']) == len(old_actions) == 411
for action in contract['actions']:
    prior = old_actions[action['id']]
    for key in ['acceptanceStatus', 'actualFrames', 'actualDurationMs', 'actualAnchor']:
        assert action.get(key) == prior.get(key), (action['id'], key)
batch = read(ROOT / 'records/continuation-20261111/user-review-batch.json')
assert sha(ROOT / batch['page']) == batch['pageSha256']
checked, warnings = [], []
for entry in batch['masters']:
    qa = read(ROOT / entry['qaRecord'])
    candidate = read(ROOT / qa['processingRecord'])
    generation = read(ROOT / candidate['generationRecord'])
    assert sha(ROOT / entry['file']) == entry['sha256'] == candidate['sha256']
    assert sha(ROOT / entry['source']) == entry['sourceSha256'] == generation['sha256']
    assert candidate['derivedFrom'][0]['generationRecordSha256'] == sha(ROOT / candidate['generationRecord'])
    for reference in generation['references']:
        assert sha(ROOT / reference['path']) == reference['sha256']
    assert sha(ROOT / generation['prompt']) == generation['promptSha256']
    with Image.open(ROOT / candidate['source']) as source, Image.open(ROOT / candidate['file']) as formal:
        source.load(); formal.load()
        assert source.format == formal.format == 'PNG' and source.mode == formal.mode == 'RGBA'
        assert min(source.size) >= 1024 and formal.size == (1344, 1344)
        expected, offset, _, _ = prepare_image(source, candidate['alphaCleanup']['enabled'])
        assert expected.tobytes() == formal.tobytes() and offset == candidate['sourceOffset']
        assert source.getchannel('A').getextrema() == formal.getchannel('A').getextrema() == (0, 255)
    for preview in entry['previews']:
        assert sha(ROOT / preview['file']) == preview['sha256']
        with Image.open(ROOT / preview['file']) as image:
            image.verify()
    row = next(r for r in inventory['items'] if r['id'] == qa['assetId'])
    entity = next(e for e in contract['entities'] if e['id'] == entry['entityId'])
    assert row['artAcceptance'] == 'in_review' and not entity.get('approvedMaster')
    assert entity['candidateMaster']['sha256'] == entry['sha256']
    checked.append({'entityId': entry['entityId'], 'nativeCanvas': entry['sourceNativeSize'],
                    'outputCanvas': entry['outputCanvas'], 'rgbaPixelsPreserved': True,
                    'sourceScale': 1, 'sha256': entry['sha256'], 'userReviewStatus': 'pending'})
    warnings.extend({'entityId': entry['entityId'], 'warning': message} for message in candidate['warnings'])
for entry in batch['uiStates']:
    assert sha(ROOT / entry['file']) == entry['sha256']
    row = next(r for r in inventory['items'] if r['id'] == entry['id'].split('::')[0])
    variant = next(v for v in row['variants'] if v['id'] == entry['id'])
    assert variant['artAcceptance'] == 'in_review' and variant['nativeReplacementVisualReviewPending']
    with Image.open(ROOT / entry['file']) as image:
        assert image.size == (1920, 1080) and image.mode == 'RGB'
        image.verify()
write(ROOT / 'qa/continuation-20261111/batch-file-check.json', {
    'checkedAt': stamp(), 'scope': 'Technical file/data consistency only; no GUI or user visual approval',
    'candidateMastersChecked': checked, 'uiStateFilesChecked': len(batch['uiStates']), 'errors': [], 'warnings': warnings,
    'historicalAcceptedVariantIdsPreserved': len(accepted), 'actionContractCount': 411,
    'actionCompletionPropertiesUnchanged': True, 'computerUseUsed': False,
    'userVisualReviewStatus': 'pending', 'allGameArtComplete': False})
print({'candidateMastersChecked': len(checked), 'uiStatesChecked': len(batch['uiStates']),
       'historicalAcceptedVariantsPreserved': len(accepted), 'technicalErrors': 0,
       'warnings': len(warnings), 'userVisualReviewStatus': 'pending'})
