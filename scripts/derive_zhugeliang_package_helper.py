"""Create a new actor-specific package helper from the checked fixed-canvas template."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
target=ROOT/'scripts/package_zhugeliang_idle_hurt_candidate.py'
assert not target.exists(),'New helper only; never touch an existing helper or package'
s=(ROOT/'scripts/package_guanyu_attack_exit_candidate.py').read_text(encoding='utf-8')
for old,new in [('GuanYu','ZhugeLiang'),('guanyu','zhugeliang'),('关羽','诸葛亮'),('attack_exit','idle_hurt'),('[657,1270]','[631,1261]'),('[612,1225]','[586,1216]')]:s=s.replace(old,new)
start=s.index('SPECS={');end=s.index('\ndef stamp()',start)
s=s[:start]+'''SPECS={
 'idle':dict(name='待机',durations=[500,420,180,500],phases=['rest','inhale','blink','exhale'],loop=True,events=[],event=dict(name='none',atMs=0),eventFrame=0),
 'hurt':dict(name='受击',durations=[70,90,100,140],phases=['impact','recoil','ease','recover'],loop=False,events=[dict(name='custom:recoil',atMs=160)],event=dict(name='custom:recoil',atMs=160),eventFrame=2)}
''' +s[end:]
replacements=[
 ("f'scripts/capture_zhugeliang_{action}_native.py'","'scripts/capture_zhugeliang_native.py'"),
 ("'scripts/record_zhugeliang_idle_hurt_observation.py'","'scripts/record_zhugeliang_idle_hurt_observation.py'"),
 ('(2240,720)','(1600,720)'),('(1100,2170)','(920,1550)'),
 ("# Fixed observation regions deliberately exclude guandao's far-left shaft.","# Fixed observation regions use separate visible shoe soles."),
 ('# Attack boots can change contour/position; proxies are never snapping instructions.','# Shoe contours are observational proxies, never snapping instructions.'),
 ("('viewer-left-boot',(280,1040,580,1240)),('viewer-right-boot',(620,1040,1050,1240))","('viewer-left-shoe',(330,1145,550,1240)),('viewer-right-shoe',(625,1145,835,1240))"),
 ('requested20pxMarginSatisfied','requested24pxMarginSatisfied'),('min(margins)>=20','min(margins)>=24'),('native_visible_margin_below_requested20','native_visible_margin_below_requested24'),
 ('(150,980,1250,1254)','(180,1030,1100,1254)'),('range(150,1251,20)','range(180,1101,20)'),('gx-150','gx-180'),('range(980,1255,20)','range(1030,1255,20)'),('gy-980','gy-1030'),('1099','919'),("[(1225,'#c24938'),(1220,'#7964ad')]","[(1216,'#c24938'),(1214,'#7964ad')]"),("['bottom7pxSupportXProxy']-150","['bottom7pxSupportXProxy']-180"),("['soleBottomYExclusive']-981","['soleBottomYExclusive']-1031"),
 ('Fixed boot-only regions excluding far-left guandao finial.','Fixed native shoe-only regions; actual slate-blue gold-rim shoes visibly extend below central ivory robe hem.'),
 ("ds['targetFrames']==6","ds['targetFrames']==4"),("ds['events']==[spec['event']]","ds['events']==spec['events']"),
 ("len({s['sha256'] for s in sources})==6","len({s['sha256'] for s in sources})==4"),("len({s['nativePixelHash'] for s in sources})==6","len({s['nativePixelHash'] for s in sources})==4"),
 ('4080','2720'),('i%3','i%2'),('i//3','i//2'),('3x2','2x2'),('3072','2048'),('768','512'),('check.n_frames==6','check.n_frames==4'),('range(6)','range(4)'),('frameCount=6','frameCount=4'),('sourceCount=6','sourceCount=4'),('sixDistinctNativeGenerations','fourDistinctNativeGenerations'),
 ('events=[spec[\'event\']]','events=spec[\'events\']'),('loop=False','loop=spec[\'loop\']'),('clipLoop=False','clipLoop=spec[\'loop\']'),
 ('Array.from({{length:6}}','Array.from({{length:4}}'),('index=5','index=3'),('i<6','i<4'),
 ('六张独立原生姿势','四张独立原生姿势'),('全六帧','全四帧'),('attack/exit','idle/hurt'),
 ('off-canvas blade pixels','off-canvas feather pixels'),
 ("'zhugeliang-attack-exit-*'","'zhugeliang-idle-hurt-*'")]
for old,new in replacements:s=s.replace(old,new)
s=s.replace("phases=['impact','recoil','ease','recover'],loop=spec['loop']","phases=['impact','recoil','ease','recover'],loop=False")
# Write a fresh concise actor-specific HTML player rather than retain template prose.
start=s.index(" doc=f'''<!doctype");end=s.index(" page.write_text(doc",start)
s=s[:start]+''' eventLabel='无事件' if not spec['events'] else f"{spec['event']['name']}@{spec['event']['atMs']}ms"
 doc=f\'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>诸葛亮{spec['name']}候选</title><style>body{{margin:24px;font:17px system-ui;background:#eee6d4;color:#123c36;line-height:1.6}}img{{max-width:100%}}.row{{display:flex;gap:16px;flex-wrap:wrap}}.row img,#single{{width:min(512px,90vw)}}#single{{background:#123c36}}li{{overflow-wrap:anywhere}}button{{font:inherit;padding:8px;margin:8px}}</style><h1>诸葛亮 · {spec['name']}候选</h1><p>四张独立原生姿势，{total}ms；{'/'.join(map(str,dur))}ms。动作loop={str(spec['loop']).lower()}；{eventLabel}。待用户整段原速审核；Unity未验证，releaseReady=false。</p><p>请检查儒雅面貌与短须、蓝纶巾、完整羽扇、画面左解剖右手持扇、画面右空左手、长袍下的两只金边鞋、体积与回合节奏。GIF会重复便于预览，不改变动作loop。</p><div class="row"><img src="{action}-light-512.gif" alt="浅底512原速"><img src="{action}-dark-512.gif" alt="深底512原速"></div><img src="{action}-light-128.gif" width="128" alt="浅底128"><img src="{action}-dark-128.gif" width="128" alt="深底128"><p><button id="play">单次播放{total}ms</button><button id="stop">回第一帧</button><span id="readout"></span></p><img id="single" src="../frames/frame-00.png" alt="单轮PNG播放器"><p>1254原生RGBA统一alpha≤8清理并加45px透明边至1344，独立鞋底根[586,1216]→[631,1261]。没有逐帧平移、缩放、旋转、镜像或鞋底吸附。</p><img src="contact-light-dark.png" alt="明暗联系表"><img src="contact-128-light-dark.png" alt="128联系表"><h2>逐图实际参考图</h2><ul>{''.join(links)}</ul><script>const durations={json.dumps(dur)},paths=Array.from({{length:4}},(_,i)=>'../frames/frame-0'+i+'.png');paths.forEach(p=>{{const im=new Image();im.src=p}});let token=0;document.querySelector('#play').onclick=()=>{{const id=++token,start=performance.now();function tick(now){{if(id!==token)return;const t=now-start;let sum=0,index=3;for(let i=0;i<4;i++){{sum+=durations[i];if(t<sum){{index=i;break}}}}document.querySelector('#single').src=paths[index];document.querySelector('#readout').textContent='帧'+(index+1)+' · '+Math.min({total},Math.round(t))+'ms · {eventLabel}';if(t<{total})requestAnimationFrame(tick)}}requestAnimationFrame(tick)}};document.querySelector('#stop').onclick=()=>{{token++;document.querySelector('#single').src=paths[0];document.querySelector('#readout').textContent='已暂停'}};</script></html>\'''
''' +s[end:]
# Shared registration/master diagnostics belong to this first ZhugeLiang group.
needle="files=sorted(set(files));assert all((ROOT/f).is_file() for f in files)"
s=s.replace(needle,"files += ['scripts/derive_zhugeliang_package_helper.py','records/continuation-20261127/zhugeliang-registration-plan.json','qa/continuation-20261127/zhugeliang-master-lower-native1to1.png','qa/continuation-20261127/zhugeliang-master-shoe-grid.png']\n "+needle)
for forbidden in ['guanyu','GuanYu','关羽','guandao','657,1270','612,1225','刀','长须']:
 assert forbidden not in s,forbidden
target.write_text(s,encoding='utf-8')
print(target)
