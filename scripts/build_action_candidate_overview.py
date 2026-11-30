"""Freeze complete pending character-motion packages for actual user review."""
from html import escape
import argparse
from review_batch_utils import ROOT,read,write,sha,stamp,discover_pending,fresh_path,rel

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--exclude-review-record', action='append', default=[],
    help='Keep earlier pending review snapshots separate; never accepts their actions.')
args=parser.parse_args()
excluded={entry['id'] for name in args.exclude_review_record for entry in read(name)['actions']}
entries=[entry for entry in discover_pending()['actions'] if entry['id'] not in excluded];body=[]
assert entries
for entry in entries:
    manifest=read(entry['animation']);previews=[p['file'] for p in entry['previews']]
    gifs=[p for p in previews if p.endswith('-512.gif')]
    assert len(gifs)==2
    playback=next(p for p in previews if p.endswith('/index.html'))
    contact=next(p for p in previews if p.endswith('contact-light-dark.png'))
    name=entry.get('name') or (manifest.get('entityName',manifest['entityId'])+' · '+manifest['actionId'])
    body.append(f'<article><h2>{escape(name)}</h2><p>{manifest["entityId"]} · {manifest["actionId"]} / {manifest["frameCount"]}帧 / {manifest["totalDurationMs"]}ms / loop={str(manifest["loop"]).lower()}</p><div class="pair">'+''.join(f'<img loading="lazy" src="../../{p}" alt="{escape(name)}明暗原速GIF">' for p in gifs)+f'</div><p><a href="../../{playback}">单轮播放、128像素与完整逐帧页</a> · <a href="../../{entry["qaRecord"]}">QA/源链/脚点观察</a></p><details><summary>逐帧联系表与技术提示</summary><img class="contact" loading="lazy" src="../../{contact}" alt="动作逐帧明暗联系表">'+''.join(f'<p>{escape(str(w))}</p>' for w in entry.get('warnings',[]))+'</details></article>')
html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>角色动作 · 待审</title><style>body{max-width:1200px;margin:auto;padding:24px;background:#eee6d4;color:#163e35;font:16px/1.7 system-ui}article{padding:22px;background:#fffdf7;border:1px solid #c8ae6f;border-radius:12px;margin:24px 0}.pair{display:flex;flex-wrap:wrap;gap:10px}.pair img{width:min(512px,44vw);max-width:100%;height:auto}.contact{width:100%;height:auto}h2{font-size:24px}a{color:#17634e}</style><h1>角色动作 · 请审核这一批</h1>'''
html+=f'<p>本页 {len(entries)} 套完整动作候选，已验收的沈青岚attack/hurt不在内。每套均包含真正独立绘制的4或6张原生全身姿势、1344方RGBA序列、图集映射、逐帧毫秒时序、脚点观察和明暗512/128预览。GIF以原速重复供审核；loop=false动作可以在单套页面按按钮只播一轮。请核对身份与持械侧、发力/恢复、脚点与体积、透明边、实速节奏和循环接缝。静态母图及特效通过不包含本页动作，Unity与业务触发仍未验证。</p><p><a href="../../docs/actual-reference-inputs-20261127.md">每帧实际参考图的绝对路径及用途</a></p>'
html+=''.join(body)+'</html>'
page=fresh_path('previews/continuation-20261127/action-overview.html');page.write_text(html,encoding='utf-8')
record=fresh_path('records/continuation-20261127/action-overview.json')
write(record,dict(recordedAt=stamp(),page=rel(page),pageSha256=sha(page),actions=entries,count=len(entries),
    excludedEarlierReviewRecords=args.exclude_review_record, excludedEarlierPendingIds=sorted(excluded),
    userReviewStatus='pending',scope='Only these complete character-motion packages, no board/UI/Unity acceptance.',allGameArtComplete=False))
print({'page':rel(page),'record':rel(record),'completeCandidateActions':len(entries),'newAcceptances':0})
