"""Create only a new exit package helper from frozen same-actor enter helper."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];p=ROOT/'scripts/package_zhugeliang_exit_candidate.py';assert not p.exists()
s=(ROOT/'scripts/package_zhugeliang_enter_candidate.py').read_text(encoding='utf-8')
s=s.replace('zhugeliang_enter','zhugeliang_exit').replace('zhugeliang-enter','zhugeliang-exit').replace('ZhugeLiang enter','ZhugeLiang exit')
start=s.index('SPECS={');end=s.index('\ndef stamp()',start)
s=s[:start]+"SPECS={'exit':dict(name='退场',durations=[80,80,80,80,80,160],phases=['lower','prepare','sidestep','farewell','collect','settle'],loop=False,events=[dict(name='custom:leave',atMs=400)],event=dict(name='custom:leave',atMs=400),eventFrame=5)}\n"+s[end:]
for forbidden in ['guanyu','GuanYu','关羽','guandao','657,1270','612,1225','刀','长须','zhugeliang-enter','zhugeliang_enter']:
 assert forbidden not in s,forbidden
p.write_text(s,encoding='utf-8');print(p)
