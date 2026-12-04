"""Create traceable technical review wrappers only; never modifies native artwork."""
import hashlib
import html
import json
import os
from pathlib import Path
import sys
from urllib.parse import quote
from PIL import Image

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'scripts'))
import package_frost_enter_dec4 as pipeline
REC='records/continuation-20261204/frost-enter'
QA='qa/continuation-20261204/frost-enter'
PREVIEW='previews/continuation-20261204/frost-enter'

def metadata(path, source, operation, **extra):
    pipeline.base.write(path+'.processing.json',dict(file=path,sha256=pipeline.base.sha(path),
        operation=operation,derivedFrom=[dict(path=source,sha256=pipeline.base.sha(source))],
        technicalPreviewOnly=True,notDeliveryArtwork=True,newAiCalls=0,**extra))

def main():
    p=pipeline.paths('enter')
    source='animations/collectible-f01-minion-07/front3q/enter/source/frame-03-v2.png'
    image=Image.open(ROOT/source).convert('RGBA')
    contact=Image.new('RGB',(1600,800))
    for i,color in enumerate(['#eee6d4','#123c36']):
        back=Image.new('RGBA',image.size,color);back.alpha_composite(image)
        contact.paste(back.convert('RGB').resize((800,800),Image.Resampling.LANCZOS),(800*i,0))
    path=QA+'/frame-03-v2-light-dark.png';contact.save(ROOT/path)
    metadata(path,source,'Light/dark compositing and uniform preview downsample only.',previewCell=[800,800])
    source='animations/collectible-f01-minion-07/front3q/enter/source/frame-04-v1.png'
    image=pipeline.base.clean(Image.open(ROOT/source).convert('RGBA'))
    back=Image.new('RGBA',image.size,'#123c36');back.alpha_composite(image)
    path=QA+'/frame-04-cleaned-native-crop.png'
    back.convert('RGB').crop((600,80,1100,780)).save(ROOT/path)
    metadata(path,source,'Uniform alpha<=8 cleanup then native 1:1 crop over dark background; preview only.',
        cropRect=[600,80,1100,780],sourceScale=1)
    md=ROOT/p['refmd']
    text=md.read_text(encoding='utf-8').replace('原图、回执、generation同exec保存。',
        '第1/2帧为旧批真实落盘来源，第4/5/6帧原图、回执和generation同exec保存；第3帧回执在真实出图exec写入，原图在下一exec纠正路径解析后逐字节复制，captureSameExec=false及原始错误回执均保留，未虚构同exec复制。')
    md.write_text(text,encoding='utf-8')
    qa=pipeline.base.read(p['qa']); final=pipeline.base.read(p['prefix']+'-final-verification.json')
    doc=ROOT/PREVIEW/'index.html';doc.parent.mkdir(parents=True,exist_ok=True)
    def link(rel):return quote(os.path.relpath(ROOT/rel,doc.parent).replace('\\','/'),safe='/')
    images=''.join(f'<figure><figcaption>{theme} · {size}px · 560ms 原速</figcaption><img width="{size}" src="{link(p["output"]+f"/previews/enter-{theme}-{size}.gif")}"></figure>' for size in [512,128] for theme in ['light','dark'])
    frames=''.join(f'<a href="{link(p["output"]+f"/frames/frame-{i:02d}.png")}">帧{i+1}</a> ' for i in range(6))
    doc.write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>霜眉剑师出场六帧待审</title><style>body{margin:24px;background:#eee6d4;color:#123c36;font:17px system-ui;line-height:1.65}.row{display:flex;flex-wrap:wrap;gap:16px}figure{margin:0}img{max-width:100%;height:auto}a{color:#8c3d22}</style><h1>霜眉剑师 · 出场待审核</h1><p>六帧，560ms，80/80/80/120/100/100ms；单次动作，reveal事件位于240ms。浅深底GIF按原时序循环展示便于目验，128像素另列。Unity未验证。</p><p>白发白眉的老太太剑师、玉色象牙金纹厚毛边服装、唯一黑金入鞘剑。请重点看第四帧腰扣和链条细节变化、致意到收手的连贯性。原生靴支撑范围：画面左x2.5px/y2px，画面右x2px/y3px，未做程序对齐。</p><div class="row">'+images+'</div><p>'+frames+'</p><p><a href="'+link(p['output']+'/previews/index.html')+'">单轮PNG实速播放器与完整逐图参考</a> · <a href="'+link(p['refmd'])+'">参考图清单</a></p><img src="'+link(p['output']+'/previews/contact-light-dark.png')+'"><img src="'+link(p['output']+'/previews/contact-128-light-dark.png')+'"></html>',encoding='utf-8')
    handoff=f'''# 霜眉剑师出场 · 2026-12-04 候选交接

已补齐6张真实原生姿势，560ms：80/80/80/120/100/100ms；reveal@240ms。旧01/02沿用；03真实透明返修v2，04/05/06新画。新增内置imagegen调用4次，实际模型和质量未披露，记录null。

- 完整包：`{p['output']}/animation.json`。
- 独立审核预览：`{PREVIEW}/index.html`；正式包预览有单轮PNG播放器、明暗512与128实速GIF及逐帧图。
- 逐图实际参考清单：`{p['refmd']}` 与 `.json`。
- 原生测量：`{p['measure']}`；原生联系表和1:1靴部网格已实际打开核对。
- 技术复核：`{p['prefix']}-final-verification.json`，6帧来源/提示词/参考/回执哈希、alpha<=8与45px补边、图集切片像素、GIF帧数与时序、事件和HTML链接通过。原生1254，交付1344，固定根[677.5,1225]→[722.5,1270]，不做平移、缩放、旋转、镜像或脚底吸附。
- 当前用户验收：待审核，新增通过数0；Unity未开始，releaseReady=false，技术release blocker={qa['releaseBlockerCount']}。

画面左靴原生支持点x范围2.5px/y范围2px，画面右x范围2px/y范围3px。所有原画可见内容留边均>=24px。第四帧腰扣与金链的细节形状相较相邻帧有变化，已明确提示用户在原速审核。未把技术检查当作用户通过。

第三帧的实际出图成功；保存路径解析曾错误地把输出说明中两个C路径连到一起。错误回执保留为`frame-03-receipt-before-path-correction.json`；纠正后的回执明确captureSameExec=false、receiptOriginallyWrittenSameExec=true，原图在下一exec按真实返回路径逐字节复制到E并验证SHA256={pipeline.EXCEPTION_SHA}。打包/核验只为这个确切源和SHA绑定显式例外，不放宽其他帧的同exec捕获检查。未把旧prepared-not-called记录改成历史成功，也没有虚构生成失败。

原旧出场03v1背景wash原图、旧计划和旧prepared记录均未覆盖。新计划v4是03的出生绑定，v5只明确04致意峰值和05回收阶段，03出生计划继续保留。只修改本角色专属文件，未动全局contract/catalogue/inventory/PUBLICATION/README或共享参考台账，未Git提交。
'''
    (ROOT/REC/'handoff.md').write_text(handoff,encoding='utf-8')
    pipeline.base.write(REC+'/completion-summary.json',dict(entityId=pipeline.base.EID,entityName='霜眉剑师',actionId='enter',
        sourceCount=6,newRealImagegenCalls=4,totalDurationMs=560,events=[dict(name='custom:reveal',atMs=240)],
        manifest=p['output']+'/animation.json',qa=p['qa'],referenceList=p['refs'],referenceListMarkdown=p['refmd'],
        preview=PREVIEW+'/index.html',technicalVerification=p['prefix']+'-final-verification.json',
        releaseBlockerCount=qa['releaseBlockerCount'],userReviewConfirmed=False,newAcceptedActions=0,
        unityValidation='not_started',captureBoundaryExceptionSourceSHA256=pipeline.EXCEPTION_SHA,
        globalContractModified=False,gitOperationsPerformed=False))
    print(json.dumps(dict(preview=PREVIEW+'/index.html',handoff=REC+'/handoff.md',newAcceptedActions=0)))

if __name__=='__main__':main()
