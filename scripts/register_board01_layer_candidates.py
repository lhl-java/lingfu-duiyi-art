"""Link three real board-layer WIPs; native/clearance failures stay unresolved."""
from copy import deepcopy
from PIL import Image
from review_batch_utils import ROOT, read, sha, stamp
from accept_continuation_master import json_bytes, apply_changes

name = 'records/art-inventory.json'
inventory = read(name)
rows = {row['id']: row for row in inventory['items']}
review = read('records/continuation-20261127/review-board01-layers-items.json')
expected = {'board-01-table', 'board-01-foreground', 'board-01-props'}
assert {entry['id'].split('::')[0] for entry in review['boards']} == expected
linked = []
foreground_clearance_resolved = False
for entry in review['boards']:
    rid, state = entry['id'].split('::')
    row = rows[rid]
    assert row['category'] == 'board-layer' and row['artAcceptance'] != 'accepted'
    variant = next(v for v in row['variants'] if v['state'] == state)
    assert variant['artAcceptance'] != 'accepted' and sha(entry['file']) == entry['sha256']
    process = read(entry['processingRecord'])
    generation = read(process['generationRecord'])
    assert process['file'] == entry['file'] and process['sha256'] == entry['sha256']
    assert process['sourceSha256'] == generation['sha256'] == sha(process['source'])
    assert process['scale'] == [1, 1] and process['nativeResolutionRequirementMet'] is False
    with Image.open(ROOT / entry['file']) as im:
        assert im.mode == 'RGBA' and list(im.size) == process['canvas'] == [1920, 1080]
    common = dict(production='processed', artAcceptance='in_review',
        acceptanceScope='incomplete_static_board_layer_candidate_only',
        userVisualReviewPending=True, candidateBatchDate='20261127',
        actualNativeCanvas=process['sourceNativeSize'], actualOutputCanvas=process['canvas'],
        generationRecord=process['generationRecord'], processingRecord=entry['processingRecord'],
        qaEvidence=[entry['qaRecord']], warnings=deepcopy(entry.get('warnings', [])),
        nativeResolutionRequirementMet=False)
    variant.update(deepcopy(common), actualOutputPath=entry['file'], actualCanvas=process['canvas'],
        sha256=entry['sha256'], mode='RGBA', formalFileExists=True, sourceScale=1)
    row.update(common, sourceDesignPath=process['source'],
        gaps=['原生分层尺寸仍不足1920×1080；透明补边不是原生补足',
            '前景净空、明暗色边、摆件比例和叠层仍需检查；具体FAIL保留在QA',
            '完整棋盘、背景原生尺寸和Unity接入尚未验收'])
    if rid == 'board-01-foreground':
        qa = read(entry['qaRecord'])
        foreground_clearance_resolved = qa.get('currentIntrusionPixelsAbove0') == 0
        row['fixedDesignClearanceVerified'] = foreground_clearance_resolved
    linked.append(entry['id'])
inventory['updatedAt'] = stamp()
path = ROOT / name
originals = {path: path.read_bytes()}
apply_changes({path: json_bytes(inventory, originals[path])}, originals)
print(dict(boardLayerCandidatesLinked=linked, newAcceptances=0, completeBoardsAccepted=0,
    nativeResolutionFailuresResolved=False, foregroundClearanceFailureResolved=foreground_clearance_resolved))
