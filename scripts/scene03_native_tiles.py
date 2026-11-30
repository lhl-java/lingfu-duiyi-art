"""Prepare and preserve genuine loading-background tile generations, no drawing."""
import argparse
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
ART='art/scenes/scene-03-native-tiles'
RECORDS='records/continuation-20261127/scene03-native-tiles'
PROMPTS='prompts/continuation-20261127/scene03-native-tiles'
WORLD='references/art/continuation-20261127/world-map-style.png'

def sha(path):return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
def now():return datetime.now(timezone.utc).isoformat()
def read(path):return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))
def write_new(path,value):
    target=ROOT/path
    assert not target.exists(),f'Preserve existing {target}'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def prepare(side):
    entries=[]
    if side=='right':
        entries.append((f'{ART}/left-v1.png','Actual left tile candidate, not approved: continue its cloud/horizon colors and scale at its actual inner right crop edge x959, source y87..1166. The actual left crop starts x0 to preserve the complete crane. Do not duplicate its paper crane.'))
    entries.append((WORLD,'User-selected Daoist Q-version environment style: softly rounded Chinese mountains and cloud shapes, jade/ivory/gold painterly materials. Do not reproduce its map geography, labels, border or UI.'))
    refs=[dict(path=path,absolutePath=str(ROOT/path),sha256=sha(path),role=role,inputImageIndex=i+1,
        actuallyViewedBeforeThisCall=True,viewEvidence='Root tools.view_image opened this exact file before this invocation',
        approval='user_supplied_style_reference' if path==WORLD else 'candidate_not_user_approved')
        for i,(path,role) in enumerate(entries)]
    world_ref=next(r for r in refs if r['path']==WORLD)
    world_ref.update(originalAbsolutePath=r'F:\work\image\designs\world-map-original-20260925\world-map-original.png',
        copyOperation='pre-existing byte-identical project reference snapshot')
    specific=('LEFT half: one charming ivory folded PAPER CRANE with a tiny warm gold folded beak and clean soft origami facets flying diagonally upward, placed at source x430 y430, wings inside x260..700 and y240..660. A few distant rounded jade mountain tops at the far left bottom edge. Keep the source right third simple quiet pale cloud mist with no crane, architecture or strong contour crossing x1107.'
        if side=='left' else 'RIGHT continuation: match the actual left reference\'s colors at its x959 edge, y87..1166: pale mint sky above and warm ivory cloud sea below, keeping this new tile\'s inner left join at x147 low contrast and uninterrupted. The left original is actually cropped x0..959 to retain its full crane, so do NOT match its unused far-right x1107 edge. The source left third is simple cloud mist. Only at the outer right edge use a very small distant rounded jade mountain peak low in the image, with subtly different silhouette. NO second crane, no mirrored left composition.')
    prompt=f'''Use case: stylized-concept
PURPOSE: original Daoist Q-version card game 灵符对弈, independent scene-03 loading / maintenance / opponent-introduction background. One genuine full-bleed opaque 1254x1254 PNG source painting, the {side.upper()} tile of a planned1920x1080 backdrop.
INPUT ROLES: {'Image1 is actual LEFT source for color/cloud continuation; Image2 is user-selected world-map STYLE only.' if side=='right' else 'Image1 is user-selected world-map STYLE only.'} Use its painterly rounded miniature world language and jade/ivory warm materials; do not copy map labels, world geography, frame, icons or logo.
SCENE: airy cloud sea floating above softly rounded Daoist jade mountains. This is a calm soft hand-painted Q-version illustration, crisp and polished yet cute. Pale mint sky occupies the upper approximately45 percent, warm ivory clouds occupy the lower55 percent, with restrained pale jade shadows and subtle honey-gold sunlight from upper-left. Rounded cloud curls, gentle depth, no photorealism or dramatic dark sky. No tabletop or board decoration.
COMPOSITION: {specific}
LAYOUT: the source half-open rectangle [147,87,1107,1167] will be cropped as exactly960x1080 native pixels at1:1 for the {side} half. Render natural imagery across the full square, no visible crop marks, letterbox or guides. Shared center is soft low-detail mist for later UI text and progress overlays; lower central region remains calm. The crane belongs to the outer left of the complete panorama, not centered across a join.
EXCLUDE: people, humanoid characters, modern game references, Three Kingdoms11 assets, cards, packs, tableau, stone courtyard floor, ornate border, paper panel, UI widgets, loading bar, circles, digits, letters, Chinese text, labels, logos, watermark, transparency, contact sheet, repeated panels. No code-generated art or blurred enlarged base. Entire native source is original AI painting.
TECHNICAL: request1254x1254 native opaque PNG. Actual returned size will be recorded honestly; do not upscale or pad source pixels. The two-source assembly is a candidate and not claimed to be one native1920 image.'''
    prompt_name=f'{PROMPTS}/{side}-v1.txt'
    target=ROOT/prompt_name
    assert not target.exists()
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(prompt+'\n',encoding='utf-8')
    parameters=dict(prompt=prompt,referenced_image_paths=[r['absolutePath'] for r in refs],transparent_background=False)
    record=dict(schema='lingfu-duiyi.scene03-native-tile-invocation.v1',preparedAt=now(),side=side,
        assetId='scene-03',tool='image_gen.imagegen',route='builtin',art_source='host_image',
        prompt=prompt_name,promptSha256=sha(prompt_name),submittedParameters=parameters,references=refs,
        requestedNativeSize=[1254,1254],actualModel=None,actualQuality=None,plannedCropHalfOpen=[147,87,1107,1167],
        nativeSourceScale=1,actualSizeSelectorAvailable=False,status='prepared_not_generated',userReviewConfirmed=False)
    write_new(f'{RECORDS}/{side}-v1-invocation.json',record)
    print(json.dumps(parameters,ensure_ascii=False))

