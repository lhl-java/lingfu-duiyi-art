"""Reconcile exact approved sidecar hashes after text-ending normalization."""
from copy import deepcopy
from review_batch_utils import ROOT, read, write, sha, stamp

contract = read('animations/action-contract.json')
evidence = read('records/user-reviews/20261128/approved-ten-masters.json')
for entry in evidence['entries']:
    entity = next(e for e in contract['entities'] if e['id'] == entry['entityId'])
    approved = entity['approvedMaster']
    assert approved['file'] == entry['candidate']['path'] and sha(approved['file']) == entry['candidate']['sha256']
    generation_hash = sha(approved['generationRecord'])
    processing_name = approved['file']+'.processing.json'
    processing = read(processing_name)
    assert processing['artAcceptance'] == 'accepted' and processing['userReview']['status'] == 'confirmed'
    processing['derivedFrom'][0]['generationRecordSha256'] = generation_hash
    write(processing_name, processing)
    qa_name = approved['qaRecord']
    qa = read(qa_name)
    qa['candidate'] = deepcopy(processing)
    write(qa_name, qa)
    approved['generationRecordSha256'] = generation_hash
    for action in contract['actions']:
        if action['entityId'] == entry['entityId']:
            action['approvedMaster']['generationRecordSha256'] = generation_hash
contract['updatedAt'] = stamp()
write('animations/action-contract.json', contract)
print({'approvedSourceLinksReconciled':len(evidence['entries']), 'pixelFilesChanged':False})
