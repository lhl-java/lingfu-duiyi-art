"""Build a local static review page; never drive a GUI or accept an asset."""
from html import escape
from pathlib import Path
from continue_card_production import ROOT, read, write, rel, sha, stamp

qa_dir = ROOT / 'qa/continuation-20261111'
page_dir = ROOT / 'previews/continuation-20261111'
page_dir.mkdir(parents=True, exist_ok=True)
inventory = read(ROOT / 'records/art-inventory.json')
by_id = {r['id']: r for r in inventory['items']}
masters, sections = [], []
def link(value):
    return '../../' + value
for qa_file in sorted(qa_dir.glob('collectible-*-master.json')):
    report = read(qa_file)
    candidate = report['candidate']
    entity = report['entityId']
    row = by_id[report['assetId']]
    assert sha(ROOT / candidate['file']) == candidate['sha256']
    generation = read(ROOT / candidate['generationRecord'])
    source_file = candidate['source']
    assert sha(ROOT / source_file) == generation['sha256']
    entry = {'entityId': entity, 'name': row['name'], 'qaRecord': rel(qa_file),
             'file': candidate['file'], 'sha256': candidate['sha256'],
             'source': source_file, 'sourceSha256': generation['sha256'],
             'sourceNativeSize': candidate['sourceNativeSize'], 'outputCanvas': candidate['canvas'],
             'previews': [{'file': p, 'sha256': sha(ROOT / p)} for p in candidate['previews']],
             'warnings': candidate['warnings'], 'status': 'candidate_pending_user_review',
             'actualModel': generation.get('actualModel'), 'actualQuality': generation.get('actualQuality')}
    masters.append(entry)
    sections.append(f'''<article><h2>{escape(row['name'])}</h2><p>{escape(entity)} · 原生 {candidate['sourceNativeSize'][0]}×{candidate['sourceNativeSize'][1]} → {candidate['canvas'][0]}×{candidate['canvas'][1]}，仅透明补边，未放大</p>
<a href="{link(candidate['previews'][0])}"><img src="{link(candidate['previews'][0])}" alt="{escape(row['name'])} 明暗背景预览"></a>
<a href="{link(candidate['previews'][1])}"><img class="small" src="{link(candidate['previews'][1])}" alt="256像素预览"></a>
<p><a href="{link(source_file)}">原生源图</a> · <a href="{link(candidate['file'])}">正式画布候选</a> · <a href="{link(row['referenceCardArt']['file'])}">身份参考卡图</a> · <a href="{link(rel(qa_file))}">检查记录</a></p>
<p>审核：身份是否一致；手脚与武器数量是否正确；剑尖、发带、脚和附件是否完整；明暗边缘及256像素是否清楚。</p></article>''')
ui_report = read(qa_dir / 'ui-028-review.json')
ui_entries = []
for state in ui_report['states']:
    assert sha(ROOT / state['file']) == state['screenSha256']
    ui_entries.append({'id': state['id'], 'file': state['file'], 'sha256': state['screenSha256'],
                       'nativeArtDependencies': state['nativeArtDependencies'], 'status': 'candidate_pending_user_review'})
    sections.append(f'''<article><h2>教学关卡 {escape(state['id'].split('::')[1])}</h2>
<a href="{link(state['file'])}"><img src="{link(state['file'])}" alt="{escape(state['id'])}" loading="lazy"></a>
<p>1920×1080现存静态设计。审核角色与关卡名称、目标/奖励文字、按钮状态和相互遮挡；实际功能尚未验证。</p></article>''')
html = '''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>灵符对弈 · 待用户审核</title><style>body{margin:0;background:#eee6d4;color:#163e35;font:16px/1.7 system-ui,sans-serif}main{max-width:1180px;margin:auto;padding:28px}h1{font-size:30px}h2{font-size:22px}article{background:#fffdf7;border:1px solid #c9b37a;border-radius:12px;margin:24px 0;padding:22px}img{display:block;width:100%;height:auto;margin:14px 0}.small{max-width:512px}a{color:#116451}p{margin:8px 0}.notice{background:#173e35;color:#fff8e7;padding:20px;border-radius:12px}</style>
<main><h1>灵符对弈 · 请审核这一批</h1><div class="notice">本页全部为待用户确认的候选，未计入历史通过数。没有使用 Computer Use 或其他GUI自动化。文件尺寸、Alpha及哈希已核对，自动检查不等于用户视觉通过。<br>请按角色/状态名称指出“通过”或需要修改的具体部位；角色母图不包含动作验收。</div>
<p>新图均由内置 image_gen 实际生成并传入参考；实际模型与质量入口未披露，记录为未知。源图没有sRGB/ICC标记，色彩编码未确认，Unity未验证。此页为静态文件，需由你打开查看。</p>
''' + '\n'.join(sections) + '</main></html>\n'
(page_dir / 'index.html').write_text(html, encoding='utf-8')
write(ROOT / 'records/continuation-20261111/user-review-batch.json', {
    'preparedAt': stamp(), 'game': '灵符对弈', 'page': rel(page_dir / 'index.html'),
    'pageSha256': sha(page_dir / 'index.html'), 'masters': masters, 'uiStates': ui_entries,
    'userReviewStatus': 'pending', 'computerUseUsed': False, 'allGameArtComplete': False,
    'warning': 'Source has neither an sRGB chunk nor an ICC profile; sRGB encoding is unverified.',
    'sourceRoute': 'builtin image_gen; actual model and quality unknown'})
policy_path = ROOT / 'records/continuation-20261111/user-review-policy.json'
policy = read(policy_path)
policy.update(newMastersPendingUserReview=[entry['entityId'] for entry in masters], recordedAt=stamp())
write(policy_path, policy)
latest_path = ROOT / 'logs/builtin-generation-latest.json'
latest = read(latest_path)
historical_entries = latest.get('historicalEntries', latest.get('entries', []))
historical_note = latest.get('historicalStatusNote', latest.get('statusNote'))
entries = []
for entry in masters:
    row = by_id['master-' + entry['entityId']]
    generation = read(ROOT / row['generationRecord'])
    entries.append({'file': entry['source'], 'generationRecord': row['generationRecord'],
                    'resultId': generation.get('callId'), 'generatedAt': generation.get('generatedAt'),
                    'sha256': entry['sourceSha256'], 'acceptance': 'candidate_pending_user_review',
                    'actualModel': generation.get('actualModel'), 'actualQuality': generation.get('actualQuality')})
latest.update(recordedAt=stamp(), tool='image_gen.imagegen', currentBlocker=None,
    nativeResults=len(entries), entries=entries, historicalEntries=historical_entries, historicalStatusNote=historical_note,
    statusNote=f'当前续作实际生成{len(entries)}张完整透明角色母图候选，全部待用户视觉审核；没有新增动作、FX或完整棋盘通过。实际型号/质量未披露。历史批次证据保留在historicalEntries。',
    userReviewBatch='records/continuation-20261111/user-review-batch.json', computerUseUsed=False)
write(latest_path, latest)
manifest_path = ROOT / 'delivery/project-art-manifest.json'
manifest = read(manifest_path)
manifest.update(recordedAt=stamp(), pendingUserReview={
    'page': rel(page_dir / 'index.html'), 'batchRecord': 'records/continuation-20261111/user-review-batch.json',
    'candidateMasters': len(masters), 'uiStates': len(ui_entries), 'status': 'pending'})
write(manifest_path, manifest)
print({'reviewPage': rel(page_dir / 'index.html'), 'masterCandidates': len(masters), 'uiStates': len(ui_entries), 'userReviewStatus': 'pending'})
