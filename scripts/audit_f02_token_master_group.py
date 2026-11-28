"""Verify this independent 13-master candidate group without accepting it."""
from copy import deepcopy
from html import escape
from pathlib import Path
from PIL import Image
from review_batch_utils import ROOT, read, write, sha, stamp, fresh_path
from stage_character_master import alpha_measure

IDS = ['collectible-f02-minion-13', 'collectible-f02-minion-14', 'token-01'] + [f'token-{n:02d}' for n in range(3, 13)]
observations = {
    'collectible-f02-minion-13': 'White braid, round spectacles, pendant cord grasp and compact scroll retained; two hands/two complete boots. Internal observation only.',
    'collectible-f02-minion-14': 'White crown/bun, forehead ornament, partly opened scroll and palm-supported lion-finial seal retained; two hands/two boots. Internal observation only.',
    'token-01': 'Single complete bamboo sword creature with two cloud arms and attached tassel; detached flight trails excluded. Internal observation only.',
    'token-03': 'Single coherent flame creature and jade belly core; intrinsic flame silhouette retained, detached fire ribbons excluded. Intrinsic material readability awaits user review.',
    'token-04': 'Two sprout leaves plus central bud, two twig hands and two root feet; empty raised hand. Internal light/dark preview inspected; no acceptance.',
    'token-05': 'One lightning crest, two cuffed cloud fists and attached jade disc/tassel; no separate companion clouds. Internal light/dark preview inspected; no acceptance.',
    'token-06': 'Orange-haired furnace attendant without furnace, two mittens holding one alchemy tong prop; grip and tong construction await user review.',
    'token-07': 'Baby crane with two spread wings, two complete orange feet, short beak and jade scarf; no cloud base. Internal observation only.',
    'token-08': 'Peach petal hood, one hand-held bud, two hands/two root boots and connected ribbons complete. Internal observation only.',
    'token-09': 'Stone golem with two attached fists and two broad feet; no detached rocks/dust. Internal observation only.',
    'token-10': 'Origami tiger has four visible paws; far hind leg is mostly occluded behind the near foreleg, so leg ownership needs user review. No automatic anatomy acceptance.',
    'token-11': 'Four complete butterfly wings, two antennae, two visible front paws and connected head wreath/tassel; translucent wing readability awaits user review.',
    'token-12': 'V2 is an actual image-tool edit to remove the v1 background fog: gourd lantern, two cloud arms, complete hook and attached star chains/red tassel remain. Local redraw consistency awaits user review; not a programmatic mask or lossless edit.',
}

