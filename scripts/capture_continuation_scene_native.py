"""Copy a genuine builtin scene result and preserve its exact invocation evidence."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--invocation', required=True)
    p.add_argument('--native-path', required=True)
    p.add_argument('--receipt-json', required=True)
    a = p.parse_args()
    invocation = (ROOT / a.invocation).resolve()
    assert invocation.is_relative_to(ROOT)
    data = json.loads(invocation.read_text(encoding='utf-8-sig'))
    native = Path(a.native_path).resolve()
    assert native.is_relative_to(Path('C:/Users/luyua/.codex/generated_images').resolve())
    assert native.is_file() and not native.is_symlink()
    output = (ROOT / data['outputProjectPath']).resolve()
    assert output.is_relative_to(ROOT) and not output.exists()
    for ref in data['references']:
        assert hashlib.sha256((ROOT / ref['path']).read_bytes()).hexdigest() == ref['sha256']
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(native, output)
    assert output.read_bytes() == native.read_bytes()
    receipt = json.loads(a.receipt_json)
    receipt_path = invocation.with_name(invocation.stem.replace('-invocation', '') + '-tool-receipt.json')
    assert not receipt_path.exists()
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    with Image.open(output) as im:
        im.load()
        size, mode = list(im.size), im.mode
        alpha = list(im.getchannel('A').getextrema()) if 'A' in im.getbands() else None
    data.update(generatedAt=datetime.now(timezone.utc).isoformat(),
        status='genuine_native_candidate_pending_assembly_and_user_review',
        imagegenActuallyCalled=True, actualModel=None, actualQuality=None,
        returnedNativePath=str(native), nativeSize=size, mode=mode, alphaExtrema=alpha,
        file=data['outputProjectPath'], sha256=hashlib.sha256(output.read_bytes()).hexdigest(),
        receipt=receipt_path.relative_to(ROOT).as_posix(), sourceByteCopy=True,
        sourcePixelsResized=False, userReviewConfirmed=False, unityValidation='not_started')
    output.with_suffix(output.suffix + '.generation.json').write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'file':data['file'],'nativeSize':size,'sha256':data['sha256'],'sourceByteCopy':True}))


if __name__ == '__main__':
    main()
