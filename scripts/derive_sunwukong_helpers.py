"""Create dedicated SunWuKong helpers from the established local pipeline; no service/Git calls."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def save(name,text):
 p=ROOT/'scripts'/name
 assert not p.exists(),p
 p.write_text(text,encoding='utf-8')

def base(name):
 return (ROOT/'scripts'/name).read_text(encoding='utf-8').replace('luzhishen','sunwukong').replace('LuZhiShen','SunWuKong').replace('classic-shuihu-sunwukong','classic-xiyou-sunwukong').replace('鲁智深','孙悟空').replace('[640.5,1224]','[637.0,1196]').replace('[685.5,1269]','[682.0,1241]')

s=base('capture_luzhishen_native.py')
start=s.index("role='PRIMARY")
end=s.index("',actuallyViewedBeforeCall",start)
role='PRIMARY user-accepted native SunWuKong identity and Daoist Q-version soft painted style: cheerful golden-furred monkey warrior, large round monkey ears, brown eyes, small fangs and swept orange-gold hair. Gold double-scroll forehead circlet without feathers, red neck scarf, gold/jade shoulder armor, ivory cloud robe and trousers, teal sash with jade buckle and red tassel, brown/gold boots. Anatomical RIGHT hand viewer-left holds ONE complete thick straight red-shaft Ruyi staff with gold endcaps. Anatomical LEFT hand viewer-right stays EMPTY near waist or specified gesture. ONE complete attached furry gold tail curls on viewer-right; preserve base and tip. Same native1254 body scale/front3q camera; no human face or priest costume.'
s=s[:start]+"role='"+role+s[end:]
save('capture_sunwukong_native.py',s)

s=base('package_luzhishen_candidate.py')
start=s.index('SPECS=');end=s.index('\n\ndef stamp',start)
s=s[:start]+"SPECS={a:dict(name=n,durations=d,phases=p,loop=l,events=[] if e is None else [e],event=e,eventFrame=f) for a,n,d,p,l,e,f in [('idle','待机',[500,420,180,500],['rest','inhale','blink','exhale'],True,None,None),('hurt','受击',[70,90,100,140],['impact','recoil','ease','recover'],False,dict(name='custom:recoil',atMs=160),2),('enter','出场',[80,80,80,120,100,100],['gather','prepare','present','reveal','recover','ready'],False,dict(name='custom:reveal',atMs=240),3),('attack','攻击',[100,140,70,90,100,140],['ready','windup','strike','followthrough','retract','recover'],False,dict(name='hit',atMs=240),2),('exit','退场',[80,80,80,80,80,160],['lower','prepare','acknowledge','farewell','collect','settle'],False,dict(name='custom:leave',atMs=400),5)]}"+s[end:]
s=s.replace(",'scripts/prepare_sunwukong_native.py'",'')
s=s.replace("(330,1120,560,1245)","(400,1060,570,1245)").replace("(700,1120,980,1245)","(690,1060,910,1245)")
s=s.replace("[(1224,'#c24938'),(1223,'#7964ad')]","[(1196,'#c24938'),(1187,'#7964ad')]")
s=s.replace("actual green ivory gold-rim boots define feet; monk staff gold lower finial is outside these fixed boot ROIs and monk robe hem is never ground.","actual brown gold boots define feet; Ruyi staff lower gold endcap and golden tail are excluded and robe hem is never ground.")
s=s.replace("anchorBasis=plan['anchorBasis']","anchorBasis=read(plan['sharedRootRegistration'])['anchorBasis']")
s=s.replace("请检查光头浓眉大须、豪爽壮实体型、青绿僧袍白牡丹、大木佛珠、完整木杆月牙三组吊环禅杖、画面左解剖右手持杖、画面右空左手、两只绿白金边靴、体积与回合节奏。","请检查金猴脸和圆耳、金箍无羽冠、红巾金玉甲白裤青带、画面左解剖右手持一根完整红金如意棒、画面右空左手和完整卷金尾、两只棕金靴、体积与回合节奏。")
start=s.index('def owned(action):');end=s.index("if __name__=='__main__':",start)
s=s[:start]+'''def owned(action):
 ps=paths(action)
 files=['scripts/derive_sunwukong_helpers.py','scripts/capture_sunwukong_native.py','scripts/package_sunwukong_candidate.py','scripts/record_sunwukong_observation.py','scripts/write_sunwukong_handoff.py','scripts/verify_sunwukong_candidate.py',ps['plan'],ps['refs'],ps['refmd'],ps['review']]
 for folder in [ps['source'],ps['output'],f'prompts/continuation-20261127/sunwukong-{action}']:
  files += [rel(f) for f in (ROOT/folder).rglob('*') if f.is_file()]
 for folder in ['qa/continuation-20261127','records/continuation-20261127']:
  files += [rel(f) for f in (ROOT/folder).glob(f'sunwukong-{action}-*') if f.is_file() and rel(f)!=ps['owned']]
 files=sorted(set(files));assert all((ROOT/f).is_file() for f in files)
 deps=[MASTER,MASTER+'.generation.json',FORMAL,'records/continuation-20261127/sunwukong-registration-plan.json','animations/action-contract.json','delivery/fonts/NotoSansSC-Variable.ttf']
 write(ps['owned'],dict(entityId=EID,actionId=action,recordedAt=stamp(),scope='Only the specified SunWuKong action and dedicated production scripts. No shared inventory or Git mutation.',status=STATUS,fileCount=len(files),files=[dict(path=f,absolutePath=str(ROOT/f),sha256=sha(f),bytes=(ROOT/f).stat().st_size) for f in files],dependencies=[dict(path=f,sha256=sha(f)) for f in deps],selfExcludedBecause='Manifest SHA reported separately.',userReviewConfirmed=False,unityValidation='not_started'))
 print(json.dumps(dict(action=action,ownedFiles=ps['owned'],fileCount=len(files),sha256=sha(ps['owned']))))

'''+s[end:]
save('package_sunwukong_candidate.py',s)
save('record_sunwukong_observation.py',base('record_luzhishen_observation.py'))
save('verify_sunwukong_candidate.py',base('verify_luzhishen_candidate.py'))

s='''"""Write factual SunWuKong candidate handoff including all warnings."""
import argparse,json
from package_sunwukong_candidate import ROOT,paths,read,sha
p=argparse.ArgumentParser();p.add_argument('action');a=p.parse_args();ps=paths(a.action);q=read(ps['qa']);m=read(ps['output']+'/animation.json');o=read(ps['obs'])
lines=[f'# 孙悟空 {a.action} 完整候选接续','',f"完整包：`{ps['output']}/animation.json`；审核预览：`{ps['output']}/previews/index.html`。原生独立新绘{m['frameCount']}张，时序{m['durationsMs']}ms，总{m['totalDurationMs']}ms，loop={m['loop']}，事件{m['events']}。",'',f"逐图实际参考图绝对路径、用途、提示词及回执：`{ps['refmd']}` 与 `{ps['refs']}`。每call前实际view_image母图，同一路径实际referenced_image_paths输入；返回同exec保存byte-identical源PNG、generation、receipt与successcall。内置image_gen；实际model/quality未披露null。无参考拼图。",'',r'唯一PRIMARY：`E:\\work\\lingfu-duiyi-art\\classic-expansion-20261129\\sunwukong-master-v1\\source.png`。用途：用户已批准金猴身份、金箍无羽冠、红巾金玉甲白裤青带、画面左解剖右手一根完整红金如意棒、画面右空左手和完整卷金尾，以及道家Q版软绘风格。','',"1254原生RGBA只统一alpha≤8清理并加45px透明边到1344，scale1。boot-only根[637,1196]→[682,1241]为元数据；无逐帧平移、旋转、缩放、镜像、复制、反放或鞋底吸附。atlas固定单元无trim；四GIF为512/128明暗原时序预览。",'',f"实际查看native明暗contact、1:1靴底grid和交付512/128contact：{o.get('postPackageContactsActuallyViewed',False)}。未GUI观看原速整段，不声称原速验收；userReviewConfirmed=false，Unitynot_started，releaseReady=false。",'',f"技术核验：`{ps['prefix']}-final-verification.json`；精确文件和SHA：`{ps['owned']}`。Git和总索引由主窗口统一保存/Push，本工作者未操作。",'','## 实际观察','',o.get('motionObservation',''),'',o.get('rootObservation',''),'','## 全部WARN（原值）','']
for w in q['warnings']:lines += ['```json',json.dumps(w,ensure_ascii=False,indent=2),'```','']
f=f'records/continuation-20261127/sunwukong-{a.action}-handoff.md';(ROOT/f).write_text('\\n'.join(lines)+'\\n',encoding='utf-8');print(f)
'''
save('write_sunwukong_handoff.py',s)
print('SunWuKong dedicated helpers created; frozen plans and art untouched.')
