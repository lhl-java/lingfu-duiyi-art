"""Create this owned Songwen attack packager from project candidate format; no art synthesis."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
target=ROOT/'scripts/package_minion03_attack_candidate.py';assert not target.exists()
s=(ROOT/'scripts/package_tingfeng_attack_candidate.py').read_text(encoding='utf-8')
s=s.replace('Tingfeng','Songwen').replace('tingfeng','minion03').replace('听风剑童','松纹剑侍').replace('collectible-f01-minion-01','collectible-f01-minion-03')
s=s.replace('ANCHOR=[556,1217]','ANCHOR=[665,1261]').replace('sourceAnchorTopLeft=[511,1172]','sourceAnchorTopLeft=[620,1216]').replace('[556,1217]','[665,1261]')
s=s.replace('rounded boot support midpointx511 and native lower sole baseline1172','accepted same-entity native logical rootx620 and native lower sole baseline1216')
s=s.replace('双手与桃木剑连续性','单手与完整带鞘剑连续性')
s=s.replace("grid=Image.new('RGB',(660,1960),'#eee6d4')","grid=Image.new('RGB',(1155,2275),'#eee6d4')")
s=s.replace("for side,box in [('viewer-left',(180,1000,500,1230)),('viewer-right',(600,1000,840,1230))]:", "for side,box in FOOT_REGIONS[i]:")
s=s.replace('top=i*280','top=i*325').replace("crop((180,1000,840,1230))","crop((75,990,1230,1245))")
s=s.replace('range(180,841,20)','range(80,1231,20)').replace('x=gx-180','x=gx-75').replace('top+255','top+280').replace('top+258','top+288')
s=s.replace('range(1000,1231,20)','range(1000,1245,20)').replace('gy-1000','gy-990').replace('0,y,659,y','0,y,1154,y')
s=s.replace("[(1172,'#c24938'),(1127,'#7964ad')]","[(1216,'#c24938'),(1206,'#7964ad')]")
s=s.replace('yy-1000','yy-990').replace("f['bottom7pxSupportXProxy']-180","f['bottom7pxSupportXProxy']-75").replace("f['soleBottomYExclusive']-1001","f['soleBottomYExclusive']-991")
s=s.replace("method='alpha>8 silhouette and bottom7px boot support proxies in fixed native regions. Proxy position is observational, not a whole-foot translation verdict.'", "method='alpha>8 silhouette and bottom7px support proxies in per-image boot/toe observation regions selected to avoid the sheathed sword. Region changes do not move, crop or fit native or delivery pixels. Viewer-right toe proxy is partial, not the whole boot centre; see raw1:1 boot grid. All frame registration stays fixed.'")
s=s.replace("'scripts/review_minion03_attack_candidate.py']", "'scripts/review_minion03_attack_candidate.py','scripts/verify_minion03_attack_candidate.py','records/continuation-20261127/minion03-attack-handoff.md','records/continuation-20261127/minion03-attack-final-audit.json']")
insert="""FOOT_REGIONS=[
 [('viewer-left-boot',(300,1030,550,1245)),('viewer-right-boot-toe',(915,1125,985,1245))],
 [('viewer-left-boot',(200,1040,450,1245)),('viewer-right-boot-toe',(965,1120,1070,1245))],
 [('viewer-left-boot',(205,1040,455,1245)),('viewer-right-boot-toe',(880,1120,985,1245))],
 [('viewer-left-boot',(110,1030,370,1245)),('viewer-right-boot-toe',(815,1125,930,1245))],
 [('viewer-left-boot',(290,1030,520,1245)),('viewer-right-boot-toe',(885,1125,980,1245))],
 [('viewer-left-boot',(300,1030,540,1245)),('viewer-right-boot-toe',(875,1125,965,1245))],
 [('viewer-left-boot',(280,1030,530,1245)),('viewer-right-boot-toe',(925,1125,995,1245))]
]
"""
s=s.replace('def stamp():',insert+'def stamp():')
# Handoff/audit are authored after packaging; include when present.
s=s.replace("files=sorted(set(files));assert all((ROOT/f).is_file() for f in files)","files=sorted(set(f for f in files if (ROOT/f).is_file()));assert all((ROOT/f).is_file() for f in files)")
compile(s,str(target),'exec');target.write_text(s,encoding='utf-8');print(target)
