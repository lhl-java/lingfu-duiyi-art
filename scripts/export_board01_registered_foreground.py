"""Place existing native foreground pixels outside the fixed card interaction area.

This is a static asset registration/export, with no new drawing or AI invocation.
The native image and all previous exports/QA remain unchanged.
"""
import copy
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'art/scenes/sources/board-01-foreground-v3-native.png'
OUTPUT = 'delivery/boards/board-01/candidates/foreground-registered-v1.png'
CLEAR = (325, 248, 1595, 887)
OFFSET = (127, 69)

def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()

def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8-sig'))

def write(path, value):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    original = target.read_bytes() if target.exists() else b''
    ending = '\r\n' if original.count(b'\r\n') > original.count(b'\n')-original.count(b'\r\n') else '\n'
    target.write_bytes((json.dumps(value, ensure_ascii=False, indent=2)+'\n').replace('\n', ending).encode())

def main():
    target = ROOT / OUTPUT
    assert not target.exists(), 'Do not overwrite an existing registered export'
    generation_name = SOURCE + '.generation.json'
    generation = read(generation_name)
    assert sha(SOURCE) == generation['sha256']
    with Image.open(ROOT / SOURCE) as source:
        source.load()
        assert source.mode == 'RGBA' and source.size == (1671, 941)
        pixels = source.copy()
    pixels.putalpha(pixels.getchannel('A').point(lambda a: 0 if a <= 8 else a))
    output = Image.new('RGBA', (1920, 1080))
    output.paste(pixels, OFFSET)
    assert output.getchannel('A').crop(CLEAR).getbbox() is None
    assert output.crop((127, 69, 127+1671, 69+941)).tobytes() == pixels.tobytes()
    target.parent.mkdir(parents=True, exist_ok=True)
    output.save(target)
    processing_name = OUTPUT + '.processing.json'
    qa_name = 'qa/continuation-20261127/board-01-foreground-registered-v1-review.json'
    date = datetime.now(timezone.utc).isoformat()
    warnings = ['Native source remains1671x941, below the recorded1920x1080 source-canvas minimum.',
        'Static foreground registration is not whole-board, background, style or Unity acceptance.',
        'Original color fringes and alpha appearance remain for user review.']
    write(processing_name, dict(file=OUTPUT, sha256=sha(OUTPUT), source=SOURCE, sourceSha256=sha(SOURCE),
        generationRecord=generation_name, sourceNativeSize=[1671,941], canvas=[1920,1080], mode='RGBA',
        operation='native_foreground_weak_alpha_finish_and_registered_unit_scale_padding',
        sourceScale=1, scale=[1,1], sourceOffset=list(OFFSET), offset=list(OFFSET), upscaled=False,
        originalCenteredOffset=[124,69], registrationDelta=[3,0], weakAlphaThreshold=8,
        sourceArtPixelsRedrawn=False, sourceArtPixelsRescaled=False, noAiCallForThisExport=True,
        nativeResolutionRequirementMet=False, fixedClearRect=list(CLEAR), nonzeroAlphaInsideClearRect=0,
        derivedFrom=[dict(path=SOURCE, sha256=sha(SOURCE), generationRecord=generation_name,
            generationRecordSha256=sha(generation_name))], warnings=warnings,
        recordedAt=date, status='candidate_pending_user_review', actualModel=None, actualQuality=None))
    previews=[]
    for name, color in [('light',(242,233,211,255)),('dark',(15,38,33,255))]:
        background=Image.new('RGBA', output.size, color)
        background.alpha_composite(output)
        filename=f'previews/continuation-20261127/board01-registered/foreground-{name}-512.png'
        (ROOT/filename).parent.mkdir(parents=True,exist_ok=True)
        background.convert('RGB').resize((512,288),Image.Resampling.LANCZOS).save(ROOT/filename)
        previews.append(dict(file=filename,sha256=sha(filename)))
    qa=dict(id='board-01-foreground::default', file=OUTPUT, sha256=sha(OUTPUT), source=SOURCE,
        sourceSha256=sha(SOURCE), generationRecord=generation_name, processingRecord=processing_name,
        status='candidate_pending_user_review', userReviewConfirmed=False, recordedAt=date,
        fixedClearRect=list(CLEAR), previousIntrusionPixelsAbove8=9, currentIntrusionPixelsAbove0=0,
        currentIntrusionPixelsAbove8=0, nativePixelRegistrationVerified=True, sourceScale=1,
        registrationDelta=[3,0], nativeCanvasMinimumMet=False, visualApprovalGranted=False,
        wholeBoardComplete=False, previews=previews, warnings=warnings)
    write(qa_name,qa)
    current='records/continuation-20261127/review-board01-layers-items.json'
    review=read(current)
    archive='records/continuation-20261127/metadata-history/board01-layer-review-before-registered-foreground.json'
    assert not (ROOT/archive).exists()
    (ROOT/archive).parent.mkdir(parents=True,exist_ok=True)
    (ROOT/archive).write_bytes((ROOT/current).read_bytes())
    old=next(entry for entry in review['boards'] if entry['id']=='board-01-foreground::default')
    replacement=copy.deepcopy(old)
    replacement.update(file=OUTPUT,sha256=sha(OUTPUT),processingRecord=processing_name,qaRecord=qa_name,
        previews=previews,warnings=warnings,actualProcessing=read(processing_name))
    review['boards']=[replacement if entry['id']==old['id'] else entry for entry in review['boards']]
    review.setdefault('supersededReviewItems',[]).append(dict(item=old,
        reason='Same native foreground re-exported at +3px static registration; fixed clear rectangle is unchanged.',
        previousRecordArchive=archive,previousRecordArchiveSha256=sha(archive)))
    review['registeredForegroundUpdatedAt']=date
    write(current,review)
    refs='records/continuation-20261127/board01-registered-foreground-reference-list.md'
    lines=['# 棋盘01前景登记导出的实际来源','',f'成图：`{target}`。本次为原生像素登记导出，没有新AI调用；未授予视觉通过。','',
        f'- 实际像素来源：`{ROOT/SOURCE}` — 保留原图细节，沿用已记录alpha≤8清理后，以1:1放入1920画布；相对旧导出仅右移3像素。',
        '', '原生绘画/编辑那次实际输入：','']
    for ref in generation['references']:
        path=Path(ref['path']);absolute=path if path.is_absolute() else ROOT/path
        lines.append(f"- `{absolute}` — {ref.get('role',ref.get('purpose','见源generation记录'))}")
    lines += ['', '没有使用参考拼图。原生1671×941限制继续保留，1920为透明导出画布。']
    (ROOT/refs).write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(dict(file=OUTPUT,sha256=sha(OUTPUT),fixedClearRectUnchanged=True,clearancePixels=0,
        sourcePixelScale=1,newAiImages=0,nativeCanvasMinimumResolved=False,newAcceptances=0,referenceList=refs))

if __name__=='__main__':
    main()
