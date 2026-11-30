"""Qingzhu attack-only prompt/provenance and diagnostic bookkeeping. No network/Git."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,shutil
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
ENTITY='collectible-f01-minion-02'
BASE='records/continuation-20261127/'
PLAN=BASE+'qingzhu-attack-generation-plan-v1.json'
SOURCE=f'animations/{ENTITY}/front3q/attack/source'
STATUS='candidate_pending_user_review'
REFS=[
 ('art/characters/collectible-f01-minion-02-master-v1.png','用户已验收原生母图；身份、道家Q版比例、青绿竹纹玉白金饰服装、双手握剑次序、剑与竹帽的权威'),
 ('animations/collectible-f01-minion-02/front3q/idle/source/frame-01-v1.png','用户已验收待机动作的真实第1帧；同角色脸部、全身尺寸、基准站姿和画布机位连续性'),
 ('animations/collectible-f01-minion-02/front3q/hurt/source/frame-04-v1.png','用户已验收受击动作的真实归位帧；同角色恢复架势、普通银剑材质与持剑侧连续性')]
PHASES=['prepare','windup','strike','followthrough','recover','return_guard']
POSES=[
 'Preparation before a normal weapon attack. Slightly lower the hips and flex both knees, chin turns a little toward viewer LEFT and expression becomes focused. Keep both hands gripping the original hilt at the same order on viewer RIGHT but draw the hilt slightly inward toward the right ribs, elbows visibly flexed. The single blade still extends diagonally toward viewer LEFT at about waist level. This is a newly articulated preparation pose, not the accepted still duplicated.',
 'Anticipation/wind-up. Twist chest gently toward viewer RIGHT while face still aims toward viewer LEFT. Both hands pull the same hilt higher beside the viewer-right shoulder; the blade points diagonally UP and LEFT, with its entire tip below the top margin. Bend the rear knee and load weight onto rear viewer-right boot, leading viewer-left boot remains planted. The sword has the same full physical length and original grip order. Sleeves compress and ponytail/ribbons lag. This is a clear distinct raised weapon silhouette before the slash.',
 'The actual ordinary weapon slash at hit240ms. Rotate torso and shoulders toward viewer LEFT and extend both arms forward-left from the same two-hand grip; hilt moves toward the central-right chest. The full straight silver blade now sweeps diagonally DOWN toward viewer LEFT, its complete tip around lower-left hip/knee height, without a trail. Shift weight into the planted viewer-left leading leg; rear heel may lift a little but both boots remain whole. Focused eyes, determined closed mouth. Actual articulated attack force through hips, elbows and knees; no projectile or magic.',
 'Follow-through after the downward-left slash. Torso rotated farther viewer LEFT, shoulders and arms settle lower; both original hands still hold the same hilt nearer the central waist, blade extending diagonally down-left with complete tip clearly above the boot soles and inside canvas. Front knee bends, rear leg lengthens, robe and ponytail follow the action. No new strike, no duplicate sword, no motion blur or FX. Both complete boots remain visible.',
 'Recovery from the slash. Ease torso back toward the original front-three-quarter angle; elbows draw the hilt back toward viewer-right waist. Raise the blade from the low follow-through back to a shallow diagonal crossing the torso toward viewer LEFT. Weight returns toward a balanced two-foot guard, knees unbend slightly, expression relaxes but eyes remain focused. Ponytail, ribbons and red tassel lag naturally. This is a distinct intermediate recovery pose, not a pasted copy of ready.',
 'Return to the original balanced two-hand guard after the attack. Torso front-three-quarter, relaxed confident amber eyes and small closed smile, both boots planted in the baseline stance. Same grip order on viewer-right, blade extending across torso toward viewer-left as in the accepted ready stance, with relaxed elbows and newly drawn cloth settling. Keep physical head/body/weapon volume and full original costume. This final newly drawn pose should settle cleanly for idle, not repeat source01 pixels.'
]
COMMON='''Use case: identity-preserve. Asset type: ONE independently AI-redrawn full-body 2D normal sword attack key pose for 灵符对弈 青竹剑客 collectible-f01-minion-02. Input1 is the USER-ACCEPTED NATIVE MASTER and absolute identity/costume/sword authority. Input2 is the USER-ACCEPTED IDLE first source for whole-canvas head/body scale, baseline stance and camera. Input3 is the USER-ACCEPTED HURT recovery source, supporting same-character guard and material continuity. All three depict the SAME character; draw only ONE person. Preserve youthful male Daoist Q-version chibi proportions, narrow rounded face and amber eyes, dark-brown long high ponytail with green/gold tie and green ribbons flowing viewer LEFT, round woven green bamboo travelling hat strapped behind his back, bamboo-patterned jade-green and ivory wide-sleeve robe with warm gold trim, gold/jade belt ornaments and paired green/gold boots. Preserve ONE straight long silver double-edged sword with green/gold hilt, gold guard, red tassel and jade/bamboo ornament. BOTH hands remain gripping the SAME hilt in the exact original order: anatomical right hand crossing from viewer LEFT remains nearest the guard; anatomical left hand from viewer RIGHT supports nearer the pommel. Never swap hand ownership, reverse grip, mirror the figure, change sword length or add another drawn blade; bamboo hat and sheathed travel fittings behind remain as in master. This is a physical ordinary weapon attack, no new magic implement. Keep front-three-quarter camera, facing, warm upper-left light, line weight, painterly jade/ivory/gold material treatment. Directly redraw articulated shoulders, hips, elbows, knees, face and cloth; no static image translation, deformation, cut-and-paste rotation, camera jump or zoom. Exact native1254x1254 transparent RGBA square PNG. Retain accepted head/body physical size and body root, foot floor approximately source y1215; do not shrink to fit or align every pose by its alpha bbox. Reserve the WHOLE sword, hair tips, ribbons, hat, tassel, fingers and both boots completely inside the canvas with24px clear visible margin; use the same physical scale for every phase. Detailed soft hand-painted Daoist Q-version, no photorealism or plastic3D. Real alpha transparent backdrop; no environment, floor, cast shadow, pedestal, smoke, fog, light haze, glow, slash trail, sparks, separate FX, blood, dismemberment, text, labels, watermark, grid, panel sheet or additional people.'''

def stamp():return datetime.now(timezone.utc).isoformat()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,v):
 p=ROOT/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def refs():return [{'path':p,'absolutePath':str(ROOT/p),'sha256':sha(ROOT/p),'role':role,'inputImageIndex':i} for i,(p,role) in enumerate(REFS,1)]
def prepare():
 assert not (ROOT/PLAN).exists(),'refuse plan overwrite'
 contract=read('animations/action-contract.json')
 actual=next(x for x in contract['actions'] if x['id']==f'anim-{ENTITY}-portrait-attack')
 spec=actual['designSpecification']
 assert spec['targetFrames']==6 and spec['targetDurationMs']==640 and spec['events']==[{'name':'hit','atMs':240}]
 frames=[]
 for i,(phase,pose) in enumerate(zip(PHASES,POSES),1):
  prompt=f'prompts/continuation-20261127/qingzhu-attack/frame-{i:02d}-{phase}-v1.txt'
  pp=ROOT/prompt;assert not pp.exists();pp.parent.mkdir(parents=True,exist_ok=True)
  pp.write_text(COMMON+f'\nAction attack, keyframe{i}/6, phase {phase}. Required pose: '+pose+'\nSINGLE complete full-body pose only,1254x1254 transparent RGBA. The sword is a real ordinary silver sword; no magic trail or backdrop.\n',encoding='utf-8')
  frames.append({'frame':i,'phase':phase,'source':f'{SOURCE}/frame-{i:02d}-v1.png','prompt':prompt,'references':refs()})
 write(PLAN,{'recordedAt':stamp(),'entityId':ENTITY,'entityName':'青竹剑客','master':f'delivery/characters/{ENTITY}/master.png','nativeIdentityMaster':REFS[0][0],'tool':'image_gen.imagegen','route':'builtin','actualModel':None,'actualQuality':None,'artAcceptance':STATUS,'userReviewConfirmed':False,'contractFile':'animations/action-contract.json','contractFileSHA256AtPlanning':sha(ROOT/'animations/action-contract.json'),'contractSnapshot':actual,'acceptedReferenceEvidence':['records/user-reviews/20261128/collectible-f01-minion-02-master.json','records/user-reviews/20261128/anim-collectible-f01-minion-02-portrait-idle.json','records/user-reviews/20261130/anim-collectible-f01-minion-02-portrait-hurt.json'],'actions':{'attack':{'durationsMs':[100,140,70,90,100,140],'events':spec['events'],'frames':frames}}})
 print(ROOT/PLAN)
def begin(i,attempt):
 f=read(PLAN)['actions']['attack']['frames'][i-1]
 path=f'{BASE}qingzhu-attack-frame-{i:02d}-v1-call{attempt:02d}.json';assert not (ROOT/path).exists()
 params={'prompt':(ROOT/f['prompt']).read_text(encoding='utf-8-sig').strip(),'referenced_image_paths':[r['absolutePath'] for r in refs()],'transparent_background':True}
 write(path,{'startedAt':stamp(),'frame':i,'phase':f['phase'],'tool':'image_gen.imagegen','route':'builtin','actualModel':None,'actualQuality':None,'networkAttempt':attempt,'status':'in_flight_result_unconfirmed','parameters':params,'allInputsActuallyViewedBeforeCall':True,'attachmentSubmissionState':'actual_parameters_about_to_submit'})
 print(json.dumps(params,ensure_ascii=False))
def adopt(i,attempt,generated):
 plan=read(PLAN);f=plan['actions']['attack']['frames'][i-1]
 src=Path(generated).resolve();src.relative_to(Path('C:/Users/luyua/.codex/generated_images').resolve())
 assert src.is_file() and src.name.startswith('exec-') and src.suffix.lower()=='.png'
 dst=ROOT/f['source'];assert not dst.exists(),'refuse source overwrite'
 im=Image.open(src);im.load();dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);assert sha(src)==sha(dst)
 rr=refs()
 for r in rr:r.update(actuallyViewedBeforeCall=True,actuallyAttached=True)
 receipt=f'{BASE}qingzhu-attack-frame-{i:02d}-v1-call{attempt:02d}.json';call=read(receipt)
 p=ROOT/f['prompt']; native_ok=im.mode=='RGBA' and im.size==(1254,1254) and im.getchannel('A').getextrema()==(0,255)
 rec={'recordedAt':stamp(),'entityId':ENTITY,'actionId':'attack','frame':i,'phase':f['phase'],'file':f['source'],'absoluteSourcePath':str(dst),'sha256':sha(dst),'sourcePixelSha256':hashlib.sha256(im.tobytes()).hexdigest(),'nativeCanvas':list(im.size),'nativeMode':im.mode,'nativeTechnicalContractMet':native_ok,'sourceOriginalToolOutput':str(src),'sourceOriginalToolOutputSha256':sha(src),'sourceCopiedWithoutModification':True,'motionSource':'direct_ai_drawn_2d_keyframes','tool':'image_gen.imagegen','route':'builtin','actualModel':None,'actualQuality':None,'prompt':f['prompt'],'promptSha256':sha(p),'references':rr,'submittedParameters':call['parameters'],'successfulBuiltinCallsForThisSource':1,'networkAttempt':attempt,'artAcceptance':STATUS,'userReviewConfirmed':False}
 write(f['source']+'.generation.json',rec)
 write(f'{BASE}qingzhu-attack-frame-{i:02d}-v1-reference-inputs.json',{'frame':i,'phase':f['phase'],'source':f['source'],'references':rr,'referenceCollage':None,'referenceCollageOriginals':[]})
 call.update(completedAt=stamp(),status='success_saved',source=f['source'],sourceSHA256=rec['sha256'],sourceOriginalToolOutput=str(src),allInputsActuallyAttached=True,attachmentSubmissionState='actual_successful_call_parameters_verified')
 write(receipt,call);f['references']=rr;write(PLAN,plan)
 print(json.dumps({'source':str(dst),'sha256':rec['sha256'],'size':im.size,'mode':im.mode,'nativeTechnicalContractMet':native_ok},ensure_ascii=False))
def fail(i,attempt,error):
 p=f'{BASE}qingzhu-attack-frame-{i:02d}-v1-call{attempt:02d}.json';c=read(p);c.update(completedAt=stamp(),status='failed',error=error);write(p,c);print(ROOT/p)
def bootgrid():
 sheet=Image.new('RGB',(1500,900),'#123c36');d=ImageDraw.Draw(sheet)
 for i in range(1,7):
  im=Image.open(ROOT/f'{SOURCE}/frame-{i:02d}-v1.png').convert('RGBA');tile=Image.new('RGBA',(1100,450),'#123c36');tile.alpha_composite(im.crop((75,850,1175,1254)),(0,25));tile=tile.resize((500,205),Image.Resampling.LANCZOS)
  x=(i-1)%3*500;y=(i-1)//3*450;sheet.paste(tile.convert('RGB'),(x,y+35));d.text((x+6,y+6),f'Frame{i}: source x75..1175 y850..1254; grid50px',fill='white')
  for sx in range(75,1176,50):
   xx=x+(sx-75)*500/1100;d.line((xx,y+35,xx,y+240),fill='#48746f');d.text((xx+1,y+245),str(sx),fill='white')
  for sy in range(850,1255,50):
   yy=y+35+(25+sy-850)*205/450;d.line((x,yy,x+499,yy),fill='#48746f');d.text((x+2,yy),str(sy),fill='white')
 out=ROOT/'qa/continuation-20261127/qingzhu-attack-boot-grid.png';out.parent.mkdir(parents=True,exist_ok=True);sheet.save(out);print(out)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('operation',choices=['prepare','begin','adopt','fail','bootgrid']);ap.add_argument('--frame',type=int);ap.add_argument('--attempt',type=int,default=1);ap.add_argument('--generated');ap.add_argument('--error');a=ap.parse_args()
 if a.operation=='prepare':prepare()
 elif a.operation=='begin':begin(a.frame,a.attempt)
 elif a.operation=='adopt':adopt(a.frame,a.attempt,a.generated)
 elif a.operation=='fail':fail(a.frame,a.attempt,a.error)
 else:bootgrid()
