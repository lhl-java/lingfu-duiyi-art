"""Build a fixed review snapshot of the 28 newly rendered FX sequences."""
from html import escape
from review_batch_utils import ROOT,read,write,sha,stamp,discover_pending,fresh_path,rel

entries=discover_pending()['fx']
assert {e['id'] for e in entries}=={f'fx-{n:03d}' for n in range(1,31) if n not in (6,8)}
body=[]
for entry in entries:
    manifest=read(entry['animation'])
    previews=[p['file'] for p in entry['previews']]
    gifs=[p for p in previews if p.endswith('.gif')]
    assert len(gifs)==2
    playback=next(p for p in previews if p.endswith('/index.html'))
    contact=next(p for p in previews if p.endswith('contact-light-dark.png'))
    body.append(f'<article><h2>{escape(entry["name"])} · {entry["id"]}</h2><p>{manifest["frameCount"]}帧 / {manifest["totalDurationMs"]}ms / loop={str(manifest["loop"]).lower()}</p><div class="pair">'+''.join(f'<img loading="lazy" src="../../{p}" alt="{escape(entry["name"])}实际时序明暗GIF">' for p in gifs)+f'</div><p><a href="../../{playback}">完整逐帧与实速页</a> · <a href="../../{entry["qaRecord"]}">QA和源链</a></p><details><summary>逐帧明暗联系表与技术提示</summary><img class="contact" loading="lazy" src="../../{contact}" alt="逐帧联系表">'+''.join(f'<p>{escape(str(w))}</p>' for w in entry.get('warnings',[]))+'</details></article>')
html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>28套特效 · 待审核</title><style>body{max-width:1400px;margin:auto;padding:24px;background:#eee6d4;color:#163e35;font:15px/1.6 system-ui}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(520px,1fr));gap:18px}article{padding:18px;background:#fffdf7;border:1px solid #c8ae6f;border-radius:12px}.pair{display:flex;flex-wrap:wrap;gap:6px}.pair img{width:256px;height:256px;max-width:100%}.contact{width:100%;height:auto}h2{font-size:21px}a{color:#17634e}</style><h1>28套新特效 · 请审核这一批</h1><p>本页包含缺失的28套候选，已通过的fx006/008不在本页。抽牌使用实际重绘的loop v2，旧nonloop稿不交本次审核。每套由4个真实绘制阶段组成，500方RGBA帧与图集齐备；以下GIF按实际逐帧毫秒时序重复展示，单次特效播放完也会为审核重复显示。请核对阶段次序、缩小可读性、明暗透明边、收尾消散、循环接缝及位置稳定性。没有GUI代审；Unity混合与触发时序仍未验证。</p><p><a href="../../docs/actual-reference-inputs-20261127.md">逐张实际参考图的绝对路径和用途</a></p><div class="grid">'''+''.join(body)+'</div></html>'
page=fresh_path('previews/continuation-20261127/fx-overview.html');page.write_text(html,encoding='utf-8')
record=fresh_path('records/continuation-20261127/fx-overview.json')
write(record,dict(recordedAt=stamp(),page=rel(page),pageSha256=sha(page),fx=entries,count=len(entries),
    userReviewStatus='pending',scope='Only the 28 FX sequences; no character motion, board or UI approval.',allGameArtComplete=False))
print({'page':rel(page),'record':rel(record),'fxSequences':len(entries),'newAcceptances':0})
