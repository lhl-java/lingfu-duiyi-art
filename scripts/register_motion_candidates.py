"""Link actual candidate motion packages without changing acceptance counts."""
import argparse
from copy import deepcopy
from pathlib import Path
from review_batch_utils import ROOT, read, write, sha, stamp, discover_pending, batch_date

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--batch-date', type=batch_date, required=True)
args = parser.parse_args()
inventory, contract = read('records/art-inventory.json'), read('animations/action-contract.json')
rows = {row['id']: row for row in inventory['items']}
actions = {action['id']: action for action in contract['actions']}
queue = discover_pending()
linked_actions, linked_fx, linked_props = [], [], []
for entry in queue['actions']:
    if not entry.get('animation') or entry.get('batchDate') != args.batch_date:
        continue
    manifest = read(entry['animation'])
    action_id = manifest.get('contractActionId') or entry.get('id')
    assert action_id in actions, 'Candidate must identify an existing contract action'
    action = actions[action_id]
    assert not action.get('acceptanceStatus', '').startswith('passed_')
    assert action['entityId'] == manifest['entityId'] and action['actionId'] == manifest['actionId']
    action['candidatePackage'] = dict(animation=entry['animation'], sha256=sha(entry['animation']),
        qaRecord=entry['qaRecord'], frameCount=manifest['frameCount'], durationsMs=manifest['durationsMs'],
        totalDurationMs=manifest['totalDurationMs'], loop=manifest['loop'], canvas=manifest['exportCanvasSize'],
        userReviewStatus='pending', completedActionCount=0, batchDate=args.batch_date)
    action['candidateProduction'] = 'packaged_pending_user_review'
    linked_actions.append(action_id)
for entry in queue['fx']:
    if not entry.get('animation') or entry.get('batchDate') != args.batch_date:
        continue
    manifest = read(entry['animation'])
    row = rows[manifest['assetId']]
    assert row['category'] == 'fx-sequence' and row['artAcceptance'] != 'accepted'
    assert sha(manifest['atlas']) == manifest['atlasSha256']
    if manifest['atlas'] != row['formalOutputPath']:
        qa = read(entry['qaRecord'])
        assert (qa.get('animation') or qa.get('animationManifest')) == entry['animation']
        assert manifest['assetId'] == entry['id'] == row['id']
        assert manifest.get('userReviewConfirmed') is not True
    source = manifest['source']
    assert sha(source['path']) == source['sha256']
    side = manifest['atlas'] + '.processing.json'
    assert (ROOT / side).is_file()
    evidence = [entry['qaRecord'], entry['animation'], *[p['file'] for p in entry.get('previews', [])]]
    row.update(production='processed', artAcceptance='in_review', acceptanceScope='candidate_only',
        sourceDesignPath=source['path'], generationRecord=source['generationRecord'], processingRecord=side,
        actualOutputPath=manifest['atlas'],
        sha256=manifest['atlasSha256'], actualNativeCanvas=manifest['sourceNativeCanvas'],
        actualOutputCanvas=manifest['atlasCanvas'], previewPath=manifest.get('contactSheet'),
        qaEvidence=evidence, candidateBatchDate=args.batch_date, userVisualReviewPending=True,
        warnings=entry.get('warnings', []), gaps=['RGBA序列与图集候选已生成，待用户逐帧/明暗/实际速度审核',
                    *entry.get('warnings', []), '待Unity混合与触发时序验证'])
    row['specification'].update(actualNativeCanvas=manifest['sourceNativeCanvas'], actualOutputCanvas=manifest['atlasCanvas'])
    row['animation']['candidatePackage'] = dict(manifestPath=entry['animation'], sha256=sha(entry['animation']),
        frameCount=manifest['frameCount'], durationsMs=manifest['durationsMs'], loop=manifest['loop'],
        userReviewStatus='pending', originalLoopContract=row['animation']['loop'])
    variant, = row['variants']
    variant.update(production='processed', artAcceptance='in_review', acceptanceScope='candidate_only',
        actualOutputPath=manifest['atlas'], actualCanvas=manifest['atlasCanvas'], mode='RGBA',
        sha256=manifest['atlasSha256'], formalFileExists=True, generationRecord=source['generationRecord'],
        processingRecord=side, qaEvidence=evidence, userVisualReviewPending=True, candidateBatchDate=args.batch_date)
    linked_fx.append(row['id'])
for entry in queue.get('props', []):
    if entry.get('batchDate') != args.batch_date:
        continue
    rid, state = entry['id'].split('::')
    row = rows[rid]
    assert row['artAcceptance'] != 'accepted'
    variant = next(v for v in row['variants'] if v['state'] == state)
    assert variant['artAcceptance'] != 'accepted' and sha(entry['file']) == entry['sha256']
    process_name = entry['file'] + '.processing.json'
    process = read(process_name)
    variant.update(production='processed', artAcceptance='in_review', actualOutputPath=entry['file'],
        actualCanvas=process['canvas'], sha256=entry['sha256'], mode='RGBA', formalFileExists=True,
        generationRecord=process['generationRecord'], processingRecord=process_name,
        qaEvidence=[entry['qaRecord'], *[p['file'] for p in entry['previews']]], userVisualReviewPending=True,
        candidateBatchDate=args.batch_date)
    if state == row['variants'][0]['state']:
        row.update(sourceDesignPath=process['source'], generationRecord=process['generationRecord'],
            processingRecord=process_name, actualNativeCanvas=process['sourceNativeSize'], actualOutputCanvas=process['canvas'])
    row.update(production='processed', artAcceptance='in_review', acceptanceScope='candidate_only',
        qaEvidence=[entry['qaRecord']], userVisualReviewPending=True, warnings=entry.get('warnings', []),
        gaps=['静态用途状态候选待用户审核',
            *(['开包动作与特效另列；不由静态壳体替代'] if rid.startswith('pack-') else []), '待Unity接入验证'])
    linked_props.append(entry['id'])
if linked_actions or linked_fx or linked_props:
    inventory['updatedAt'] = contract['updatedAt'] = stamp()
    write('records/art-inventory.json', inventory)
    write('animations/action-contract.json', contract)
print(dict(candidateActionsLinked=linked_actions, candidateFXLinked=linked_fx, candidatePropsLinked=linked_props, newAcceptances=0))