def adopt(side,host_path,receipt_path):
    host=Path(host_path).resolve()
    assert host.is_relative_to(Path(r'C:\Users\luyua\.codex\generated_images').resolve()) and host.is_file()
    dest=f'{ART}/{side}-v1.png'
    assert not (ROOT/dest).exists()
    (ROOT/dest).parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(host,ROOT/dest)
    receipt=read(receipt_path)
    receipt_name=f'{RECORDS}/{side}-v1-tool-receipt.json'
    write_new(receipt_name,receipt)
    record=read(f'{RECORDS}/{side}-v1-invocation.json')
    with Image.open(ROOT/dest) as opened:
        opened.load()
        native=list(opened.size)
        mode=opened.mode
        alpha=list(opened.getchannel('A').getextrema()) if 'A' in opened.getbands() else None
        metadata=list(opened.info)
    record.update(schema='lingfu-duiyi.scene03-native-tile-generation.v1',recordedAt=now(),file=dest,
        sha256=sha(dest),nativeSize=native,mode=mode,alphaExtrema=alpha,isOpaque=alpha in (None,[255,255]),
        sourceByteCopy=True,returnedNativePath=str(host),hostOriginalPreserved=True,receipt=receipt_name,
        imageMetadataKeys=metadata,sourceManipulation='none; original native bytes copied',
        plannedCropFitsActualNative=native[0]>=1107 and native[1]>=1167,
        actualModel=None,actualQuality=None,single1920NativeImage=False,
        status='candidate_pending_visual_and_user_review',userReviewConfirmed=False)
    write_new(dest+'.generation.json',record)
    print(json.dumps(dict(file=dest,sha256=record['sha256'],nativeSize=native,mode=mode,
        cropFits=record['plannedCropFitsActualNative']),ensure_ascii=False))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['prepare','adopt'])
    parser.add_argument('side',choices=['left','right'])
    parser.add_argument('--host-path')
    parser.add_argument('--receipt')
    args=parser.parse_args()
    if args.mode=='prepare':prepare(args.side)
    else:adopt(args.side,args.host_path,args.receipt)
