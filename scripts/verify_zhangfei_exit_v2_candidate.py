"""Read-only pixel/provenance verification of ZhangFei exit; updates own QA only."""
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
BASE = f'delivery/animations/{EID}/front3q/exit-v2'
PREFIX = 'qa/continuation-20261127/zhangfei-exit-v2'
REC = 'records/continuation-20261127'
DURATIONS = [80, 80, 80, 80, 80, 160]

def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()

def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8-sig'))

def write(path, data):
    (ROOT / path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def main():
    animation = read(BASE + '/animation.json')
    plan = read(REC + '/zhangfei-exit-v2-selected-plan.json')
    measure = read(PREFIX + '-native-measurements.json')
    observation = read(PREFIX + '-delivery-observation.json')
    assert observation['actuallyViewed'] and observation['outputContactsActuallyViewed']
    assert animation['frameCount'] == 6 and animation['durationsMs'] == DURATIONS
    assert animation['totalDurationMs'] == 560 and animation['loop'] is False
    assert animation['anchorTopLeft'] == [706, 1232]
    assert animation['events'] == [{'name': 'custom:leave', 'atMs': 400}]
    assert animation['userReviewConfirmed'] is False and animation['unityValidation'] == 'not_started'
    assert read(BASE + '/timing.json')['frameStartsMs'] == [0, 80, 160, 240, 320, 400]
    assert read(BASE + '/events.json')['eventAtFrameIndex'] == 5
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
    refs = read(REC + '/zhangfei-exit-v2-reference-list.json')
    frames, caches, rows, cache_probes = [], [], [], []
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
        assert len(g['references']) == (3 if index == 4 else 1)
        for actualref in g['references']:
            assert actualref['sha256'] == sha(actualref['path']) and actualref['actuallyAttached'] and actualref['actuallyViewedBeforeCall']
        assert expected_ref['sha256'] == sha(expected_ref['path'])
        assert expected_ref['actuallyAttached'] and expected_ref['actuallyViewedBeforeCall']
        assert g['submittedParameters'] == {'transparent_background': True, 'referenced_image_paths': [actualref['absolutePath'] for actualref in g['references']]}
        assert receipt['captureSameExec'] and receipt['frame'] == index + 1 and receipt['target'] == source
        assert receipt['nativeCacheFile'] == g['evidence']['nativeCacheFile']
        successful_calls = []
        callpattern = 'zhangfei-exit-v2-native-frame-05-call*.json' if index == 4 else f'zhangfei-exit-native-frame-{index + 1:02d}-call*.json'
        for callpath in (ROOT / REC).glob(callpattern):
            call = read(callpath.relative_to(ROOT).as_posix())
            if call.get('success') is True:
                successful_calls.append((callpath.relative_to(ROOT).as_posix(), call))
        assert len(successful_calls) == 1
        callpath, call = successful_calls[0]
        assert call['source'] == source and call.get('sourceSha256', call.get('sha256')) == g['sha256']
        assert call['receipt'] == g['evidence']['receipt']
        if index == 4:
            assert g['referenceInputRecord'] == p['referenceInputRecord']
            assert receipt['actualArguments']['referenced_image_paths'] == [ref['absolutePath'] for ref in g['references']]
        else:
            assert call['referenceInputRecord'] == p['referenceInputRecord']
        # Host caches are historical capture locations, not required project
        # files. A clone must verify from its saved source and success receipt.
        cache = Path(receipt['nativeCacheFile'])
        cache_hash, cache_error = None, None
        try:
            if cache.is_file():
                cache_hash = hashlib.sha256(cache.read_bytes()).hexdigest()
        except OSError as error:
            cache_error = type(error).__name__
        cache_probes.append(dict(frame=index + 1, historicalNativeCacheFile=str(cache),
            currentCacheSha256=cache_hash, currentCacheMatchesSavedSource=cache_hash == g['sha256'],
            probeError=cache_error, savedSuccessCall=callpath, savedSuccessCallSha256=sha(callpath),
            savedSourceAndCaptureReceiptVerified=True, hostCacheRequiredForReproduction=False))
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
            file = BASE + f'/previews/exit-{theme}-{size}.gif'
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
    assert 'requestAnimationFrame' in page_text and 't<560' in page_text and 't>=400' in page_text
    atlas_bytes = (ROOT / BASE / 'atlas.png').stat().st_size
    report = dict(entityId=EID, actionId='exit', recordedAt=datetime.now(timezone.utc).isoformat(),
        animation=BASE + '/animation.json', animationSha256=sha(BASE + '/animation.json'),
        rows=rows, sourceCount=6, distinctSourceCachePaths=6, distinctOutputPixelHashes=6,
        currentHostCacheProbes=cache_probes,
        currentHostCachesMatchingSavedSources=sum(p['currentCacheMatchesSavedSource'] for p in cache_probes),
        verificationUsesProjectSourcesAndSavedCaptureReceipts=True, historicalHostCachesRequired=False,
        allProtectedProvenanceHashesUnchanged=True, newBuiltinGenerationsThisBatch=1, reusedSuccessfulNativeFrames=[1,2,3,4,6], generationCallsDuringPackaging=0,
        transformations='Only alpha<=8 to0 with RGB unchanged, then45px zeroRGBA padding. No fitting, translation, scale, mirroring, rotation or warp.',
        atlas=dict(path=BASE + '/atlas.png', sha256=sha(BASE + '/atlas.png'), dimensions=[4080, 2720],
            bytes=atlas_bytes, rgba8UncompressedBytes=4080 * 2720 * 4, noExtrusion=True,
            runtimeFilteringCompressionAndMaxTextureSizeNotValidated=True),
        gifs=gifs, htmlStaticLinksVerified=len(links), singleShotHTMLRuntimeActuallyExecuted=False,
        originalSpeedMotionAcceptance=False, postPackageVisualObservation=PREFIX + '-delivery-observation.json',
        warningCount=len(animation['warnings']), warningIds=[w['id'] for w in animation['warnings']],
        status='candidate_pending_user_review', userReviewConfirmed=False, unityValidation='not_started', unityValidatedActions=0)
    write(PREFIX + '-final-verification.json', report)
    qa = read(PREFIX + '-candidate.json')
    qa.update(finalTechnicalVerification=PREFIX + '-final-verification.json',
        postPackageVisualObservation=PREFIX + '-delivery-observation.json',
        unityValidatedActions=0,
        visualReview='Actually tools.view_image inspected accepted native/formal master, all-six native light/dark contact, native1:1 boot grid, and exported512/128 light/dark contacts. Original-speed user action review and Unity verification remain pending; no GUI/browser used.')
    qa['technicalChecks'].update(nativeRGBUnchanged=True, zeroTransparentPaddingVerified=True, separateTimingAndEventsFilesVerified=True)
    write(PREFIX + '-candidate.json', qa)
    review = read(REC + '/review-zhangfei-exit-v2-items.json')
    review['actions'][0].update(finalTechnicalVerification=PREFIX + '-final-verification.json',
        postPackageVisualObservation=PREFIX + '-delivery-observation.json', unityValidatedActions=0)
    review['unityValidatedActions'] = 0
    write(REC + '/review-zhangfei-exit-v2-items.json', review)
    original_plan=read(plan['originalV1Plan'])
    assert sha(plan['originalV1Plan'])==plan['originalV1PlanSha256']
    for index,(selected,original) in enumerate(zip(plan['frames'],original_plan['frames'])):
        if index==4:assert selected['source'].endswith('frame-05-v2.png')
        else:assert selected==original
    review=read(REC+'/review-zhangfei-exit-v2-items.json')
    assert review['supersededReviewItems']==[dict(item=dict(animation='delivery/animations/classic-sanguo-zhangfei/front3q/exit/animation.json'))]
    assert animation['actionId']=='exit' and animation['contractActionId']=='anim-classic-sanguo-zhangfei-portrait-exit' and animation['releaseBlockerCount']==0
    assert len(refs['frames'][4]['references'])==3
    warnings=animation['warnings']
    lines=['# 张飞退场候选：全部WARN原文','','每条保留发布QA中的id/value/threshold/files。共'+str(len(warnings))+'条，其中发布阻塞'+str(animation['releaseBlockerCount'])+'条。']
    for w in warnings:lines += ['', '```json',json.dumps(w,ensure_ascii=False,indent=2),'```']
    (ROOT/REC/'zhangfei-exit-v2-warnings.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    frozen=[]
    for oldaction in ['idle','hurt','exit']:
        oldowned=read(REC+f'/zhangfei-{oldaction}-owned-files.json')
        for row in oldowned['files']:assert sha(row['path'])==row['sha256']
        frozen.append(dict(action=oldaction,allOldOwnedFileHashesUnchanged=True))
    report.update(version=2,onlySelectedFrame5Changed=True,originalV1PlanSHAUnchanged=True,supersededV1PreservedDiagnostic=True,newCorrectionCount=1,otherFiveSuccessfulSourcesReused=True,correctionComparison=read(PREFIX+'-manual-observation.json')['correctionComparison'],frozenPriorPackages=frozen,releaseReady=False,releaseBlockerCount=animation['releaseBlockerCount'],warnings=warnings,minimumVisibleMarginPx=min(min(r['visibleMarginsLTRBPx']) for r in measure['frames'][1:]),allSixMarginsAtLeast24Px=all(min(r['visibleMarginsLTRBPx'])>=24 for r in measure['frames'][1:]),sourceAnchorTopLeft=[661,1187],anchorTopLeft=[706,1232],gitTouched=False,allGameArtComplete=False)
    write(PREFIX + '-final-verification.json', report)
    print(json.dumps(dict(verification=PREFIX + '-final-verification.json', sha256=sha(PREFIX + '-final-verification.json'),
        animationSha256=report['animationSha256'], atlasSha256=sha(BASE + '/atlas.png'),
        sourceCount=6, warnings=report['warningCount'], userReviewConfirmed=False, unityValidatedActions=0), ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
