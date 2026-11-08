"""Record native image provenance, without claiming undisclosed model fields."""
import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def within(value):
    p = (ROOT / value).resolve()
    if not p.is_relative_to(ROOT):
        raise ValueError('Output must stay within this project')
    return p

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('image')
    parser.add_argument('--prompt', required=True)
    parser.add_argument('--source-path', required=True)
    parser.add_argument('--call-id', required=True)
    parser.add_argument('--generated-at', required=True)
    parser.add_argument('--transparent', action='store_true')
    parser.add_argument('--reference', action='append', default=[])
    args = parser.parse_args()
    path = within(args.image)
    prompt = within(args.prompt)
    im = Image.open(path)
    im.verify()
    im = Image.open(path)
    refs = []
    for ref in args.reference:
        r = within(ref)
        refs.append({'path': r.relative_to(ROOT).as_posix(), 'sha256': sha(r),
                     'role': 'style reference' if r.is_relative_to(ROOT / 'references/art') else 'generation/edit input; exact role stated in prompt'})
    config = json.loads((ROOT / 'config/image-generation.json').read_text(encoding='utf-8-sig'))
    data = {
        'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path),
        'generatedAt': args.generated_at, 'generatedAtEvidence': 'file_creation_time_not_service_timestamp',
        'recordedAt': datetime.now().astimezone().isoformat(),
        'width': im.width, 'height': im.height, 'format': im.format, 'mode': im.mode,
        'tool': 'image_gen.imagegen', 'route': 'builtin', 'callId': args.call_id,
        'configSnapshot': config,
        'submittedParameters': {'model': None, 'quality': None, 'transparent_background': args.transparent,
            'referenced_image_paths': [str(within(r)) for r in args.reference]},
        'actualModel': None, 'actualQuality': None,
        'unverifiedReason': '宿主管理，工具未披露实际型号、质量或可核实的模型元数据；无型号/质量选择器。',
        'evidence': {'returnedFields': ['image_url', 'output_hint'], 'returnedNativePath': args.source_path,
            'resultId': args.call_id, 'imageMetadataKeys': list(im.info)},
        'prompt': prompt.relative_to(ROOT).as_posix(), 'promptSha256': sha(prompt), 'references': refs,
        'acceptance': 'needs_visual_and_spec_review', 'nativePixelsUnscaled': True,
    }
    if 'A' in im.getbands():
        a = im.getchannel('A')
        data['alpha'] = {'extrema': list(a.getextrema()), 'fullyTransparentPixels': a.histogram()[0],
                         'fullyOpaquePixels': a.histogram()[255], 'bbox': list(a.getbbox() or [])}
    target = Path(str(path) + '.generation.json')
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'record': target.relative_to(ROOT).as_posix(), 'size': list(im.size), 'mode': im.mode}, ensure_ascii=False))

if __name__ == '__main__':
    main()
