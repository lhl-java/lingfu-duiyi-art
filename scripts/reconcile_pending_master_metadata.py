"""Rebind five staged source records after validating every unchanged pixel/input."""
from copy import deepcopy
from PIL import Image
from review_batch_utils import ROOT, read, write, sha, stamp
from stage_character_master import prepare_image

changes=[]
for number in range(1,6):
    entity_id=f'collectible-neutral-minion-{number:02d}'
    qa_name=f'qa/continuation-20261127/{entity_id}-master.json'
    qa=read(qa_name)
    processing_name=qa['processingRecord']
    processing=read(processing_name)
    generation=read(processing['generationRecord'])
    assert processing['artAcceptance']=='candidate_pending_user_review'
    assert sha(processing['source'])==generation['sha256']
    assert sha(processing['file'])==processing['sha256']
    assert sha(generation['prompt'])==generation['promptSha256']
    for reference in generation['references']:
        assert sha(reference['path'])==reference['sha256']
    with Image.open(ROOT/processing['source']) as source, Image.open(ROOT/processing['file']) as formal:
        expected,offset,_,_=prepare_image(source,processing.get('alphaCleanup',{}).get('enabled',False))
        assert expected.size==formal.size and expected.tobytes()==formal.tobytes() and offset==processing['sourceOffset']
    actual_hash=sha(processing['generationRecord'])
    old_hash=processing['derivedFrom'][0]['generationRecordSha256']
    if old_hash==actual_hash:
        continue
    archive=f'records/continuation-20261127/metadata-history/{entity_id}'
    for suffix,name in [('processing-before.json',processing_name),('qa-before.json',qa_name)]:
        target=ROOT/(archive+'-'+suffix)
        assert not target.exists()
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes((ROOT/name).read_bytes())
    processing['derivedFrom'][0]['generationRecordSha256']=actual_hash
    processing['sourceRecordReconciliation']=dict(recordedAt=stamp(),previousGenerationRecordSha256=old_hash,
        actualGenerationRecordSha256=actual_hash,sourcePixelSha256=generation['sha256'],
        reason='Generation-record bytes changed after staging; exact prior metadata change is not inferred. Native pixels, prompt, input images and unchanged output/padding were verified before rebinding.',
        visualAcceptanceGranted=False)
    write(processing_name,processing)
    qa['candidate']=deepcopy(processing)
    write(qa_name,qa)
    changes.append(dict(entityId=entity_id,previousGenerationRecordSha256=old_hash,
        actualGenerationRecordSha256=actual_hash,sourcePixelsChanged=False,formalPixelsChanged=False))
write('qa/continuation-20261127/pending-source-record-reconciliation.json',dict(recordedAt=stamp(),
    changes=changes,technicalErrors=[],newAcceptances=0,visualAcceptanceGranted=False))
print({'sourceMetadataLinksReconciled':len(changes),'nativeOrFormalPixelsChanged':False,'newAcceptances':0})
