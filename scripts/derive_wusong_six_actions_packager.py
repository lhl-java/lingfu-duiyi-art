"""Create new six-frame helpers; read earlier four-frame helper, never modify it."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
s=(ROOT/'scripts/package_wusong_idle_hurt_candidate.py').read_text(encoding='utf-8')
s=s.replace('idle and hurt','enter, attack and exit')
start=s.index('SPECS={');end=s.index('\n\ndef stamp()',start)
s=s[:start]+'''SPECS={
 'enter':dict(name='入场',durations=[80,80,80,120,100,100],phases=['gather','prepare','open','reveal','settle','guard'],loop=False,events=[dict(name='custom:reveal',atMs=240)],event=dict(name='custom:reveal',atMs=240),eventFrame=3),
 'attack':dict(name='攻击',durations=[100,140,70,90,100,140],phases=['ready','windup','strike','followthrough','retract','recover'],loop=False,events=[dict(name='hit',atMs=240)],event=dict(name='hit',atMs=240),eventFrame=2),
 'exit':dict(name='退场',durations=[80,80,80,80,80,160],phases=['collect','turn','withdrawprep','shortstep','transfer','leavehold'],loop=False,events=[dict(name='custom:leave',atMs=400)],event=dict(name='custom:leave',atMs=400),eventFrame=5)}'''+s[end:]
s=s.replace('prepare_wusong_idle_hurt_native.py','prepare_wusong_six_actions_native.py').replace('capture_wusong_idle_hurt_native.py','capture_wusong_six_actions_native.py').replace('package_wusong_idle_hurt_candidate.py','package_wusong_six_actions_candidate.py').replace('record_wusong_idle_hurt_observation.py','record_wusong_six_actions_observation.py').replace('verify_wusong_idle_hurt_candidate.py','verify_wusong_six_actions_candidate.py')
s=s.replace('(1600,720)','(2240,720)').replace('(920,1550)','(920,2170)')
s=s.replace("ds['targetFrames']==4","ds['targetFrames']==6").replace("})==4","})==6")
s=s.replace("(2720,2720)","(4080,2720)").replace("[2720,2720]","[4080,2720]").replace('i%2*1360','i%3*1360').replace('i//2*1360','i//3*1360').replace('2x2_fixed_canvas_atlas','3x2_fixed_canvas_atlas')
s=s.replace('(2048,1100)','(3072,1100)').replace('(512,320)','(768,320)').replace(',2048,',',3072,').replace(',512,(ti+1)*160',',768,(ti+1)*160')
s=s.replace('check.n_frames==4','check.n_frames==6').replace('range(4)','range(6)').replace('frameCount=4','frameCount=6').replace('sourceCount=4','sourceCount=6').replace('fourDistinctNativeGenerations','sixDistinctNativeGenerations')
s=s.replace('四张独立原生姿势','六张独立原生姿势').replace('length:4','length:6').replace('index=3','index=5').replace('i<4','i<6')
start=s.index('def owned(action):');end=s.index("\nif __name__=='__main__':",start)
s=s[:start]+'''def owned(action):
 ps=paths(action)
 files=['scripts/prepare_wusong_six_actions_native.py','scripts/capture_wusong_six_actions_native.py','scripts/derive_wusong_six_actions_packager.py','scripts/package_wusong_six_actions_candidate.py','scripts/record_wusong_six_actions_observation.py','scripts/verify_wusong_six_actions_candidate.py','scripts/finalize_wusong_six_actions_handoff.py',ps['plan'],ps['refs'],ps['refmd'],ps['review'],'records/continuation-20261127/wusong-six-prior-owned-frozen-baseline.json']
 for folder in [ps['source'],ps['output'],f'prompts/continuation-20261127/wusong-{action}']:
  files += [rel(f) for f in (ROOT/folder).rglob('*') if f.is_file()]
 for folder,pattern in [('qa/continuation-20261127',f'wusong-{action}-*'),('records/continuation-20261127',f'wusong-{action}-native-frame-*'),('records/continuation-20261127',f'wusong-{action}-handoff*')]:
  files += [rel(f) for f in (ROOT/folder).glob(pattern) if f.is_file()]
 files=sorted(set(files));assert all((ROOT/f).is_file() for f in files)
 deps=[MASTER,FORMAL,'records/continuation-20261127/wusong-registration-plan.json','qa/continuation-20261127/wusong-master-boot-grid.png','animations/action-contract.json','delivery/fonts/NotoSansSC-Variable.ttf']
 write(ps['owned'],dict(entityId=EID,actionId=action,recordedAt=stamp(),scope='Only NEW WuSong enter/attack/exit own files. Earlier idle/hurt frozen, original masters/root read-only dependencies. No global or Git mutation.',status=STATUS,fileCount=len(files),files=[dict(path=f,absolutePath=str(ROOT/f),sha256=sha(f),bytes=(ROOT/f).stat().st_size) for f in files],dependencies=[dict(path=f,sha256=sha(f)) for f in deps],selfExcludedBecause='Manifest SHA reported separately.',userReviewConfirmed=False,unityValidation='not_started'))
 print(json.dumps(dict(action=action,ownedFiles=ps['owned'],fileCount=len(files),sha256=sha(ps['owned']))))
'''+s[end:]
s=s.replace('Independent WuSong complete action candidate only','Independent NEW WuSong six-frame complete action candidate only')
assert 'idle_hurt' not in s
p=ROOT/'scripts/package_wusong_six_actions_candidate.py';assert not p.exists();p.write_text(s,encoding='utf-8');print(p.relative_to(ROOT).as_posix())
