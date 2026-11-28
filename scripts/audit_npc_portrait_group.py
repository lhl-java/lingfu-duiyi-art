"""Check exact NPC source/export evidence and create review artifacts; no acceptance."""
from html import escape
from pathlib import Path
from PIL import Image, ImageDraw
from review_batch_utils import ROOT, read, write, sha, stamp
from stage_character_master import alpha_measure

rows=[r for r in read('records/art-inventory.json')['items'] if r['id'].startswith('npc-')]
queue=read('records/continuation-20261127/review-npc-items.json')
assert len(queue['props'])==12
assert all(p['status']=='candidate_pending_user_review' for p in queue['props'])
names={'normal':'平常','happy':'开心','concerned':'担忧'}
contact=Image.new('RGB',(1536,1400),'#eee6d4')
report=[]
cards=[]
for y,row in enumerate(rows):
    state_cards=[]
    for x,variant in enumerate(row['variants']):
        item=next(p for p in queue['props'] if p['id']==variant['id'])
        source=f"art/characters/{row['id']}-{variant['state']}-v1.png"
        generation_name=source+'.generation.json'
        generation=read(generation_name)
        processing=read(item['file']+'.processing.json')
        assert sha(source)==generation['sha256']
        assert sha(generation['prompt'])==generation['promptSha256']
        assert sha(item['file'])==item['sha256']==processing['sha256']
        assert processing['derivedFrom'][0]['generationRecordSha256']==sha(generation_name)
        assert generation['actualModel'] is None and generation['actualQuality'] is None
        for ref in generation['references']:
            assert sha(ref['path'])==ref['sha256']
            assert Path(ref['absolutePath']).resolve()==(ROOT/ref['path']).resolve()
        with Image.open(ROOT/source) as raw:
            raw.load()
            assert raw.mode=='RGBA' and raw.size==(1254,1254)
            assert raw.getchannel('A').histogram()[0]>0
            expected=Image.new('RGBA',(768,896))
            expected.paste(raw.convert('RGBa').resize((768,768),Image.Resampling.LANCZOS).convert('RGBA'),(0,64))
            source_alpha=alpha_measure(raw,8)
            assert min(source_alpha['marginsLTRBPixels'])>=4
        with Image.open(ROOT/item['file']) as formal:
            formal.load()
            assert formal.mode=='RGBA' and formal.size==(768,896)
            assert expected.tobytes()==formal.tobytes()
            thumb=formal.convert('RGBa').resize((256,299),Image.Resampling.LANCZOS).convert('RGBA')
            for background_index,color in enumerate(('#eee6d4','#123c36')):
                left=(x*2+background_index)*256
                top=y*350
                contact.paste(color,(left,top,left+256,top+350))
                contact.paste(thumb,(left,top),thumb)
                label=row['id']+' / '+variant['state']
                ImageDraw.Draw(contact).text((left+8,top+308),label,fill='#21604e' if background_index==0 else '#eee6d4')
        entry=dict(id=item['id'],name=item['name'],source=source,absoluteSourcePath=str(ROOT/source),
            sourceSha256=sha(source),generationRecord=generation_name,generationRecordSha256=sha(generation_name),
            formalOutput=item['file'],formalSha256=sha(item['file']),sourceNativeCanvas=[1254,1254],
            outputCanvas=[768,896],sourceScale=768/1254,sourceOffset=[0,64],upscaled=False,
            sourceAlphaAbove8=source_alpha,actualReferences=generation['references'],referenceCollagesUsed=False,
            prompt=generation['prompt'],tool='image_gen.imagegen',actualModel=None,actualQuality=None,
            fileAndFixedTransformChecks='pass',userVisualReviewStatus='pending',artAcceptance='candidate_pending_user_review',
            warnings=item['warnings'])
        report.append(entry)
        references=''.join('<li><code>'+escape(ref['absolutePath'])+'</code><br>'+escape(ref['role'])+'</li>' for ref in entry['actualReferences'])
        state_cards.append('<article><h3>'+escape(names[variant['state']])+'</h3><div class="art"><img alt="'+escape(item['name'])+'" src="../../'+item['file']+'"></div><p><a href="../../'+source+'">原生源图</a> · <a href="../../'+generation['prompt']+'">提示词</a> · <a href="../../'+item['qaRecord']+'">技术记录</a></p><details><summary>参考图：实际输入</summary><ol>'+references+'</ol></details></article>')
    cards.append('<section><h2>'+escape(row['name'])+' '+row['id']+'</h2><div class="states">'+''.join(state_cards)+'</div></section>')

