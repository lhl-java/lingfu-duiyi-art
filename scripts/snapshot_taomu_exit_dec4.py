"""Save the independently completed peachwood-spirit exit batch; no global edits."""
from datetime import datetime, timezone
import hashlib
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REC = Path('records/continuation-20261204/taomu-exit')
QA = Path('qa/continuation-20261204/taomu-exit')
PREVIEW = Path('previews/continuation-20261204/taomu-exit')
OLD = Path('records/continuation-20261127')
OLD_QA = Path('qa/continuation-20261127')
OUTPUT = Path('delivery/animations/collectible-f01-minion-05/front3q/exit')


def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8-sig'))


def write(path, content):
    file = ROOT / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(content, encoding='utf-8')


def write_json(path, content):
    write(path, json.dumps(content, ensure_ascii=False, indent=2) + '\n')


def main():
    refs = read(OLD / 'taomujianling-exit-reference-list.json')
    verification = read(OLD_QA / 'taomujianling-exit-runtime-v2-final-verification.json')
    animation = read(OUTPUT / 'animation.json')
    assert verification['technicalPixelProvenanceAndTimingChecksPassed']
    assert animation['frameCount'] == 6 and animation['totalDurationMs'] == 560
    assert not animation['userReviewConfirmed'] and animation['releaseBlockerCount'] == 0
    write_json(REC / 'reference-list.json', refs)
    write(REC / 'reference-list.md', (ROOT / OLD / 'taomujianling-exit-reference-list.md').read_text(encoding='utf-8-sig'))
    write_json(QA / 'final-verification.json', verification)
    write_json(QA / 'native-measurements.json', read(OLD_QA / 'taomujianling-exit-runtime-v2-native-measurements.json'))
    write_json(QA / 'manual-observation.json', read(OLD_QA / 'taomujianling-exit-runtime-v2-manual-observation.json'))
    current = dict(entityId='collectible-f01-minion-05', entityName='桃木剑灵', actionId='exit',
        recordedAt=datetime.now(timezone.utc).isoformat(), completeActionCandidate=True,
        frameCount=6, reusedNativeFrames=[1, 2], newBuiltinImageCallsThisBatch=4,
        newlyGeneratedFrames=[3, 4, 5, 6], durationsMs=animation['durationsMs'],
        totalDurationMs=560, loop=False, events=animation['events'],
        manifest=OUTPUT.as_posix() + '/animation.json',
        preview=(PREVIEW / 'index.html').as_posix(),
        referenceList=(REC / 'reference-list.md').as_posix(),
        canonicalReviewItems=(OLD / 'review-taomujianling-exit-items.json').as_posix(),
        status='candidate_pending_user_review', userReviewConfirmed=False,
        unityValidation='not_started', releaseReady=False,
        technicalPixelProvenanceAndTimingChecksPassed=True,
        releaseBlockerCount=0, footSupportMaxXDeviationFromMasterPx=2,
        footSupportMaxYDeviationFromMasterPx=2,
        actualNativeSourceAndPreviewContactsViewed=True,
        originalSpeedPlaybackActuallyViewed=False,
        mandatoryHumanReview='560ms原速中2→3→4枝臂开合和5→6收定；完整上下文及Unity另验。',
        allGameArtComplete=False, globalInventoryOrActionContractEdited=False,
        generationRoute='builtin_image_gen', actualModel=None, actualQuality=None)
    write_json(REC / 'handoff.json', current)
    source_rows = []
    for frame in refs['frames']:
        source_rows.append(f"- 第{frame['frame']}帧 `{frame['outputSourceAbsolutePath']}`：实际参考图 `{frame['references'][0]['absolutePath']}`；用途：{frame['references'][0]['role']}。")
    write(REC / 'handoff.md', '# 桃木剑灵退场完整候选\n\n'
        + '本轮真实补齐03–06共4张原生图，沿用此前已保存01/02，整套6帧560ms。待用户原速目验，Unity未验证；不构成整款上线验收。\n\n'
        + f"预览：`{ROOT / PREVIEW / 'index.html'}`；正式候选：`{ROOT / OUTPUT / 'animation.json'}`。\n\n"
        + '原生1254×1254 RGBA，仅统一alpha≤8清理与45px透明补边到1344；没有逐帧平移、缩放、旋转、镜像、变形或脚底吸附。双木足X/Y相对母图最大偏差均2px；原生顶边20–22px未达到期望24px，实际没有边缘裁切。未标注色彩编码为已验证sRGB。\n\n'
        + '已实际查看原生明暗联系表、1:1木足grid与交付512/128联系表；GIF整数时序、atlas切片、真实调用/参考/源哈希均已核验。尚未通过GUI看实速，2→3→4双枝收放与5→6收定需用户审核。\n\n'
        + '逐图实际参考（无拼图）：\n\n' + '\n'.join(source_rows) + '\n\n'
        + f"完整提示词、回执、逐图参考SHA和用途：`{ROOT / REC / 'reference-list.json'}`。\n\n"
        + 'Git提交、Push、全局清单和审核整合交根窗口处理；未更新已验收idle/hurt或其他角色文件。\n')
    base = '../../../' + OUTPUT.as_posix() + '/previews/'
    items = ''.join('<li>第' + str(f['frame']) + '帧：<code>'
        + html.escape(f['outputSourceAbsolutePath']) + '</code><br>实际参考：<code>'
        + html.escape(f['references'][0]['absolutePath']) + '</code><br>用途：'
        + html.escape(f['references'][0]['role']) + '</li>' for f in refs['frames'])
    page = '''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>桃木剑灵退场·待审核</title>
<style>body{margin:24px;background:#eee6d4;color:#123c36;font:17px system-ui;line-height:1.65}a{color:#12675c}.row{display:flex;gap:16px;flex-wrap:wrap}.large{width:min(512px,90vw)}.small{width:128px}img{max-width:100%}li,code{overflow-wrap:anywhere}</style>
<h1>桃木剑灵·退场完整候选</h1><p>6张真实原生帧，560ms（80/80/80/80/80/160ms），custom:leave@400ms，动作不循环；GIF重复用于审核。</p>
<p>待用户审核；Unity未验证。请重点看2→3→4枝臂张合和5→6收定。双木足X/Y较母图最大偏2px；顶边20–22px，无边缘裁切。</p>
<div class="row"><img class="large" src="BASEexit-light-512.gif" alt="浅底512原速"><img class="large" src="BASEexit-dark-512.gif" alt="深底512原速"></div>
<div class="row"><img class="small" src="BASEexit-light-128.gif" alt="浅底128原速"><img class="small" src="BASEexit-dark-128.gif" alt="深底128原速"></div>
<p><a href="BASEindex.html">打开单次播放和逐帧页面</a></p><img src="BASEcontact-light-dark.png" alt="六帧明暗联系表"><img src="BASEcontact-128-light-dark.png" alt="128联系表"><h2>逐张实际参考图</h2><ul>ITEMS</ul></html>'''.replace('BASE', base).replace('ITEMS', items)
    write(PREVIEW / 'index.html', page)
    owned = read(OLD / 'taomujianling-exit-owned-files.json')
    paths = {row['path'] for row in owned['files']}
    paths.add((OLD / 'taomujianling-exit-owned-files.json').as_posix())
    paths.add('scripts/snapshot_taomu_exit_dec4.py')
    for prefix in (REC, QA, PREVIEW):
        paths.update(p.relative_to(ROOT).as_posix() for p in (ROOT / prefix).rglob('*') if p.is_file())
    paths.discard((REC / 'owned-files.json').as_posix())
    rows = [dict(path=p, absolutePath=str(ROOT / p), bytes=(ROOT / p).stat().st_size,
        sha256=digest(p)) for p in sorted(paths)]
    write_json(REC / 'owned-files.json', dict(schema='lingfu-duiyi.independent-taomu-exit-complete-batch.v1',
        files=rows, fileCount=len(rows), manifestSelfExcluded=True,
        scope='Peachwood sword spirit exit only, including earlier two real native frames and new four real sources.',
        newlyAcceptedActions=0, userReviewConfirmed=False, gitOperationsPerformed=False))
    print(json.dumps(dict(completeCandidate=True, frames=6, durationMs=560,
        preview=str(ROOT / PREVIEW / 'index.html'), ownedFiles=len(rows),
        ownedSHA256=digest(REC / 'owned-files.json'), userReviewConfirmed=False), ensure_ascii=False))


if __name__ == '__main__':
    main()
