"""Record own actual contact views and write handoff; no original-speed view claim."""
import argparse,json
from datetime import datetime,timezone
from package_wusong_idle_hurt_candidate import ROOT,read,write,paths,sha
p=argparse.ArgumentParser();p.add_argument('action',choices=['idle','hurt']);args=p.parse_args();a=args.action;ps=paths(a)
v=ps['prefix']+'-preview-view-observation.json';assert not (ROOT/v).exists()
write(v,dict(entityId='classic-shuihu-wusong',actionId=a,recordedAt=datetime.now(timezone.utc).isoformat(),actuallyViewedContacts=True,viewTool='tools.view_image',files=[ps['output']+'/previews/contact-light-dark.png',ps['output']+'/previews/contact-128-light-dark.png'],observation='Actual512/128 light-dark static contacts viewed: young WuSong face, green headband/tails, prayer beads, green/ivory Daoist clothing, paired curved silver sabres retained one in each own hand, both boots and all blade/hair tips visible. No obvious grey wash/FX in static views. Pose/volume and original-speed continuity require user judgment.',originalSpeedPlaybackActuallyViewed=False,userReviewConfirmed=False,unityValidation='not_started'))
m=read(ps['output']+'/animation.json');h=f'records/continuation-20261127/wusong-{a}-handoff.md'
text=f'''# 武松{a}四帧候选交接

- 仅本角色本动作；状态 candidate_pending_user_review，userReviewConfirmed=false，Unity not_started，releaseReady=false。母图通过不是动作通过。
- 动画：`{ROOT/ps['output']/'animation.json'}`
- 预览：`{ROOT/ps['output']/'previews/index.html'}`；明暗512/128四个GIF时间逐帧验证，静态联系表已实看，未声称观看原速播放。
- QA：`{ROOT/ps['qa']}`；验证：`{ROOT/(ps['prefix']+'-final-verification.json')}`。
- 逐图实际参考图：`{ROOT/ps['refmd']}` 和 JSON同名；全部4张原图各自本次实开并真实传入 `E:\\work\\lingfu-duiyi-art\\classic-expansion-20261129\\wusong-master-v1\\source.png`，用途为武松道家Q身份、绿色行者服装、双戒刀各归原手、体量、材质、画法和相机。无拼图/无其他图作为输入。各图完整路径、用途、SHA、prompt、receipt、generation均逐帧列明。
- 模型/quality 宿主未披露均null；8bit1254RGBA原图逐次同exec保存源+generation+receipt后展示，源birthplan和hash冻结。clone恢复只依赖项目内源和证据，不需要host cache。
- 自己独立靴底根 native[621.25,1215] → pad[666.25,1260]；registration SHA aa09a183cc83524077792e8a80b5335c5a95c224d3cb2cfb8b5fe702bdd3f13a。双刀尖/衣摆不是地面。
- 唯一出图处理：统一alpha≤8置0，RGB不变，加45px透明边至1344；无逐帧fit/平移/缩放/镜像/移脚/复制。2720固定2x2图集、atlas map/timing/events齐全。
- 不改原180母图/全局索引/其他窗口/Git。保存与Push由主窗口按owned清单负责；本agent未提交或Push。

实际保留警告：
'''
for w in m['warnings']:text+='- '+json.dumps(w,ensure_ascii=False)+'\n'
q=ROOT/h;assert not q.exists();q.write_text(text,encoding='utf-8');print(h)
