"""Inspect/package GuiYanJianShi attack and exit native candidates; never grants acceptance."""
import argparse, hashlib, html, json, os, re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, unquote
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[1]
EID = 'collectible-f01-minion-06'
MASTER = 'art/characters/collectible-f01-minion-06-master-v1.png'
FORMAL = 'delivery/characters/collectible-f01-minion-06/master.png'
NATIVE = (1254, 1254)
CANVAS = (1344, 1344)
OFFSET = (45, 45)
ANCHOR = [675.5, 1266]
STATUS = 'candidate_pending_user_review'
SPECS = {a: dict(name=n, durations=d, phases=p, loop=l, events=[] if e is None else [e], event=e, eventFrame=f) for a, n, d, p, l, e, f in [('idle', '待机', [500, 420, 180, 500], ['rest', 'inhale', 'blink', 'exhale'], True, None, None), ('hurt', '受击', [70, 90, 100, 140], ['impact', 'recoil', 'ease', 'recover'], False, dict(name='custom:recoil', atMs=160), 2), ('enter', '出场', [80, 80, 80, 120, 100, 100], ['gather', 'prepare', 'present', 'reveal', 'collect', 'ready'], False, dict(name='custom:reveal', atMs=240), 3), ('attack', '攻击', [100, 140, 70, 90, 100, 140], ['ready', 'windup', 'strike', 'followthrough', 'retract', 'recover'], False, dict(name='hit', atMs=240), 2), ('exit', '退场', [80, 80, 80, 80, 80, 160], ['lower', 'prepare', 'acknowledge', 'farewell', 'collect', 'settle'], False, dict(name='custom:leave', atMs=400), 5)]}

def stamp():
    return datetime.now(timezone.utc).isoformat()

def read(p):
    return json.loads((ROOT / p).read_text(encoding='utf-8-sig'))

def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()

def rel(p):
    return p.resolve().relative_to(ROOT).as_posix()

def write(p, d):
    q = ROOT / p
    q.parent.mkdir(parents=True, exist_ok=True)
    q.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def font(size):
    return ImageFont.truetype(str(ROOT / 'delivery/fonts/NotoSansSC-Variable.ttf'), size)

def paths(action):
    prefix = f'qa/continuation-20261127/guiyanjianshi-{action}'
    version = 3 if (ROOT / f'records/continuation-20261127/guiyanjianshi-{action}-runtime-plan-v3.json').is_file() else 2
    runtime = f'records/continuation-20261127/guiyanjianshi-{action}-runtime-plan-v{version}.json'
    if (ROOT / runtime).is_file():
        prefix += f'-runtime-v{version}'
    return dict(plan=runtime if (ROOT / runtime).is_file() else f'records/continuation-20261127/guiyanjianshi-{action}-native-plan.json', prefix=prefix, source=f'animations/{EID}/front3q/{action}/source', output=f'delivery/animations/{EID}/front3q/{action}', measure=prefix + '-native-measurements.json', obs=prefix + '-manual-observation.json', qa=prefix + '-candidate.json', reg=prefix + '-registration.json', refs=f'records/continuation-20261127/guiyanjianshi-{action}-reference-list.json', refmd=f'records/continuation-20261127/guiyanjianshi-{action}-reference-list.md', review=f'records/continuation-20261127/review-guiyanjianshi-{action}-items.json', owned=f'records/continuation-20261127/guiyanjianshi-{action}-owned-files.json')

def protected(action):
    p = read(paths(action)['plan'])
    files = [paths(action)['plan'], p['sharedRootRegistration'], 'scripts/capture_guiyanjianshi_native.py']
    if p.get('sourceCaptureBirthPlan'):
        files += [p['sourceCaptureBirthPlan'], p['captureHelper']]
        for s in p.get('supersededSources', []):
            files += [s['path'], s['generationRecord']]
    for f in p['frames']:
        files += [f['source'], f['source'] + '.generation.json', f['prompt'], f['referenceInputRecord']]
        legacy_receipt = f"records/continuation-20261127/guiyanjianshi-{action}-native-frame-{f['frame']:02d}-imagegen-receipt.json"
        if (ROOT / legacy_receipt).is_file():
            files.append(legacy_receipt)
        files += [rel(q) for q in (ROOT / 'records/continuation-20261127').glob(f"guiyanjianshi-{action}-native-frame-{f['frame']:02d}-call*.json")]
        if (ROOT / (f['source'] + '.generation.json')).is_file():
            files += [read(f['source'] + '.generation.json')['evidence']['receipt']]
    files += [rel(q) for q in (ROOT / 'records/continuation-20261127').glob(f'guiyanjianshi-{action}-native-frame-*-v2-*.json')]
    return [dict(path=f, sha256=sha(f)) for f in sorted(set(files))]

