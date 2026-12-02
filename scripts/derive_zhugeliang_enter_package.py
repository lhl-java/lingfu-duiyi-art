"""Create a new six-frame enter helper from this actor's frozen fixed-canvas helper."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];out=ROOT/'scripts/package_zhugeliang_enter_candidate.py';assert not out.exists()
s=(ROOT/'scripts/package_zhugeliang_idle_hurt_candidate.py').read_text(encoding='utf-8')
s=s.replace('idle_hurt','enter').replace('ZhugeLiang idle/hurt','ZhugeLiang enter')
start=s.index('SPECS={');end=s.index('\ndef stamp()',start)
s=s[:start]+"SPECS={'enter':dict(name='出场',durations=[80,80,80,120,100,100],phases=['gather','step','present','reveal','recover','ready'],loop=False,events=[dict(name='custom:reveal',atMs=240)],event=dict(name='custom:reveal',atMs=240),eventFrame=3)}\n"+s[end:]
replacements=[
 ('scripts/capture_zhugeliang_native.py','scripts/capture_zhugeliang_enter_native.py'),
 ('(1600,720)','(2240,720)'),('(920,1550)','(920,2170)'),
 ("ds['targetFrames']==4","ds['targetFrames']==6"),
 ("len({s['sha256'] for s in sources})==4","len({s['sha256'] for s in sources})==6"),
 ("len({s['nativePixelHash'] for s in sources})==4","len({s['nativePixelHash'] for s in sources})==6"),
 ("Image.new('RGBA',(2720,2720))","Image.new('RGBA',(4080,2720))"),('i%2','i%3'),('i//2','i//3'),('2x2_fixed','3x2_fixed'),('canvas=[2720,2720]','canvas=[4080,2720]'),
 ("contact=Image.new('RGB',(2048,1100));small=Image.new('RGB',(512,320))","contact=Image.new('RGB',(3072,1100));small=Image.new('RGB',(768,320))"),
 ('(0,ti*550,2048,(ti+1)*550)','(0,ti*550,3072,(ti+1)*550)'),('(0,ti*160,512,(ti+1)*160)','(0,ti*160,768,(ti+1)*160)'),
 ('check.n_frames==4','check.n_frames==6'),('range(4)','range(6)'),('frameCount=4','frameCount=6'),('sourceCount=4','sourceCount=6'),('fourDistinctNativeGenerations','sixDistinctNativeGenerations'),
 ('四张独立原生姿势','六张独立原生姿势'),('Array.from({{length:4}}','Array.from({{length:6}}'),('index=3','index=5'),('i<4','i<6'),
 ("'zhugeliang-idle-hurt-*'","'zhugeliang-enter-*'"),
 ("'scripts/derive_zhugeliang_package_helper.py'","'scripts/derive_zhugeliang_enter_package.py'")]
for a,b in replacements:s=s.replace(a,b)
# Do not list frozen shared registration or old master diagnostics as new owned files.
s=s.replace(" files += ['scripts/derive_zhugeliang_enter_package.py','records/continuation-20261127/zhugeliang-registration-plan.json','qa/continuation-20261127/zhugeliang-master-lower-native1to1.png','qa/continuation-20261127/zhugeliang-master-shoe-grid.png']"," files += ['scripts/derive_zhugeliang_enter_package.py']")
s=s.replace(" files += [rel(f) for f in (ROOT/'qa/continuation-20261127').glob('zhugeliang-master-*') if f.is_file()]",'')
for forbidden in ['guanyu','GuanYu','关羽','guandao','657,1270','612,1225','刀','长须','idle_hurt','zhugeliang-idle-hurt']:
 assert forbidden not in s,forbidden
out.write_text(s,encoding='utf-8');print(out)
