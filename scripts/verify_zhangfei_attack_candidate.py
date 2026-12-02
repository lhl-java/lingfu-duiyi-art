"""Read-only pixel/provenance verification of ZhangFei attack; updates own QA only."""
import hashlib
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
EID = 'classic-sanguo-zhangfei'
BASE = f'delivery/animations/{EID}/front3q/attack'
PREFIX = 'qa/continuation-20261127/zhangfei-attack'
REC = 'records/continuation-20261127'
DURATIONS = [100, 140, 70, 90, 100, 140]

def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()

def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8-sig'))

def write(path, data):
    (ROOT / path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def main():
    animation = read(BASE + '/animation.json')
    plan = read(REC + '/zhangfei-attack-selected-plan-v3.json')
    measure = read(PREFIX + '-native-measurements.json')
    observation = read(PREFIX + '-post-package-visual-observation.json')
    assert observation['actuallyViewed'] and observation['outputContactsActuallyViewed']
    for protected in plan['protectedClassicFiles']:
        assert sha(protected['path']) == protected['sha256']
    assert len(plan['protectedClassicFiles']) == 180
    assert sha(plan['originalSixFramePlan'])==plan['originalSixFramePlanSha256']
    for protected in plan['protectedOtherActionFiles']:
        assert sha(protected['path'])==protected['sha256']
    assert animation['frameCount'] == 6 and animation['durationsMs'] == DURATIONS
    assert animation['totalDurationMs'] == 640 and animation['loop'] is False
    assert animation['anchorTopLeft'] == [706, 1232]
    assert animation['events'] == [{'name': 'hit', 'atMs': 240}]
    assert animation['userReviewConfirmed'] is False and animation['unityValidation'] == 'not_started'
    assert read(BASE + '/timing.json')['frameStartsMs'] == [0, 100, 240, 310, 400, 500]
    assert read(BASE + '/events.json')['eventAtFrameIndex'] == 2
    for protected in measure['protectedSourceHashes']:
        assert sha(protected['path']) == protected['sha256']

    contract = read('animations/action-contract.json')
    approved = next(x for x in contract['entities'] if x['id'] == EID)
    inventory = next(x for x in read('records/art-inventory.json')['items'] if x['id'] == f'master-{EID}')
    assert approved['masterStatus'] == 'accepted_master_identity' and inventory['artAcceptance'] == 'accepted'
    assert inventory['sourceDesignPath'] == plan['approvedMaster']['path']
    assert sha(inventory['formalOutputPath']) == approved['approvedMaster']['sha256'] == animation['approvedMaster']['sha256']
    assert sha(plan['sharedRootRegistration']) == plan['sharedRootRegistrationSha256']
    root_record = read(plan['sharedRootRegistration'])
    assert root_record['sourceAnchorTopLeft'] == [661, 1187] and root_record['anchorTopLeft'] == [706, 1232]

    atlas = Image.open(ROOT / BASE / 'atlas.png')
    atlas.load()
    assert atlas.mode == 'RGBA' and atlas.size == (4080, 2720)
    amap = read(BASE + '/atlas.json')
    assert sha(BASE + '/atlas.png') == amap['sha256']
    refs = read(REC + '/zhangfei-attack-reference-list.json')
    frames, caches, rows = [], [], []
    for index, (f, p, ref) in enumerate(zip(animation['frames'], plan['frames'], refs['frames'])):
        source = p['source']
        g = read(source + '.generation.json')
        receipt = read(g['evidence']['receipt'])
        refinput = read(p['referenceInputRecord'])
        assert sha(source) == g['sha256'] == f['source']['sha256']
        assert g['actualPrompt'] == (ROOT / p['prompt']).read_text(encoding='utf-8')
        assert sha(p['prompt']) == p['promptSha256'] == g['promptSha256']
        assert g['references'] == refinput['referenceImages'] == ref['references']
        expected_ref = g['references'][0]
        assert len(g['references']) == (2 if index==3 else 1)
        expected_plan=plan['originalSixFramePlan'] if index!=3 else plan['sourceCapturePlanForCorrectedFrame']
        assert g['generationPlan']==expected_plan and sha(expected_plan)==g['generationPlanSha256']
        if index==3:
            target_ref=g['references'][1]
            assert target_ref['path']==p['supersededDiagnosticSource']
            assert target_ref['sha256']==sha(target_ref['path']) and target_ref['actuallyViewedBeforeCall'] and target_ref['actuallyAttached']
            assert target_ref['sourceApproval']=='diagnostic_edit_target_not_accepted_art'
        assert expected_ref['sha256'] == sha(expected_ref['path'])
        assert expected_ref['actuallyAttached'] and expected_ref['actuallyViewedBeforeCall']
        assert g['submittedParameters'] == {'transparent_background': True, 'referenced_image_paths': [r['absolutePath'] for r in g['references']]}
        assert receipt['captureSameExec'] and receipt['frame'] == index + 1 and receipt['target'] == source
        assert receipt['nativeCacheFile'] == g['evidence']['nativeCacheFile']
        cache = Path(receipt['nativeCacheFile'])
        assert cache.is_file() and hashlib.sha256(cache.read_bytes()).hexdigest() == g['sha256']
        caches.append(receipt['nativeCacheFile'])
        assert ref['deliveryFrame'] == BASE + '/' + f['file']
        assert g['actualModel'] is None and g['actualQuality'] is None
        src = Image.open(ROOT / source)
        src.load()
        framepath = BASE + '/' + f['file']
        frame = Image.open(ROOT / framepath)
        frame.load()
        assert src.mode == 'RGBA' and src.size == (1254, 1254)
        assert frame.mode == 'RGBA' and frame.size == (1344, 1344)
        assert sha(framepath) == f['sha256']
        core = frame.crop((45, 45, 1299, 1299))
        assert core.convert('RGB').tobytes() == src.convert('RGB').tobytes(), 'RGB changed'
        expected_alpha = src.getchannel('A').point(lambda alpha: alpha if alpha > 8 else 0)
        assert core.getchannel('A').tobytes() == expected_alpha.tobytes(), 'Unexpected alpha transform'
        for box in [(0, 0, 1344, 45), (0, 1299, 1344, 1344), (0, 45, 45, 1299), (1299, 45, 1344, 1299)]:
            padding = frame.crop(box)
            assert padding.tobytes() == bytes(padding.width * padding.height * 4), 'Padding not zero RGBA'
        rect = amap['frames'][index]['rect']
        x, y, width, height = rect
        assert rect == f['atlasRectTopLeft'] and width == height == 1344
        assert atlas.crop((x, y, x + width, y + height)).tobytes() == frame.tobytes()
        assert f['registration']['sourceOffset'] == [45, 45] and f['registration']['sourceScale'] == 1
        assert f['registration']['perFrameTranslation'] == [0, 0] and f['registration']['anchorTopLeft'] == [706, 1232]
        hist = src.getchannel('A').histogram()
        rows.append(dict(frame=index + 1, native=source, nativeSha256=sha(source), delivery=framepath,
            deliverySha256=sha(framepath), nativeBytes=(ROOT / source).stat().st_size,
            deliveryBytes=(ROOT / framepath).stat().st_size, alpha1To8ClearedPixels=sum(hist[1:9]),
            nativeRGBUnchanged=True, cleanedAlphaExactlyMatches=True, zeroRGBAPaddingOnly=True,
            atlasSliceByteExact=True, ICCOrSRGBTagged=bool(src.info.get('icc_profile') or 'srgb' in src.info)))
        frames.append(frame.tobytes())
    assert len(set(caches)) == len(set(frames)) == 6
    gifs = []
    for theme in ['light', 'dark']:
        for size in [512, 128]:
            file = BASE + f'/previews/attack-{theme}-{size}.gif'
            with Image.open(ROOT / file) as image:
                assert image.size == (size, size) and image.n_frames == 6
                actual = []
                for index in range(image.n_frames):
                    image.seek(index)
                    actual.append(image.info['duration'])
                assert actual == DURATIONS and image.info['loop'] == 0
            gifs.append(dict(path=file, sha256=sha(file), bytes=(ROOT / file).stat().st_size,
                durationsMs=actual, totalDurationMs=sum(actual), previewRepeats=True, actionLoop=False))
    page = ROOT / BASE / 'previews/index.html'
    page_text = page.read_text(encoding='utf-8')
    links = re.findall(r'(?:href|src)=[\"\x27]([^\"\x27]+)[\"\x27]', page_text)
    assert all((page.parent / unquote(html.unescape(link))).is_file() for link in links)
    assert 'requestAnimationFrame' in page_text and 't<640' in page_text and 't>=240' in page_text
    expected_atlas=Image.new('RGBA',(4080,2720))
    for i, frame in enumerate(frames):
        expected_atlas.paste(Image.frombytes('RGBA',(1344,1344),frame),(8+i%3*1360,8+i//3*1360))
    assert atlas.tobytes()==expected_atlas.tobytes(), 'Full atlas including transparent gutters changed'
    atlas_bytes = (ROOT / BASE / 'atlas.png').stat().st_size
    report = dict(entityId=EID, actionId='attack', recordedAt=datetime.now(timezone.utc).isoformat(),
        animation=BASE + '/animation.json', animationSha256=sha(BASE + '/animation.json'),
        rows=rows, sourceCount=6, distinctSourceCachePaths=6, distinctOutputPixelHashes=6,
        allProtectedProvenanceHashesUnchanged=True, classic180HashesUnchanged=True, fullAtlasAndGuttersPixelExact=True, technicalErrors=0, newBuiltinGenerationsThisBatch=7, selectedSources=6, diagnosedUnusedOriginalFrame4Retained=True, otherZhangFeiActionsUnchanged=True, generationCallsDuringPackaging=0,
        transformations='Only alpha<=8 to0 with RGB unchanged, then45px zeroRGBA padding. No fitting, translation, scale, mirroring, rotation or warp.',
        atlas=dict(path=BASE + '/atlas.png', sha256=sha(BASE + '/atlas.png'), dimensions=[4080, 2720],
            bytes=atlas_bytes, rgba8UncompressedBytes=4080 * 2720 * 4, noExtrusion=True,
            runtimeFilteringCompressionAndMaxTextureSizeNotValidated=True),
        gifs=gifs, htmlStaticLinksVerified=len(links), singleShotHTMLRuntimeActuallyExecuted=False,
        originalSpeedMotionAcceptance=False, postPackageVisualObservation=PREFIX + '-post-package-visual-observation.json',
        warningCount=len(animation['warnings']), warningIds=[w['id'] for w in animation['warnings']],
        status='candidate_pending_user_review', userReviewConfirmed=False, unityValidation='not_started', unityValidatedActions=0)
    write(PREFIX + '-final-verification.json', report)
    qa = read(PREFIX + '-candidate.json')
    qa.update(finalTechnicalVerification=PREFIX + '-final-verification.json',
        postPackageVisualObservation=PREFIX + '-post-package-visual-observation.json',
        unityValidatedActions=0,
        visualReview='Actually tools.view_image inspected accepted native/formal master, all-six native light/dark contact, native1:1 boot grid, and exported512/128 light/dark contacts. Original-speed user action review and Unity verification remain pending; no GUI/browser used.')
    qa['technicalChecks'].update(nativeRGBUnchanged=True, zeroTransparentPaddingVerified=True, separateTimingAndEventsFilesVerified=True)
    write(PREFIX + '-candidate.json', qa)
    review = read(REC + '/review-zhangfei-attack-items.json')
    review['actions'][0].update(finalTechnicalVerification=PREFIX + '-final-verification.json',
        postPackageVisualObservation=PREFIX + '-post-package-visual-observation.json', unityValidatedActions=0)
    review['unityValidatedActions'] = 0
    write(REC + '/review-zhangfei-attack-items.json', review)
    print(json.dumps(dict(verification=PREFIX + '-final-verification.json', sha256=sha(PREFIX + '-final-verification.json'),
        animationSha256=report['animationSha256'], atlasSha256=sha(BASE + '/atlas.png'),
        sourceCount=6, warnings=report['warningCount'], userReviewConfirmed=False, unityValidatedActions=0), ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
