"""Targeted disclosure/check of one superseded capture incident; no relaxed checks."""
import json,hashlib,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from package_taomujianling_candidate import paths,read,write,sha
ps=paths('hurt');incident='records/continuation-20261127/taomujianling-hurt-frame01-capture-incident-v1.json';inc=read(incident)
assert inc['sourceCopySameExec'] is False and inc['recoveredInFollowingExec'] and inc['initialReceiptRawBytesPreserved'] is False
cache=Path(inc['exactReturnedCachePath']);src=ROOT/inc['sourcePath'];assert cache.read_bytes()==src.read_bytes() and sha(inc['sourcePath'])==inc['cacheSha256']==inc['sourceSha256']
attempts=[]
for p in sorted((ROOT/'animations/collectible-f01-minion-05/front3q/hurt/source').glob('*.png.generation.json')):
 g=json.loads(p.read_text(encoding='utf-8'));runtime=any(f['source']==g['file'] for f in read(ps['plan'])['frames'])
 assert sha(g['file'])==g['sha256']
 if runtime:assert read(g['evidence']['receipt'])['captureSameExec'] and g.get('sourceCopySameExec',True)
 attempts.append(dict(source=g['file'],sourceAbsolutePath=str(ROOT/g['file']),sourceSha256=g['sha256'],runtimeSelected=runtime,references=g['references'],sourceCopySameExec=g.get('sourceCopySameExec',True),generationRecord=str(p.relative_to(ROOT)).replace('\\','/'),receipt=g['evidence']['receipt']))
disclosure=dict(incident=incident,incidentSha256=sha(incident),scope='Superseded original hurt frame01-v1 only; runtime frame01-v2 uses strict same-exec source copy.',source=inc['sourcePath'],sourceSha256=inc['sourceSha256'],sourceCopySameExec=False,recoveredInFollowingExec=True,initialReceiptRawBytesPreserved=False,allRuntimeSelectedSourcesStrictSameExec=True)
manifest=read(ps['output']+'/animation.json');manifest['sourceCaptureExceptions']=[disclosure];write(ps['output']+'/animation.json',manifest)
q=read(ps['qa']);q['animationSha256']=sha(ps['output']+'/animation.json');q['sourceCaptureExceptions']=[disclosure];q['allNativeAttempts']=attempts;write(ps['qa'],q)
r=read(ps['refs']);r['sourceCaptureExceptions']=[disclosure];r['allNativeAttemptsIncludingSuperseded']=attempts;write(ps['refs'],r)
md=ROOT/ps['refmd'];s=md.read_text(encoding='utf-8');marker='\n## 未入选原生帧及捕获例外审计\n'
if marker in s:s=s.split(marker)[0]
s+=marker+'\n运行帧01/02选用真实新绘v2；原v1保留。已弃用的01-v1回执在同exec写入，但源复制因本地路径解析错误在后续exec恢复；sourceCopySameExec=false，recoveredInFollowingExec=true。恢复helper覆盖原receipt.recordedAt，原回执完整原字节未保留，禁止称其为原始raw档案。精确outputHint、最初错误路径、原ref与真实缓存/工作区SHA见：`'+str(ROOT/incident)+'`。此例外未放宽当前运行帧校验。\n'
for a in attempts:
 if a['runtimeSelected']:continue
 s+='\n### 未入选原生图：`'+a['sourceAbsolutePath']+'`\n\n- SHA-256：`'+a['sourceSha256']+'`\n- 原始生成参考如下；无拼图。\n'
 for ref in a['references']:s+='- 实际参考图：`'+ref['absolutePath']+'`\n- 用途：'+ref['role']+'\n'
md.write_text(s,encoding='utf-8')
subprocess.run([sys.executable,str(ROOT/'scripts/verify_taomujianling_candidate.py'),'hurt'],cwd=ROOT,check=True)
v=read(ps['prefix']+'-final-verification.json');v.update(sourceCaptureExceptions=[disclosure],allRuntimeSelectedSourcesStrictSameExec=True,supersededIncidentCacheAndSourceByteIdentical=True,supersededOriginalReceiptRawBytesUnavailable=True);write(ps['prefix']+'-final-verification.json',v)
subprocess.run([sys.executable,str(ROOT/'scripts/write_taomujianling_handoff.py'),'hurt'],cwd=ROOT,check=True)
h=ROOT/'records/continuation-20261127/taomujianling-hurt-handoff.md';h.write_text(h.read_text(encoding='utf-8')+'\n## 捕获例外与全部实际尝试\n\n'+s.split(marker)[1],encoding='utf-8')
subprocess.run([sys.executable,str(ROOT/'scripts/package_taomujianling_candidate.py'),'hurt','owned'],cwd=ROOT,check=True)
own=read(ps['owned']);files={f['path']:f for f in own['files']}
for f in ['scripts/capture_taomujianling_hurt_edit.py','scripts/finalize_taomujianling_hurt_audit.py']:
 p=ROOT/f;files[f]=dict(path=f,absolutePath=str(p),sha256=sha(f),bytes=p.stat().st_size)
own['files']=[files[f] for f in sorted(files)];own['fileCount']=len(files);write(ps['owned'],own)
print(json.dumps(dict(owned=ps['owned'],fileCount=own['fileCount'],sha256=sha(ps['owned']),runtimeFrames=len(manifest['frames']),successNativeImages=len(attempts),sourceCaptureException=incident)))
