"""Copy one actual host image and record its exact prompt/reference evidence."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import shutil
from PIL import Image
from continue_card_production import ROOT, read, write, rel, sha

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--source', required=True)
parser.add_argument('--target', required=True)
parser.add_argument('--prompt', required=True)
parser.add_argument('--call-id', required=True)
parser.add_argument('--references', required=True, help='Project-local JSON array of actual image inputs and roles')
parser.add_argument('--transparent', action='store_true')
args = parser.parse_args()
def within(value):
    path = (ROOT / value).resolve()
    assert path.is_relative_to(ROOT), value
    return path
source, target = Path(args.source), within(args.target)
assert source.is_file() and not target.exists()
prompt = within(args.prompt)
refs = read(within(args.references))
for index, reference in enumerate(refs, 1):
    actual = within(reference['path'])
    assert actual.is_file()
    reference.update(absolutePath=str(actual), sha256=sha(actual), inputImageIndex=index)
target.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(source, target)
with Image.open(target) as image:
    image.load()
    assert image.format == 'PNG'
    data = dict(file=rel(target), sha256=sha(target), width=image.width, height=image.height,
        format=image.format, mode=image.mode, imageMetadataKeys=list(image.info))
    if 'A' in image.getbands():
        alpha = image.getchannel('A')
        data['alpha'] = dict(extrema=list(alpha.getextrema()), fullyTransparentPixels=alpha.histogram()[0],
                             bbox=list(alpha.getbbox() or []))
    data['colorEncoding'] = dict(iccPresent=bool(image.info.get('icc_profile')), sRGBChunkPresent='srgb' in image.info,
                                  verified=False)
data.update(generatedAt=datetime.fromtimestamp(source.stat().st_ctime, timezone.utc).isoformat(),
    generatedAtEvidence='host_file_creation_time_not_service_timestamp', recordedAt=datetime.now(timezone.utc).isoformat(),
    tool='image_gen.imagegen', route='builtin', art_source='host_image', callId=args.call_id,
    actualModel=None, actualQuality=None, configSnapshot=read(ROOT / 'config/image-generation.json'),
    prompt=rel(prompt), promptSha256=sha(prompt), references=refs,
    submittedParameters=dict(prompt=prompt.read_text(encoding='utf-8-sig').rstrip('\n'),
        referenced_image_paths=[r['absolutePath'] for r in refs], transparent_background=args.transparent),
    evidence=dict(returnedNativePath=str(source), resultId=args.call_id, returnedFields=['image_url', 'output_hint']),
    nativePixelsUnscaled=True, acceptance='candidate_pending_user_review',
    userReview={'status':'not_confirmed'},
    unverifiedReason='Host image tool exposes no model, quality or native-size selector; unknown fields are not inferred from prompt.')
write(Path(str(target) + '.generation.json'), data)
print({'file':rel(target), 'nativeCanvas':[data['width'],data['height']], 'mode':data['mode'], 'acceptance':data['acceptance']})
