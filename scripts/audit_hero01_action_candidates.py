"""Audit hero01 candidate file/timing/provenance only, never accept art."""
from pathlib import Path
from html import escape
from PIL import Image
from review_batch_utils import ROOT, read, write, sha, stamp

plan=read('records/continuation-20261127/hero01-action-generation-plan.json')['actions']
entries=[];sources=[];html=[]
for action,data in plan.items():
    qa_name=f'qa/continuation-20261127/hero-01-{action}-candidate.json';qa=read(qa_name)
    animation=qa['animation'];manifest=read(animation);directory=Path(animation).parent
    assert manifest['entityId']=='hero-01' and manifest['actionId']==action
    assert manifest['frameCount']==len(data['frames']) and manifest['durationsMs']==data['durations']
    assert manifest['totalDurationMs']==sum(data['durations']) and manifest['loop']==data['loop']
    assert manifest['exportCanvasSize']==[1344,1344] and manifest['sourceNativeCanvas']==[1254,1254]
    assert manifest['userReviewConfirmed'] is False and qa['userReviewConfirmed'] is False
    assert sha(animation)==qa['animationSha256']
    with Image.open(ROOT/directory/'atlas.png') as atlas:
        atlas.load()
        for frame,source_spec in zip(manifest['frames'],data['frames']):
            source=frame['source'];generation=read(source['generationRecord'])
            assert sha(source['path'])==source['sha256']==generation['sha256']
            assert sha(source['generationRecord'])==source['generationRecordSha256']
            assert sha(generation['prompt'])==generation['promptSha256']
            assert generation['actualModel'] is None and generation['actualQuality'] is None
            receipt=read(generation['hostReceipt']);assert sha(generation['hostReceipt'])==generation['hostReceiptSha256']
            assert receipt['callId']==generation['callId'] and receipt['submittedParameters']==generation['submittedParameters']
            for ref in generation['references']:
                assert sha(ref['path'])==ref['sha256'] and Path(ref['absolutePath']).is_absolute()
                assert ref['actuallyViewedBeforeCall'] and ref['actuallyAttached']
            destination=(directory/frame['file']).as_posix();assert sha(destination)==frame['sha256']
            with Image.open(ROOT/source['path']) as raw,Image.open(ROOT/destination) as delivered:
                assert raw.size==(1254,1254) and raw.mode=='RGBA' and delivered.size==(1344,1344) and delivered.mode=='RGBA'
                cleaned=raw.copy();cleaned.putalpha(raw.getchannel('A').point(lambda a:0 if a<=8 else a))
                expected=Image.new('RGBA',(1344,1344));expected.paste(cleaned,(45,45))
                assert expected.tobytes()==delivered.tobytes()
                x,y,w,h=frame['atlasRectTopLeft'];assert atlas.crop((x,y,x+w,y+h)).tobytes()==delivered.tobytes()
            sources.append(dict(actionId=action,frame=generation['frame'],phase=generation['phase'],file=source['path'],
                absolutePath=str((ROOT/source['path']).resolve()),generationRecord=source['generationRecord'],
                prompt=generation['prompt'],callId=generation['callId'],references=generation['references']))
    for gif in qa['gifTechnicalChecks']:
        assert sha(gif['file'])==gif['sha256']
        with Image.open(ROOT/gif['file']) as opened:
            assert opened.n_frames==len(data['frames']);durations=[]
            for i in range(opened.n_frames):opened.seek(i);durations.append(opened.info['duration'])
            assert durations==data['durations']
    warnings=[w.get('detail',str(w)) for w in qa['warnings']]
    entries.append(dict(id=qa['id'],name='沈青岚 '+action,entityId='hero-01',actionId=action,animation=animation,
        qaRecord=qa_name,previews=qa['previews'],status='candidate_pending_user_review',frameCount=manifest['frameCount'],
        durationsMs=data['durations'],totalDurationMs=sum(data['durations']),loop=data['loop'],warnings=warnings))
    html.append(f'<article><h2>{escape(action)} · {manifest["frameCount"]}帧 / {manifest["totalDurationMs"]}ms</h2><p><a href="../../delivery/animations/hero-01/front3q/{action}/previews/index.html">明暗原速GIF、128px、逐帧及单轮播放器</a></p><img src="../../{qa["contactSheet"]}" alt="{escape(action)}明暗逐帧"><p>待用户审核；脚点与手持身份风险见QA。没有GUI自动化。</p></article>')
write('records/continuation-20261127/review-hero01-items.json',dict(actions=entries,userReviewStatus='pending',allGameArtComplete=False))
write('records/continuation-20261127/hero01-action-reference-inputs.json',dict(recordedAt=stamp(),images=sources,referenceCollagesUsed=False))
lines=['# 沈青岚五套动作的实际参考图','','逐次实际打开并附入。无参考拼图；母图/动作视觉通过与此技术记录分开。','']
for source in sources:
    lines += [f'## {source["file"]}', '',f'提示词：`{source["prompt"]}`；实际调用：`{source["callId"]}`。','']
    lines += [f'- `{r["absolutePath"]}` — {r["role"]}' for r in source['references']]
    lines += ['']
(ROOT/'records/continuation-20261127/hero01-action-reference-inputs.md').write_text('\n'.join(lines),encoding='utf-8')
page=ROOT/'previews/continuation-20261127/hero01-actions.html'
page.write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>沈青岚5动作候选</title><style>body{max-width:1200px;margin:auto;padding:24px;background:#eee6d4;color:#163e35;font:17px/1.7 system-ui}img{width:100%;height:auto}article{background:#fffdf7;border:1px solid #c0ac7e;padding:20px;margin:24px 0;border-radius:10px}a{color:#17634e}</style><h1>沈青岚5套动作 · 请审核这一批</h1><p>28个真实独立重绘源帧。固定整画布透明补边、无逐帧bbox适配或程序变形。技术检查不代表用户视觉验收；完整帧序、身体体积、脚底、木剑持侧、透明边缘、原速及循环接缝仍待审。</p><p><a href="../../records/continuation-20261127/hero01-action-reference-inputs.md">逐张实际参考图绝对路径和用途</a></p>'+''.join(html)+'</html>',encoding='utf-8')
write('qa/continuation-20261127/hero01-five-actions-technical-audit.json',dict(recordedAt=stamp(),actions=len(entries),nativeSources=len(sources),
    errors=[],allSourceAndReferenceAndPromptHashesVerified=True,hostReceiptsBound=True,rgbaPixelsAndFixedTransformVerified=True,
    atlasSlicesVerified=True,all20GifsExactFrameCountAndDurations=True,userVisualReviewStatus='pending',
    computerUseUsed=False,unityValidation='not_started',newAcceptedActions=0,allGameArtComplete=False))
print({'actionsPackaged':len(entries),'nativeSourceFrames':len(sources),'technicalErrors':0,'userVisualReviewStatus':'pending','page':str(page)})
