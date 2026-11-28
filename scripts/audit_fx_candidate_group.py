"""Audit real FX candidate files and append only this review batch's indexes.

Never grants visual acceptance or touches shared inventory/action/Git state.
"""
import argparse
from copy import deepcopy
from pathlib import Path

from PIL import Image
from review_batch_utils import ROOT, batch_date, read, write, sha, rel, within, stamp


def reference_entry(generation_name):
    generation = read(generation_name)
    submitted = generation['submittedParameters']['referenced_image_paths']
    if len(submitted) != len(generation['references']):
        raise ValueError('Reference input count mismatch')
    refs = []
    for order, (actual, reference) in enumerate(zip(submitted, generation['references']), 1):
        path = within(reference['path'])
        if str(path).lower() != str(Path(actual).resolve()).lower() or sha(path) != reference['sha256']:
            raise ValueError('Reference absolute path/hash mismatch: ' + reference['path'])
        role = reference.get('role')
        if reference['path'] in ['references/art/mail-ui.png', 'references/art/team-ui.png']:
            purpose = 'primary Daoist chibi hand-painted style/palette reference'
        elif reference['path'] in ['art/fx/fx-006-sheet-v1.png', 'art/fx/fx-008-sheet-v1.png']:
            purpose = 'historically accepted FX material, alpha-edge and four-cell framing reference'
        else:
            purpose = role or 'generation/edit input; role stated in the saved prompt'
        refs.append(dict(inputOrder=order, path=reference['path'], absolutePath=str(path),
            actualSubmittedAbsolutePath=actual, sha256=reference['sha256'], purpose=purpose,
            recordedRole=role, hashVerified=True))
    return dict(assetId=Path(generation['file']).name.split('-sheet-')[0], source=generation['file'],
        sourceAbsolutePath=str(within(generation['file'])), sourceSha256=generation['sha256'], generationRecord=generation_name,
        prompt=generation['prompt'], artAcceptance=generation.get('artAcceptance', generation.get('acceptance')),
        actualModel=generation.get('actualModel'), actualQuality=generation.get('actualQuality'), references=refs)