def clean(im):
    im = im.copy()
    im.putalpha(im.getchannel('A').point(lambda v: 0 if v <= 8 else v))
    return im

def shown(im, color, size):
    b = Image.new('RGBA', im.size, color)
    b.alpha_composite(im)
    return b.convert('RGB').resize((size, size), Image.Resampling.LANCZOS)

def meta(file, operation, derived, **extra):
    write(file + '.processing.json', dict(file=file, sha256=sha(file), operation=operation, derivedFrom=derived, artAcceptance=STATUS, userReviewConfirmed=False, unityValidation='not_started', actualModel=None, actualQuality=None, **extra))

def inspect(action):
    ps = paths(action)
    spec = SPECS[action]
    plan = read(ps['plan'])
    pro = protected(action)
    N = len(plan['frames'])
    if (ROOT / ps['measure']).exists():
        assert read(ps['measure'])['protectedSourceHashes'] == pro
    contact = Image.new('RGB', (320 * (N + 1), 720))
    grid = Image.new('RGB', (920, 310 * (N + 1)), '#eee6d4')
    rows = []
    for i, path in enumerate([MASTER] + [f['source'] for f in plan['frames']]):
        im = Image.open(ROOT / path)
        im.load()
        assert im.size == NATIVE and im.mode == 'RGBA' and (im.format == 'PNG')
        a = im.getchannel('A')
        h = a.histogram()
        mask = a.point(lambda v: 255 if v > 8 else 0)
        box = mask.getbbox()
        assert box
        feet = []
        for side, roi in [('viewer-left-boot', (390, 1060, 550, 1250)), ('viewer-right-boot', (640, 1060, 870, 1250))]:
            bb = mask.crop(roi).getbbox()
            if bb:
                bottom = bb[3] + roi[1]
                band = mask.crop((roi[0], bottom - 7, roi[2], bottom)).getbbox()
                feet.append(dict(side=side, region=list(roi), soleBottomYExclusive=bottom, bottom7pxSupportXProxy=roi[0] + (band[0] + band[2]) / 2))
        margins = [box[0], box[1], 1254 - box[2], 1254 - box[3]]
        rows.append(dict(file=path, sha256=sha(path), canvas=list(im.size), mode=im.mode, visibleAlphaAbove8BBox=list(box), visibleMarginsLTRBPx=margins, rawNonzeroAlphaBBox=list(a.getbbox()), alpha1To8Pixels=sum(h[1:9]), fullyTransparentPixels=h[0], fullyOpaquePixels=h[255], alphaExtrema=list(a.getextrema()), colorEncodingTagged=bool(im.info.get('icc_profile') or 'srgb' in im.info), feet=feet, visibleEdgeContact=min(margins) == 0, requested24pxMarginSatisfied=min(margins) >= 24))
        fixed = clean(im)
        for ti, (color, ink) in enumerate([('#eee6d4', '#123c36'), ('#123c36', '#eee6d4')]):
            y = ti * 360
            contact.paste(color, (i * 320, y, (i + 1) * 320, y + 360))
            contact.paste(shown(fixed, color, 320), (i * 320, y))
            ImageDraw.Draw(contact).text((i * 320 + 8, y + 328), 'MASTER' if not i else f"{i} {spec['phases'][i - 1]} {spec['durations'][i - 1]}ms", font=font(15), fill=ink)
        y = i * 310
        grid.paste(shown(fixed, '#eee6d4', 1254).crop((180, 1030, 1100, 1254)), (0, y + 26))
        d = ImageDraw.Draw(grid)
        d.text((8, y + 3), 'MASTER | native1:1 boot crop' if not i else f"FRAME{i} {spec['phases'][i - 1]} | native1:1 boot crop", font=font(15), fill='#123c36')
        for gx in range(180, 1101, 20):
            x = gx - 180
            d.line((x, y + 26, x, y + 299), fill='#9ab2a3')
            if gx % 100 == 0:
                d.text((x + 2, y + 300), str(gx), font=font(10), fill='#123c36')
        for gy in range(1030, 1255, 20):
            yy = y + 26 + gy - 1030
            d.line((0, yy, 919, yy), fill='#9ab2a3')
            d.text((2, yy + 1), str(gy), font=font(10), fill='#123c36')
        for gy, color in [(1221, '#c24938'), (1202, '#7964ad')]:
            yy = y + 26 + gy - 1030
            d.line((0, yy, 919, yy), fill=color, width=2)
        for f in feet:
            x = f['bottom7pxSupportXProxy'] - 180
            yy = y + 26 + f['soleBottomYExclusive'] - 1031
            d.line((x - 8, yy, x + 8, yy), fill='#d82f21', width=3)
            d.line((x, yy - 7, x, yy + 6), fill='#d82f21', width=3)
    cp = ps['prefix'] + '-native-contact.png'
    gp = ps['prefix'] + '-native-foot-grid.png'
    contact.save(ROOT / cp)
    grid.save(ROOT / gp)
    derived = [dict(path=r['file'], sha256=r['sha256']) for r in rows]
    for f in [cp, gp]:
        meta(f, 'technical_alpha8_composite_or_native1to1_boot_crop_grid_only_no_native_mutation', derived, notDeliveryArt=True, newAiCalls=0)
    write(ps['measure'], dict(entityId=EID, actionId=action, recordedAt=stamp(), frames=rows, contact=cp, bootGrid=gp, protectedSourceHashes=pro, technicalMeasurementsOnly=True, sourceAnchorTopLeft=[630.5, 1221], anchorTopLeft=ANCHOR, sourceOffset=list(OFFSET), sourceScale=1, perFrameTranslation=[0, 0], footProxyCaveat='Fixed native boot-only regions. The travelling swordsman stands on two jade-gold boots; sword sheath, bag tassels, scarf and robe are excluded from ground. Bottom7px contour proxies are observations, never permission to align or transform artwork. The frozen root uses this actor bottom6px support measurement.', userReviewConfirmed=False, unityValidation='not_started'))
    print(json.dumps(dict(action=action, measure=ps['measure'], contact=cp, bootGrid=gp, margins=[r['visibleMarginsLTRBPx'] for r in rows[1:]])))

