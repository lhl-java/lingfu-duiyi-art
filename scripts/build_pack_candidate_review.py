"""Build a static page for the actual eight pack state candidates."""
from html import escape
from review_batch_utils import ROOT, read, write, sha, stamp

items = read('records/continuation-20261127/review-prop-items.json')['props']
assert len(items) == 8
body = []
for entry in items:
    assert sha(entry['file']) == entry['sha256']
    preview = entry['previews'][0]
    body.append(f'<article><h2>{escape(entry["name"])}</h2><img src="../../{preview}" alt="{escape(entry["name"])}"><p><a href="../../{entry["file"]}">RGBA候选</a> · <a href="../../{entry["qaRecord"]}">来源/技术记录</a></p></article>')
html = '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>牌包静态状态 · 待审</title><style>body{margin:auto;max-width:1100px;padding:24px;background:#eee6d4;color:#163e35;font:16px/1.7 system-ui}img{max-width:100%;height:auto}article{background:#fffdf7;border:1px solid #bfa867;padding:18px;margin:20px 0;border-radius:12px}a{color:#17634e}</style><h1>4种牌包 × sealed/open_shell · 请审核这一批</h1><p>每对使用相同整画布降采样及透明补边变换。原生1254方，输出768×896，无原生放大。物件轮廓、局部重绘一致性及透明边缘待用户审核，静态状态不代表开包动画完成。没有GUI自动化。</p><p><a href="../../docs/actual-reference-inputs-20261127.md">逐张实际参考图绝对路径和用途</a></p>' + ''.join(body) + '</html>'
target = ROOT/'previews/continuation-20261127/pack-states.html'
assert not target.exists()
target.write_text(html, encoding='utf-8')
write('qa/continuation-20261127/pack-02-open-shell-v1-rejected.json', dict(
    recordedAt=stamp(), file='art/props/pack-02-open-shell-v1.png',
    sha256=sha('art/props/pack-02-open-shell-v1.png'), status='rejected_for_revision',
    reason='Floating background white residues above flap; actual host edit v2 used instead.',
    replacement='art/props/pack-02-open-shell-v2.png', userAcceptanceGranted=False))
print({'page':str(target), 'packStates':len(items), 'newAcceptances':0})
