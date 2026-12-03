"""Make a small local review navigation page from current, separate art gates."""
import argparse
import hashlib
import html
import json
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8-sig'))
def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--version', type=int, required=True)
args = parser.parse_args()
assert args.version > 0
directory = ROOT / f'previews/continuation-20261127/review-dashboard-v{args.version}'
assert not directory.exists(), 'Preserve earlier review navigation snapshots'
contract = read('animations/action-contract.json')
passed = {a['id'] for a in contract['actions'] if a.get('acceptanceStatus', '').startswith('passed_')}
summary = read('qa/current-delivery-audit.json')['summary']
groups = []
for version, title in [(23, '唐三藏攻击与退场、桃木剑灵出场与攻击、归雁剑士出场、霜眉剑师待机与受击'),
                       (22, '孙悟空攻击与退场、唐三藏出场、桃木剑灵受击、归雁剑士待机与受击'),
                       (21, '鲁智深退场、孙悟空受击与出场、唐三藏待机与受击、桃木剑灵待机'),
                       (19, '林冲受击、鲁智深攻击、孙悟空待机'),
                       (18, '武松攻击与退场、鲁智深出场'),
                       (17, '林冲待机、武松出场、鲁智深待机与受击'),
                       (16, '林冲：普通攻击、退场'),
                       (15, '林冲出场、武松待机与受击'),
                       (14, '张飞攻击与退场修正版、诸葛亮五套'),
                       (13, '关羽：普通攻击、退场'), (11, '张飞：出场、待机、受击'),
                       (10, '关羽：出场、待机、受击'), (9, '踏云女侠：出场、攻击、退场'),
                       (8, '听风剑童退场、松纹剑侍五套、踏云女侠待机与受击')]:
    source = f'records/continuation-20261127/action-overview-v{version}.json'
    batch = read(source)
    ids = [a['id'] for a in batch['actions']]
    groups.append(dict(title=title, pending=sum(i not in passed for i in ids), total=len(ids),
        page=batch['page'], sourceRecord=source, scope='仅这批完整2D动作美术；明暗原速和128像素。Unity另审。',
        references='docs/actual-reference-inputs-20261127.md'))
avatar = read('records/continuation-20261127/review-classic-avatars-v1-items.json')
groups.append(dict(title='猪八戒九齿修正版静态母图', pending=1, total=1,
    page='classic-expansion-20261129/zhubajie-master-v2-nine-tines/preview.html',
    sourceRecord='records/continuation-20261127/zhubajie-nine-tines-review-request.json',
    scope='仅复审实际重绘的九齿静态母图。旧十齿待机/受击存在明确返修阻塞，不随此项通过；新参考用于后续真实改图。',
    references='classic-expansion-20261129/zhubajie-master-v2-nine-tines/references.md'))
rows = {row['id']: row for row in read('records/art-inventory.json')['items']}
groups.append(dict(title='九位经典角色头像', pending=sum(rows[a['id']]['artAcceptance'] != 'accepted' for a in avatar['items']),
    total=9, page='previews/continuation-20261127/classic-avatars-v1/index.html',
    sourceRecord='records/continuation-20261127/review-classic-avatars-v1-items.json',
    scope='母图已通过；本项独立审核512头像裁切与128显示。',
    references='records/continuation-20261127/classic-avatars-v1/reference-source-list.md'))
current_batch_record = read('records/pending-review-index.json')['currentBatchRecord']
current_batch = read(current_batch_record)
groups.extend([
    dict(title='春节UI全状态组合', pending=248-summary['uiSpringThemeAcceptedStates'], total=248,
         page='previews/continuation-20261127/spring-ui-all-states-v1/index.html',
         sourceRecord='records/continuation-20261127/spring-ui-all-states-v1/index-v1.json',
         scope='8张样例已通过。本项审核春节装饰与位置；既有67个基础美术缺项仍须分别补齐。',
         references='records/continuation-20261127/spring-ui-all-states-v1/references-v1.md'),
    dict(title='春节语境下的控件81状态', pending=81-summary['uiSpringControlAcceptedStates'], total=81,
         page='previews/continuation-20261127/spring-control-states-v1/index.html',
         sourceRecord='records/continuation-20261127/spring-control-states-v1/review-v1.json',
         scope='33族既有控件的春节适配、材质与状态对照；输入、九宫格和Unity另验。',
         references='records/continuation-20261127/spring-control-states-v1/reference-list-v1.md'),
    dict(title='其余静态UI、教学物件与棋盘候选', pending=None, total=None,
         page=current_batch['page'], sourceRecord=current_batch_record,
         scope='按页面各独立项验收；页面也保留上列动作，避免重复提交结论。'),
    dict(title='棋盘原生图块与分层拼装规格', pending=None, total=None,
         page='previews/continuation-20261127/board01-native-tiles/assembled-v1/index.html',
         sourceRecord='records/user-reviews/20261203/board-native-assembly-method-confirmed.json',
         scope='用户已明确允许原生图层／图块按1:1拼装至1920×1080并保留透明留边，禁止放大像素。此项仅确认制作方法；六套棋盘画面、接缝、透明边及玩法净空仍逐套验收。'),
])
body = []
for group in groups:
    for key in ['page', 'sourceRecord', 'references']:
        if group.get(key):
            assert (ROOT / group[key]).is_file(), group[key]
            group[key+'Sha256'] = sha(group[key])
    def link(path):
        return html.escape(os.path.relpath(ROOT/path, directory).replace('\\', '/'), quote=True)
    count = '' if group['pending'] is None else f' · {group["pending"]}/{group["total"]} 待审核'
    refs = f'<p><a href="{link(group["references"])}">逐图实际参考路径与用途</a></p>' if group.get('references') else ''
    body.append(f'<article><h2>{html.escape(group["title"])}{count}</h2><p>{html.escape(group["scope"])}</p><a href="{link(group["page"])}">打开这批预览</a>{refs}</article>')
page = '''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>灵符对弈 · 当前审核入口</title><style>body{max-width:1000px;margin:auto;padding:24px;background:#eee6d4;color:#163e35;font:17px/1.7 system-ui}article{padding:18px 24px;margin:20px 0;border:1px solid #c9b37a;border-radius:12px;background:#fffdf7}h2{font-size:22px}a{color:#116451}</style><h1>灵符对弈 · 当前审核入口</h1>'''
page += f'<p>已验收母图90位，动作{len(passed)}/456套，特效30套。整款美术与Unity接入仍未完成。本页只汇集现有本地预览，不授予任何新验收。</p><p>请按批次给出通过项或返修部位；已通过的母图、静态头像、完整动作、春节组合分别记录。</p>'
page += ''.join(body) + '</html>'
directory.mkdir(parents=True)
(directory/'index.html').write_text(page, encoding='utf-8')
record = dict(observedAtUTC=datetime.now(timezone.utc).isoformat(),
    page=(directory/'index.html').relative_to(ROOT).as_posix(),
    pageSha256=hashlib.sha256(page.encode()).hexdigest(), groups=groups, acceptedActions=len(passed),
    allGameArtComplete=False, newAcceptances=0, externalMessagesSent=False, browserRuntimeVerified=False)
name = f'records/continuation-20261127/review-dashboard-v{args.version}.json'
(ROOT/name).write_text(json.dumps(record, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps(dict(page=record['page'], record=name, groups=len(groups), newAcceptances=0), ensure_ascii=False))
