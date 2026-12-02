"""Create only LinChong's independent four-frame idle/hurt packaging helper."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];p=ROOT/'scripts/package_linchong_idle_hurt_candidate.py';assert not p.exists()
s=(ROOT/'scripts/package_zhugeliang_idle_hurt_candidate.py').read_text(encoding='utf-8')
for a,b in [('classic-sanguo-zhugeliang','classic-shuihu-linchong'),('ZhugeLiang','LinChong'),('zhugeliang','linchong'),('诸葛亮','林冲'),('[631,1261]','[660.5,1240]'),('[586,1216]','[615.5,1195]')]:s=s.replace(a,b)
replacements=[
 ('(920,1550)','(800,1550)'),("('viewer-left-shoe',(330,1145,550,1240)),('viewer-right-shoe',(625,1145,835,1240))","('viewer-left-boot',(400,1060,575,1225)),('viewer-right-boot',(650,1060,850,1225))"),
 ('(180,1030,1100,1254)','(250,980,1050,1254)'),('range(180,1101,20)','range(250,1051,20)'),('gx-180','gx-250'),('range(1030,1255,20)','range(980,1255,20)'),('gy-1030','gy-980'),('919','799'),("[(1216,'#c24938'),(1214,'#7964ad')]","[(1193,'#c24938'),(1195,'#7964ad')]"),("['bottom7pxSupportXProxy']-180","['bottom7pxSupportXProxy']-250"),("['soleBottomYExclusive']-1031","['soleBottomYExclusive']-981"),
 ('Fixed native shoe-only regions; actual slate-blue gold-rim shoes visibly extend below central ivory robe hem.','Fixed own LinChong boot-only ROIs exclude spear gold finial nearx380 and cape hem; neither defines ground.'),
 ('linchong-master-shoe-grid.png','linchong-master-boot-grid.png'),
 ('儒雅面貌与短须、蓝纶巾、完整羽扇、画面左解剖右手持扇、画面右空左手、长袍下的两只金边鞋','英武面貌与短须、绿武士巾和披风、完整长枪、画面左解剖右手持枪、画面右空左手、两只金边靴'),
 ('独立鞋底根','独立靴底根'),('off-canvas feather pixels','off-canvas spear pixels'),
 ("files += ['scripts/derive_linchong_package_helper.py'","files += [f'records/continuation-20261127/linchong-{action}-handoff.md','scripts/derive_linchong_package_helper.py'")]
for a,b in replacements:s=s.replace(a,b)
for x in ['zhugeliang','ZhugeLiang','诸葛亮','guanyu','关羽','羽扇','631,1261','586,1216']:
 assert x not in s,x
p.write_text(s,encoding='utf-8');print(p)
