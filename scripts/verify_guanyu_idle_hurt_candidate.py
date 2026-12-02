"""Independent read-only checks for own GuanYu idle/hurt exports; writes only own final audit."""
import hashlib
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote
from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[1]
REC = 'records/continuation-20261127'
QA = 'qa/continuation-20261127'
MASTER = 'classic-expansion-20261129/guanyu-master-v1/source.png'
FORMAL = 'classic-expansion-20261129/guanyu-master-v1/master.png'
STATUS = 'candidate_pending_user_review'
AUDIT = f'{REC}/guanyu-idle-hurt-final-audit.json'
SPECS = {
    'idle': dict(durations=[500, 420, 180, 500], loop=True, events=[]),
    'hurt': dict(durations=[70, 90, 100, 140], loop=False, events=[dict(name='custom:recoil', atMs=160)]),
}


def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8-sig'))


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def loaded(path):
    with Image.open(ROOT / path) as image:
        image.load()
        return image.copy()


def preview(frame, color, size):
    back = Image.new('RGBA', frame.size, color)
    back.alpha_composite(frame)
    return back.convert('RGB').resize((size, size), Image.Resampling.LANCZOS)


def verify_action(action):
    spec = SPECS[action]
    base = f'delivery/animations/classic-sanguo-guanyu/front3q/{action}'
    manifest = read(base + '/animation.json')
    atlasmeta = read(base + '/atlas.json')
    report = read(f'{QA}/guanyu-{action}-candidate.json')
    refs = read(f'{REC}/guanyu-{action}-reference-list.json')
    review = read(f'{REC}/review-guanyu-{action}-items.json')['actions'][0]
    plan = read(f'{REC}/guanyu-{action}-native-plan.json')
    contract = next(x for x in read('animations/action-contract.json')['actions'] if x['id'] == manifest['contractActionId'])
    assert contract['designSpecification']['targetDurationMs'] == sum(spec['durations'])
    assert contract['designSpecification']['targetFrames'] == 4
    assert contract['designSpecification']['events'] == spec['events']
    for doc in [manifest, report, review]:
        assert doc['status'] == doc['artAcceptance'] == STATUS
        assert doc['userReviewConfirmed'] is False and doc['unityValidation'] == 'not_started'
        assert doc['durationsMs'] == spec['durations']
        assert doc['totalDurationMs'] == sum(spec['durations'])
        assert doc['loop'] == spec['loop'] and doc['events'] == spec['events']
        assert doc['frameCount'] == 4
    assert manifest['anchorTopLeft'] == [657, 1270]
    assert manifest['approvedMaster']['file'] == FORMAL and manifest['approvedMaster']['sha256'] == sha(FORMAL)
    assert manifest['actualNativeMaster']['file'] == MASTER and manifest['actualNativeMaster']['sha256'] == sha(MASTER)
    assert report['animationSha256'] == review['animationSha256'] == sha(base + '/animation.json')
    assert manifest['generationPlanSha256'] == sha(manifest['generationPlan'])
    assert len(refs['frames']) == len(report['perFrameActualReferences']) == 4
    assert refs['frames'] == report['perFrameActualReferences']
    frames, native_hashes, pixel_hashes, rows = [], [], [], []
    atlas_expected = Image.new('RGBA', (2720, 2720))
    for i, entry in enumerate(manifest['frames']):
        original = plan['frames'][i]
        source = original['source']
        generation = read(source + '.generation.json')
        reference_input = read(original['referenceInputRecord'])
        ref = refs['frames'][i]
        assert entry['durationMs'] == spec['durations'][i] and entry['startMs'] == sum(spec['durations'][:i])
        assert entry['source']['sha256'] == generation['sha256'] == ref['outputSourceSha256'] == sha(source)
        assert generation['promptSha256'] == ref['promptSha256'] == sha(original['prompt'])
        assert generation['actualPrompt'] == (ROOT / original['prompt']).read_text(encoding='utf-8')
        assert generation['references'] == reference_input['referenceImages'] == ref['references']
        assert generation['submittedParameters'] == ref['submittedParameters'] == dict(transparent_background=True, referenced_image_paths=[str(ROOT / MASTER)])
        assert len(ref['references']) == 1 and ref['referenceComposite'] is None
        actual = ref['references'][0]
        assert actual['path'] == MASTER and actual['sha256'] == sha(MASTER)
        assert actual['actuallyViewedBeforeCall'] and actual['actuallyAttached'] and actual['sourceApproval'] == 'accepted_master_identity'
        assert ref['receiptSha256'] == sha(ref['receipt'])
        assert ref['generationRecordSha256'] == sha(source + '.generation.json')
        receipt = read(ref['receipt'])
        assert sha(Path(receipt['nativeCacheFile'])) == sha(source)
        native = loaded(source)
        assert native.mode == 'RGBA' and native.size == (1254, 1254)
        native_hashes.append(sha(source))
        pixel_hashes.append(hashlib.sha256(native.tobytes()).hexdigest())
        expected = native.copy()
        expected.putalpha(native.getchannel('A').point(lambda value: value if value > 8 else 0))
        padded = Image.new('RGBA', (1344, 1344))
        padded.paste(expected, (45, 45))
        output_path = base + '/' + entry['file']
        exported = loaded(output_path)
        assert exported.mode == 'RGBA' and exported.size == (1344, 1344)
        assert exported.tobytes() == padded.tobytes()
        assert entry['sha256'] == sha(output_path)
        assert entry['registration'] == dict(sourceOffset=[45, 45], sourceScale=1, perFrameTranslation=[0, 0], perFrameTrim=False, alphaCleanupThresholdInclusive=8, anchorTopLeft=[657, 1270], pivotNormalizedBottomLeft=[657/1344, 1-1270/1344])
        x, y = 8 + i % 2 * 1360, 8 + i // 2 * 1360
        assert entry['atlasRectTopLeft'] == [x, y, 1344, 1344]
        assert entry['atlasRectBottomLeft'] == [x, 2720-y-1344, 1344, 1344]
        assert atlasmeta['frames'][i]['rect'] == entry['atlasRectTopLeft']
        assert atlasmeta['frames'][i]['unityRectBottomLeft'] == entry['atlasRectBottomLeft']
        atlas_expected.paste(padded, (x, y))
        frames.append(exported)
        rows.append(dict(frame=i+1, source=source, sourceSha256=sha(source), delivery=output_path, deliverySha256=sha(output_path), actualReference=MASTER, referenceSha256=sha(MASTER), pixelExact=True))
    assert len(set(native_hashes)) == len(set(pixel_hashes)) == 4
    atlas = loaded(base + '/atlas.png')
    assert atlas.mode == 'RGBA' and atlas.size == (2720, 2720) and atlas.tobytes() == atlas_expected.tobytes()
    assert atlasmeta['sha256'] == review['sha256'] == sha(base + '/atlas.png')
    assert atlasmeta['rotation'] is False and atlasmeta['trim'] is False
    gif_checks = []
    big_contact = loaded(base + '/previews/contact-light-dark.png')
    small_contact = loaded(base + '/previews/contact-128-light-dark.png')
    assert big_contact.size == (2048, 1100) and small_contact.size == (512, 320)
    for theme_index, (theme, color) in enumerate([('light', '#eee6d4'), ('dark', '#123c36')]):
        for size in [512, 128]:
            file = base + f'/previews/{action}-{theme}-{size}.gif'
            durations, gif_hashes, means = [], [], []
            with Image.open(ROOT / file) as gif:
                assert gif.size == (size, size) and gif.n_frames == 4 and gif.info['loop'] == 0
                for i in range(4):
                    gif.seek(i)
                    shown = gif.convert('RGB')
                    durations.append(gif.info['duration'])
                    gif_hashes.append(hashlib.sha256(shown.tobytes()).hexdigest())
                    expected = preview(frames[i], color, size)
                    errors = ImageStat.Stat(ImageChops.difference(shown, expected)).mean
                    assert max(errors) < 10, (file, i, errors)
                    means.append(errors)
                    contact = big_contact if size == 512 else small_contact
                    y = theme_index * (550 if size == 512 else 160)
                    assert contact.crop((i*size, y, (i+1)*size, y+size)).tobytes() == expected.tobytes()
            assert durations == spec['durations'] and len(set(gif_hashes)) == 4
            gif_checks.append(dict(file=file, sha256=sha(file), frameCount=4, durationsMs=durations, expectedSequenceMeanRGBErrors=means, previewRepeats=True, clipLoop=spec['loop']))
    page = ROOT / base / 'previews/index.html'
    text = page.read_text(encoding='utf-8')
    links = re.findall(r'(?:href|src)=[\"\x27]([^\"\x27]+)[\"\x27]', text)
    assert all((page.parent / unquote(html.unescape(link))).is_file() for link in links)
    assert f'const durations={json.dumps(spec["durations"])},total={sum(spec["durations"])},events={json.dumps(spec["events"])}' in text
    assert 'Array.from({length:4}' in text and 'if(t<total)requestAnimationFrame(tick)' in text
    metadata = sorted((ROOT / base).rglob('*.processing.json'))
    for path in metadata:
        doc = read(path)
        assert doc['sha256'] == sha(doc['file'])
        assert doc['artAcceptance'] == STATUS and doc['userReviewConfirmed'] is False
    delivery_observation = read(f'{QA}/guanyu-{action}-delivery-observation.json')
    assert delivery_observation['actuallyViewed512And128LightDarkContacts'] is True
    assert delivery_observation['wholeActionOriginalSpeedPlaybackActuallyViewed'] is False
    return dict(action=action, animation=base+'/animation.json', animationSha256=sha(base+'/animation.json'), items=1, sourceCount=4, frameCount=4, durationsMs=spec['durations'], totalDurationMs=sum(spec['durations']), loop=spec['loop'], events=spec['events'], fullFrameRGBAExact=True, completeAtlasRGBAExactIncludingTransparentGutters=True, root=[657,1270], allActualReferencesAndPromptHashesVerified=True, sourceNativeAndPixelHashesDistinct=True, gifChecks=gif_checks, staticContactCellsPixelExact=True, htmlStaticLinkCount=len(links), processingMetadataCount=len(metadata), frameChecks=rows, warningCount=len(manifest['warnings']), status=STATUS, userReviewConfirmed=False, unityValidation='not_started')


