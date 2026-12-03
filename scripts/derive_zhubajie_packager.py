"""Create ZhuBaJie-only dynamic four/six-frame packager from the unchanged template."""
from pathlib import Path
import hashlib
ROOT=Path(__file__).resolve().parents[1]
base=ROOT/'scripts/package_linchong_idle_hurt_candidate.py'
s=base.read_text(encoding='utf-8')
def once(old,new):
 global s
 assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new,1)
for a,b in [('classic-shuihu-linchong','classic-xiyou-zhubajie'),('LinChong','ZhuBaJie'),('linchong','zhubajie'),('林冲','猪八戒'),('[660.5,1240]','[658,1244]'),('[615.5,1195]','[613,1199]')]:s=s.replace(a,b)
start=s.index('SPECS={');end=s.index('def stamp()',start)
s=s[:start]+'''SPECS={}
for _a,_n in [('idle','待机'),('hurt','受击'),('enter','出场'),('attack','攻击'),('exit','退场')]:
 _p=json.loads((ROOT/f'records/continuation-20261127/zhubajie-{_a}-native-plan.json').read_text(encoding='utf-8'))
 _event=_p['events'][0] if _p['events'] else dict(name='none',atMs=0)
 _ef=next((i for i,f in enumerate(_p['frames']) if f['startMs']==_event['atMs']),0)
 SPECS[_a]=dict(name=_n,durations=_p['durationsMs'],phases=[f['phase'] for f in _p['frames']],loop=_p['loop'],events=_p['events'],event=_event,eventFrame=_ef)
\n'''+s[end:]
once("return dict(plan=f'records/continuation-20261127/zhubajie-{action}-native-plan.json'","runtime=f'records/continuation-20261127/zhubajie-{action}-runtime-plan-v2.json'\n return dict(plan=runtime if (ROOT/runtime).is_file() else f'records/continuation-20261127/zhubajie-{action}-native-plan.json'")
start=s.index('def protected(action):');end=s.index('\ndef clean(',start)
s=s[:start]+'''def protected(action):
 p=read(paths(action)['plan']);files=[paths(action)['plan'],p['sharedRootRegistration'],'scripts/capture_zhubajie_native.py','scripts/derive_zhubajie_packager.py']
 if p.get('sourceCaptureBirthPlan'):files.append(p['sourceCaptureBirthPlan'])
 for f in p['frames']:
  g=read(f['source']+'.generation.json');files += [f['source'],f['source']+'.generation.json',f['prompt'],f['referenceInputRecord'],g['evidence']['receipt'],g['generationPlan']]
 for old in p.get('supersededSources',[]):
  g=read(old['generationRecord']);files += [old['path'],old['generationRecord'],g['prompt'],g['referenceInputRecord'],g['evidence']['receipt'],g['generationPlan']]
 files += [rel(q) for q in (ROOT/'records/continuation-20261127').glob(f'zhubajie-{action}-native-frame-*call*.json')]
 files += [rel(q) for q in (ROOT/'scripts').glob('capture_zhubajie_*edit.py')]
 return [dict(path=f,sha256=sha(f)) for f in sorted(set(files))]

'''+s[end:]
once("contact=Image.new('RGB',(1600,720));grid=Image.new('RGB',(800,1550),'#eee6d4');rows=[]","contact=Image.new('RGB',((len(plan['frames'])+1)*320,720));grid=Image.new('RGB',(920,(len(plan['frames'])+1)*310),'#eee6d4');rows=[]")
once("('viewer-left-boot',(400,1060,575,1225)),('viewer-right-boot',(650,1060,850,1225))","('viewer-left-boot',(360,1100,570,1245)),('viewer-right-boot',(680,1100,910,1245))")
for a,b in [('(250,980,1050,1254)','(180,980,1100,1254)'),('range(250,1051,20)','range(180,1101,20)'),('gx-250','gx-180'),('799','919'),("['bottom7pxSupportXProxy']-250","['bottom7pxSupportXProxy']-180"),("[(1193,'#c24938'),(1195,'#7964ad')]","[(1194,'#c24938'),(1199,'#7964ad')]")]:s=s.replace(a,b)
s=s.replace('Fixed own ZhuBaJie boot-only ROIs exclude spear gold finial nearx380 and cape hem; neither defines ground.','Own pig boot-only ROIs exclude rake ferrule, robe hem and pink tail; none defines ground.')
s=s.replace("obs=read(ps['obs']);dur=spec['durations'];total=sum(dur)","obs=read(ps['obs']);dur=spec['durations'];total=sum(dur);n=len(dur);cols=2 if n==4 else 3")
s=s.replace('ds[\'targetFrames\']==4',"ds['targetFrames']==n")
once("assert g['references']==ri['referenceImages'] and len(rr)==1 and rr[0]['path']==MASTER and rr[0]['sha256']==sha(MASTER) and rr[0]['actuallyViewedBeforeCall'] and rr[0]['actuallyAttached']","assert g['references']==ri['referenceImages'] and len(rr) in [1,2] and rr[0]['path']==MASTER and rr[0]['sha256']==sha(MASTER)\n  assert all(r['actuallyViewedBeforeCall'] and r['actuallyAttached'] and sha(r['path'])==r['sha256'] and Path(r['absolutePath']).is_absolute() for r in rr)\n  assert sha(g['generationPlan'])==g['generationPlanSha256']\n  if len(rr)==2:assert rr[1]['path']==f'animations/{EID}/front3q/{action}/source/frame-{f[\"frame\"]:02d}-v1.png' and g['editTarget']==rr[1]")
once("referenced_image_paths=[str(ROOT/MASTER)]) and rc['captureSameExec']","referenced_image_paths=[r['absolutePath'] for r in rr]) and rc['captureSameExec']")
s=s.replace('off-canvas spear pixels','off-canvas rake, tail or body pixels')
s=s.replace("len({s['sha256'] for s in sources})==4 and len({s['nativePixelHash'] for s in sources})==4","len({s['sha256'] for s in sources})==n and len({s['nativePixelHash'] for s in sources})==n")
s=s.replace("atlas=Image.new('RGBA',(2720,2720))","atlas=Image.new('RGBA',(cols*1360,2720))").replace('i%2*1360','i%cols*1360').replace('i//2*1360','i//cols*1360')
s=s.replace("'2x2_fixed_canvas_atlas_no_trim_no_rotate_no_scale'","f'{cols}x2_fixed_canvas_atlas_no_trim_no_rotate_no_scale'").replace('canvas=[2720,2720]','canvas=[cols*1360,2720]')
s=s.replace("contact=Image.new('RGB',(2048,1100));small=Image.new('RGB',(512,320))","contact=Image.new('RGB',(n*512,1100));small=Image.new('RGB',(n*128,320))")
s=s.replace('(0,ti*550,2048,(ti+1)*550)','(0,ti*550,n*512,(ti+1)*550)').replace('(0,ti*160,512,(ti+1)*160)','(0,ti*160,n*128,(ti+1)*160)')
s=s.replace('check.n_frames==4','check.n_frames==n').replace('range(4)','range(n)').replace('frameCount=4','frameCount=n').replace('sourceCount=4','sourceCount=n')
s=s.replace('fourDistinctNativeGenerations=True','allSelectedNativeFramesDistinct=True')
s=s.replace("plan['anchorBasis']","read(plan['sharedRootRegistration'])['anchorBasis']")
s=s.replace('每帧均实际使用tools.view_image打开已验收猪八戒原生母图后，将同一绝对路径传入内置image_gen.imagegen。原图、回执、generation同exec保存。无拼图，未使用其他角色或动作候选作输入。模型和质量由宿主管理，未披露，记录null。','每次调用前实际tools.view_image打开下列所列输入，并以所列绝对路径实际传入内置image_gen.imagegen。默认仅使用已验收猪八戒原生母图；若有唯一一次定向纠正，另列本动作真实原稿作为编辑目标。原图、回执、generation同exec保存。无拼图、未使用其他角色。模型和质量由宿主管理、未披露，记录null。')
old="f'- 参考图：`{f[\"references\"][0][\"absolutePath\"]}`',f'- 用途：{f[\"references\"][0][\"role\"]}','- 拼图：未使用。']"
new="]\n  for r in f['references']:lines += [f'- 参考图：`{r[\"absolutePath\"]}`',f'- 用途：{r[\"role\"]}']\n  lines += ['- 拼图：未使用。']"
once(old,new)
once("r=f['references'][0];url=quote(os.path.relpath(ROOT/r['path'],page.parent).replace('\\\\','/'),safe='/');links.append(f'<li>成图{f[\"frame\"]} {f[\"phase\"]}<br><a href=\"{url}\">{html.escape(r[\"absolutePath\"])}</a><br>{html.escape(r[\"role\"])}</li>')","for r in f['references']:\n   url=quote(os.path.relpath(ROOT/r['path'],page.parent).replace('\\\\','/'),safe='/');links.append(f'<li>成图{f[\"frame\"]} {f[\"phase\"]}<br><a href=\"{url}\">{html.escape(r[\"absolutePath\"])}</a><br>{html.escape(r[\"role\"])}</li>')")
s=s.replace('四张独立原生姿势','{n}张独立原生姿势').replace('length:4','length:{n}').replace('sum=0,index=3','sum=0,index={n-1}').replace('i<4;i++','i<{n};i++')
s=s.replace('英武面貌与短须、绿武士巾和披风、完整长枪、画面左解剖右手持枪、画面右空左手、两只金边靴','胖粉猪面貌与大垂耳/猪鼻、黑金玉帽和画右系带、外露大肚皮、完整木杆金色九齿耙、画左解剖右手持耙、画右空左手、画右小卷尾和两只棕鞋')
start=s.index('def owned(action):');end=s.index('\nif __name__',start)
s=s[:start]+'''def owned(action):
 ps=paths(action);files=[ps['plan'],ps['refs'],ps['refmd'],ps['review'],f'records/continuation-20261127/zhubajie-{action}-handoff.md']
 files += [rel(f) for f in (ROOT/'scripts').glob('*zhubajie*.py') if f.is_file()]
 for folder in [ps['source'],ps['output'],f'prompts/continuation-20261127/zhubajie-{action}']:
  files += [rel(f) for f in (ROOT/folder).rglob('*') if f.is_file()]
 files += [rel(f) for f in (ROOT/'qa/continuation-20261127').glob(f'zhubajie-{action}-*') if f.is_file()]
 files += [rel(f) for f in (ROOT/'records/continuation-20261127').glob(f'zhubajie-{action}-*') if f.is_file() and rel(f)!=ps['owned']]
 files=sorted(set(files));assert all((ROOT/f).is_file() for f in files)
 deps=[MASTER,MASTER+'.generation.json',FORMAL,'records/continuation-20261127/zhubajie-registration-plan.json','animations/action-contract.json','delivery/fonts/NotoSansSC-Variable.ttf']
 write(ps['owned'],dict(entityId=EID,actionId=action,recordedAt=stamp(),scope='Only the specified ZhuBaJie action and its dedicated production scripts. No shared inventory or Git mutation.',status=STATUS,fileCount=len(files),files=[dict(path=f,absolutePath=str(ROOT/f),sha256=sha(f),bytes=(ROOT/f).stat().st_size) for f in files],dependencies=[dict(path=f,sha256=sha(f)) for f in deps],selfExcludedBecause='Manifest SHA reported separately.',userReviewConfirmed=False,unityValidation='not_started'))
 print(json.dumps(dict(action=action,ownedFiles=ps['owned'],fileCount=len(files),sha256=sha(ps['owned']))))

'''+s[end:]
for bad in ['linchong','LinChong','林冲','660.5','615.5','spear','武士巾','持枪']:
 assert bad not in s,bad
s='"""ZhuBaJie dedicated package derivative; original template SHA256 '+hashlib.sha256(base.read_bytes()).hexdigest()+' unchanged."""\n'+s
p=ROOT/'scripts/package_zhubajie_candidate.py';assert not p.exists();compile(s,str(p),'exec');p.write_text(s,encoding='utf-8');print(p)
