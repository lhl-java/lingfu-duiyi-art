"""Save an observed built-in keyframe result and its actual inputs, without approval."""
import argparse
import copy
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'animations/collectible-f01-minion-02/front3q/hurt/source'
PHASES = ['contact', 'recoil', 'brace', 'regain_guard']

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def rel(path):
    return path.resolve().relative_to(ROOT).as_posix()

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--frame', type=int, choices=[2, 3, 4], required=True)
    parser.add_argument('--generated-file', type=Path, required=True)
    parser.add_argument('--actual-inputs-viewed-and-attached', action='store_true', required=True)
    args = parser.parse_args()
    original = args.generated_file.resolve()
    assert original.is_file() and original.name.startswith('exec-') and original.suffix == '.png'
    source = BASE / f'frame-{args.frame:02d}-v1.png'
    assert not source.exists() and not Path(str(source) + '.generation.json').exists()
    template = json.loads((BASE / 'frame-01-v1.png.generation.json').read_text(encoding='utf-8'))
    prompt = ROOT / f'prompts/continuation-20261127/collectible-f01-minion-02-hurt-frame-{args.frame:02d}-v1.txt'
    references = copy.deepcopy(template['references'])
    first = BASE / 'frame-01-v1.png'
    references.append(dict(path=rel(first), absolutePath=str(first), sha256=sha(first),
        role='actual hurt frame1 candidate for registration and anatomy continuity; approved native master remains identity authority',
        inputImageIndex=2, actuallyViewedBeforeCall=True, actuallyAttached=True,
        observationEvidence='Root explicitly supplied the observed inputs flag after the real view_image and imagegen calls.'))
    with Image.open(original) as im:
        im.load()
        assert im.size == (1254, 1254) and im.mode == 'RGBA' and im.format == 'PNG'
        a = im.getchannel('A'); hist = a.histogram()
        bbox = a.point(lambda v: 255 if v > 8 else 0).getbbox()
        assert hist[0] and hist[255] and bbox
        metadata = dict(width=im.width, height=im.height, format=im.format, mode=im.mode,
            imageMetadataKeys=list(im.info), alpha=dict(extrema=list(a.getextrema()), fullyTransparentPixels=hist[0],
                bbox=list(a.getbbox()), visibleAbove8BBox=list(bbox)),
            colorEncoding=dict(iccPresent=bool(im.info.get('icc_profile')), sRGBChunkPresent='srgb' in im.info, verified=False))
    source.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(original, source)
    template.update(metadata)
    template.update(file=rel(source), sha256=sha(source), recordedAt=datetime.now(timezone.utc).isoformat(),
        generatedAt=datetime.fromtimestamp(original.stat().st_ctime, timezone.utc).isoformat(),
        callId=original.stem, prompt=rel(prompt), promptSha256=sha(prompt), references=references,
        submittedParameters=dict(prompt=prompt.read_text(encoding='utf-8'),
            referenced_image_paths=[r['absolutePath'] for r in references], transparent_background=True),
        originalGeneratedFile=str(original), frame=args.frame, phase=PHASES[args.frame-1])
    write(Path(str(source) + '.generation.json'), template)
    write(ROOT / f'records/continuation-20261127/collectible-f01-minion-02-hurt-frame-{args.frame:02d}-reference-inputs.json',
        dict(file=rel(source), prompt=rel(prompt), references=references, referenceCollageUsed=False))
    attempts_path = ROOT / 'records/continuation-20261127/qingzhu-hurt-generation-attempts.json'
    attempts = json.loads(attempts_path.read_text(encoding='utf-8'))
    attempts['attempts'].append(dict(status='succeeded', callId=original.stem, prompt=rel(prompt),
        source=rel(source), sourceSha256=sha(source), actualModel=None, actualQuality=None))
    attempts['nativeFrameFilesProduced'] = len(list(BASE.glob('frame-*-v1.png')))
    attempts['completeAction'] = False
    write(attempts_path, attempts)
    print(dict(source=rel(source), sha256=sha(source), visibleAbove8BBox=bbox, artAcceptance='candidate_pending_user_review'))

if __name__ == '__main__':
    main()