def main():
    audit = read(AUDIT)
    protected = audit['protectedClassicFiles'] + audit['protectedNativeFiles']
    for record in protected:
        assert sha(record['path']) == record['sha256'], record['path']
    journal = read(f'{REC}/guanyu-idle-hurt-resume.json')
    assert len(journal['verifiedFrames']) == 8 and len(journal['attempts']) == 8
    assert journal['verificationHistory'] and any(not x.get('sourceExists') for x in journal['verificationHistory'][0]['verifiedFrames'])
    assert all(x['sourceExists'] and x['receiptExists'] and x['confirmedSuccess'] for x in journal['verifiedFrames'])
    checks = [verify_action(action) for action in SPECS]
    audit.update(verifiedAt=datetime.now(timezone.utc).isoformat(), independentVerifier='scripts/verify_guanyu_idle_hurt_candidate.py', independentVerifierSha256=sha('scripts/verify_guanyu_idle_hurt_candidate.py'), actions=checks, technicalErrors=0, protectedClassicHashesUnchanged=True, protectedNativeHashesUnchanged=True, resumeVerifiedSources=8, priorResumeSnapshotPreserved=True, newAiCalls=0, newAcceptedActions=0, items=2, noGitOrGlobalIndexMutation=True, originalSpeedPlaybackActuallyViewed=False, allGameArtComplete=False, userReviewConfirmed=False, unityValidation='not_started')
    (ROOT / AUDIT).write_text(json.dumps(audit, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(audit=AUDIT, sha256=sha(AUDIT), actions=[dict(action=x['action'], frames=x['frameCount'], totalDurationMs=x['totalDurationMs']) for x in checks], protectedClassicFileCount=audit['protectedClassicFileCount'], protectedNativeFileCount=len(audit['protectedNativeFiles']), technicalErrors=0, items=2), ensure_ascii=False))


if __name__ == '__main__':
    main()
