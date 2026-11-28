"""Preserve a technically rejected, unaccepted token12 stage before its v2."""
from copy import deepcopy
from pathlib import Path
from PIL import Image
from review_batch_utils import ROOT, read, write, sha, rel, stamp
from stage_character_master import alpha_measure

eid = 'token-12'
new_source = 'art/characters/token-12-master-v2.png'
assert (ROOT / new_source).is_file()
with Image.open(ROOT / new_source) as im:
    assert im.mode == 'RGBA' and im.size == (1254,1254)
    assert min(alpha_measure(im,8)['marginsLTRBPixels']) >= 4
old_formal = 'delivery/characters/token-12/master.png'
old_processing = old_formal + '.processing.json'
old_qa = 'qa/continuation-20261127/token-12-master.json'
old = read(old_processing)
assert old['artAcceptance'] == 'candidate_pending_user_review'
assert old['userReview']['status'] == 'not_confirmed'
assert old['source'] == 'art/characters/token-12-master-v1.png'
row = next(r for r in read('records/art-inventory.json')['items'] if r['id'] == 'master-token-12')
assert row['artAcceptance'] != 'accepted'
destdir = ROOT / 'qa/continuation-20261127/rejected/token-12-v1'
assert destdir.resolve().is_relative_to(ROOT.resolve())
destdir.mkdir(parents=True,exist_ok=True)
paths = [old_formal, old_processing, old_qa]
for p in old['previews']:
    paths += [p, p+'.processing.json']
mapping = {}
for p in paths:
    src = (ROOT / p).resolve()
    dst = (destdir / ('stage.json' if p == old_qa else src.name)).resolve()
    assert src.is_relative_to(ROOT.resolve()) and dst.is_relative_to(destdir.resolve())
    assert src.is_file() and not dst.exists()
    mapping[p] = rel(dst)
for p, dest in mapping.items():
    (ROOT / p).rename(ROOT / dest)

generation = read(old['generationRecord'])
generation['acceptance'] = 'rejected_technical_background_alpha'
generation['technicalRejection'] = dict(recordedAt=stamp(), reason='Native alpha>8 background fog reaches top edge, despite complete solid hook contour. Actual image edit v2 requested; raw v1 retained.', userReview=False)
write(old['generationRecord'], generation)
old['file'] = mapping[old_formal]
old['qaRecord'] = mapping[old_qa]
old['previews'] = [mapping[p] for p in old['previews']]
old['derivedFrom'][0]['generationRecordSha256'] = sha(old['generationRecord'])
old['artAcceptance'] = 'rejected_technical_background_alpha'
old['archiveReason'] = generation['technicalRejection']
write(mapping[old_processing], old)
qa = read(mapping[old_qa])
qa.update(artAcceptance=old['artAcceptance'], candidate=deepcopy(old), processingRecord=mapping[old_processing])
write(mapping[old_qa], qa)
for preview in old['previews']:
    sidecar = read(preview+'.processing.json')
    sidecar['file'] = preview
    sidecar['derivedFrom'] = [dict(path=old['file'],sha256=sha(old['file']))]
    sidecar['artAcceptance'] = old['artAcceptance']
    write(preview+'.processing.json',sidecar)
write('records/continuation-20261127/rejected-token-12-v1-stage.json',dict(recordedAt=stamp(),
    reason=generation['technicalRejection'],originalStageToArchive=mapping,
    previousFormalHash=old['sha256'],nativeSource=old['source'],nativeSourceUnchanged=True,
    rejectedSourceGeneration=old['generationRecord'],replacementSource=new_source,
    sharedIndexesModified=False,allGameArtComplete=False))
print(dict(archivedUnacceptedStage=len(mapping),nativeV1Preserved=True,sharedIndexesModified=False))
