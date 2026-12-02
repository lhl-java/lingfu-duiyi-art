"""Register nine existing classic-avatar use cases; never accepts or edits pixels."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
REVIEW = 'records/continuation-20261127/review-classic-avatars-v1-items.json'
REGISTRATION = 'records/continuation-20261127/classic-avatar-inventory-registration.json'


def read(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8-sig'))


def sha(name):
    return hashlib.sha256((ROOT / name).read_bytes()).hexdigest()


def write(name, value):
    path = ROOT / name
    original = path.read_bytes() if path.is_file() else b''
    ending = '\r\n' if original.count(b'\r\n') > original.count(b'\n') - original.count(b'\r\n') else '\n'
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + '\n').replace('\n', ending).encode('utf-8'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    inventory = read('records/art-inventory.json')
    before_rows = {row['id']: row for row in inventory['items']}
    contract = read('animations/action-contract.json')
    entities = {entity['id']: entity for entity in contract['entities']}
    reviewed = read(REVIEW)
    assert len(reviewed['items']) == 9
    pending = []
    for item in reviewed['items']:
        entity = entities[item['entityId']]
        master = before_rows['master-' + item['entityId']]
        assert entity['masterStatus'] == 'accepted_master_identity'
        assert master['artAcceptance'] == 'accepted'
        assert master['sourceDesignPath'] == item['nativeSource']['path']
        assert sha(master['formalOutputPath']) == item['acceptedMaster']['sha256']
        for path, digest in [
            (item['file'], item['sha256']),
            (item['runtimePreview'], item['runtimePreviewSha256']),
            (item['nativeSource']['path'], item['nativeSource']['sha256']),
            (item['acceptedMaster']['humanReview'], item['acceptedMaster']['humanReviewSha256']),
            (item['sourceGenerationRecord']['path'], item['sourceGenerationRecord']['sha256']),
        ]:
            assert sha(path) == digest, path
        for path, expected in [(item['file'], (512, 512)), (item['runtimePreview'], (128, 128))]:
            with Image.open(ROOT / path) as image:
                image.load()
                assert image.size == expected and image.mode == 'RGBA'
        assert item['newAiCalls'] == 0 and item['userReviewConfirmed'] is False
        if item['id'] in before_rows:
            existing = before_rows[item['id']]
            assert existing['entityId'] == item['entityId'] and existing['sha256'] == item['sha256']
            continue
        processing = read(item['processingRecord'])
        assert processing['file'] == item['file'] and processing['sha256'] == item['sha256']
        common = dict(production='processed', artAcceptance='in_review', unityValidation='not_started',
            sha256=item['sha256'], generationRecord=item['sourceGenerationRecord']['path'],
            processingRecord=item['processingRecord'], actualOutputPath=item['file'],
            actualCanvas=[512, 512], formalFileExists=True, mode='RGBA', userVisualReviewPending=True)
        row = dict(id=item['id'], name=item['name'], entityId=item['entityId'],
            system='characters/classic-literature/avatars', category='portrait',
            basis='user_requested_classic_character_expansion_and_applicable_avatar_assets',
            evidence=[REVIEW, 'records/user-instructions/20261130-daoist-q-spring-completion.json'],
            quantity=1, usage='经典角色静态UI头像；512主图与128显示核对，不代表新动作、卡牌规则或模型。',
            specification=dict(requestedCanvas=[512, 512], actualNativeCanvas=[1254, 1254], format='PNG',
                colorSpace='source_encoding_unverified', alphaRequired=True, noUpscaleClaim=True,
                unitySpriteType='Single', pivotNormalized=[0.5, 0.5], ppuSuggested=100,
                filterSuggested='Bilinear', wrapSuggested='Clamp', mipmapsSuggested=False,
                nineSliceBorderLBRTPixels=None),
            sourceDesignPath=item['nativeSource']['path'], formalOutputPath=item['file'],
            previewPath=item['runtimePreview'], runtimePreviewSha256=item['runtimePreviewSha256'],
            runtimePreviewCanvas=[128, 128], directions=['front_3q'], actions=[],
            acceptanceScope='candidate_only', actualNativeCanvas=[1254, 1254], actualOutputCanvas=[512, 512],
            qaEvidence=[REVIEW, item['visualObservation'], item['inputViews'], item['referenceListJson']],
            candidateReviewRecord=REVIEW, candidateReviewRecordSha256=sha(REVIEW),
            cropRectTopLeftXYWH=item['cropRectTopLeftXYWH'], newAiCalls=0,
            gaps=['512头像裁切和128像素显示待用户独立验收', '待Unity实际头像框裁显验证'], **common)
        row['variants'] = [dict(id=item['id'] + '::default', state='default', outputPath=item['file'], **common)]
        pending.append(row)
    if args.apply and pending:
        inventory['items'].extend(pending)
        inventory['updatedAt'] = datetime.now(timezone.utc).isoformat()
        write('records/art-inventory.json', inventory)
        assert all(before_rows[key] == next(row for row in inventory['items'] if row['id'] == key) for key in before_rows)
        write(REGISTRATION, dict(observedAtUTC=datetime.now(timezone.utc).isoformat(),
            reviewRecord=REVIEW, reviewRecordSha256=sha(REVIEW),
            newInventoryRows=[row['id'] for row in pending], primaryVariantsAdded=len(pending),
            runtime128FilesArePreviewsNotAdditionalCountedVariants=True, originalRowsPreserved=len(before_rows),
            newImagesGenerated=0, newAcceptances=0, allGameArtComplete=False,
            scope='Register already-produced avatar use cases separately from accepted mothers. Existing2D contract has onefront3q view and5actions per classic; no extra view,3D model,gameplay role or card rule invented.'))
    print(json.dumps(dict(apply=args.apply, newPortraitRows=len(pending), newImagesGenerated=0,
        newAcceptances=0, originalRowsPreserved=len(before_rows)), ensure_ascii=False))


if __name__ == '__main__':
    main()
