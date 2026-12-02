"""Prepare native 1:1 boot diagnostics for three approved masters; no art approval."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'records/continuation-20261127/xiyou-boot-measurements-v1.json'
CONFIG = {
    'sunwukong': [[400, 1060, 570, 1245], [690, 1060, 910, 1245]],
    'zhubajie': [[360, 1100, 570, 1245], [680, 1100, 910, 1245]],
    'tangsanzang': [[430, 1120, 620, 1245], [710, 1120, 930, 1245]],
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def write(path, value):
    assert not path.exists(), str(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    assert not OUT.exists(), 'Preserve this observation snapshot; use a new version.'
    inventory = {row['id']: row for row in read(ROOT / 'records/art-inventory.json')['items']}
    master_ids = {action['entityId']: action['masterAssetId']
                  for action in read(ROOT / 'animations/action-contract.json')['actions']}
    observed = datetime.now(timezone.utc).isoformat()
    entries = []
    for actor, rois in CONFIG.items():
        entity = 'classic-xiyou-' + actor
        native = ROOT / f'classic-expansion-20261129/{actor}-master-v1/source.png'
        formal = native.with_name('master.png')
        proof = ROOT / f'records/user-reviews/classic-master-adoption/c9f07cd4d3a42e8b/{entity}.json'
        master = inventory[master_ids[entity]]
        assert master['artAcceptance'] == 'accepted'
        variant, = master['variants']
        assert sha(formal) == variant['sha256']
        assert read(proof)['decision'] == 'approved'
        with Image.open(native) as opened, Image.open(formal) as padded:
            opened.load()
            padded.load()
            assert opened.size == (1254, 1254) and opened.mode == 'RGBA'
            expected = Image.new('RGBA', (1344, 1344))
            expected.paste(opened, (45, 45))
            assert expected.tobytes() == padded.tobytes(), 'Formal must preserve native pixels.'
            alpha = opened.getchannel('A').point(lambda value: 255 if value > 8 else 0)
            feet = []
            for side, roi in zip(['viewer-left-boot', 'viewer-right-boot'], rois):
                local = alpha.crop(roi)
                bbox = local.getbbox()
                assert bbox
                sole = roi[1] + bbox[3]
                support = alpha.crop((roi[0], sole - 7, roi[2], sole)).getbbox()
                left, right = roi[0] + support[0], roi[0] + support[2] - 1
                feet.append(dict(side=side, roi=roi, soleBottomYExclusive=sole,
                    bottom7pxSupportRange=[left, right], bottom7pxSupportXProxy=(left + right) / 2))
            root = [sum(foot['bottom7pxSupportXProxy'] for foot in feet) / 2,
                    max(foot['soleBottomYExclusive'] for foot in feet)]
            crop = [200, 1000, 1100, 1254]
            debug = Image.new('RGB', (900, 294), '#eee6d4')
            backdrop = Image.new('RGBA', opened.size, '#eee6d4')
            backdrop.alpha_composite(opened)
            debug.paste(backdrop.convert('RGB').crop(crop), (0, 40))
            draw = ImageDraw.Draw(debug)
            font = ImageFont.load_default()
            draw.text((8, 8), actor + ' | native 1:1 lower crop; metadata only', font=font, fill='#163e35')
            for x in range(200, 1101, 20):
                draw.line((x - 200, 40, x - 200, 293), fill='#b4c9c0')
            for y in range(1000, 1255, 20):
                draw.line((0, y - 1000 + 40, 899, y - 1000 + 40), fill='#b4c9c0')
                draw.text((2, y - 1000 + 41), str(y), font=font, fill='#5b776d')
            for foot, color in zip(feet, ['#c04532', '#235c9e']):
                left, top, right, bottom = foot['roi']
                draw.rectangle((left - 200, top - 1000 + 40, right - 200, bottom - 1000 + 40), outline=color, width=2)
                y = foot['soleBottomYExclusive'] - 1000 + 40
                draw.line((left - 200, y, right - 200, y), fill=color, width=2)
            path = ROOT / f'qa/continuation-20261127/{actor}-master-boot-grid.png'
            assert not path.exists()
            debug.save(path)
            write(Path(str(path) + '.processing.json'), dict(operation='technical_native1to1_crop_with_boot_ROI_grid_overlay',
                file=path.relative_to(ROOT).as_posix(), sha256=sha(path), source=native.relative_to(ROOT).as_posix(),
                sourceSha256=sha(native), sourceCrop=crop, sourceScale=1, debugCaptionHeight=40,
                artSourceModified=False, productArt=False, grantsVisualApproval=False))
            entries.append(dict(entityId=entity, nativeMaster=dict(path=native.relative_to(ROOT).as_posix(),
                absolutePath=str(native), sha256=sha(native)), formalMaster=dict(path=formal.relative_to(ROOT).as_posix(),
                sha256=sha(formal)), approvalEvidence=proof.relative_to(ROOT).as_posix(), approvalEvidenceSha256=sha(proof),
                nativeCanvas=[1254, 1254], visibleAlphaAbove8BBox=list(alpha.getbbox()), feet=feet,
                sourceAnchorTopLeft=root, anchorTopLeft=[root[0] + 45, root[1] + 45], sourceOffset=[45, 45],
                sourceScale=1, bootGrid=path.relative_to(ROOT).as_posix(), bootGridSha256=sha(path),
                actualNativeViewedByRootBeforeThisMeasurement=True, actualBootGridViewed=False,
                status='candidate_boot_ROIs_awaiting_actual_grid_view', newArtGenerated=False,
                anchorIsMetadataOnly=True, perFrameFitOrTranslationForbidden=True))
    write(OUT, dict(observedAtUTC=observed, scope='Three independent boot-only candidate measurements; original masters unchanged.',
        entries=entries, newAcceptances=0, unityValidation='not_started'))
    print(json.dumps(dict(record=OUT.relative_to(ROOT).as_posix(), roots={entry['entityId']: entry['sourceAnchorTopLeft']
        for entry in entries}, requiresActualBootGridReview=True), ensure_ascii=False))


if __name__ == '__main__':
    main()
