"""Write an honest candidate handoff from completed action records, then owned separately."""
import argparse,json
from pathlib import Path
from package_zhubajie_candidate import ROOT,SPECS,paths,read
p=argparse.ArgumentParser();p.add_argument('action',choices=list(SPECS));a=p.parse_args();action=a.action;ps=paths(action);spec=SPECS[action]
qa=read(ps['qa']);vf=read(ps['prefix']+'-final-verification.json');obs=read(ps['obs']);plan=read(ps['plan']);n=len(plan['frames'])
assert vf['technicalPixelReferenceAndTimingChecksPassed'] and vf['postPackageContactsActuallyViewed'] and not qa['userReviewConfirmed'] and not qa['releaseReady']
event='无事件' if not spec['events'] else json.dumps(spec['events'],ensure_ascii=False)
text=f'''# 猪八戒{spec['name']}{n}帧候选接续

本批只制作本动作。未改已验收母图、其他角色或根目录inventory/action-contract/README；未操作Git status/HEAD/index/stage/commit/LFS。阶段备份与私有远端Push由主窗口单独处理，本批新增等待其阶段保存与远端核验。

完整动作：`{ROOT/ps['output']/'animation.json'}`。
原速预览：`{ROOT/ps['output']/'previews/index.html'}`。
逐图实际参考：`{ROOT/ps['refmd']}` 及同名JSON。

共{n}张选定原生1254×1254 RGBA帧，独立实际builtin新绘；任何定向纠正另按runtime plan记录，最多每套一次，旧原稿/提示词/回执/birth plan保留。每次调用前实际tools.view_image重新打开同actor已验收母图 `E:/work/lingfu-duiyi-art/classic-expansion-20261129/zhubajie-master-v1/source.png` 并作为真实图像输入；若有编辑目标则在逐图参考中完整列出并实际打开/附入。返回时在同一functions.exec解析output_hint真实缓存路径、逐字节复制PNG进本项目并保存generation/receipt/call后才展示。模型/质量由宿主管理且未披露，均null；无API/CLI/CUA/key路线，无参考拼图。

猪八戒道家Q版：胖粉猪、大肚皮外露、大垂耳/猪鼻、黑金玉帽和画右系带、深绿金边敞袍/象牙裤/棕绳腰/赭围裙/棕鞋、画右小卷尾；解剖右手画左持一根完整直木杆金耙，画右空左手。实际静态观察：{obs['motionObservation']}

时序{'/'.join(map(str,spec['durations']))}ms，总{sum(spec['durations'])}ms，loop={str(spec['loop']).lower()}，{event}。输出1344方图只统一清除alpha≤8并四周45px补透明边，RGB保留、scale1；无逐帧平移、缩放、旋转、镜像、warp、fit或鞋底吸附。冻结本角色原生根[613,1199]→补边根[658,1244]只作元数据；耙尾/衣摆/卷尾不定地，靴底轮廓代理不推定整体移动。

图集{'2×2 2720²' if n==4 else '3×2 4080×2720'}、8px外边/16px内间距、明暗512/128四份原速GIF、512/128明暗联系表、单次HTML播放器及timing/events/registration/processing/QA完整。已实际打开原生明暗contact、原生1:1靴底grid、封装后512/128明暗静态contact；未声称已看过整段原速或通过Unity。

最终技术核对：原生图/提示词/实际参考/receipt/生成计划哈希、统一加工像素、图集切片、每份GIF实际{n}帧及精确时序、动作loop/事件、静态HTML链接均通过。可视触边帧：{vf['nativeVisibleEdgeContactFrames']}；24px余量例外：{json.dumps(vf['margin24pxExceptions'],ensure_ascii=False)}。

状态candidate_pending_user_review、userReviewConfirmed=false、Unity not_started、releaseReady=false；无自动动作验收，不据此声称整款游戏完成。实际WARN及释放阻塞逐项保留在下方。

## 原始WARN逐项

```json
{json.dumps(qa['warnings'],ensure_ascii=False,indent=2)}
```
'''
file=ROOT/f'records/continuation-20261127/zhubajie-{action}-handoff.md';file.write_text(text,encoding='utf-8');print(file)
