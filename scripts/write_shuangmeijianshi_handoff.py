"""Write the elderly-female-swordteacher candidate handoff from its own frozen identity records."""
import argparse, json
from package_shuangmeijianshi_candidate import ROOT, paths, read, sha
p = argparse.ArgumentParser()
p.add_argument('action')
a = p.parse_args()
ps = paths(a.action)
q = read(ps['qa'])
m = read(ps['output'] + '/animation.json')
o = read(ps['obs'])
plan = read(ps['plan'])
reg = read(plan['sharedRootRegistration'])
lines = [f'# 霜眉剑师 {a.action} 完整候选接续', '', f"完整包：`{ROOT / ps['output'] / 'animation.json'}`；预览：`{ROOT / ps['output'] / 'previews/index.html'}`。", '', f"实际独立新绘{m['frameCount']}张，时序{m['durationsMs']}ms，总{m['totalDurationMs']}ms，loop={m['loop']}，事件{m['events']}。", '', f"逐图实际参考绝对路径、用途和回执：`{ROOT / ps['refmd']}`。", '', f"唯一PRIMARY：`{reg['nativeMaster']['absolutePath']}`；用途：{reg['identityObservation']}", '', f"1254原生RGBA仅alpha<=8统一清理及45px透明padding至1344；native root{reg['sourceAnchorTopLeft']}→padded{reg['anchorTopLeft']}，坐标仅元数据，不做逐帧平移/缩放/旋转/镜像/warp或脚底吸附。剑鞘、流苏和衣袍尖端不是脚底。", '', f"实际查看native明暗contact、1:1靴底grid和交付512/128contact：{o.get('postPackageContactsActuallyViewed', False)}。未观看原速整段，不冒称时间连续性通过；userReviewConfirmed=false、releaseReady=false、Unitynot_started。", '', f"技术核验：`{ROOT / (ps['prefix'] + '-final-verification.json')}`；精确文件SHA：`{ROOT / ps['owned']}`。", '', '## 实际观察', '', o.get('motionObservation', ''), '', o.get('rootObservation', ''), '', '## 全部WARN', '']
for w in q['warnings']:
    lines += ['```json', json.dumps(w, ensure_ascii=False, indent=2), '```', '']
name = f'records/continuation-20261127/shuangmeijianshi-{a.action}-handoff.md'
(ROOT / name).write_text('\n'.join(lines) + '\n', encoding='utf-8')
print(name)
