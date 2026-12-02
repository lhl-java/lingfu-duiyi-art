"""Derive actor-specific packager from read-only proven ZhugeLiang enter template."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'scripts/package_linchong_enter_attack_exit_candidate.py';assert not p.exists()
s=(ROOT/'scripts/package_zhugeliang_enter_candidate.py').read_text(encoding='utf-8')
s=s.replace('classic-sanguo-zhugeliang','classic-shuihu-linchong').replace('zhugeliang','linchong').replace('ZhugeLiang','LinChong').replace('诸葛亮','林冲')
s=s.replace('[631,1261]','[660.5,1240]').replace('[586,1216]','[615.5,1195]')
s=s.replace("SPECS={'enter':dict(name='出场',durations=[80,80,80,120,100,100],phases=['gather','step','present','reveal','recover','ready'],loop=False,events=[dict(name='custom:reveal',atMs=240)],event=dict(name='custom:reveal',atMs=240),eventFrame=3)}", "SPECS={a:dict(name=n,durations=d,phases=p,loop=False,events=[e],event=e,eventFrame=f) for a,n,d,p,e,f in [('enter','出场',[80,80,80,120,100,100],['gather','step','present','reveal','recover','ready'],dict(name='custom:reveal',atMs=240),3),('attack','攻击',[100,140,70,90,100,140],['ready','windup','strike','followthrough','retract','recover'],dict(name='hit',atMs=240),2),('exit','退场',[80,80,80,80,80,160],['lower','prepare','sidestep','farewell','collect','settle'],dict(name='custom:leave',atMs=400),5)]}")
s=s.replace("'scripts/prepare_linchong_enter_native.py','scripts/capture_linchong_enter_native.py'", "'scripts/prepare_linchong_enter_attack_exit_native.py','scripts/capture_linchong_enter_attack_exit_native.py'")
s=s.replace("('viewer-left-shoe',(330,1145,550,1240)),('viewer-right-shoe',(625,1145,835,1240))", "('viewer-left-shoe',(400,1060,575,1225)),('viewer-right-shoe',(650,1060,850,1225))")
s=s.replace("[(1216,'#c24938'),(1214,'#7964ad')]", "[(1195,'#c24938'),(1193,'#7964ad')]")
s=s.replace('actual slate-blue gold-rim shoes visibly extend below central ivory robe hem.','actual green ivory gold-rim boots define feet; spear gold lower finial is outside these fixed boot ROIs and cape hem is never ground.')
s=s.replace('off-canvas feather pixels','off-canvas weapon or body pixels')
s=s.replace('儒雅面貌与短须、蓝纶巾、完整羽扇、画面左解剖右手持扇、画面右空左手、长袍下的两只金边鞋','白净面貌与短须、深绿武巾、完整长绿杆银枪、画面左解剖右手持枪、画面右空左手、两只绿白金边靴')
s=s.replace("ps=paths(action);files=['scripts/prepare_linchong_enter_attack_exit_native.py','scripts/capture_linchong_enter_attack_exit_native.py','scripts/package_linchong_enter_candidate.py','scripts/record_linchong_enter_observation.py','scripts/verify_linchong_enter_candidate.py',ps['plan'],ps['refs'],ps['refmd'],ps['review']]", "ps=paths(action);files=['scripts/prepare_linchong_enter_attack_exit_native.py','scripts/capture_linchong_enter_attack_exit_native.py','scripts/derive_linchong_enter_attack_exit_packager.py','scripts/package_linchong_enter_attack_exit_candidate.py','scripts/verify_linchong_enter_attack_exit_candidate.py',ps['plan'],ps['refs'],ps['refmd'],ps['review']]")
s=s.replace(".glob('linchong-enter-*')", ".glob(f'linchong-{action}-*')")
s=s.replace(" files += ['scripts/derive_linchong_enter_package.py']",'')
s=s.replace('Only LinChong enter own independent files.', 'Only the specified LinChong action and its dedicated shared production scripts.')
p.write_text(s,encoding='utf-8');print(p)
