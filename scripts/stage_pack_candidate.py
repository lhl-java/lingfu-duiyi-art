"""Export matching pack states with one fixed transform; no user acceptance."""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw
from review_batch_utils import ROOT, read, write, sha, stamp, rel
from stage_character_master import alpha_measure

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--pack-id', default='pack-01', choices=['pack-01','pack-02','pack-03','pack-04'])
parser.add_argument('--sealed-version', type=int, default=1)
parser.add_argument('--open-version', type=int, default=1)
args = parser.parse_args()
pack_id = args.pack_id
inventory = read('records/art-inventory.json')
row = next(r for r in inventory['items'] if r['id'] == pack_id)
assert row['artAcceptance'] != 'accepted'
variants = {v['state']: v for v in row['variants']}
items, refs, src_sizes = [], [], []
sources = [('sealed', f'art/props/{pack_id}-sealed-v{args.sealed_version}.png'), ('open_shell', f'art/props/{pack_id}-open-shell-v{args.open_version}.png')]
for state, source in sources:
    generation = read(source + '.generation.json')
    assert sha(source) == generation['sha256']
    with Image.open(ROOT / source) as opened:
        opened.load()
        assert opened.mode == 'RGBA' and opened.size == (1254, 1254)
        assert alpha_measure(opened, 8)['marginsLTRBPixels'] and min(alpha_measure(opened, 8)['marginsLTRBPixels']) >= 4
        # Same whole-canvas scale and offset for both states; never per-state bbox fit.
        small = opened.convert('RGBa').resize((768, 768), Image.Resampling.LANCZOS).convert('RGBA')
        formal = Image.new('RGBA', (768, 896))
        formal.paste(small, (0, 64))
    output = variants[state]['outputPath']
    assert not (ROOT / output).exists(), output
    (ROOT / output).parent.mkdir(parents=True, exist_ok=True)
    formal.save(ROOT / output)
    preview = f'qa/continuation-20261127/{pack_id}-{state}-light-dark.png'
    contact = Image.new('RGB', (768, 500), '#eee6d4')
    contact.paste('#123c36', (384, 0, 768, 500))
    thumb = formal.convert('RGBa').resize((384, 448), Image.Resampling.LANCZOS).convert('RGBA')
    for x in (0, 384):
        contact.paste(thumb, (x, 0), thumb)
        ImageDraw.Draw(contact).text((x + 8, 468), state + ' / pending user review', fill='#21604e' if x == 0 else '#eee6d4')
    contact.save(ROOT / preview)
    warnings = ['Source has neither an sRGB chunk nor an ICC profile; sRGB encoding is unverified.',
        'Open-shell redraw changes local body/ornament pixels; state-to-state geometry and registration await user review. One fixed source transform is used; no bbox recentering.',
        'Static sealed/open-shell prop states do not complete pack-opening motion or FX.']
    processing = dict(file=output, sha256=sha(output), canvas=[768, 896], source=source,
        generationRecord=source+'.generation.json', derivedFrom=[dict(path=source, sha256=generation['sha256'],
            generationRecord=source+'.generation.json', generationRecordSha256=sha(source+'.generation.json'))],
        sourceNativeSize=[1254,1254], sourceScale=768/1254, sourceOffset=[0,64], upscaled=False,
        operation='same_full_canvas_premultiplied_downsample_and_transparent_padding_for_both_states',
        pivotNormalized=[.5,.5], alpha=alpha_measure(formal), artAcceptance='candidate_pending_user_review',
        userReviewConfirmed=False, warnings=warnings, unityValidation='not_started')
    write(output+'.processing.json', processing)
    write(preview+'.processing.json', dict(file=preview, sha256=sha(preview), operation='light_dark_preview_only',
        formalAsset=False, derivedFrom=[dict(path=output,sha256=sha(output))]))
    items.append(dict(id=pack_id+'::'+state, name=row['name']+' '+state, category='prop', file=output,
        sha256=sha(output), qaRecord=f'qa/continuation-20261127/{pack_id}-candidate.json',
        previews=[preview], status='candidate_pending_user_review', warnings=warnings))
    refs.append(source+'.generation.json')
write(f'qa/continuation-20261127/{pack_id}-candidate.json', dict(recordedAt=stamp(), id=pack_id, category='prop',
    states=items, sourceGenerationRecords=refs, outputCanvas=[768,896], sourceScale=768/1254,
    sharedTransform=True, userVisualReviewStatus='pending', artAcceptance='candidate_pending_user_review',
    checkScope='Source hashes, RGBA, native size, clear alpha margins and fixed transform only; no visual approval.',
    allGameArtComplete=False))
review_name = 'records/continuation-20261127/review-prop-items.json'
review = read(review_name) if (ROOT / review_name).exists() else {'props':[]}
assert not any(e['id'].startswith(pack_id+'::') for e in review['props']), 'Review entry already exists'
review['props'].extend(items)
write(review_name, review)
print(dict(packStatesExported=len(items), userVisualReviewStatus='pending', newAcceptances=0))