assets = []
for eid in IDS:
    src = f'art/characters/{eid}-master-v2.png' if eid == 'token-12' else f'art/characters/{eid}-master-v1.png'
    gen_path = src + '.generation.json'
    gen = read(gen_path)
    formal = f'delivery/characters/{eid}/master.png'
    processing_path = formal + '.processing.json'
    qa_path = f'qa/continuation-20261127/{eid}-master.json'
    processing, qa = read(processing_path), read(qa_path)
    assert sha(src) == gen['sha256']
    assert sha(gen['prompt']) == gen['promptSha256']
    assert gen['actualModel'] is None and gen['actualQuality'] is None
    assert gen['acceptance'] == 'candidate_pending_user_review'
    assert len(gen['references']) == 4
    for index, reference in enumerate(gen['references'], 1):
        assert sha(reference['path']) == reference['sha256']
        assert Path(reference['absolutePath']).resolve() == (ROOT / reference['path']).resolve()
        assert reference['inputImageIndex'] == index and reference['actuallyViewedBeforeThisCall'] is True
    assert gen['submittedParameters']['referenced_image_paths'] == [r['absolutePath'] for r in gen['references']]
    assert gen['submittedParameters']['prompt'] == (ROOT / gen['prompt']).read_text(encoding='utf-8-sig').rstrip('\n')
    assert sha(formal) == processing['sha256']
    assert processing['sourceScale'] == 1 and not processing['upscaled']
    assert processing['sourceOffset'] == [45, 45] and processing['canvas'] == [1344, 1344]
    assert processing['derivedFrom'][0]['generationRecordSha256'] == sha(gen_path)
    assert processing['artAcceptance'] == 'candidate_pending_user_review'
    assert processing['userReview']['status'] == 'not_confirmed'
    with Image.open(ROOT / src) as image, Image.open(ROOT / formal) as exported:
        assert image.mode == 'RGBA' and image.size == (1254, 1254)
        assert exported.mode == 'RGBA' and exported.size == (1344, 1344)
        assert exported.crop((45, 45, 1299, 1299)).tobytes() == image.tobytes()
        native_alpha, visible_alpha = alpha_measure(image), alpha_measure(image, 8)
        assert min(visible_alpha['marginsLTRBPixels']) >= 4
        residue = sum(image.getchannel('A').histogram()[1:9])
    if min(native_alpha['marginsLTRBPixels']) == 0:
        warning = 'Source alpha<=8 residue reaches a native canvas edge; all raw RGBA preserved without cleanup. Visible alpha>8 retains clear margins. Inspect native and light/dark previews before adoption.'
        if warning not in processing['warnings']:
            processing['warnings'].append(warning)
    processing['internalObservation'] = dict(note=observations[eid], userVisualReview=False, notAcceptance=True)
    write(processing_path, processing)
    qa['candidate'] = deepcopy(processing)
    qa['internalObservation'] = deepcopy(processing['internalObservation'])
    write(qa_path, qa)
    for preview in processing['previews']:
        sidecar = read(preview + '.processing.json')
        assert sha(preview) == sidecar['sha256'] and sidecar['formalAsset'] is False
    assets.append(dict(entityId=eid, name=processing['name'], source=src, sourceSha256=sha(src),
        formalCandidate=formal, formalSha256=sha(formal), qaRecord=qa_path,
        prompt=gen['prompt'], generationRecord=gen_path, references=gen['references'],
        nativeCanvas=[1254,1254], formalCanvas=[1344,1344], sourceScale=1,
        sourceAlpha=native_alpha, visibleSourceAlphaAbove8=visible_alpha,
        sourceAlphaLe8ResiduePixels=residue, warnings=processing['warnings'],
        internalObservation=observations[eid], artAcceptance='candidate_pending_user_review',
        userReviewConfirmed=False, technicalErrors=[]))

rejected_v1 = read('art/characters/token-12-master-v1.png.generation.json')
assert rejected_v1['acceptance'] == 'rejected_technical_background_alpha'
rejected_history = dict(source='art/characters/token-12-master-v1.png',
    sourceSha256=sha('art/characters/token-12-master-v1.png'),
    generationRecord='art/characters/token-12-master-v1.png.generation.json',
    prompt=rejected_v1['prompt'], references=rejected_v1['references'],
    acceptance=rejected_v1['acceptance'],reason=rejected_v1['technicalRejection'])
report = dict(recordedAt=stamp(), schema='lingfu-duiyi.independent-master-group.v1',
    scope='Only f02-13/14 and token-01,03..12 newly generated static masters; token02/historical assets unchanged.',
    route='builtin image_gen.imagegen', model=None, quality=None,
    allReferenceImagesActuallyOpenedAndPassed=True, referenceCollagesUsed=False,
    acceptedCount=0, candidateCount=len(assets), technicalErrors=[],
    userVisualReviewStatus='pending', allGameArtComplete=False, assets=assets,
    rejectedSourceHistory=[rejected_history])
write('records/continuation-20261127/f02-token-master-reference-inputs.json', report)
write('qa/continuation-20261127/f02-token-master-group-technical.json', report)
lines = ['# f02 末两张与 11 张衍生物母图实际参考图', '',
    '内建图像工具生成；每次调用前实际打开下列参考图并作为图像输入。无参考拼图。全部为待用户审核候选，技术检查不等于验收。', '']
