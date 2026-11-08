"""Refresh only newly produced card rows; never reset other categories or actions."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import json,hashlib
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inventory_path=ROOT/'records/art-inventory.json'
inventory=read(inventory_path)
rows={x['id']:x for x in inventory['items']}
updated=[]
for result_file in sorted((ROOT/'records/continuation/results').glob('*.json')):
    r=read(result_file);cid=r['cardId'];item=rows['card-'+cid]
    p=ROOT/r['file'];source=ROOT/r['source']
    if sha(p)!=r['sha256'] or sha(source)!=r['sha256']:raise ValueError('Card hash mismatch '+cid)
    with Image.open(p) as im:canvas=list(im.size);mode=im.mode
    verdict=r['acceptance'];passed=verdict.startswith('passed_')
    revision=verdict.startswith('needs_revision')
    item.update({'production':'generated','artAcceptance':'accepted' if passed else 'needs_revision' if revision else 'not_reviewed',
      'sourceDesignPath':r['source'],'formalOutputPath':r['file'],'latestArtReview':r.get('visualReview'),
      'generationRecord':r['source']+'.generation.json','processingRecord':r['file']+'.processing.json',
      'actualModel':None,'actualQuality':None,'unityValidation':'not_started','sha256':r['sha256'],
      'actualOutputCanvas':canvas,'generationRecords':[r['source']+'.generation.json'],
      'qaEvidence':[str(result_file.relative_to(ROOT)).replace('\\','/')],
      'relatedPortraitStatus':'not_completed_by_card_art','relatedAnimationStatus':'not_completed_by_card_art'})
    item['specification']['actualNativeCanvas']=canvas
    item['specification']['actualOutputCanvas']=canvas
    item['gaps']=['待Unity下一阶段接入验证'] if passed else ['待返修：'+r.get('visualReview',{}).get('note','')] if revision else ['待实际视觉验收']
    for v in item['variants']:
        v.update({'production':'generated','artAcceptance':item['artAcceptance'],'actualCanvas':canvas,
          'sha256':r['sha256'],'generationRecord':r['source']+'.generation.json','processingRecord':r['file']+'.processing.json',
          'formalFileExists':True,'actualOutputPath':r['file'],'mode':mode})
    updated.append(cid)
inventory['updatedAt']=datetime.now(timezone.utc).isoformat()
cards=[i for i in inventory['items'] if i['category']=='card-art']
stats={'required':len(cards),'generated':sum((ROOT/i['formalOutputPath']).is_file() for i in cards),
       'accepted':sum(i['artAcceptance']=='accepted' for i in cards),
       'needsRevision':sum(i['artAcceptance']=='needs_revision' for i in cards),
       'notGenerated':sum(not (ROOT/i['formalOutputPath']).is_file() for i in cards)}
counts={'resourceRows':len(inventory['items']),'requiredUseCaseVariants':sum(len(i['variants']) for i in inventory['items']),
        'acceptedStaticRows':sum(i['artAcceptance']=='accepted' for i in inventory['items']),
        'acceptedStaticUseCaseVariants':sum(v['artAcceptance']=='accepted' for i in inventory['items'] for v in i['variants'])}
inventory['summary']['continuationCards']=stats
inventory['summary']['continuationCounts']=counts
inventory['summary'].update({'acceptedRows':counts['acceptedStaticRows'],'acceptedVariants':counts['acceptedStaticUseCaseVariants'],
    'cardArtGenerated':stats['generated'],'cardArtAccepted':stats['accepted'],'cardArtNeedsRevision':stats['needsRevision'],
    'rowsWithAnyObservedOutput':sum(any((ROOT/v.get('actualOutputPath',v['outputPath'])).is_file() for v in i['variants']) for i in inventory['items']),
    'observedUseCaseVariants':sum((ROOT/v.get('actualOutputPath',v['outputPath'])).is_file() for i in inventory['items'] for v in i['variants'])})
write(inventory_path,inventory)
report={'recordedAt':inventory['updatedAt'],'cards':stats,**counts,'updatedCardIds':updated,
        'allGameArtComplete':False,'scope':'Static card illustrations only; no portraits, actions, UI or engine validation inferred',
        'inventorySha256':sha(inventory_path)}
write(ROOT/'qa/continued-card-progress-latest.json',report)
latest=read(ROOT/'qa/project-progress-latest.json')
latest.update({'checkedAt':inventory['updatedAt'],**counts,'inventorySha256':sha(inventory_path)})
latest.setdefault('cards', {}).update(stats)
latest['cards']['unaccepted']=len(cards)-stats['accepted']
latest['cards']['needsRevisionIds']=[i['card']['cardId'] for i in cards if i['artAcceptance']=='needs_revision']
write(ROOT/'qa/project-progress-latest.json',latest)
with (ROOT/'docs/continued-production.md').open('w',encoding='utf-8') as f:
    f.write('# 继续制作：当前卡图实物核验\n\n')
    f.write('核实时间：'+report['recordedAt']+'。继续沿用本对话原独立目录。\n\n')
    f.write(f"当前完整卡图合同{len(cards)}幅（原108可收集+12衍生+补漏1张系统借气符），已生成{stats['generated']}，静态美术通过{stats['accepted']}，待返修{stats['needsRevision']}，未生成{stats['notGenerated']}。新卡均为独立内置模型调用，原生尺寸以逐图记录为准，未上采样。\n\n")
    f.write('本文件只更新卡图事实。整款美术尚未完成，411动作、UI各状态、独立控件图标、教学敌手、棋盘分层及其他缺口继续保留在总清单；没有缩小原范围，没有把卡图算作动作或透明人物。\n\n')
    f.write('本次未执行Git操作、提交或Push；成果远端及提交要求仍待用户提供。\n')
print(json.dumps(report,ensure_ascii=False))
