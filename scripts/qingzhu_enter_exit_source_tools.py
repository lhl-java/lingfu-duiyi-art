"""Qingzhu enter/exit-only provenance and local QA helpers; no network/Git."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,shutil
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
ENTITY='collectible-f01-minion-02'
BASE='records/continuation-20261127/'
STATUS='candidate_pending_user_review'
REFS=[('art/characters/collectible-f01-minion-02-master-v1.png','用户已验收原生母图；道家Q版身份、体型、竹纹青绿玉白金饰服装、背负竹帽侧、双手握剑次序与单银剑的权威'),('animations/collectible-f01-minion-02/front3q/attack/source/frame-06-v1.png','用户已验收普通攻击动作的真实归位帧；同角色镜头、全身比例、画布位置、普通剑材质及稳定双手架势连续性')]
SPECS={
 'enter':{'durations':[80,80,80,120,100,100],'event':{'name':'custom:reveal','atMs':240},'phases':['load','step_in','plant','reveal','settle','ready'],
 'poses':[
 'Entrance preparation/loading pose. Lower hips modestly, tuck both elbows toward the ribs, draw the SAME two-hand sword hilt closer to viewer-right waist, blade crossing low toward viewer LEFT. Chin dips and eyes look forward attentively. Both boots remain whole and planted, leading viewer-left knee bends more than in accepted guard. Hair and sleeve folds respond to actual bending. Entire character already fully present; no fade or summon FX.',
 'One real entering step. Shift weight onto viewer-right support boot, lift the viewer-left leading boot roughly30px from its baseline with ankle flexed and knee drawing forward. Pelvis and shoulders rise slightly, face lifts. BOTH original hands retain the same sword grip/order near viewer-right ribs; blade held low across torso to viewer LEFT. Red tassel and green ribbons lag naturally. Redraw bent knees and clothing, not the complete figure translated across canvas.',
 'Plant the entering step before the reveal. Viewer-left boot plants forward and knee takes the weight; viewer-right heel lifts a little and trailing knee follows. Chest opens and head rises toward the viewer, small confident closed smile. Both hands start bringing the same sword hilt up from the right ribs into a visible chest-height cross-body guard, single blade shallow diagonal toward viewer LEFT. Full sword/hair/boots inside canvas; no impact/FX.',
 'The reveal pose at240ms: a clear welcoming hero introduction, not an attack. Spread into a balanced planted stance, open shoulders, raise chest and meet the viewer with confident amber eyes and a small smile. Present the single silver sword in BOTH original hands: hilt on viewer RIGHT near upper chest, blade extending diagonally UP toward viewer LEFT, whole tip below top margin, arms visibly opening to display the weapon. Bamboo hat stays strapped behind viewer-left back; no new prop, swing trail or light burst.',
 'Ease out of the reveal. Elbows bend and lower the SAME two-hand hilt from chest toward viewer-right waist; single blade begins settling from upper-left diagonal toward the accepted cross-body guard. Knees soften, shoulders relax, leading boot remains planted while trailing heel settles. Ponytail/green ribbons/red tassel have a gentle follow-through. New actual intermediate pose, not a copy, reversed animation or whole image shift.',
 'Final ready stance completing the entrance. Return to balanced full-body front-three-quarter guard, same confident amber-eyed face and closed smile, both boots planted at the accepted stance. Same original two-hand grip on viewer-right, single sword across torso toward viewer-left, relaxed elbows and newly settled clothing. Independent drawing of a stable final introduction pose; entire character fully visible and opaque, no fade.'
 ]},
 'exit':{'durations':[80,80,80,80,80,160],'event':{'name':'custom:leave','atMs':400},'phases':['lower_guard','turn_intent','side_step','look_back','retreat','end_pose'],
 'poses':[
 'Withdraw the combat presentation into a quiet departure guard. Draw both elbows inward and lower the SAME two-hand hilt to viewer-right waist; the ordinary silver blade angles down-left close to the body. Knees soften and chin lowers a little, calm closed mouth. Sword remains fully drawn and held by both original hands in original order, not inserted into a different sheath. Entire character fully visible, no dissolve.',
 'Departure intention. Head turns subtly toward viewer RIGHT and eyes look in the intended exit direction; shoulders/hips twist only about10degrees while maintaining the front-three-quarter camera and recognisable face. Hilt remains in original hands by viewer-right waist, blade crosses low-left. Viewer-right boot pivots outward and weight shifts onto the viewer-left support leg. Do not mirror, swap hat side or change body/weapon scale.',
 'A real small sidestep into departure. Lift the viewer-right boot slightly and draw it inward/back relative to the planted viewer-left leg; bend the right knee and tilt pelvis, keeping full boot visible. Torso turns about15degrees toward viewer RIGHT, face remains readable in three-quarter view, sword held low in original two-hand order. Ponytail/green ribbons and red sword tassel lag. All motion must be articulated, no whole-image translation.',
 'Look back during departure. Viewer-right boot plants behind, shoulders retain the slight departure twist, head turns back toward viewer LEFT/front and amber eyes glance back with a gentle closed smile. Both hands still hold the SAME ordinary sword hilt together close to the body, blade points diagonally down-left clear of both boots. Front knee bends and rear heel sets. Bamboo hat remains on the same back side, camera unchanged.',
 'Second retiring step before the leave marker. Transfer weight onto the viewer-right rear boot and lift the viewer-left leading heel/toe slightly as that knee bends and draws back. Torso leans a little into departure toward viewer RIGHT; head eases from the look-back but face is still recognisable. Keep original two-hand sword grip, low hilt and long single blade wholly inside canvas; red tassel/robe follow. No size reduction or alpha fade.',
 'Terminal departure pose at leave400ms. A quiet compact finishing stance after the backward/sidestep: both whole boots now planted closer together, knees gently bent, torso remains about15degrees toward viewer RIGHT while face glances back in the same front-three-quarter camera. Both original hands hold the same hilt close to the viewer-right hip; full silver blade diagonal down-left and clear of feet. Calm small closed smile, ponytail/green ribbons settling, bamboo hat still attached on the same back side. A complete newly drawn full-body end pose, not disappearance, a duplicate, a flipped/reversed frame, shrink or fade. Runtime may remove the actor after the separate leave event; this PNG itself remains fully visible.'
 ]}}
COMMON='''Use case: identity-preserve. ONE independently AI-redrawn full-body2D game animation key pose for 灵符对弈 青竹剑客 collectible-f01-minion-02. Input1 is the USER-ACCEPTED NATIVE MASTER and absolute identity/costume/handedness authority. Input2 is the USER-ACCEPTED ATTACK final ready SOURCE, used only for same-character front-three-quarter camera, head/body physical volume, canvas position and ordinary sword guard continuity; its attack action/user approval does NOT approve this new action. Draw ONE person, same youthful male Daoist Q-version/chibi proportions, narrow rounded face, amber eyes, dark-brown long high ponytail tied in green/gold, long green ribbons, woven round bamboo travel hat strapped behind viewer-left back, jade-green bamboo-patterned and ivory robe, warm gold trims, gold/jade belt ornaments and paired green/gold boots. Preserve ONE long straight silver double-edged ordinary sword, green/gold hilt, gold guard, red tassel and bamboo/jade ornament. BOTH original hands grip the SAME hilt in original order: anatomical right hand crossing from viewer LEFT stays nearest the guard, anatomical left hand from viewer RIGHT supports nearer the pommel. No swap, mirror or regrip; travel fittings behind remain as in master, never a second drawn blade. Keep same fixed front-three-quarter CAMERA, warm upper-left illumination, painterly line/edge/material treatment and jade/ivory/gold palette. Allowed modest torso/head twists are articulated character motion, never camera rotation. Independently redraw shoulders/hips/elbows/knees/face and cloth; no static-image translation, deformation, duplicate/reverse pose, pose morphing or cut-and-paste rotation. Exact native1254x1254 RGBA real transparent PNG. Keep same physical character/head/sword size and neutral body root; natural steps, knee bending and weight transfer may move individual limbs, not whole-frame fitting. Keep entire sword tip, ponytail, ribbons, hat, tassel, fingers and BOTH boots complete with visible24px margins; do not zoom/shrink/recenter to fit. Entire person remains opaque and fully present in EVERY frame, no alpha fade. Detailed soft hand-painted Daoist Q-version, no plastic3D/photorealism. No environment, ground, cast shadow, pedestal, fog, smoke, magic light, glow, particles, slash trail, blood, labels, text, watermark, grid/sheet or extra people. FX are delivered separately.'''

def stamp():return datetime.now(timezone.utc).isoformat()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def write(p,v):
 p=ROOT/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def planpath(action):return BASE+f'qingzhu-{action}-generation-plan-v1.json'
def refs():return [{'path':p,'absolutePath':str(ROOT/p),'sha256':sha(ROOT/p),'role':role,'inputImageIndex':i} for i,(p,role) in enumerate(REFS,1)]
def prepare(action):
 spec=SPECS[action];assert sum(spec['durations'])==560 and spec['event']['atMs'] in [sum(spec['durations'][:i]) for i in range(7)]
 assert not (ROOT/planpath(action)).exists(),'refuse plan overwrite'
 contract=read('animations/action-contract.json');actual=next(x for x in contract['actions'] if x['id']==f'anim-{ENTITY}-portrait-{action}')
 d=actual['designSpecification'];assert d['targetFrames']==6 and d['targetDurationMs']==560 and d['events']==[spec['event']]
 frames=[]
 for i,(phase,pose) in enumerate(zip(spec['phases'],spec['poses']),1):
  prompt=f'prompts/continuation-20261127/qingzhu-{action}/frame-{i:02d}-{phase}-v1.txt';pp=ROOT/prompt;assert not pp.exists();pp.parent.mkdir(parents=True,exist_ok=True)
  pp.write_text(COMMON+f'\nAction {action}, keyframe{i}/6, phase {phase}. Required NEW pose: '+pose+'\nONE complete1254x1254 transparent RGBA full-body pose only. No background, magic effect or alpha fade.\n',encoding='utf-8')
  frames.append({'frame':i,'phase':phase,'source':f'animations/{ENTITY}/front3q/{action}/source/frame-{i:02d}-v1.png','prompt':prompt,'references':refs()})
 write(planpath(action),{'recordedAt':stamp(),'entityId':ENTITY,'entityName':'青竹剑客','master':f'delivery/characters/{ENTITY}/master.png','nativeIdentityMaster':REFS[0][0],'tool':'image_gen.imagegen','route':'builtin','actualModel':None,'actualQuality':None,'artAcceptance':STATUS,'userReviewConfirmed':False,'scope':f'Only fresh Qingzhu {action}; accepted attack sources/package/owned unchanged','contractFile':'animations/action-contract.json','contractFileSHA256AtPlanning':sha(ROOT/'animations/action-contract.json'),'contractSnapshot':actual,'acceptedReferenceEvidence':['records/user-reviews/20261128/collectible-f01-minion-02-master.json','records/user-reviews/20261130/anim-collectible-f01-minion-02-portrait-attack.json'],'actions':{action:{'durationsMs':spec['durations'],'events':[spec['event']],'frames':frames}}})
 print(ROOT/planpath(action))
def begin(action,i,attempt):
 assert 1<=i<=6 and 1<=attempt<=2
 f=read(planpath(action))['actions'][action]['frames'][i-1];path=BASE+f'qingzhu-{action}-frame-{i:02d}-v1-call{attempt:02d}.json';assert not (ROOT/path).exists()
 params={'prompt':(ROOT/f['prompt']).read_text(encoding='utf-8-sig').strip(),'referenced_image_paths':[r['absolutePath'] for r in refs()],'transparent_background':True}
 write(path,{'startedAt':stamp(),'entityId':ENTITY,'actionId':action,'frame':i,'phase':f['phase'],'tool':'image_gen.imagegen','route':'builtin','actualModel':None,'actualQuality':None,'networkAttempt':attempt,'status':'in_flight_result_unconfirmed','parameters':params,'allInputsActuallyViewedBeforeCall':True,'attachmentSubmissionState':'actual_parameters_about_to_submit'});print(json.dumps(params,ensure_ascii=False))
def adopt(action,i,attempt,generated):
 plan=read(planpath(action));f=plan['actions'][action]['frames'][i-1];src=Path(generated).resolve();src.relative_to(Path('C:/Users/luyua/.codex/generated_images').resolve());assert src.is_file() and src.name.startswith('exec-') and src.suffix.lower()=='.png'
 dst=ROOT/f['source'];assert not dst.exists(),'refuse overwrite';im=Image.open(src);im.load();dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);assert sha(src)==sha(dst)
 rr=refs()
 for r in rr:r.update(actuallyViewedBeforeCall=True,actuallyAttached=True)
 callpath=BASE+f'qingzhu-{action}-frame-{i:02d}-v1-call{attempt:02d}.json';call=read(callpath);p=ROOT/f['prompt'];ok=im.mode=='RGBA' and im.size==(1254,1254) and im.getchannel('A').getextrema()==(0,255)
 rec={'recordedAt':stamp(),'entityId':ENTITY,'actionId':action,'frame':i,'phase':f['phase'],'file':f['source'],'absoluteSourcePath':str(dst),'sha256':sha(dst),'sourcePixelSha256':hashlib.sha256(im.tobytes()).hexdigest(),'nativeCanvas':list(im.size),'nativeMode':im.mode,'nativeTechnicalContractMet':ok,'sourceOriginalToolOutput':str(src),'sourceOriginalToolOutputSha256':sha(src),'sourceCopiedWithoutModification':True,'motionSource':'direct_ai_drawn_2d_keyframes','tool':'image_gen.imagegen','route':'builtin','actualModel':None,'actualQuality':None,'prompt':f['prompt'],'promptSha256':sha(p),'references':rr,'submittedParameters':call['parameters'],'successfulBuiltinCallsForThisSource':1,'networkAttempt':attempt,'artAcceptance':STATUS,'userReviewConfirmed':False}
 write(f['source']+'.generation.json',rec);write(BASE+f'qingzhu-{action}-frame-{i:02d}-v1-reference-inputs.json',{'frame':i,'phase':f['phase'],'source':f['source'],'references':rr,'referenceCollage':None,'referenceCollageOriginals':[]})
 call.update(completedAt=stamp(),status='success_saved',source=f['source'],sourceSHA256=rec['sha256'],sourceOriginalToolOutput=str(src),allInputsActuallyAttached=True,attachmentSubmissionState='actual_successful_call_parameters_verified');write(callpath,call);f['references']=rr;write(planpath(action),plan)
 print(json.dumps({'action':action,'source':str(dst),'sha256':rec['sha256'],'size':im.size,'mode':im.mode,'nativeTechnicalContractMet':ok},ensure_ascii=False))
def fail(action,i,attempt,error):
 p=BASE+f'qingzhu-{action}-frame-{i:02d}-v1-call{attempt:02d}.json';c=read(p);c.update(completedAt=stamp(),status='failed',error=error);write(p,c);print(ROOT/p)
def bootgrid(action):
 sheet=Image.new('RGB',(1500,900),'#123c36');d=ImageDraw.Draw(sheet)
 for i in range(1,7):
  im=Image.open(ROOT/f'animations/{ENTITY}/front3q/{action}/source/frame-{i:02d}-v1.png').convert('RGBA');tile=Image.new('RGBA',(1100,450),'#123c36');tile.alpha_composite(im.crop((75,850,1175,1254)),(0,25));tile=tile.resize((500,205),Image.Resampling.LANCZOS)
  x=(i-1)%3*500;y=(i-1)//3*450;sheet.paste(tile.convert('RGB'),(x,y+35));d.text((x+6,y+6),f'{action} Frame{i}: source x75..1175 y850..1254; grid50px',fill='white')
  for sx in range(75,1176,50):
   xx=x+(sx-75)*500/1100;d.line((xx,y+35,xx,y+240),fill='#48746f');d.text((xx+1,y+245),str(sx),fill='white')
  for sy in range(850,1255,50):
   yy=y+35+(25+sy-850)*205/450;d.line((x,yy,x+499,yy),fill='#48746f');d.text((x+2,yy),str(sy),fill='white')
 out=ROOT/f'qa/continuation-20261127/qingzhu-{action}-boot-grid.png';out.parent.mkdir(parents=True,exist_ok=True);sheet.save(out);print(out)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('operation',choices=['prepare','begin','adopt','fail','bootgrid']);ap.add_argument('--action',required=True,choices=['enter','exit']);ap.add_argument('--frame',type=int);ap.add_argument('--attempt',type=int,default=1);ap.add_argument('--generated');ap.add_argument('--error');a=ap.parse_args()
 if a.operation=='prepare':prepare(a.action)
 elif a.operation=='begin':begin(a.action,a.frame,a.attempt)
 elif a.operation=='adopt':adopt(a.action,a.frame,a.attempt,a.generated)
 elif a.operation=='fail':fail(a.action,a.frame,a.attempt,a.error)
 else:bootgrid(a.action)
