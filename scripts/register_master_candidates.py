"""Register staged files as candidates only; never grant visual acceptance."""
from copy import deepcopy
from continue_card_production import ROOT, read, write, rel, sha, stamp

inventory_path, contract_path = ROOT / 'records/art-inventory.json', ROOT / 'animations/action-contract.json'
inventory, contract = read(inventory_path), read(contract_path)
registered = []
for qa_path in sorted((ROOT / 'qa/continuation-20261111').glob('collectible-*-master.json')):
    qa = read(qa_path)
    entity_id = qa['entityId']
    row = next(r for r in inventory['items'] if r['id'] == qa['assetId'])
    assert row['category'] == 'character-master' and row['entityId'] == entity_id
    if row['artAcceptance'] == 'accepted':
        continue
    candidate = read(ROOT / qa['processingRecord'])
    generation_path = ROOT / candidate['generationRecord']
    generation = read(generation_path)
    assert sha(ROOT / candidate['file']) == candidate['sha256']
    assert sha(ROOT / candidate['source']) == generation['sha256']
    assert candidate['sourceScale'] == 1 and not candidate['upscaled']
    assert generation['actualModel'] is None and generation['actualQuality'] is None
    for reference in generation['references']:
        assert sha(ROOT / reference['path']) == reference['sha256']
    qa_evidence = [rel(qa_path), *candidate['previews']]
    row.update(production='processed', artAcceptance='in_review', acceptanceScope='candidate_only',
        sourceDesignPath=candidate['source'], actualNativeCanvas=candidate['sourceNativeSize'],
        actualOutputCanvas=candidate['canvas'], previewPath=candidate['previews'][0],
        sha256=candidate['sha256'], generationRecord=candidate['generationRecord'], processingRecord=qa['processingRecord'],
        qaEvidence=qa_evidence, warnings=candidate['warnings'], userVisualReviewPending=True,
        gaps=['已生成完整透明母图候选，待用户视觉审核确认', '动作仍需独立关键帧、锚点及实际速度审核',
              *candidate['warnings'], '待Unity接入验证'])
    row['specification'].update(actualNativeCanvas=candidate['sourceNativeSize'], actualOutputCanvas=candidate['canvas'],
        basisNote='原生像素保持1:1，透明补边的静态母图候选；用户尚未确认，不能计通过。')
    row['variants'][0].update(production='processed', artAcceptance='in_review', acceptanceScope='candidate_only',
        actualOutputPath=candidate['file'], actualCanvas=candidate['canvas'], mode='RGBA', formalFileExists=True,
        sha256=candidate['sha256'], generationRecord=candidate['generationRecord'], processingRecord=qa['processingRecord'],
        qaEvidence=qa_evidence, userVisualReviewPending=True, warnings=candidate['warnings'])
    entity = next(e for e in contract['entities'] if e['id'] == entity_id)
    assert not entity.get('approvedMaster')
    if 'identity' in entity and 'internalIdentityObservations' not in entity:
        entity['internalIdentityObservations'] = entity['identity']
    entity['identity'] = '以关联卡图为身份参考的独立完整透明母图候选已生成；用户视觉审核尚未确认。'
    entity.update(masterStatus='candidate_pending_user_review', candidateMaster={
        'file': candidate['file'], 'sha256': candidate['sha256'], 'canvas': candidate['canvas'],
        'sourceNativeSize': candidate['sourceNativeSize'], 'sourceOffset': candidate['sourceOffset'], 'sourceScale': 1,
        'generationRecord': candidate['generationRecord'], 'generationRecordSha256': sha(generation_path),
        'qaRecord': rel(qa_path), 'acceptanceScope': 'candidate_only', 'userVisualReviewPending': True,
        'pivotNormalized': [0.5, 0.5], 'actionRoot': None, 'actionRootMeasured': False})
    for action in contract['actions']:
        if action['entityId'] == entity_id:
            assert not action.get('approvedMaster') and 'approved_character_master_missing' in action['blockers']
    registered.append(entity_id)
inventory['updatedAt'] = contract['updatedAt'] = stamp()
write(inventory_path, inventory)
write(contract_path, contract)
print({'registeredCandidates': registered, 'newAcceptedMasters': 0, 'newAcceptedActions': 0})
