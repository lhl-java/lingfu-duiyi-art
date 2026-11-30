"""Prepare/adopt one builtin scene03 right-tile seam repair; preserve all v1 files."""
import argparse,base64,hashlib,json,shutil
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
BASE='records/continuation-20261127/scene03-native-tiles'
ART='art/scenes/scene-03-native-tiles'
PROMPT='prompts/continuation-20261127/scene03-native-tiles/right-v2.txt'
CONTEXT='references/art/continuation-20261127/scene03-seam-context-native-v2.png'
LEFT=ART+'/left-v1.png'
TARGET=ART+'/right-v1.png'
OUTPUT=ART+'/right-v2.png'
INVOCATION=BASE+'/right-v2-invocation.json'
RECEIPT=BASE+'/right-v2-tool-receipt.json'
def now():return datetime.now(timezone.utc).isoformat()
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def write_new(p,v):
    path=ROOT/p
    assert not path.exists(),f'Preserve existing {path}'
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def prepare():
    context=ROOT/CONTEXT
    assert not context.exists()
    context.parent.mkdir(parents=True,exist_ok=True)
    with Image.open(ROOT/LEFT) as im:
        assert im.mode=='RGB' and im.size==(1254,1254)
        crop=im.crop((704,87,1216,1167))
        assert crop.size==(512,1080)
        crop.save(context)
    write_new(CONTEXT+'.processing.json',dict(file=CONTEXT,sha256=sha(CONTEXT),
        canvas=[512,1080],mode='RGB',operation='reference_only_exact_native_source_crop',
        derivedFrom=[dict(path=LEFT,absolutePath=str(ROOT/LEFT),sha256=sha(LEFT),sourceCrop=[704,87,1216,1167],
            outputRegion=[0,0,512,1080],scale=[1,1])],
        assemblyType='single_source_crop_not_a_collage',referenceOnly=True,
        seamAtContextX=256,leftContextRange=[0,0,256,1080],desiredContinuationRange=[256,0,512,1080],
        sourceArtPixelsRedrawn=False,sourceArtPixelsRescaled=False,newAiCalls=0,userReviewConfirmed=False))
    entries=[(TARGET,'Edit target: actual unapproved right-v1 source. Repair only its left-side cloud seam; preserve its calm Daoist Q-version environment direction and far-right composition.'),
        (LEFT,'Actual left-v1 source. Fixed final left crop [0,87,960,1167]. Boundary is source x959 at y87..1166; do not duplicate its crane or left mountains.'),
        (CONTEXT,'Exact native crop of left-v1 [704,87,1216,1167], no scaling. x256 is the panorama join. Right half x256..511 shows natural desired continuation beyond left source x959; transfer cloud tangents/value structure to edited right source x147..402 at y87..1166. Reference only, not output artwork.')]
    refs=[dict(path=p,absolutePath=str(ROOT/p),sha256=sha(p),role=role,inputImageIndex=i+1,
        actuallyViewedBeforeThisCall=True,viewEvidence='tools.view_image opened exact input before the builtin right-v2 invocation',approval='candidate_not_user_approved') for i,(p,role) in enumerate(entries)]
    prompt='''Use case: compositing
Asset type: original Daoist Q-version card game 灵符对弈, scene-03 paper-crane cloud-sea RIGHT native background tile.
Primary request: edit Image 1 into a revised RIGHT tile, a single full-bleed opaque square native 1254x1254 painting. Repair the cloud boundary continuity, keeping the existing polished soft hand-painted jade/ivory/gold Daoist Q-version style. Do not output the panorama or the reference strip.
Input images: Image 1 is the right-v1 EDIT TARGET. Image 2 is the actual full LEFT source for boundary/color continuation only. Image 3 is an exact 512x1080 native crop from Image 2: source [704,87,1216,1167]. Image 3 has NO captions or frame. Its x256 vertical line is the real panorama join; its right half x256..511 is the naturally painted continuation that is currently missing at the join.
Exact layout: final left source remains cropped [0,87,960,1167]. The revised RIGHT output will be cropped [147,87,1107,1167] and placed at panorama x960. Therefore the edited right source pixel column x147,y87..1166 must continue the fixed left source column x959,y87..1166. Do not match left x1107 and do not shift the cloud horizon vertically.
Targeted repair: repaint only the left-side region of Image 1, especially source x0..500. At revised right source x147..402,y87..1166, use Image 3's right-half cloud shapes, pale jade sky values, warm ivory cloud values, flowing tendrils and contour tangents at the same vertical positions. Continue these smoothly into Image 1 by x500..650. At the join there must be no hard vertical tonal stripe, cloud lobe suddenly beginning, clipped upper drifting cloud, or sudden lower-cloud density jump. Follow the actual natural continuation in Image 3 instead of inventing new cloud banks at the seam.
Preserve: the existing right tile's broad quiet mint sky, warm ivory cloud sea, pale jade shadows and honey-gold light from upper-left; distant tiny rounded mountain at the far-right lower edge. Keep the rest of its right-side composition and scale as close as possible.
Exclude: NO paper crane in this right tile, no copied left-side mountains or flowers, no people, no architecture, no cards, no UI, no text/digits/labels/logo/watermark, no frame, no panels, no contact sheet. Do not reproduce the narrow reference strip as the whole output. No Three Kingdoms 11 material.
Technical: request exactly1254x1254 native opaque RGB PNG. Paint across full square; no crop guides or blank padding. Do not enlarge or blur pixels. The two-source panorama remains a candidate, not a claim of one native1920 image.'''
    path=ROOT/PROMPT
    assert not path.exists()
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(prompt+'\n',encoding='utf-8')
    params=dict(prompt=prompt,referenced_image_paths=[r['absolutePath'] for r in refs],transparent_background=False)
    write_new(INVOCATION,dict(schema='lingfu-duiyi.scene03-native-tile-invocation.v2',assetId='scene-03',side='right',
        preparedAt=now(),tool='image_gen.imagegen',route='builtin',art_source='host_image',intent='edit',
        prompt=PROMPT,promptSha256=sha(PROMPT),submittedParameters=params,references=refs,
        requestedNativeSize=[1254,1254],actualModel=None,actualQuality=None,actualSizeSelectorAvailable=False,
        plannedCropHalfOpen=[147,87,1107,1167],nativeSourceScale=1,status='prepared_not_generated',
        userReviewConfirmed=False,wholeGameComplete=False))
    print(json.dumps({'context':CONTEXT,'prompt':PROMPT,'invocation':INVOCATION},ensure_ascii=False))
