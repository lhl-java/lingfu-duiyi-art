"""Verify native capture/provenance/timing/padding/atlas only; no user acceptance."""
import argparse, hashlib, json, re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote
from PIL import Image
from package_shuangmeijianshi_candidate import ROOT, SPECS, paths, protected, read, write, sha, clean
p = argparse.ArgumentParser()
p.add_argument('action', choices=list(SPECS))
args = p.parse_args()
action = args.action
spec = SPECS[action]
ps = paths(action)
m = read(ps['measure'])
a = read(ps['output'] + '/animation.json')
plan = read(ps['plan'])
refs = read(ps['refs'])
N = len(plan['frames'])
reg = 'records/continuation-20261127/shuangmeijianshi-registration-plan.json'
regsha = sha(reg)
assert protected(action) == m['protectedSourceHashes'] and plan['sharedRootRegistrationSha256'] == regsha
assert read(reg)['sourceAnchorTopLeft'] == [677.5, 1225] and a['anchorTopLeft'] == [722.5, 1270]
assert a['durationsMs'] == spec['durations'] and a['events'] == spec['events'] and (a['totalDurationMs'] == sum(spec['durations'])) and (a['loop'] == spec['loop'])
assert a['frameCount'] == N and a['userReviewConfirmed'] is False and (a['releaseReady'] is False) and (a['unityValidation'] == 'not_started')
hashes = []
pixels = []
with Image.open(ROOT / ps['output'] / 'atlas.png') as atlas:
    assert atlas.size == (2720 if N == 4 else 4080, 2720) and atlas.mode == 'RGBA'
    for f, e, mm, rr in zip(plan['frames'], a['frames'], m['frames'][1:], refs['frames']):
        g = read(f['source'] + '.generation.json')
        rc = read(g['evidence']['receipt'])
        ri = read(f['referenceInputRecord'])
        assert sha(f['source']) == g['sha256'] == e['source']['sha256'] == mm['sha256'] and sha(f['source'] + '.generation.json') == e['source']['generationRecordSha256']
        assert g['references'] == ri['referenceImages'] == rr['references'] and len(g['references']) in [1, 2]
        assert g['references'][0]['path'] == 'art/characters/collectible-f01-minion-07-master-v1.png'
        for ref in g['references']:
            assert ref['actuallyViewedBeforeCall'] and ref['actuallyAttached'] and (sha(ref['path']) == ref['sha256']) and Path(ref['absolutePath']).is_absolute()
        text = (ROOT / f['prompt']).read_text(encoding='utf-8')
        assert g['actualPrompt'] == (text.strip() if g.get('submittedPromptWhitespaceTrimmed') else text) and sha(f['prompt']) == g['promptSha256'] and (g['generationPlanSha256'] == sha(g['generationPlan']))
        assert g['submittedParameters'] == dict(transparent_background=True, referenced_image_paths=[r['absolutePath'] for r in g['references']]) and rc['target'] == f['source'] and (rc['captureSameExec'] is True) and (g['actualModel'] is None) and (g['actualQuality'] is None)
        with Image.open(ROOT / f['source']) as src, Image.open(ROOT / ps['output'] / e['file']) as out:
            assert src.size == (1254, 1254) and src.mode == 'RGBA' and (out.size == (1344, 1344)) and (out.mode == 'RGBA') and (out.crop((45, 45, 1299, 1299)).tobytes() == clean(src).tobytes())
            for b in [(0, 0, 1344, 45), (0, 1299, 1344, 1344), (0, 45, 45, 1299), (1299, 45, 1344, 1299)]:
                assert out.crop(b).getchannel('A').getbbox() is None
            x, y, w, h = e['atlasRectTopLeft']
            assert atlas.crop((x, y, x + w, y + h)).tobytes() == out.tobytes()
            hashes.append(sha(f['source']))
            pixels.append(hashlib.sha256(src.tobytes()).hexdigest())
assert len(set(hashes)) == len(set(pixels)) == N
for theme in ['light', 'dark']:
    for size in [512, 128]:
        with Image.open(ROOT / ps['output'] / f'previews/{action}-{theme}-{size}.gif') as gif:
            assert gif.n_frames == N and gif.size == (size, size)
            dur = []
            for i in range(N):
                gif.seek(i)
                dur.append(gif.info['duration'])
            assert dur == spec['durations']
if spec['events']:
    assert sum(spec['durations'][:spec['eventFrame']]) == spec['event']['atMs']
page = ROOT / ps['output'] / 'previews/index.html'
doc = page.read_text(encoding='utf-8')
links = re.findall('(?:href|src)=["\\x27]([^"\\x27]+)["\\x27]', doc)
assert all(((page.parent / unquote(t)).is_file() for t in links))
obs = read(ps['obs'])
thin = [dict(frame=f['frame'], margins=mm['visibleMarginsLTRBPx'], requestedMinimumPx=24, visibleEdgeContact=mm['visibleEdgeContact']) for f, mm in zip(plan['frames'], m['frames'][1:]) if not mm['requested24pxMarginSatisfied']]
write(ps['prefix'] + '-final-verification.json', dict(entityId='collectible-f01-minion-07', actionId=action, recordedAt=datetime.now(timezone.utc).isoformat(), technicalPixelProvenanceAndTimingChecksPassed=True, sourceCount=N, nativeSourceSHA256=hashes, sharedFrozenRegistrationSHA256=regsha, nativeInputsUnchanged=True, allPromptReferenceAndBirthPlanHashesVerified=True, uniformAlphaLE8And45PaddingPixelExact=True, atlasSlicesPixelExact=True, fourGIFsIntegerTimingVerified=True, eventAtCorrectFrameStart=True, allHTMLStaticLinksExist=True, native24pxMarginExceptions=thin, originalSpeedPlaybackActuallyViewed=False, postPackageContactsActuallyViewed=obs.get('postPackageContactsActuallyViewed', False), warnings=a['warnings'], status='candidate_pending_user_review', userReviewConfirmed=False, unityValidation='not_started', releaseReady=False))
print(json.dumps(dict(action=action, sourceCount=N, technicalPixelProvenanceAndTimingChecksPassed=True, marginExceptions=thin, warningCount=len(a['warnings']))))
