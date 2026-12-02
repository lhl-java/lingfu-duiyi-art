"""Create only ZhugeLiang attack packaging helper from project mechanics."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 s=(ROOT/'scripts/package_zhangfei_exit_candidate.py').read_text(encoding='utf-8').replace('zhangfei','zhugeliang').replace('ZhangFei','ZhugeLiang').replace('张飞','诸葛亮')
 a=s.index('SPECS={');b=s.index('\ndef stamp()',a)
 s=s[:a]+"SPECS={'attack':dict(name='攻击',durations=[100,140,70,90,100,140],phases=['ready','windup','strike','followthrough','retract','recover'],event=dict(name='hit',atMs=240),eventFrame=2)}\n"+s[b:]
 s=s.replace('ANCHOR=[706,1232]','ANCHOR=[631,1261]').replace('[661,1187]','[586,1216]').replace('固定逻辑根[706,1232]','固定逻辑根[631,1261]')
 s=s.replace('prepare_zhugeliang_exit_native.py','prepare_zhugeliang_attack_native.py').replace('package_zhugeliang_exit_candidate.py','package_zhugeliang_attack_candidate.py').replace('record_zhugeliang_exit_observation.py','record_zhugeliang_attack_observation.py').replace('verify_zhugeliang_exit_candidate.py','verify_zhugeliang_attack_candidate.py').replace('build_zhugeliang_exit_packager.py','build_zhugeliang_attack_packager.py')
 s=s.replace("'scripts/build_zhugeliang_exit_verifier.py',",'')
 s=s.replace('(390,1140,590,1225)','(290,1145,570,1240)').replace('(580,1120,1020,1225)','(610,1145,910,1240)')
 s=s.replace("[(1187,'#c24938'),(1180,'#7964ad')]","[(1216,'#c24938'),(1214,'#7964ad')]")
 s=s.replace('Own exit lower-boot ROIs left39011405901225/right580112010201225 exclude spear ferrule above lower-left sole ROI; right ROI intentionally covers the actual collect-step foot rather than clipping it. Read-only actor root unchanged.','Own broad attack shoe observation ROIs left29011455701240/right61011459101240. Frozen master shoe-root uses424.5/747.5and1216/1214. Central robehem1172is not ground. ROIs observe all actual shoes without redefining root.')
 s=s.replace(".glob('zhugeliang-exit-*')",".glob('zhugeliang-attack-*')")
 s=s.replace('Only NEW ZhugeLiang exit own independent files. Prior idle/hurt/registration and other actions frozen read only.','Only NEW ZhugeLiang attack independent files. Actor registration, prior idle/hurt, enter and all other actions read only.')
 s=s.replace('snake spear ferrule above the left lower-boot ROI','feather fan and central robe hem from shoe root').replace('Exit boots can change contour/position','Attack shoes can change contour/position')
 q=ROOT/'scripts/package_zhugeliang_attack_candidate.py';assert not q.exists();q.write_text(s,encoding='utf-8');print(q)
if __name__=='__main__':main()
