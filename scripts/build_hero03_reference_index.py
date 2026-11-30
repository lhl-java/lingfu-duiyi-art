"""Publish per-frame actual absolute reference paths, purposes and source hashes."""
import argparse
from hero03_motion_plan import ROOT, CONFIG, read, write, sha, stamp, selected_sources
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--action',choices=['idle','hurt','cast'],required=True)
args=parser.parse_args()
selected=selected_sources()['actions'][args.action]
records=[]
lines=[f'# 胡百草 hero-03 · {args.action} 候选逐图参考', '',
       '使用内置 image_gen.imagegen；模型、质量未披露，均记为 null。每次调用前实际打开母图、本人上一帧候选及 mail/team，且按记录顺序输入原文件；没有参考拼图。用户验收待定。','']
for index in range(1,len(CONFIG[args.action]['phases'])+1):
    source=selected[str(index)]
    g=read(source+'.generation.json')
    assert sha(source)==g['sha256'] and sha(g['prompt'])==g['promptSha256']
    for r in g['references']:
        assert sha(r['path'])==r['sha256'] and r['actuallyViewedBeforeCall'] and r['actuallyAttached']
    record=dict(frame=index,phase=g['phase'],sourceAbsolutePath=str(ROOT/source),sourceSha256=g['sha256'],
        outputAbsolutePath=str(ROOT/f'delivery/animations/hero-03/front3q/{args.action}/frames/frame-{index-1:02d}.png'),
        generationRecord=source+'.generation.json',promptAbsolutePath=str(ROOT/g['prompt']),promptSha256=g['promptSha256'],
        actualModel=g['actualModel'],actualQuality=g['actualQuality'],references=g['references'],referenceCollage=None)
    records.append(record)
    lines += [f'## 成图 {index:02d} · {g["phase"]}', '',f'- 原始成图：`{record["sourceAbsolutePath"]}`',f'- 交付补边：`{record["outputAbsolutePath"]}`', f'- 提示词：`{record["promptAbsolutePath"]}`','', '参考图：','']
    for r in g['references']:
        lines += [f'- `{r["absolutePath"]}` — {r["role"]}；SHA256 `{r["sha256"]}`。']
    lines.append('')
base=f'records/continuation-20261127/hero-03-{args.action}-reference-list'
write(base+'.json',dict(entityId='hero-03',actionId=args.action,recordedAt=stamp(),frames=records,referenceCollage=None,userReviewConfirmed=False))
(ROOT/(base+'.md')).write_text('\n'.join(lines),encoding='utf-8')
print(base+'.md')
