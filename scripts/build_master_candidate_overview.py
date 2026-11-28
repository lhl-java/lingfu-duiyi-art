"""Build a versioned, compact overview of every currently pending master."""
import argparse
from html import escape
from review_batch_utils import ROOT, discover_pending, fresh_path, rel, sha, write, stamp

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--exclude-entity', action='append', default=[])
args=parser.parse_args()
entries = [e for e in discover_pending()['masters'] if e['entityId'] not in args.exclude_entity]
sections=[]
for prefix, title in [('collectible-f01-', '剑竹灵侍'),('collectible-f02-', '符铃灵侍'),
                      ('collectible-f03-', '丹炉灵侍'),('collectible-neutral-', '中立灵侍'),('token-', '衍生灵侍')]:
    group = [entry for entry in entries if entry['entityId'].startswith(prefix)]
    sections.append(f'<h2>{title}（{len(group)}）</h2><div class="grid">')
    for entry in group:
        preview = entry['previews'][-1]['file']
        sections.append(f'<article><h3>{escape(entry["name"])}</h3><p>{escape(entry["entityId"])}</p>'
            f'<a href="../../{entry["previews"][0]["file"]}"><img loading="lazy" src="../../{preview}" alt="{escape(entry["name"])} 明暗底预览"></a>'
            f'<p><a href="../../{entry["file"]}">完整透明候选</a> · <a href="../../{entry["qaRecord"]}">QA/源链</a></p></article>')
    sections.append('</div>')
html = '''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>角色母图汇总 · 待审</title><style>body{margin:auto;max-width:1500px;padding:26px;background:#eee6d4;color:#163e35;font:15px/1.6 system-ui}h1{font-size:30px}h2{font-size:24px;margin-top:32px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px}article{padding:16px;background:#fffdf7;border:1px solid #c8ae6f;border-radius:10px}h3{margin:0}img{width:100%;height:auto}p{word-break:break-word}a{color:#17634e}</style><h1>角色母图 · 请审核这一批</h1>'''
html += f'<p>本页 {len(entries)} 张静态母图候选，均未自动记作用户通过。已确认的上批10张已从此待审页移除。点击小图可看512像素明暗预览，再点完整透明候选查看原图。核对身份、持侧、肢体数量、轮廓边缘和256像素可读性；静态母图通过不包含动作验收。</p><p><a href="../../docs/actual-reference-inputs-20261127.md">每张图片实际参考图的绝对路径与用途</a></p>'
if args.exclude_entity:
    html += '<p>正在修正、未包含在本页：' + escape('、'.join(args.exclude_entity)) + '。这些图另行交审。</p>'
html += ''.join(sections) + '</html>'
page = fresh_path('previews/continuation-20261127/master-overview.html')
page.write_text(html, encoding='utf-8')
record = fresh_path('records/continuation-20261127/master-overview.json')
write(record, dict(recordedAt=stamp(), page=rel(page), pageSha256=sha(page), masters=entries,
    count=len(entries), excludedEntities=args.exclude_entity, userReviewStatus='pending', allGameArtComplete=False))
print({'page':rel(page),'record':rel(record),'pendingMasters':len(entries),'newAcceptances':0})
