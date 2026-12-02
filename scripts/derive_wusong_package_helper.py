"""Create own four-frame WuSong helper from read-only known four-frame layout."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'scripts/package_wusong_idle_hurt_candidate.py';assert not p.exists()
s=(ROOT/'scripts/package_zhugeliang_idle_hurt_candidate.py').read_text(encoding='utf-8')
s=s.replace('classic-sanguo-zhugeliang','classic-shuihu-wusong').replace('zhugeliang','wusong').replace('ZhugeLiang','WuSong').replace('诸葛亮','武松')
s=s.replace('ANCHOR=[631,1261]','ANCHOR=[666.25,1260]').replace('[586,1216]','[621.25,1215]').replace('[631,1261]','[666.25,1260]')
s=s.replace('scripts/capture_wusong_native.py','scripts/capture_wusong_idle_hurt_native.py')
s=s.replace("('viewer-left-shoe',(330,1145,550,1240)),('viewer-right-shoe',(625,1145,835,1240))", "('viewer-left-boot',(320,1140,550,1240)),('viewer-right-boot',(700,1140,930,1240))")
s=s.replace("[(1216,'#c24938'),(1214,'#7964ad')]", "[(1215,'#c24938'),(1208,'#7964ad')]")
s=s.replace('Fixed native shoe-only regions; actual slate-blue gold-rim shoes visibly extend below central ivory robe hem. Bottom7px contour proxies alone do not establish whole-foot/root motion. No artwork was aligned or transformed.', 'Own WuSong boot-only fixed lower ROIs exclude both sabre tips and ivory trouser/green garment hems. Bottom7px support contours are observational proxies only, never proof of whole-foot/root movement or pixel snapping instructions. No source moved.')
s=s.replace('off-canvas feather pixels','off-canvas hair/blade/boot pixels')
s=s.replace('请检查儒雅面貌与短须、蓝纶巾、完整羽扇、画面左解剖右手持扇、画面右空左手、长袍下的两只金边鞋、体积与回合节奏。','请检查武松年轻英气面貌与极短细须、绿色行者装和飘带、双手各自持有的完整双戒刀、双靴、体量与回合节奏。')
s=s.replace('独立鞋底根[621.25,1215]→[666.25,1260]','独立靴底根[621.25,1215]→[666.25,1260]')
s=s.replace("'scripts/derive_wusong_package_helper.py','records/continuation-20261127/wusong-registration-plan.json','qa/continuation-20261127/wusong-master-lower-native1to1.png','qa/continuation-20261127/wusong-master-shoe-grid.png'", "'scripts/derive_wusong_package_helper.py','scripts/prepare_wusong_registration.py','records/continuation-20261127/wusong-registration-plan.json','qa/continuation-20261127/wusong-master-boot-grid.png'")
assert 'zhugeliang' not in s and 'ZhugeLiang' not in s and 'slate-blue' not in s and '羽扇' not in s
p.write_text(s,encoding='utf-8');print(p.relative_to(ROOT).as_posix())
