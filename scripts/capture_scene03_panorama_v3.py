"""Capture a genuine whole-panorama scene03 repair; never upscale or accept art."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
REC = 'records/continuation-20261127/scene03-panorama-v3'
OUT = 'art/scenes/scene-03-panorama-v3/source.png'
PROMPT = 'prompts/continuation-20261127/scene03-panorama-v3.txt'
REFS = [
    ('delivery/scenes/loading/candidates/background-native-tiles-v2.png',
     'Edit target and composition: actual 1920x1080 two-native-tile candidate, with a visible central cloud seam to repair. It is unapproved, not a single native AI source.',
     ['art/scenes/scene-03-native-tiles/left-v1.png', 'art/scenes/scene-03-native-tiles/right-v2.png']),
    ('references/art/continuation-20261127/world-map-style.png',
     'User-selected Daoist Q environment style: rounded jade mountains, tiny gold-leaf trees, ivory/gold materials and warm soft light. Do not copy map layout, UI or lettering.', [])]
TEXT = '''Edit Image 1 into ONE coherent continuous full-bleed opaque landscape painting for the original Daoist Q-version card game 灵符对弈, scene-03 paper-crane cloud-sea loading background. Image 2 is a visual style reference only, never a map/UI source.
Repair the accidental vertical join at Image 1 x960 from top to bottom, especially the cut sky ribbon near y0..200, broken cloud lobe around y430..550 and discontinuous cloud banks y650..1080. Repaint continuous flowing cloud forms and lighting across the center so there is no straight vertical stripe or abrupt cloud termination. This request is an actual painted scene repair, not a comparison sheet or two separate tiles.
Preserve the composition of Image 1: exactly ONE complete delicate ivory folded-paper crane with subtle gold cloud ornament in the upper-left; small rounded jade peaks and tiny gold-leaf trees at lower-left; a large quiet pale-jade/mint sky region through the center and right; rich warm ivory cloud sea across the bottom; soft honey-gold dawn rays from upper-left. Preserve the crane's entire beak, tail and wing tips, direction and approximate proportion. Match the existing gentle polished hand-painted Daoist Q environment, rounded compact forms, delicate clean edges, creamy depth and jade/ivory/gold palette; Image 2 reinforces this project's stylized materials and environment art.
Request actual native 1920x1080 opaque PNG with the same landscape 16:9 camera and complete composition. Paint the entire image at native resolution. No artificial enlargement, blur, framing, crop guides or padding. No extra crane, people, architecture, lantern UI, panels, cards, map markers, lettering, logos, signatures, watermarks, before/after layout or grid. The map reference's Chinese labels and frame must never appear. No Three Kingdoms 11 material.'''


def sha(name):
    return hashlib.sha256((ROOT / name).read_bytes()).hexdigest()


def write(name, value):
    path = ROOT / name
    assert not path.exists(), name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['prepare', 'capture'])
    parser.add_argument('--receipt-json')
    args = parser.parse_args()
    if args.mode == 'prepare':
        prompt_path = ROOT / PROMPT
        assert not prompt_path.exists()
        prompt_path.parent.mkdir(parents=True, exist_ok=True)
        prompt_path.write_text(TEXT+'\n', encoding='utf-8')
        references = [dict(path=p, absolutePath=str(ROOT/p), sha256=sha(p), purpose=purpose,
            actuallyViewedBeforeCall=True, actuallyAttached=True, viewTool='tools.view_image',
            containedOriginals=[dict(path=part, absolutePath=str(ROOT/part),sha256=sha(part)) for part in parts])
            for p,purpose,parts in REFS]
        params = dict(prompt=TEXT, referenced_image_paths=[r['absolutePath'] for r in references],
                      transparent_background=False)
        write(REC+'/invocation.json', dict(preparedAtUTC=datetime.now(timezone.utc).isoformat(),
            tool='image_gen.imagegen', route='builtin', actualModel=None, actualQuality=None,
            status='prepared_not_generated', prompt=PROMPT,promptSha256=sha(PROMPT),
            submittedParameters=params,references=references,requestedNativeCanvas=[1920,1080],
            userReviewConfirmed=False, unityValidation='not_started'))
        print(json.dumps(params, ensure_ascii=False))
        return
    receipt = json.loads(args.receipt_json)
    native = Path(receipt['nativeCacheFile']).resolve()
    assert native.is_relative_to(Path('C:/Users/luyua/.codex/generated_images').resolve()) and native.is_file()
    dest = ROOT / OUT
    assert not dest.exists()
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(native,dest)
    assert dest.read_bytes() == native.read_bytes()
    write(REC+'/tool-receipt.json',receipt)
    record=json.loads((ROOT/(REC+'/invocation.json')).read_text(encoding='utf-8'))
    with Image.open(dest) as im:
        size=list(im.size); mode=im.mode
        alpha=list(im.getchannel('A').getextrema()) if 'A' in im.getbands() else None
    conforms=size==[1920,1080] and alpha in (None,[255,255])
    record.update(file=OUT,sha256=sha(OUT),nativeCanvas=size,mode=mode,alphaExtrema=alpha,
        generatedAt=datetime.now(timezone.utc).isoformat(),receipt=REC+'/tool-receipt.json',
        returnedNativePath=str(native),operation='byte_identical_copy_of_native_returned_image',
        requestedNativeCanvasConforms=conforms,artAcceptance='candidate_pending_user_review',
        status='candidate_pending_visual_review' if conforms else 'wip_native_size_mismatch_no_upscale',
        sourcePixelsResized=False,wholeGameArtComplete=False)
    write(OUT+'.generation.json',record)
    print(json.dumps(dict(file=OUT,sha256=sha(OUT),nativeCanvas=size,mode=mode,
        conforms=conforms,status=record['status']),ensure_ascii=False))


if __name__=='__main__':
    main()