def package(action):
    ps = paths(action)
    spec = SPECS[action]
    plan = read(ps['plan'])
    m = read(ps['measure'])
    obs = read(ps['obs'])
    dur = spec['durations']
    total = sum(dur)
    N = len(plan['frames'])
    assert obs['actuallyInspectedNativeContactAndBootGrid'] and obs['anchorTopLeft'] == ANCHOR and (protected(action) == m['protectedSourceHashes'])
    assert not (ROOT / ps['output']).exists() and (not (ROOT / ps['qa']).exists())
    c = next((x for x in read('animations/action-contract.json')['actions'] if x['id'] == f'anim-{EID}-portrait-{action}'))
    ds = c['designSpecification']
    assert ds['targetFrames'] == N and ds['targetDurationMs'] == total and (ds['events'] == spec['events']) and (ds['kind'] == ('cycle' if spec['loop'] else 'oneshot'))
    assert c['approvedMaster']['file'] == FORMAL and c['approvedMaster']['sha256'] == sha(FORMAL) and (plan['approvedMaster']['sha256'] == sha(MASTER))
    warnings = list(obs['warnings'])
    frames = []
    entries = []
    refs = []
    sources = []
    for f, mm in zip(plan['frames'], m['frames'][1:]):
        src = f['source']
        g = read(src + '.generation.json')
        ri = read(f['referenceInputRecord'])
        rc = read(g['evidence']['receipt'])
        rr = g['references']
        assert g['entityId'] == EID and g['actionId'] == action and (g['frame'] == f['frame']) and (g['sha256'] == sha(src) == mm['sha256'])
        promptText = (ROOT / f['prompt']).read_text(encoding='utf-8')
        assert g['actualPrompt'] == (promptText.strip() if g.get('submittedPromptWhitespaceTrimmed') else promptText) and g['promptSha256'] == sha(f['prompt'])
        assert sha(g['generationPlan']) == g['generationPlanSha256'] and g['references'] == ri['referenceImages'] and (len(rr) in [1, 2]) and (rr[0]['path'] == MASTER) and (rr[0]['sha256'] == sha(MASTER))
        assert all((r['actuallyViewedBeforeCall'] and r['actuallyAttached'] and (sha(r['path']) == r['sha256']) for r in rr))
        if len(rr) == 2:
            if f.get('editTarget'):
                assert rr[1]['path'] == f['editTarget']
                assert g.get('editTarget', rr[1]) == rr[1]
                assert rr[1]['path'] == f"animations/{EID}/front3q/{action}/source/frame-{f['frame']:02d}-v1.png"
            else:
                assert rr[1]['path'] == f"animations/{EID}/front3q/idle/source/frame-01-v1.png"
                assert rr[1]['sourceApproval'] == 'accepted_idle_sequence_source'
        assert g['submittedParameters'] == dict(transparent_background=True, referenced_image_paths=[r['absolutePath'] for r in rr]) and rc['captureSameExec'] and (rc['target'] == src)
        assert g['actualModel'] is None and g['actualQuality'] is None and (mm['fullyTransparentPixels'] > 0) and (mm['fullyOpaquePixels'] > 0)
        if not mm['requested24pxMarginSatisfied']:
            warnings.append(dict(id='native_visible_margin_below_requested24', frame=f['frame'], severity='release_blocker' if mm['visibleEdgeContact'] else 'review_required', value=mm['visibleMarginsLTRBPx'], files=[src], note='Raw source retained. Padding does not restore any off-canvas weapon or body pixels. No art acceptance.'))
        if not mm['colorEncodingTagged']:
            warnings.append(dict(id='source_color_encoding_unverified', frame=f['frame'], value='Native has no ICC/sRGB tag; no verified sRGB claim.', files=[src]))
        im = Image.open(ROOT / src)
        im.load()
        fixed = clean(im)
        out = Image.new('RGBA', CANVAS)
        out.paste(fixed, OFFSET)
        assert out.crop((45, 45, 1299, 1299)).tobytes() == fixed.tobytes()
        frames.append(out)
        s = dict(path=src, sha256=sha(src), generationRecord=src + '.generation.json', generationRecordSha256=sha(src + '.generation.json'), nativePixelHash=hashlib.sha256(im.tobytes()).hexdigest(), phase=f['phase'], measurement=mm, alphaCleanupChangedPixelCount=mm['alpha1To8Pixels'])
        sources.append(s)
        refs.append(dict(frame=f['frame'], phase=f['phase'], deliveryFrame=ps['output'] + f"/frames/frame-{f['frame'] - 1:02d}.png", deliveryFrameAbsolutePath=str(ROOT / ps['output'] / f"frames/frame-{f['frame'] - 1:02d}.png"), outputSource=src, outputSourceAbsolutePath=str(ROOT / src), outputSourceSha256=sha(src), prompt=f['prompt'], promptAbsolutePath=str(ROOT / f['prompt']), promptSha256=sha(f['prompt']), references=rr, submittedParameters=g['submittedParameters'], referenceInputRecord=f['referenceInputRecord'], generationRecord=src + '.generation.json', receipt=g['evidence']['receipt'], referenceComposite=None))
    assert len({s['sha256'] for s in sources}) == N and len({s['nativePixelHash'] for s in sources}) == N
    output = ROOT / ps['output']
    (output / 'frames').mkdir(parents=True)
    cols = 2 if N == 4 else 3
    atlas = Image.new('RGBA', (1360 * cols, 2720))
    pivot = [ANCHOR[0] / 1344, 1 - ANCHOR[1] / 1344]
    for i, (f, s) in enumerate(zip(frames, sources)):
        file = ps['output'] + f'/frames/frame-{i:02d}.png'
        f.save(ROOT / file)
        x, y = (8 + i % cols * 1360, 8 + i // cols * 1360)
        atlas.paste(f, (x, y))
        entry = dict(frameIndex=i, file=f'frames/frame-{i:02d}.png', sha256=sha(file), phase=spec['phases'][i], durationMs=dur[i], startMs=sum(dur[:i]), atlasRectTopLeft=[x, y, 1344, 1344], atlasRectBottomLeft=[x, 2720 - y - 1344, 1344, 1344], source=s, registration=dict(sourceOffset=list(OFFSET), sourceScale=1, perFrameTranslation=[0, 0], perFrameTrim=False, alphaCleanupThresholdInclusive=8, anchorTopLeft=ANCHOR, pivotNormalizedBottomLeft=pivot))
        entries.append(entry)
        meta(file, 'uniform_alpha_le8_cleanup_then45px_transparent_padding_only', [s], canvas=list(CANVAS), upscaled=False, sourceOffset=list(OFFSET), sourceScale=1)
    af = ps['output'] + '/atlas.png'
    atlas.save(ROOT / af)
    with Image.open(ROOT / af) as check:
        for f, e in zip(frames, entries):
            x, y, w, h = e['atlasRectTopLeft']
            assert check.crop((x, y, x + w, y + h)).tobytes() == f.tobytes()
    derived = [dict(path=ps['output'] + '/' + e['file'], sha256=e['sha256']) for e in entries]
    meta(af, f'{cols}x2_fixed_canvas_atlas_no_trim_no_rotate_no_scale', derived)
    write(ps['output'] + '/atlas.json', dict(file='atlas.png', sha256=sha(af), canvas=[1360 * cols, 2720], columns=cols, rows=2, coordinateOrigin='top-left', outerPaddingPixels=8, innerGapPixels=16, extrusionPixels=0, rotation=False, trim=False, frames=[dict(frameIndex=e['frameIndex'], rect=e['atlasRectTopLeft'], unityRectBottomLeft=e['atlasRectBottomLeft'], pivotNormalizedBottomLeft=pivot) for e in entries]))
    (output / 'previews').mkdir()
    gifs = []
    contact = Image.new('RGB', (512 * N, 1100))
    small = Image.new('RGB', (128 * N, 320))
    for ti, (theme, color, ink) in enumerate([('light', '#eee6d4', '#123c36'), ('dark', '#123c36', '#eee6d4')]):
        contact.paste(color, (0, ti * 550, 512 * N, (ti + 1) * 550))
        small.paste(color, (0, ti * 160, 128 * N, (ti + 1) * 160))
        for size in [512, 128]:
            images = [shown(f, color, size) for f in frames]
            file = ps['output'] + f'/previews/{action}-{theme}-{size}.gif'
            images[0].save(ROOT / file, save_all=True, append_images=images[1:], duration=dur, loop=0, disposal=2, optimize=False)
            with Image.open(ROOT / file) as check:
                assert check.n_frames == N
                actual = []
                for i in range(N):
                    check.seek(i)
                    actual.append(check.info['duration'])
            assert actual == dur
            gifs.append(dict(file=file, sha256=sha(file), frameCount=N, durationsMs=actual, totalDurationMs=total, previewRepeats=True, clipLoop=spec['loop']))
            meta(file, 'actual_speed_composite_downsample_preview_only', derived)
            for i, img in enumerate(images):
                target, xy, fs = (contact, (i * 512, ti * 550), 16) if size == 512 else (small, (i * 128, ti * 160), 10)
                target.paste(img, xy)
                ImageDraw.Draw(target).text((xy[0] + 4, xy[1] + size + 4), f"{i + 1} {spec['phases'][i]} {dur[i]}ms", font=font(fs), fill=ink)
    for name, im in [('contact-light-dark.png', contact), ('contact-128-light-dark.png', small)]:
        file = ps['output'] + '/previews/' + name
        im.save(ROOT / file)
        meta(file, 'fixedcell_light_dark_contact_preview_only', derived)
    write(ps['refs'], dict(entityId=EID, actionId=action, recordedAt=stamp(), route='builtin_image_gen', actualModel=None, actualQuality=None, referenceCompositesUsed=False, frames=refs))
    lines = [f"# 归雁剑士{spec['name']}候选：逐图实际参考图", '', '每次均实际使用tools.view_image打开下列全部输入后，按所列顺序传入内置image_gen.imagegen。默认唯一输入是已验收归雁剑士原生母图；仅确有可见问题的一次精准编辑额外实际传入本动作原失败帧作为edit target，逐帧列表按事实列明，其余帧未使用动作候选。原图、回执、generation同exec保存。无拼图，未使用其他角色。模型和质量由宿主管理，未披露，记录null。']
    for f in refs:
        lines += ['', f"## 成图{f['frame']} · {f['phase']}", '', f"- 原图：`{f['outputSourceAbsolutePath']}`", f"- 交付帧：`{f['deliveryFrameAbsolutePath']}`", f"- 提示词：`{f['promptAbsolutePath']}`", f"- SHA-256：`{f['outputSourceSha256']}`"]
        for r in f['references']:
            lines += [f"- 参考图：`{r['absolutePath']}`", f"- 用途：{r['role']}"]
        lines += ['- 拼图：未使用。']
    (ROOT / ps['refmd']).write_text('\n'.join(lines) + '\n', encoding='utf-8')
    write(ps['reg'], dict(entityId=EID, actionId=action, sourceAnchorTopLeft=[630.5, 1221], anchorTopLeft=ANCHOR, sourceOffset=list(OFFSET), sourceScale=1, perFrameTranslation=[0, 0], anchorBasis=read(plan['sharedRootRegistration'])['rootBasis'], measurement=ps['measure'], manualObservation=ps['obs'], artAcceptance=STATUS, userReviewConfirmed=False, unityValidation='not_started'))
    blockers = [w for w in warnings if w.get('severity') == 'release_blocker']
    manifest = dict(entityId=EID, entityName='归雁剑士', actionId=action, contractActionId=f'anim-{EID}-portrait-{action}', view='front3q', motionSource='direct_ai_drawn_2d_keyframes', sourceNativeCanvas=list(NATIVE), exportCanvasSize=list(CANVAS), frameCount=N, durationsMs=dur, totalDurationMs=total, loop=spec['loop'], events=spec['events'], anchorTopLeft=ANCHOR, pivotNormalizedBottomLeft=pivot, frames=entries, atlas='atlas.png', sliceMap='atlas.json', approvedMaster=dict(file=FORMAL, sha256=sha(FORMAL)), actualNativeMaster=dict(file=MASTER, sha256=sha(MASTER)), generationPlan=ps['plan'], referenceList=ps['refs'], referenceListMarkdown=ps['refmd'], actualModel=None, actualQuality=None, status=STATUS, artAcceptance=STATUS, userReviewConfirmed=False, unityValidation='not_started', warnings=warnings, releaseReady=False, releaseBlockerCount=len(blockers), qaRecord=ps['qa'])
    manifest.update(sharedRootRegistration=plan['sharedRootRegistration'], sharedRootRegistrationSha256=plan['sharedRootRegistrationSha256'])
    write(ps['output'] + '/animation.json', manifest)
    write(ps['output'] + '/timing.json', dict(durationsMs=dur, frameStartsMs=[sum(dur[:i]) for i in range(N)], totalDurationMs=total, loop=spec['loop']))
    write(ps['output'] + '/events.json', dict(events=spec['events'], eventAtFrameIndex=spec['eventFrame'] if spec['events'] else None, unityValidation='not_started'))
    page = output / 'previews/index.html'
    links = []
    for f in refs:
        for r in f['references']:
            url = quote(os.path.relpath(ROOT / r['path'], page.parent).replace('\\', '/'), safe='/')
            links.append(f'''<li>成图{f['frame']} {f['phase']}<br><a href="{url}">{html.escape(r['absolutePath'])}</a><br>{html.escape(r['role'])}</li>''')
    eventLabel = '无事件' if not spec['events'] else f"{spec['event']['name']}@{spec['event']['atMs']}ms"
    doc = f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>归雁剑士{spec['name']}候选</title><style>body{{margin:24px;font:17px system-ui;background:#eee6d4;color:#123c36;line-height:1.6}}img{{max-width:100%}}.row{{display:flex;gap:16px;flex-wrap:wrap}}.row img,#single{{width:min(512px,90vw)}}#single{{background:#123c36}}li{{overflow-wrap:anywhere}}button{{font:inherit;padding:8px;margin:8px}}</style><h1>归雁剑士 · {spec['name']}候选</h1><p>{N}张独立原生姿势，{total}ms；{'/'.join(map(str, dur))}ms。动作loop={str(spec['loop']).lower()}；{eventLabel}。待用户整段原速审核；Unity未验证，releaseReady=false。</p><p>请检查年轻男性剑士的棕色高马尾、玉饰与浅青发带、云纹围巾、绿色短袍、象牙色云纹挎包、背部蓝灰铺盖卷，以及左髋唯一入鞘佩剑。右手始终抓挎包带，待机和受击时不拔剑。GIF会重复便于预览，不改变动作loop。</p><div class="row"><img src="{action}-light-512.gif" alt="浅底512原速"><img src="{action}-dark-512.gif" alt="深底512原速"></div><img src="{action}-light-128.gif" width="128" alt="浅底128"><img src="{action}-dark-128.gif" width="128" alt="深底128"><p><button id="play">单次播放{total}ms</button><button id="stop">回第一帧</button><span id="readout"></span></p><img id="single" src="../frames/frame-00.png" alt="单轮PNG播放器"><p>1254原生RGBA统一alpha≤8清理并加45px透明边至1344，独立靴底根[630.5,1221]→[675.5,1266]。没有逐帧平移、缩放、旋转、镜像或鞋底吸附。</p><img src="contact-light-dark.png" alt="明暗联系表"><img src="contact-128-light-dark.png" alt="128联系表"><h2>逐图实际参考图</h2><ul>{''.join(links)}</ul><script>const durations={json.dumps(dur)},events={json.dumps(spec['events'])},paths=Array.from({{length:{N}}},(_,i)=>'../frames/frame-0'+i+'.png');paths.forEach(p=>{{const im=new Image();im.src=p}});let token=0;document.querySelector('#play').onclick=()=>{{const id=++token,start=performance.now();function tick(now){{if(id!==token)return;const t=now-start;let sum=0,index={N - 1};for(let i=0;i<{N};i++){{sum+=durations[i];if(t<sum){{index=i;break}}}}document.querySelector('#single').src=paths[index];document.querySelector('#readout').textContent='帧'+(index+1)+' · '+Math.min({total},Math.round(t))+'ms'+(events.length&&t>=events[0].atMs?' · '+events[0].name+' @'+events[0].atMs+'ms':'');if(t<{total})requestAnimationFrame(tick)}}requestAnimationFrame(tick)}};document.querySelector('#stop').onclick=()=>{{token++;document.querySelector('#single').src=paths[0];document.querySelector('#readout').textContent='已暂停'}};</script></html>'''
    page.write_text(doc, encoding='utf-8')
    targets = re.findall('(?:href|src)=[\\"\\x27]([^\\"\\x27]+)[\\"\\x27]', doc)
    assert all(((page.parent / unquote(html.unescape(t))).is_file() for t in targets))
    report = dict(entityId=EID, actionId=action, recordedAt=stamp(), animation=ps['output'] + '/animation.json', animationSha256=sha(ps['output'] + '/animation.json'), sourceCount=N, frameCount=N, durationsMs=dur, totalDurationMs=total, events=spec['events'], status=STATUS, artAcceptance=STATUS, userReviewConfirmed=False, unityValidation='not_started', releaseReady=False, releaseBlockerCount=len(blockers), warnings=warnings, measurements=ps['measure'], manualObservation=ps['obs'], registration=ps['reg'], referenceList=ps['refs'], referenceListMarkdown=ps['refmd'], contactSheet=ps['output'] + '/previews/contact-light-dark.png', playbackPreview=gifs[0]['file'], previews=[g['file'] for g in gifs] + [rel(page)], gifTechnicalChecks=gifs, technicalChecks=dict(allNativeGenerationsDistinct=True, allPromptReferenceAndReceiptHashesVerified=True, uniformAlpha8And45PaddingOnly=True, atlasSlicesPixelExact=True, fourGIFsExactIntegerTiming=True, allHTMLStaticLinksExist=True, nativeInputsUnchanged=protected(action) == m['protectedSourceHashes']), sharedInventoryModified=False, actionContractModified=False, allGameArtComplete=False)
    write(ps['qa'], report)
    write(ps['review'], dict(scope='Independent GuiYanJianShi complete action candidate only; no acceptance/shared-index mutation.', actions=[dict(id=manifest['contractActionId'], name='归雁剑士' + spec['name'], entityId=EID, actionId=action, manifest=report['animation'], file=af, qaRecord=ps['qa'], referenceList=ps['refs'], referenceListMarkdown=ps['refmd'], contactSheet=report['contactSheet'], playbackPreview=report['playbackPreview'], status=STATUS, artAcceptance=STATUS, userReviewConfirmed=False, unityValidation='not_started', releaseReady=False)], newAcceptedActions=0, allGameArtComplete=False))
    print(json.dumps(dict(action=action, animation=report['animation'], qa=ps['qa'], referenceList=ps['refmd'], releaseBlockerCount=len(blockers), status=STATUS)))

def owned(action):
    ps = paths(action)
    files = ['scripts/derive_guiyanjianshi_helpers.py', 'scripts/capture_guiyanjianshi_native.py', 'scripts/package_guiyanjianshi_candidate.py', 'scripts/record_guiyanjianshi_observation.py', 'scripts/write_guiyanjianshi_handoff.py', 'scripts/verify_guiyanjianshi_candidate.py', ps['plan'], ps['refs'], ps['refmd'], ps['review']]
    files += [item['path'] for item in protected(action)]
    files += [rel(f) for f in (ROOT / 'scripts').glob('capture_guiyanjianshi_registered*_native.py')]
    for prompt_folder in (ROOT / 'prompts/continuation-20261127').glob(f'guiyanjianshi-{action}-runtime-*'):
        files += [rel(f) for f in prompt_folder.rglob('*') if f.is_file()]
    for folder in [ps['source'], ps['output'], f'prompts/continuation-20261127/guiyanjianshi-{action}']:
        files += [rel(f) for f in (ROOT / folder).rglob('*') if f.is_file()]
    for folder in ['qa/continuation-20261127', 'records/continuation-20261127']:
        files += [rel(f) for f in (ROOT / folder).glob(f'guiyanjianshi-{action}-*') if f.is_file() and rel(f) != ps['owned']]
    files = sorted(set(files))
    assert all(((ROOT / f).is_file() for f in files))
    deps = [MASTER, MASTER + '.generation.json', FORMAL, 'records/continuation-20261127/guiyanjianshi-registration-plan.json', 'animations/action-contract.json', 'delivery/fonts/NotoSansSC-Variable.ttf']
    write(ps['owned'], dict(entityId=EID, actionId=action, recordedAt=stamp(), scope='Only the specified GuiYanJianShi action and dedicated production scripts. No shared inventory or Git mutation.', status=STATUS, fileCount=len(files), files=[dict(path=f, absolutePath=str(ROOT / f), sha256=sha(f), bytes=(ROOT / f).stat().st_size) for f in files], dependencies=[dict(path=f, sha256=sha(f)) for f in deps], selfExcludedBecause='Manifest SHA reported separately.', userReviewConfirmed=False, unityValidation='not_started'))
    print(json.dumps(dict(action=action, ownedFiles=ps['owned'], fileCount=len(files), sha256=sha(ps['owned']))))
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('action', choices=list(SPECS))
    p.add_argument('mode', choices=['inspect', 'package', 'owned'])
    a = p.parse_args()
    globals()[a.mode](a.action)
