"""Audit the accepted native card illustrations and export an art-only gallery."""
from pathlib import Path
from collections import Counter,defaultdict
from PIL import Image,ImageDraw,ImageFont
import json,html
from continue_card_production import ROOT,read,write,rel,sha,stamp
inventory=read(ROOT/'records/art-inventory.json')
cards=[x for x in inventory['items'] if x['category']=='card-art' and x['card'].get('role')!='system_compensation']
system_cards=[x for x in inventory['items'] if x['category']=='card-art' and x['card'].get('role')=='system_compensation']
assert len(cards)==120
required_count=len(cards)+len(system_cards)
cards.extend(row for row in system_cards if row['artAcceptance']=='accepted')
errors=[];assets=[];hash_groups=defaultdict(list);legacy_prompt_notes=[]
for row in cards:
    cid=row['card']['cardId'];file=ROOT/row['formalOutputPath'];source=ROOT/row['sourceDesignPath']
    genpath=ROOT/row['generationRecord'];procpath=ROOT/row['processingRecord']
    try:
        if row['artAcceptance']!='accepted':raise ValueError('not visually accepted')
        if file.read_bytes()[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('not actual PNG')
        with Image.open(file) as im:im.verify()
        with Image.open(file) as im:size=list(im.size);mode=im.mode
        if min(size)<1024 or size[0]!=size[1]:raise ValueError('below square native minimum')
        digest=sha(file)
        if digest!=sha(source):raise ValueError('formal/source pixels differ')
        gen=read(genpath);proc=read(procpath)
        if digest!=gen['sha256'] or digest!=proc['sha256']:raise ValueError('provenance hash mismatch')
        if gen.get('actualModel') is not None or gen.get('actualQuality') is not None:raise ValueError('unexpected claimed returned model/quality; audit manually')
        pp=ROOT/gen['prompt']
        current_prompt_sha=sha(pp)
        if gen.get('promptSha256'):
            if gen['promptSha256']!=current_prompt_sha:raise ValueError('prompt differs from provenance')
            prompt_evidence='generation_record_prompt_hash_matches'
        elif isinstance(gen.get('submittedParameters',{}).get('prompt'),str):
            if gen['submittedParameters']['prompt'].strip()!=pp.read_text(encoding='utf-8-sig').strip():raise ValueError('prompt text differs from submitted literal')
            prompt_evidence='submitted_literal_matches_current_text; historical_prompt_file_hash_not_captured'
            legacy_prompt_notes.append({'id':cid,'evidence':prompt_evidence,'currentPromptSha256':current_prompt_sha})
        else:
            prompt_evidence='historical_record_references_saved_prompt_file; original_file_hash_not_captured'
            legacy_prompt_notes.append({'id':cid,'evidence':prompt_evidence,'currentPromptSha256':current_prompt_sha})
        hash_groups[digest].append(cid)
        assets.append({'id':cid,'name':row['name'],'faction':row['card']['factionId'],'type':row['card']['type'],
          'collectible':row['card']['collectible'],'image':row['formalOutputPath'],'size':size,'mode':mode,'sha256':digest,
          'source':row['sourceDesignPath'],'generationRecord':row['generationRecord'],'processingRecord':row['processingRecord'],
          'promptEvidence':prompt_evidence,'currentPromptSha256':current_prompt_sha,
          'artAcceptance':'accepted_static_card_illustration','unityValidation':'not_started'})
    except Exception as exc:errors.append({'id':cid,'error':str(exc)})
duplicates=[ids for ids in hash_groups.values() if len(ids)>1]
if duplicates:errors.append({'duplicateImageGroups':duplicates})
report={'checkedAt':stamp(),'required':required_count,'passedFiles':len(assets),'errors':errors,
  'distinctImageHashes':len(hash_groups),'initial120IllustrationsAccepted':len(assets)>=120 and not errors,
  'allCardIllustrationsAccepted':len(assets)==required_count and not errors,
  'additionalSystemCardRows':[{'id':x['id'],'file':x['formalOutputPath'],'artAcceptance':x['artAcceptance'],'fileExists':(ROOT/x['formalOutputPath']).is_file()} for x in system_cards],
    'allGameArtComplete':False,'scope':'Original 108 collectible cards, 12 token cards and the separately tracked system compensation spell.',
  'types':dict(Counter(a['type'] for a in assets)),'collectible':sum(a['collectible'] for a in assets),
  'nativeSizes':dict(Counter('x'.join(map(str,a['size'])) for a in assets)),
  'actualModelQuality':'Not disclosed by built-in entry. Config targets are retained in individual source records.',
  'legacyPromptEvidenceNotes':legacy_prompt_notes,'files':assets}
write(ROOT/'qa/card-collection-native-audit.json',report)
if errors:print(json.dumps({'errors':errors},ensure_ascii=False));raise SystemExit(1)
write(ROOT/'delivery/cards/collection.json',{'game':'灵符对弈','schemaVersion':1,'coordinateOrigin':'top-left',
  'initial120IllustrationsAccepted':report['initial120IllustrationsAccepted'],
  'allCardIllustrationsAccepted':report['allCardIllustrationsAccepted'],
  'requiredCardIllustrations':120+len(system_cards),'additionalSystemCardRows':report['additionalSystemCardRows'],
  'allGameArtComplete':False,'cards':assets})
out=ROOT/'previews/cards';out.mkdir(parents=True,exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16);small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',11)
contacts=[]
for page in range((len(assets)+29)//30):
    sheet=Image.new('RGB',(1200,1230),'#eee6d4');draw=ImageDraw.Draw(sheet);sources=[]
    for n,a in enumerate(assets[page*30:(page+1)*30]):
        x=(n%6)*200;y=(n//6)*246
        with Image.open(ROOT/a['image']) as im:
            im=im.convert('RGB');im.thumbnail((188,188),Image.Resampling.LANCZOS);sheet.paste(im,(x+6,y+6))
        draw.text((x+6,y+198),a['name'],font=font,fill='#214d42')
        draw.text((x+6,y+225),a['id'],font=small,fill='#597267');sources.append({'path':a['image'],'sha256':a['sha256']})
    p=out/f'card-contact-{page+1:02d}.jpg';sheet.save(p,quality=94);contacts.append(rel(p))
    write(Path(str(p)+'.processing.json'),{'operation':'contact_sheet_downsample_for_review','derivedFrom':sources,
      'sha256':sha(p),'formalAsset':False,'nativeDetailUpscaled':False})
markup=[]
for a in assets:
    url='../../'+a['image'];name=html.escape(a['name']);cid=a['id']
    markup.append(f'<article data-key="{html.escape(cid+name+a["faction"]+a["type"])}"><a href="{url}"><img loading="lazy" src="{url}" alt="{name}"></a><b>{name}</b><code>{cid}</code><small>{a["faction"]} · {a["type"]} · {a["size"][0]}²</small></article>')
page='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>灵符对弈 · 120卡图检视</title><style>body{margin:0;background:#eee6d4;color:#214d42;font:16px system-ui}header{position:sticky;top:0;background:#eee6d4f2;padding:20px 4vw;border-bottom:1px solid #b99d55}h1{margin:0 0 8px}input{font:inherit;padding:10px;width:min(80vw,500px);border:1px solid #9ebbb0;border-radius:8px}main{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:20px;padding:24px 4vw}article{display:flex;flex-direction:column;gap:5px;min-width:0}img{width:100%;border-radius:14px}code,small{overflow-wrap:anywhere;font-size:12px;color:#597267}p{font-size:14px;margin:8px 0}</style><header><h1>灵符对弈 · 120幅卡图</h1><p>108可收集卡＋12衍生卡。静态卡图已验收；角色动作、UI与Unity接入另行验收。</p><input id="q" placeholder="按名称、ID、流派或类型筛选"><span id="count">120 / 120</span></header><main>'''+''.join(markup)+'''</main><script>q.oninput=()=>{let n=0;for(const el of document.querySelectorAll('article')){const show=el.dataset.key.includes(q.value.trim());el.hidden=!show;el.style.display=show?'flex':'none';n+=show}count.textContent=n+' / 120'}</script></html>'''
status = '系统法术“借气符”已验收。' if report['allCardIllustrationsAccepted'] else '系统法术“借气符”仍待验收。'
page=page.replace('120卡图',f'{len(assets)}卡图').replace('120幅',f'{len(assets)}幅')
page=page.replace('120 / 120',f'{len(assets)} / {required_count}').replace(" / 120'",f" / {required_count}'")
page=page.replace('静态卡图已验收；',status)
(out/'index.html').write_text(page,encoding='utf-8')
doc=ROOT/'docs/card-collection-acceptance.md'
doc.write_text(f'# {len(assets)}幅静态卡图验收\n\n'+f'核实时间 {report["checkedAt"]}。{len(assets)}幅原生图通过PNG尺寸、唯一哈希及来源与正式图字节一致检查。逐图视觉采用记录见总清单和对应侧车。\n\n'
  +'108可收集卡、12衍生卡和1张系统卡均有独立ID。内置入口未披露实际模型和画质。\n\n'
  +f'{len(legacy_prompt_notes)}份早期记录没有生成时的提示词文件哈希：其中可用提交文字逐字比对的已比对，其余保留“历史记录引用提示词文件”的证据级别。当前文件哈希另记在技术报告，不倒填成当时已锁定，也未改写旧逐图记录。\n\n'
  +'正式图片位于 `delivery/cards/art/`，机器清单见 `delivery/cards/collection.json`，检视入口为 `previews/cards/index.html`。技术检查记录位于 `qa/card-collection-native-audit.json`。\n\n'
  +f'{status} 当前静态卡图通过 {len(assets)}/{required_count}。\n\n'
  +'本验收仅覆盖无框静态卡牌插画，不等于完整卡面、透明角色、场上动作、法术特效、UI或整款游戏美术完成。Unity接入仍待下一阶段。\n',encoding='utf-8')
print(json.dumps({'cards':len(assets),'distinctHashes':len(hash_groups),'types':report['types'],'nativeSizes':report['nativeSizes'],'errors':0,'contacts':contacts},ensure_ascii=False))
