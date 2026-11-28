"""Adopt only actual returned host images and immutable per-call receipts."""
import argparse, shutil
from pathlib import Path
from PIL import Image
from review_batch_utils import ROOT, read, write, sha, stamp
from stage_character_master import alpha_measure

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--action',required=True)
args=parser.parse_args()
plan=read('records/continuation-20261127/hero01-action-generation-plan.json')['actions'][args.action]
adopted=[]
for frame in plan['frames']:
    receipt_name=f"records/continuation-20261127/hero01-host-receipts/{args.action}-{frame['frame']:02d}.json"
    if not (ROOT/receipt_name).is_file():
        continue
    receipt=read(receipt_name)
    target=ROOT/frame['source']
    if target.exists():
        assert sha(frame['source'])==read(frame['source']+'.generation.json')['sha256']
        continue
    source=Path(receipt['returnedNativePath'])
    assert source.is_file()
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(source,target)
    references=[]
    for i,ref in enumerate(plan['references'],1):
        references.append(dict(**ref,absolutePath=str((ROOT/ref['path']).resolve()),sha256=sha(ref['path']),
            inputImageIndex=i,actuallyViewedBeforeCall=True,actuallyAttached=True))
    with Image.open(target) as image:
        image.load()
        assert image.format=='PNG' and image.mode=='RGBA'
        data=dict(file=frame['source'],sha256=sha(frame['source']),width=image.width,height=image.height,
            mode=image.mode,format=image.format,alpha=alpha_measure(image),visibleAlphaAbove8=alpha_measure(image,8),
            imageMetadataKeys=list(image.info),colorEncoding=dict(iccPresent=bool(image.info.get('icc_profile')),
                sRGBChunkPresent='srgb' in image.info,verified=False))
    assert receipt['submittedParameters']['prompt']==(ROOT/frame['prompt']).read_text(encoding='utf-8').strip()
    data.update(entityId='hero-01',actionId=args.action,frame=frame['frame'],phase=frame['phase'],
        prompt=frame['prompt'],promptSha256=sha(frame['prompt']),references=references,
        tool='image_gen.imagegen',route='builtin',art_source='host_image',motionSource='direct_ai_drawn_2d_keyframes',
        callId=receipt['callId'],returnedNativePath=str(source),nativePixelsUnscaled=True,
        submittedParameters=receipt['submittedParameters'],requestObservedAt=receipt['requestObservedAt'],
        responseObservedAt=receipt['responseObservedAt'],recordedAt=stamp(),serviceGeneratedAt=None,
        generatedAtEvidence='Local request/response observations; no service timestamp/model/quality returned.',
        actualModel=None,actualQuality=None,configSnapshot=read('config/image-generation.json'),
        output_hint=receipt.get('output_hint'),hostReceipt=receipt_name,hostReceiptSha256=sha(receipt_name),
        artAcceptance='candidate_pending_user_review',userReviewConfirmed=False)
    write(frame['source']+'.generation.json',data)
    adopted.append(dict(file=frame['source'],nativeCanvas=[data['width'],data['height']],visibleMargins=data['visibleAlphaAbove8']['marginsLTRBPixels']))
print({'adopted':adopted,'newAcceptances':0})