for asset in assets:
    lines += [f"## {asset['entityId']} {asset['name']}", '', f"成图：`{ROOT / asset['formalCandidate']}`", f"提示词：`{ROOT / asset['prompt']}`", '']
    lines += [f"- `{r['absolutePath']}` — {r['role']}（SHA256 `{r['sha256']}`）" for r in asset['references']]
    lines += ['', '技术说明：原生 1254×1254 RGBA；不缩放，以 (45,45) 透明补边至 1344×1344。源 alpha 原样保留；颜色编码未验证。',
        f"内部观察（不是验收）：{asset['internalObservation']}", '']
lines += ['## token-12 v1 技术拒绝记录', '',
    f"原生成图仍保留：`{ROOT / rejected_history['source']}`", '原因：背景微光 alpha>8 到达原生画布顶边，已用内建图像编辑工具制作 v2；这不表示用户拒绝或通过。', '']
lines += [f"- `{r['absolutePath']}` — {r['role']}（SHA256 `{r['sha256']}`）" for r in rejected_history['references']]
(ROOT / 'records/continuation-20261127/f02-token-master-reference-inputs.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
cards = []
for asset in assets:
    processing = read(asset['formalCandidate']+'.processing.json')
    references = ''.join(f"<li><code>{escape(r['absolutePath'])}</code><br>{escape(r['role'])}</li>" for r in asset['references'])
    warning_items = ''.join(f"<li>{escape(w)}</li>" for w in asset['warnings'])
    cards.append(f"""<article><h2>{escape(asset['entityId'])} · {escape(asset['name'])}</h2>
<p class="pending">待用户审核 · 静态母图候选</p>
<a href="../../{escape(asset['formalCandidate'])}"><img loading="lazy" src="../../{escape(processing['previews'][0])}" alt="{escape(asset['name'])} 明暗底预览"></a>
<p><a href="../../{escape(asset['formalCandidate'])}">完整透明母图</a> · <a href="../../{escape(asset['source'])}">原生生成图</a> · <a href="../../{escape(asset['prompt'])}">实际提示词</a></p>
<details><summary>参考图：本张实际使用的 4 张输入</summary><ul>{references}</ul></details>
<details><summary>技术说明与待审事项</summary><p>1254×1254 原生 RGBA，原比例透明补边至 1344×1344；未放大。颜色编码尚未验证，技术检查不等于美术通过。</p><p>{escape(asset['internalObservation'])}</p><ul>{warning_items}</ul><code>SHA256 {asset['formalSha256']}</code></details></article>""")
html = '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>末两张符箓门与衍生物母图待审</title><style>body{margin:0 auto;padding:28px;max-width:1100px;background:#eee6d4;color:#174b40;font:16px/1.6 system-ui}article{margin:24px 0;padding:24px;border:1px solid #bba66d;background:#f9f3e6;border-radius:16px}img{width:100%;height:auto}code{overflow-wrap:anywhere;font-size:12px}a{color:#246854}h2{font-size:21px}.pending{color:#975b21}details{margin:12px 0}li{margin-bottom:12px}</style><h1>13 张静态母图候选</h1><p>天书守卷人、紫府符宗，以及 11 张衍生物。护身纸人沿用此前已采用版本。</p><p><strong>请审核这一批。</strong>这些新图尚未验收；整款游戏的动作、特效与场景仍需独立制作和审核。</p>' + ''.join(cards) + '<p><a href="../../records/continuation-20261127/f02-token-master-reference-inputs.md">逐图绝对参考路径、用途与哈希清单</a> · <a href="../../records/continuation-20261127/rejected-token-12-v1-stage.json">灯灵 v1 技术拒绝与保留记录</a></p></html>'
preview_path = fresh_path('previews/continuation-20261127/f02-token-masters.html')
preview_path.write_text(html, encoding='utf-8')
print(dict(candidateCount=len(assets), technicalErrors=0, acceptedCount=0, referenceInputs=len(assets)*4))
