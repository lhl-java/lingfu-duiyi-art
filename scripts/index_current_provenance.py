"""Index existing generation and processing evidence without changing historical records."""
from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit,urlunsplit
import configparser
from continue_card_production import ROOT,read,write,rel,sha,stamp

records=[];errors=[]
for directory in ['art','branding','animations']:
    for p in sorted((ROOT/directory).rglob('*.generation.json')):
        r=read(p);file=r.get('file');media=ROOT/file if file else None
        entry={'record':rel(p),'recordSha256':sha(p),'file':file,'fileExists':bool(media and media.is_file()),
            'tool':r.get('tool'),'route':r.get('route'),'operation':r.get('operation'),
            'configuredTargetSnapshot':r.get('configSnapshot'),'actualSubmittedParameters':r.get('submittedParameters'),
            'actualModel':r.get('actualModel'),'actualQuality':r.get('actualQuality'),
            'generatedAt':r.get('generatedAt'),'recordedAt':r.get('recordedAt'),
            'timeEvidence':r.get('generatedAtEvidence',r.get('evidence',{}).get('timestampEvidence')),
            'evidence':r.get('evidence'),'references':r.get('references',[]),'prompt':r.get('prompt'),
            'historicalPromptHashCaptured':bool(r.get('promptSha256'))}
        if media and media.is_file():
            entry['sha256']=sha(media)
            if r.get('sha256') and sha(media)!=r['sha256']:errors.append({'record':rel(p),'error':'source_media_hash_changed'})
        prompt=r.get('prompt')
        if prompt and (ROOT/prompt).is_file() and r.get('promptSha256'):
            if sha(ROOT/prompt)!=r['promptSha256']:errors.append({'record':rel(p),'error':'saved_prompt_hash_changed'})
        records.append(entry)
inv=read(ROOT/'records/art-inventory.json');links=[]
for row in inv['items']:
    for v in row['variants']:
        if v['artAcceptance']!='accepted':continue
        links.append({'variantId':v['id'],'file':v.get('actualOutputPath',v['outputPath']),
            'sha256':v['sha256'],'processingRecord':v.get('processingRecord'),
            'generationRecords':v.get('generationRecords') or ([v['generationRecord']] if v.get('generationRecord') else []),
            'sourceDesignPath':row.get('sourceDesignPath'),'qaEvidence':v.get('qaEvidence',row.get('qaEvidence',[]))})
write(ROOT/'records/image-provenance-index.json',{'indexedAt':stamp(),'existingSourceRecords':records,
    'acceptedUseCaseLinks':links,'errors':errors,'defaultConfiguration':'config/image-generation.json',
    'limitations':['索引现存历史证据，不补造未披露实际型号/画质或服务时间。','生成记录数包含返修稿、编辑和加工，不等于已验收原画数量。',
        '旧记录未捕获的提示词哈希保持缺失；新索引中的当前哈希不能冒称生成当时已锁定。','加工链见逐文件processing.json，84卡内肖像另见battlefield-portraits.json，动作见animation.json。']})
remotes=[];config=ROOT.parent/'.git/config'
if config.is_file():
    parser=configparser.ConfigParser(interpolation=None);parser.read(config,encoding='utf-8')
    for section in parser.sections():
        if not section.startswith('remote '):continue
        address=parser.get(section,'url',fallback=None)
        if address and '://' in address:
            u=urlsplit(address);address=urlunsplit((u.scheme,u.hostname or '',u.path,'',''))
        remotes.append({'name':section,'sanitizedLocalConfiguredURL':address})
write(ROOT/'records/art-reference-local-remote-evidence.json',{'checkedAt':stamp(),'source':str(config),
    'readOnlyLocalConfig':True,'remotes':remotes,'remoteContentsVerified':False,'historicalOriginVerified':False,
    'notResultsRepository':True,'note':'只读本地配置；未运行Git，未把原有美术仓库远端当作本项目成果提交目标。URL不保留凭据或查询参数。'})
print({'existingSourceRecordsIndexed':len(records),'acceptedUseCaseLinks':len(links),'sourceEvidenceErrors':errors,
    'actualModelDisclosedRecords':sum(r['actualModel'] is not None for r in records),'actualQualityDisclosedRecords':sum(r['actualQuality'] is not None for r in records),
    'localReferenceRemoteCount':len(remotes),'remoteVerified':False})
if errors:raise SystemExit(1)
