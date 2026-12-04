"""Record one finished Guiyan action with all real attempts, without global edits."""
import argparse
from datetime import datetime, timezone
import hashlib
import html
import json
from pathlib import Path
import re
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


def sha(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
def read(p): return json.loads((ROOT / p).read_text(encoding='utf-8-sig'))
def write(p, text):
    q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(text,encoding='utf-8')
def write_json(p, data): write(p,json.dumps(data,ensure_ascii=False,indent=2)+'\n')


def main():
    cli=argparse.ArgumentParser();cli.add_argument('action',choices=['attack','exit']);a=cli.parse_args();action=a.action
    old=Path('records/continuation-20261127');rec=Path(f'records/continuation-20261204/guiyan-{action}')
    qa=Path(f'qa/continuation-20261204/guiyan-{action}');preview=Path(f'previews/continuation-20261204/guiyan-{action}')
    output=Path(f'delivery/animations/collectible-f01-minion-06/front3q/{action}')
    version=3 if (ROOT/old/f'guiyanjianshi-{action}-runtime-plan-v3.json').exists() else 2
    prefix=Path(f'qa/continuation-20261127/guiyanjianshi-{action}-runtime-v{version}')
    planpath=old/f'guiyanjianshi-{action}-runtime-plan-v{version}.json';plan=read(planpath)
    verification=read(str(prefix)+'-final-verification.json');manifest=read(output/'animation.json')
    assert verification['technicalPixelProvenanceAndTimingChecksPassed'] and manifest['frameCount']==6
    assert not manifest['userReviewConfirmed'] and manifest['releaseBlockerCount']==0
    refs=read(old/f'guiyanjianshi-{action}-reference-list.json');attempts=[]
    for file in sorted((ROOT/f'animations/collectible-f01-minion-06/front3q/{action}/source').glob('*.png.generation.json')):
        g=read(file.relative_to(ROOT));assert sha(g['file'])==g['sha256']
        assert read(g['evidence']['receipt'])['captureSameExec']
        attempts.append(dict(source=g['file'],sourceAbsolutePath=str(ROOT/g['file']),sourceSHA256=g['sha256'],
            runtimeSelected=any(f['source']==g['file'] for f in plan['frames']),
            generationRecord=file.relative_to(ROOT).as_posix(),prompt=g['prompt'],
            references=g['references'],receipt=g['evidence']['receipt'],sourceCopySameExec=True))
    refs['allActualNativeAttemptsIncludingSuperseded']=attempts
    write_json(rec/'reference-list.json',refs)
    md='# 归雁剑士'+('普通攻击' if action=='attack' else '退场')+'逐图实际参考\n\n无拼图；只使用内置 imagegen。以下每张原图均保留实际输入、提示词和回执，未入选原图也不隐藏。\n\n'
    for row in attempts:
        md+='## '+row['sourceAbsolutePath']+'\n\n'+('入选运行序列。' if row['runtimeSelected'] else '未入选；原图与实际回执保留。')+'\n\n'
        for ref in row['references']:md+='- 实际参考：`'+ref['absolutePath']+'`\n- 用途：'+ref['role']+'\n- SHA256：`'+ref['sha256']+'`\n'
        md+='\n提示词：`'+str(ROOT/row['prompt'])+'`；回执：`'+str(ROOT/row['receipt'])+'`。\n\n'
    write(rec/'reference-list.md',md)
    write_json(qa/'final-verification.json',verification)
    measure=read(str(prefix)+'-native-measurements.json');write_json(qa/'native-measurements.json',measure)
    observation=read(str(prefix)+'-manual-observation.json');write_json(qa/'manual-observation.json',observation)
    master=measure['frames'][0];maxx=max(abs(foot['bottom7pxSupportXProxy']-master['feet'][i]['bottom7pxSupportXProxy']) for frame in measure['frames'][1:] for i,foot in enumerate(frame['feet']))
    maxy=max(abs(foot['soleBottomYExclusive']-master['feet'][i]['soleBottomYExclusive']) for frame in measure['frames'][1:] for i,foot in enumerate(frame['feet']))
    data=dict(entityId='collectible-f01-minion-06',entityName='归雁剑士',actionId=action,
        recordedAt=datetime.now(timezone.utc).isoformat(),completeActionCandidate=True,
        manifest=(output/'animation.json').as_posix(),preview=(preview/'index.html').as_posix(),
        canonicalReviewItems=(old/f'review-guiyanjianshi-{action}-items.json').as_posix(),
        frameCount=6,totalNativeAttempts=len(attempts),durationsMs=manifest['durationsMs'],
        totalDurationMs=manifest['totalDurationMs'],events=manifest['events'],loop=False,
        status='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started',
        releaseReady=False,releaseBlockerCount=0,nativeFootProxyMaxXDeviationPx=maxx,
        nativeFootMaxYDeviationPx=maxy,sourceAnchorTopLeft=[630.5,1221],anchorTopLeft=[675.5,1266],
        globalInventoryOrActionContractEdited=False,gitOperationsPerformed=False,
        originalSpeedPlaybackActuallyViewed=False,allGameArtComplete=False)
    write_json(rec/'handoff.json',data)
    write(rec/'handoff.md','# 归雁剑士'+('普通攻击' if action=='attack' else '退场')+'完整候选\n\n'
        +f"6帧、{manifest['totalDurationMs']}ms，真实原生尝试{len(attempts)}张。待用户原速目验、Unity未验证。\n\n"
        +f"预览：`{ROOT/preview/'index.html'}`；正式候选：`{ROOT/output/'animation.json'}`。\n\n"
        +'沿用本角色冻结根和ROI：1254RGBA仅统一alpha≤8清理及45透明补边到1344，无逐帧像素变换。靴底同法测量相对母图X最大'+str(maxx)+'px、Y最大'+str(maxy)+'px。\n\n'
        +observation['motionObservation']+'\n\n'+observation['rootObservation']+'\n\n'
        +f"全部实际参考（逐原图含未入选稿）、用途、SHA、提示词与回执：`{ROOT/rec/'reference-list.md'}`。\n\n"
        +'已实看原生明暗联系表、1:1靴底grid和交付512/128联系表。GIF时序、atlas与源/参考/回执SHA技术检查已通过，不代替原速或Unity人审。Git和全局台账交根窗口。\n')
    base='../../../'+output.as_posix()+'/previews/'
    title='归雁剑士·'+('普通攻击' if action=='attack' else '退场')+'完整候选'
    links=''.join('<li>第'+str(f['frame'])+'帧'+html.escape(f['phase'])+''.join('<br>实际参考：<code>'+html.escape(r['absolutePath'])+'</code><br>用途：'+html.escape(r['role']) for r in f['references'])+'</li>' for f in refs['frames'])
    page='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>TITLE</title><style>body{margin:24px;font:17px system-ui;line-height:1.65;background:#eee6d4;color:#123c36}.row{display:flex;gap:16px;flex-wrap:wrap}img{max-width:100%}.large{width:min(512px,90vw)}.small{width:128px}li,code{overflow-wrap:anywhere}</style><h1>TITLE</h1><p>6张真实原生帧，TOTALms；DURATIONSms。EVENT。候选待用户审核，Unity未验。</p><p>请检查左手单剑及左髋单鞘、右手包带、独一挎包和铺盖卷、靴底恢复、表情/袖口/红穗连续性。GIF重复用于审核，动作本身不循环。</p><div class="row"><img class="large" src="BASEACTION-light-512.gif" alt="浅底512原速"><img class="large" src="BASEACTION-dark-512.gif" alt="深底512原速"></div><div class="row"><img class="small" src="BASEACTION-light-128.gif" alt="浅底128原速"><img class="small" src="BASEACTION-dark-128.gif" alt="深底128原速"></div><p><a href="BASEindex.html">打开单次播放器和逐帧预览</a></p><img src="BASEcontact-light-dark.png" alt="明暗六帧联系表"><img src="BASEcontact-128-light-dark.png" alt="128联系表"><h2>逐帧实际参考</h2><ul>LINKS</ul></html>'''
    for key,value in [('TITLE',title),('TOTAL',str(manifest['totalDurationMs'])),('DURATIONS','/'.join(map(str,manifest['durationsMs']))),('EVENT',html.escape(json.dumps(manifest['events'],ensure_ascii=False))),('BASE',base),('ACTION',action),('LINKS',links)]:page=page.replace(key,value)
    write(preview/'index.html',page)
    for uri in re.findall(r'(?:src|href)="([^"]+)"',page):assert (ROOT/preview/unquote(uri)).resolve().is_file()
    paths={r['path'] for r in read(old/f'guiyanjianshi-{action}-owned-files.json')['files']}
    paths.add((old/f'guiyanjianshi-{action}-owned-files.json').as_posix())
    paths.update(['scripts/capture_guiyan_dec4.py','scripts/snapshot_guiyan_dec4.py'])
    for prefix in [rec,qa,preview,Path(f'prompts/continuation-20261204/guiyan-{action}')]:paths.update(p.relative_to(ROOT).as_posix() for p in (ROOT/prefix).rglob('*') if p.is_file())
    paths.discard((rec/'owned-files.json').as_posix())
    for row in attempts:
        g=read(row['generationRecord']);paths.update([g['prompt'],g['referenceInputRecord'],g['evidence']['receipt'],g['generationPlan']])
    rows=[dict(path=p,absolutePath=str(ROOT/p),bytes=(ROOT/p).stat().st_size,sha256=sha(p)) for p in sorted(paths)]
    write_json(rec/'owned-files.json',dict(entityId='collectible-f01-minion-06',actionId=action,files=rows,fileCount=len(rows),selfExcluded=True,userReviewConfirmed=False,newAcceptedActions=0))
    print(json.dumps(dict(action=action,completeCandidate=True,frames=6,preview=str(ROOT/preview/'index.html'),ownedFiles=len(rows),ownedSHA256=sha(rec/'owned-files.json'),releaseBlockerCount=0),ensure_ascii=False))


if __name__=='__main__':main()