contact_name='qa/continuation-20261127/npc-portraits-contact-light-dark.png'
assert not (ROOT/contact_name).exists()
contact.save(ROOT/contact_name)
write(contact_name+'.processing.json',dict(file=contact_name,sha256=sha(contact_name),formalAsset=False,
    operation='12_candidate_portraits_light_dark_contact_preview_only',
    derivedFrom=[dict(path=p['file'],sha256=p['sha256']) for p in queue['props']]))
report_name='records/continuation-20261127/npc-reference-inputs.json'
write(report_name,dict(recordedAt=stamp(),sourceImageCount=12,entries=report,userReviewStatus='pending',
    referenceCollagesUsed=False,allGameArtComplete=False,checkScope='Exact file/hash/RGBA/alpha/native size/shared transform only; no user visual approval.'))
md=['# NPC 本批实际参考图清单','',
    '12 张均通过内建 image_gen 生成/编辑；未知模型和质量未推测。每次生成前已实际打开列出的图，并作为图像输入。没有使用参考拼图。四位 NPC 没有历史身份图，平常态依已采用项目设定新建身份，其他表情以本批平常态候选为编辑目标。全部待用户审核。','']
for item in report:
    md.extend(['## '+item['name'],'','成图：`'+item['absoluteSourcePath']+'`','',
        '导出：`'+str(ROOT/item['formalOutput'])+'`',''])
    md.extend('- `'+ref['absolutePath']+'`：'+ref['role'] for ref in item['actualReferences'])
    md.extend(['','提示词：`'+str(ROOT/item['prompt'])+'`',''])
(ROOT/'records/continuation-20261127/npc-reference-inputs.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
page='previews/continuation-20261127/npc-portraits.html'
html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>NPC 表情候选 · 待审核</title><style>body{margin:0;padding:24px;background:#e9dfca;color:#183c33;font:16px system-ui,sans-serif;line-height:1.6}main{max-width:1400px;margin:auto}.states{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}article{background:#f8f1e3;border:1px solid #bb9b5a;border-radius:12px;padding:16px;overflow-wrap:anywhere}h1,h2,h3{margin:.3em 0}.art{background:var(--art-bg,#eee6d4);border-radius:8px;text-align:center}.art img{display:block;width:100%;max-height:560px;object-fit:contain}button{padding:10px 18px;margin:0 8px 12px 0;border:1px solid #8b733f;border-radius:8px;cursor:pointer}a{color:#26685a}summary{cursor:pointer}code{font-size:12px}section{margin-top:32px}@media(max-width:800px){.states{grid-template-columns:1fr}}</style><main><h1>NPC 三种表情候选</h1><p>请审核这一批：引路童、牌铺掌柜、云笺信使、山门执事，共 12 张。平常、开心、担忧为独立静态表情。当前全部待审；技术检查不等于美术通过。</p><p>源图原生 1254×1254 RGBA，统一整画布缩小至 768×768 并置入 768×896；没有逐状态按包围盒缩放或重新居中。请对照脸型、表情、手指、道具和衣纹，以及切换时的大小和位置。</p><button onclick="document.documentElement.style.setProperty('--art-bg','#eee6d4')">浅色背景</button><button onclick="document.documentElement.style.setProperty('--art-bg','#123c36')">深色背景</button><p><a href="../../records/continuation-20261127/npc-reference-inputs.md">逐张实际参考图清单</a> · <a href="../../qa/continuation-20261127/npc-portraits-contact-light-dark.png">全部深浅底对照</a></p>'''+''.join(cards)+'</main></html>'
assert not (ROOT/page).exists()
(ROOT/page).write_text(html,encoding='utf-8')
for item in queue['props']:
    item['previews'] += [page,contact_name]
write('records/continuation-20261127/review-npc-items.json',queue)
write('qa/continuation-20261127/npc-portraits-group-audit.json',dict(recordedAt=stamp(),count=12,
    technicalErrors=[],entries=[{k:v for k,v in e.items() if k not in ('actualReferences',)} for e in report],
    page=page,pageSha256=sha(page),contact=contact_name,contactSha256=sha(contact_name),
    referenceReport=report_name,referenceReportSha256=sha(report_name),userVisualReviewStatus='pending',newAcceptances=0))
print(dict(npcPortraitsChecked=12,technicalErrors=0,page=page,newAcceptances=0,userVisualReviewStatus='pending'))
