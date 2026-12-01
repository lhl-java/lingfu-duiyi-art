"""Derive this group's dedicated six-frame packager from the accepted project format."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
target=ROOT/'scripts/package_tingfeng_attack_candidate.py'
assert not target.exists()
s=(ROOT/'scripts/package_tingfeng_hurt_candidate.py').read_text(encoding='utf-8')
s=s.replace('hurt','attack').replace('four real','six real').replace('fourReal','sixReal').replace('fourGifs','fourGifs')
s=s.replace("ATLAS=(2720,2720)","ATLAS=(4096,2736)")
s=s.replace("DURATIONS=[70,90,100,140];PHASES=['impact','recoil','soften','recover'];EVENTS=[dict(name='custom:recoil',atMs=160)]", "DURATIONS=[100,140,70,90,100,140];PHASES=['ready','windup','contact','follow','retract','settle'];EVENTS=[dict(name='hit',atMs=240)]")
s=s.replace('(1600,720)','(2240,720)').replace('(660,1400)','(660,1960)')
s=s.replace('sourceCount=4','sourceCount=6').replace('frameCount=4','frameCount=6').replace("['targetFrames']==4","['targetFrames']==6")
s=s.replace(')==4',' )==6').replace('check.n_frames==4','check.n_frames==6').replace('range(4)','range(6)')
s=s.replace("['targetDurationMs']==400","['targetDurationMs']==640").replace('totalDurationMs=400','totalDurationMs=640')
s=s.replace('8+i%2*1360,8+i//2*1360','8+i%3*1360,8+i//3*1360').replace('2720-y-1344','2736-y-1344')
s=s.replace('2x2_fixed_canvas_atlas','3x2_fixed_canvas_atlas').replace('2720square untrimmed2x2 atlas','4096x2736 untrimmed3x2 atlas')
s=s.replace('(2048,1100)','(3072,1100)').replace('(512,320)','(768,320)').replace('top,2048,top+550','top,3072,top+550').replace('160,512,(ti+1)*160','160,768,(ti+1)*160')
s=s.replace("eventNote='custom:recoil at160ms, exactly start of frame3 soften/recoil release; art cue only, runtime event unverified.'", "eventNote='hit at240ms, exactly start of frame3 contact; art cue only, runtime event unverified.'")
s=s.replace('event160ExactlyFrame3Start','event240ExactlyFrame3Start')
s=s.replace('四帧每次生成前','六帧每次生成前').replace('四张独立原生姿势：受击、后挫、缓和、恢复。单次400ms；70/90/100/140ms。custom:recoil在160ms','六张独立原生姿势：准备、蓄势、出手、随势、回收、归位。单次640ms；100/140/70/90/100/140ms。hit在240ms')
s=s.replace('受击','攻击').replace('单次播放400ms','单次播放640ms')
s=s.replace('const durations=[70,90,100,140],paths=Array.from({length:4}', 'const durations=[100,140,70,90,100,140],paths=Array.from({length:6}')
s=s.replace('index=3;for(let i=0;i<4;i++)','index=5;for(let i=0;i<6;i++)').replace('Math.min(400','Math.min(640').replace("t>=160?'custom:recoil @160ms'","t>=240?'hit @240ms'").replace('t<400','t<640')
s=s.replace('Four distinct','Six distinct').replace('four distinct','six distinct')
s=s.replace("+'-imagegen-receipt.json']","+'-imagegen-receipt.json']")
# Capture invocation begin/success evidence belongs in the protected source set.
s=s.replace('return [dict(path=f,sha256=sha(f)) for f in sorted(set(files))]', 'files += [f\'records/continuation-20261127/tingfeng-attack-native-frame-{f["frame"]:02d}-call01.json\' for f in p["frames"]]\n    return [dict(path=f,sha256=sha(f)) for f in sorted(set(files))]')
s=s.replace("'scripts/package_tingfeng_attack_candidate.py']", "'scripts/package_tingfeng_attack_candidate.py','scripts/build_tingfeng_attack_packager.py']")
assert 'hurt' not in s and '2720' not in s and '400ms' not in s and 'atMs=160' not in s
compile(s,str(target),'exec')
target.write_text(s,encoding='utf-8')
print(target)