def audit(asset, date, rows, candidate_version=1):
    row = rows[asset]
    suffix = '' if candidate_version == 1 else f'-v{candidate_version}'
    qa_name = f'qa/continuation-{date}/{asset}-candidate{suffix}.json'
    qa = read(qa_name)
    name = qa['animation']
    manifest = read(name)
    source = manifest['source']
    generation = read(source['generationRecord'])
    if sha(source['path']) != source['sha256'] or generation['sha256'] != source['sha256']:
        raise ValueError(asset + ': source hash mismatch')
    if sha(source['generationRecord']) != source['generationRecordSha256']:
        raise ValueError(asset + ': generation record hash mismatch')
    if sha(generation['prompt']) != generation['promptSha256']:
        raise ValueError(asset + ': prompt hash mismatch')
    with Image.open(within(source['path'])) as image:
        image.load()
        if image.mode != 'RGBA' or min(image.size) < 1024 or image.getchannel('A').histogram()[0] == 0:
            raise ValueError(asset + ': native RGBA/minimum/real-zero-alpha check failed')
    if sha(name) != qa['animationSha256'] or manifest['artAcceptance'] != 'candidate_pending_user_review':
        raise ValueError(asset + ': candidate manifest status/hash mismatch')
    if manifest['userReviewConfirmed'] is not False:
        raise ValueError(asset + ': this command cannot audit a user-accepted package as pending')
    margins = [min(cell['visibleAlphaAbove8']['marginsLTRBPixels']) for cell in qa['quadrantSpill']]
    if len(margins) != 4 or min(margins) < 6:
        raise ValueError(asset + ': native quadrant spill check failed')
    with Image.open(within(manifest['atlas'])) as atlas:
        atlas.load()
        if atlas.mode != 'RGBA' or atlas.size != (1024, 1024) or sha(manifest['atlas']) != manifest['atlasSha256']:
            raise ValueError(asset + ': atlas check failed')
        if len(manifest['frames']) != 4 or len({frame['sha256'] for frame in manifest['frames']}) != 4:
            raise ValueError(asset + ': expected4 distinct frames')
        for frame in manifest['frames']:
            if sha(frame['file']) != frame['sha256']:
                raise ValueError(asset + ': frame hash mismatch')
            x, y, width, height = frame['atlasRectTopLeft']
            with Image.open(within(frame['file'])) as image:
                image.load()
                if image.mode != 'RGBA' or image.size != (500, 500) or atlas.crop((x, y, x + width, y + height)).tobytes() != image.tobytes():
                    raise ValueError(asset + ': atlas/frame pixels differ')
    for info in qa['gifTechnicalChecks']:
        if sha(info['file']) != info['sha256'] or info['clipLoop'] != manifest['loop']:
            raise ValueError(asset + ': GIF hash/loop metadata mismatch')
        with Image.open(within(info['file'])) as gif:
            if gif.n_frames != 4 or gif.info['loop'] != 0:
                raise ValueError(asset + ': GIF frame/repeat check failed')
            times = []
            for index in range(4):
                gif.seek(index)
                times.append(gif.info['duration'])
            if times != manifest['durationsMs']:
                raise ValueError(asset + ': GIF durations mismatch')
    for record_path in within(name).parent.rglob('*.processing.json'):
        record = read(record_path)
        if record.get('sha256') and sha(record['file']) != record['sha256']:
            raise ValueError(asset + ': processing output mismatch')
        for input_record in record.get('derivedFrom', []):
            if sha(input_record['path']) != input_record['sha256']:
                raise ValueError(asset + ': processing input mismatch')
    reference = reference_entry(source['generationRecord'])
    item = read(f'records/continuation-{date}/{asset}-review-item{suffix}.json')
    return dict(assetId=asset, name=manifest['name'], sourceNativeCanvas=manifest['sourceNativeCanvas'],
        nativeCellCanvas=manifest['nativeCellCanvas'], frameCanvas=manifest['frameCanvas'], durationsMs=manifest['durationsMs'],
        totalDurationMs=manifest['totalDurationMs'], loop=manifest['loop'], designLoopRequired=manifest['designLoopRequired'],
        loopSeamUserReview=manifest['loopSeamUserReview'], alphaAbove8MinimumMarginsByFrame=margins,
        animation=name, animationSha256=sha(name), qaRecord=qa_name, errors=[], warnings=qa['warnings'],
        userReviewConfirmed=False, technicalFileChecksOnly=True), item, reference


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('assets', nargs='+')
    parser.add_argument('--batch-date', default='20261127', type=batch_date)
    parser.add_argument('--report', required=True)
    parser.add_argument('--append-review-index', action='store_true')
    parser.add_argument('--candidate-version', type=int, default=1)
    parser.add_argument('--replace-review-item', action='store_true', help='Keep prior item evidence and replace only this pending review index entry with an audited revised candidate')
    parser.add_argument('--retained-generation', action='append', default=[],
        help='Retained failed/replaced generation sidecar; reference evidence only, never a review item')
    args = parser.parse_args()
    output = within(args.report)
    if output.exists():
        raise ValueError('Refusing to overwrite an existing group audit report')
    rows = {row['id']: row for row in read('records/art-inventory.json')['items']}
    results = [audit(asset, args.batch_date, rows, args.candidate_version) for asset in args.assets]
    retained = [reference_entry(name) for name in args.retained_generation]
    if args.append_review_index:
        index_name = f'records/continuation-{args.batch_date}/review-fx-items.json'
        index_hash, index = sha(index_name), read(index_name)
        old_items = deepcopy(index['fx'])
        ids = {item['id'] for item in old_items}
        for _, item, _ in results:
            if item['id'] in ids:
                if not args.replace_review_item:
                    raise ValueError('Refusing to replace an existing review item: ' + item['id'])
                old = next(old for old in index['fx'] if old['id'] == item['id'])
                if old.get('userReviewConfirmed') is not False or old.get('artAcceptance') != 'candidate_pending_user_review':
                    raise ValueError('Refusing to replace accepted or unclassified review item')
                index.setdefault('supersededReviewItems', []).append(dict(item=deepcopy(old), replacedAt=stamp(), replacementAnimation=item['animation'], reason='Actual regenerated candidate; prior source and package retained unchanged.'))
                index['fx'][index['fx'].index(old)] = item
                continue
            ids.add(item['id'])
            index['fx'].append(item)
        if (not args.replace_review_item and index['fx'][:len(old_items)] != old_items) or sha(index_name) != index_hash:
            raise ValueError('Existing review index changed during this check')
        index.update(updatedAt=stamp(), userReviewStatus='pending', allGameArtComplete=False)
        ref_name = f'records/continuation-{args.batch_date}/fx-reference-inputs.json'
        ref_hash, refs = sha(ref_name), read(ref_name)
        old_sources = deepcopy(refs['sources'])
        seen = {source['source'] for source in refs['sources']}
        for reference in [result[2] for result in results] + retained:
            if reference['source'] not in seen:
                refs['sources'].append(reference)
                seen.add(reference['source'])
        if refs['sources'][:len(old_sources)] != old_sources or sha(ref_name) != ref_hash:
            raise ValueError('Existing reference index changed during this check')
        refs.update(updatedAt=stamp(), sourceCount=len(refs['sources']),
            assetIds=sorted({source['assetId'] for source in refs['sources']}),
            scope='Actual inputs for this continuation FX sources, including retained failed source versions; unknown model/quality remain unknown.')
        write(index_name, index)
        write(ref_name, refs)
    write(output, dict(recordedAt=stamp(), items=[result[0] for result in results], errors=[], warningsPreserved=True,
        retainedSourceEvidence=args.retained_generation,
        previousReviewItemsPreserved=True, computerUseUsed=False, sharedIndexesModified=False, newAcceptedFX=0,
        userVisualAndActualSpeedReview='pending', allGameArtComplete=False))
    print(dict(report=rel(output), items=[dict(assetId=result[0]['assetId'], durationMs=result[0]['totalDurationMs'],
        loop=result[0]['loop'], margins=result[0]['alphaAbove8MinimumMarginsByFrame']) for result in results], accepted=False))


if __name__ == '__main__':
    main()