def adopt(host_path,receipt_b64):
    host=Path(host_path).resolve()
    assert host.is_relative_to(Path(r'C:\Users\luyua\.codex\generated_images').resolve()) and host.is_file()
    dest=ROOT/OUTPUT
    assert not dest.exists() and not (ROOT/(OUTPUT+'.generation.json')).exists()
    before={p:sha(p) for p in [LEFT,TARGET]}
    shutil.copy2(host,dest)
    receipt=json.loads(base64.b64decode(receipt_b64).decode('utf-8'))
    write_new(RECEIPT,receipt)
    record=read(INVOCATION)
    with Image.open(dest) as im:
        im.load()
        native=list(im.size); mode=im.mode
        alpha=list(im.getchannel('A').getextrema()) if 'A' in im.getbands() else None
        metadata=list(im.info)
    conforms=native==[1254,1254] and mode=='RGB' and alpha is None
    record.update(schema='lingfu-duiyi.scene03-native-tile-generation.v2',file=OUTPUT,sha256=sha(OUTPUT),
        nativeSize=native,mode=mode,alphaExtrema=alpha,isOpaque=alpha in (None,[255,255]),
        recordedAt=now(),returnedNativePath=str(host),hostOriginalPreserved=True,sourceByteCopy=True,
        sourceManipulation='none; original native bytes copied',imageMetadataKeys=metadata,receipt=RECEIPT,
        requestedNativeFrameConforms=conforms,plannedCropFitsActualNative=native[0]>=1107 and native[1]>=1167,
        actualModel=None,actualQuality=None,single1920NativeImage=False,
        status='candidate_pending_visual_review' if conforms else 'wip_native_frame_mismatch_no_upscale',
        userReviewConfirmed=False,wholeGameComplete=False)
    write_new(OUTPUT+'.generation.json',record)
    assert before=={p:sha(p) for p in before}
    print(json.dumps({'file':OUTPUT,'sha256':sha(OUTPUT),'nativeSize':native,'mode':mode,'conforms':conforms,'status':record['status']},ensure_ascii=False))
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['prepare','adopt'])
    parser.add_argument('--host-path')
    parser.add_argument('--receipt-b64')
    args=parser.parse_args()
    if args.mode=='prepare':prepare()
    else:adopt(args.host_path,args.receipt_b64)
