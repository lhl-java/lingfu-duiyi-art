"""Use actual capture receipt paths for versioned attack/exit plans; strict QA unchanged."""
import argparse,runpy,sys
from pathlib import Path
import package_taomujianling_candidate as p
def protected_actual(action):
 ps=p.paths(action);plan=p.read(ps['plan'])
 files=[ps['plan'],plan['sharedRootRegistration'],'scripts/capture_taomujianling_native.py','scripts/capture_taomujianling_registered.py','scripts/package_taomujianling_registered.py']
 if plan.get('sourceCaptureBirthPlan'):files += [plan['sourceCaptureBirthPlan'],plan['captureHelper']]
 for f in plan['frames']:
  files += [f['source'],f['source']+'.generation.json',f['prompt'],f['referenceInputRecord']]
  g=p.read(f['source']+'.generation.json');files.append(g['evidence']['receipt'])
 for s in plan.get('supersededSources',[]):
  files += [s['path'],s['generationRecord']]
  g=p.read(s['generationRecord']);files += [g['prompt'],g['referenceInputRecord'],g['evidence']['receipt']]
 for q in (p.ROOT/'records/continuation-20261127').glob(f'taomujianling-{action}-native-frame-*-call*.json'):files.append(p.rel(q))
 for q in (p.ROOT/'records/continuation-20261127').glob(f'taomujianling-{action}-native-frame-*-v2-*.json'):files.append(p.rel(q))
 return [dict(path=f,sha256=p.sha(f)) for f in sorted(set(files))]
p.protected=protected_actual
def supplement(action):
 ps=p.paths(action);attempts=[];plan=p.read(ps['plan'])
 for q in sorted((p.ROOT/ps['source']).glob('*.png.generation.json')):
  g=p.read(p.rel(q));selected=any(f['source']==g['file'] for f in plan['frames'])
  assert p.sha(g['file'])==g['sha256'] and p.read(g['evidence']['receipt'])['captureSameExec'] and g.get('sourceCopySameExec',True)
  attempts.append(dict(source=g['file'],sourceAbsolutePath=str(p.ROOT/g['file']),sourceSha256=g['sha256'],runtimeSelected=selected,prompt=g['prompt'],references=g['references'],generationRecord=p.rel(q),receipt=g['evidence']['receipt'],sourceCopySameExec=True))
 r=p.read(ps['refs']);r['allNativeAttemptsIncludingSuperseded']=attempts;p.write(ps['refs'],r)
 q=p.read(ps['qa']);q['allNativeAttemptsIncludingSuperseded']=attempts;q['protectedReceiptsUseActualGenerationEvidencePaths']=True;p.write(ps['qa'],q)
 md=p.ROOT/ps['refmd'];s=md.read_text(encoding='utf-8');mark='\n## 未入选原生图的实际参考\n'
 if mark in s:s=s.split(mark)[0]
 for a in attempts:
  if a['runtimeSelected']:continue
  s+=mark+'\n原生图：`'+a['sourceAbsolutePath']+'`；SHA：`'+a['sourceSha256']+'`。未进入运行图集，原始图片/提示词/回执保留；无拼图。\n'
  for ref in a['references']:s+='- 实际参考图：`'+ref['absolutePath']+'`\n- 用途：'+ref['role']+'\n'
 md.write_text(s,encoding='utf-8')
def verify(action):
 sys.argv=['verify_taomujianling_candidate.py',action];runpy.run_path(str(p.ROOT/'scripts/verify_taomujianling_candidate.py'),run_name='__main__')
 ps=p.paths(action);v=p.read(ps['prefix']+'-final-verification.json');v['protectedReceiptsUseActualGenerationEvidencePaths']=True;v['allRuntimeSourcesStrictSameExec']=True;p.write(ps['prefix']+'-final-verification.json',v)
def owned(action):
 p.owned(action);ps=p.paths(action);own=p.read(ps['owned']);files={f['path']:f for f in own['files']}
 for f in ['scripts/capture_taomujianling_registered.py','scripts/package_taomujianling_registered.py']:
  q=p.ROOT/f;files[f]=dict(path=f,absolutePath=str(q),sha256=p.sha(f),bytes=q.stat().st_size)
 own['files']=[files[f] for f in sorted(files)];own['fileCount']=len(files);p.write(ps['owned'],own)
 print(dict(owned=ps['owned'],fileCount=own['fileCount'],sha256=p.sha(ps['owned'])))
if __name__=='__main__':
 cli=argparse.ArgumentParser();cli.add_argument('action',choices=['attack','exit']);cli.add_argument('mode',choices=['inspect','package','supplement','verify','owned']);a=cli.parse_args()
 if a.mode in ['inspect','package']:getattr(p,a.mode)(a.action)
 else:globals()[a.mode](a.action)
