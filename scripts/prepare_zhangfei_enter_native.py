"""Plan only six original ZhangFei enter drawings; never modifies shared registration or Git."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
REC='records/continuation-20261127'; EID='classic-sanguo-zhangfei'
MASTER='classic-expansion-20261129/zhangfei-master-v1/source.png'
FORMAL='classic-expansion-20261129/zhangfei-master-v1/master.png'
PLAN=f'{REC}/zhangfei-enter-native-plan.json'
REG=f'{REC}/zhangfei-registration-plan.json'
DURATIONS=[80,80,80,120,100,100]
PHASES=['gather','step','present','reveal','recover','ready']
BASE='''Use case: identity-preserve
Asset type: ONE fresh hand-painted2D Daoist Q-version full-body animation keyframe, ZhangFei 张飞, 灵符对弈. Native1254x1254 RGBA PNG.
Image1 is this project's HUMAN-ACCEPTED ZhangFei native master. It is the SOLE actual image input and authority for identity, stocky chibi head/body proportions, costume, spear ownership/design, front3q camera, scale, lighting and materials. Preserve this exact original adaptation.
IDENTITY: vigorous friendly Chinese chibi ZhangFei, large rounded head/short broad body, warm peach skin, large round brown eyes and sharply thick slanted black eyebrows, broad cheerful mouth showing upper teeth, distinctive thick curled black moustache and dense short black beard with jagged lower locks. Thick wild black hair, large high topknot wrapped purple, purple headband with warm-gold cloud patterns and two long flowing purple/gold tails at viewer-right. Preserve exact face/hair/beard mass. Deep plum-purple and charcoal robe with gold cloud embroidery, ivory wide sleeves and puffed trousers with gold clouds, ornate warm-gold cloud shoulder guards and wristguards, purple braided rope belt with ONE large round green jade buckle, two separate ivory tassels/jade beads, purple/ivory/gold boots with round jade settings. Soft warm painted daylight, same brush finish. No green GuanYu cap/long beard/red face, different person, new armor, cape or costume.
WEAPON AND HANDS: Exactly ONE complete ZhangBa SNAKE SPEAR in anatomical RIGHT hand at VIEWER-LEFT; opposite LEFT hand at VIEWER-RIGHT is an EMPTY clenched fist near waist/hip. Same long BROWN wooden shaft, tall SILVER wavy snake-shaped double-curved blade with pale gold cloud details, gold collars/mount, green jade round settings, PURPLE weapon tassel and bottom gold/jade ferrule. Preserve complete silver tip and shaft tail and their connected rigid shape. No crescent guandao, sword, straight spearhead, second pole, hand swap, mirror, detached fingers, shortened/cropped weapon or mount.
CAMERA/ROOT: exact original native1254 square framing, front3q camera, head/body/weapon scale and perspective. Accepted alpha>8 silhouette bbox[188,29,997,1187]. Fixed native viewer-left lower-boot ROI[400,1140,565,1210] has bottom7px supportx464/sole1187; right ROI[730,1140,930,1210] supportx858/sole1180. Logical root[661,1187] is metadata only, later45px transparent padding gives[706,1232]. The lower spear ferrule is NOT a boot. Do not move artwork to the root. Keep original perspective sole-height difference and planted support regions except the explicitly requested small articulated step. Real shoulder/elbow/hip/knee/ankle/face/cloth motion only, never transform-only motion, whole-sprite translation/rotation/scale, per-frame fit, mirror, warp, cropping, copied/reversed frame. Full blade tip/hair/tails/boots/ferrule safely within canvas.
OUTPUT: one complete independent new anatomical drawing, one absolute pose, truly transparent background. No floor/shadow, scenery, checkerboard pixels, grid, panel, labels, words, frame, watermark, glow, magic, dust, slash, impact, victim or external FX. Preserve ordinary full painted opacity. Do not output a sheet or multiple poses.
POSE_REQUEST
'''
POSES=[
'GATHER: small grounded preparatory knee bend with chin/chest slightly lowered and focused lively eyes. Both boots stay near accepted regions. Right elbow viewer-left flexes while holding original upright complete snake spear; empty left fist remains at viewer-right waist. Purple headband tails and two ivory belt tassels settle slightly inward. New joint and cloth drawing; no attack or full-sprite drop.',
'STEP: tiny articulated arrival step through viewer-right hip/knee/ankle: this boot turns inward and advances only slightly, opposite boot remains load-bearing near accepted support. Chest begins rising, brows lively, eyes open. Same original upright spear continuously held right hand viewer-left; empty left fist at waist. Keep full blade and ferrule inside square. No large stride or sprite translation.',
'PRESENT: plant both boots again close to broad accepted stance and open chest/shoulders modestly. Right shoulder/elbow moves a little outward to present the SAME full upright brown-shaft silver snake spear, preserving its rigid dimensions and grip. Empty left fist stays viewer-right waist. Friendly proud teeth-showing smile and open round eyes; black beard and purple tails begin opening softly.',
'REVEAL at240ms: ceremonial arrival highlight, bold friendly confident ZhangFei grin with both round brown eyes open. Chest opens, chin lifts only a little; right arm viewer-left proudly presents the single complete upright wavy silver snake spear with brown shaft, gold/jade mounts and purple tassel; full silver tip and gold/jade tail visible. Empty left fist remains at viewer-right hip. Both boots grounded near original footprints. Purple/gold headband tails, robe edges and ivory tassels open gently. No roar/attack/glow or FX; retain head/body volume.',
'RECOVER: soften from display; relax chest and right elbow halfway toward accepted resting pose while maintaining same right-hand viewer-left spear grip. Empty left fist remains near viewer-right belt, chin returns toward original gaze, knees soften. Short thick beard, purple tails, sleeves and ivory tassels settle with gentle lag. New intermediate articulated pose, never reverse/reuse frame3.',
'READY: settle near original accepted broad front3q stance, both boots supported at original different perspective sole heights, steady oversized head, round eyes open and original broad friendly smile. Exactly one original full silver snake-blade brown-shaft spear held right hand viewer-left; empty left fist viewer-right at waist. Hair/topknot, thick short beard, purple/gold headband tails, robe and two ivory tassels finish settling. Fresh ready drawing, not copied mother or duplicate earlier frame; ready for idle.'
]
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def main():
    read=lambda p:json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
    reg=read(REG);assert sha(REG)=='0200758671baa32b42515096f31f6ef6c5cf0bb1c3d7f5a7ad8748473c772783'
    assert sha(reg['footGrid'])=='dbc545b39b53efb12ebdd5bc567d36c7e18a18e40e8a4da6063b70cc698de03d'
    assert reg['sourceAnchorTopLeft']==[661,1187] and reg['anchorTopLeft']==[706,1232]
    inv=next(x for x in read('records/art-inventory.json')['items'] if x['id']==f'master-{EID}')
    action=next(x for x in read('animations/action-contract.json')['actions'] if x['id']==f'anim-{EID}-portrait-enter')
    assert inv['sourceDesignPath']==MASTER and inv['formalOutputPath']==FORMAL and inv['artAcceptance']=='accepted' and inv['userReview']['status']=='confirmed'
    assert sha(MASTER)==reg['nativeMaster']['sha256']=='6f459e03c5dabb880bbfb784f1e0d344f92f39ffd95324626bcc71fa850d96ac'
    assert sha(FORMAL)==reg['formalApprovedMaster']['sha256']==action['approvedMaster']['sha256']
    with Image.open(ROOT/MASTER) as im:
        assert im.mode=='RGBA' and im.size==(1254,1254)
        mask=im.getchannel('A').point(lambda x:255 if x>8 else 0)
        observed=[]
        for box in [(400,1140,565,1210),(730,1140,930,1210)]:
            b=mask.crop(box).getbbox();sole=box[1]+b[3];band=mask.crop((box[0],sole-7,box[2],sole)).getbbox();observed.append([box[0]+(band[0]+band[2])/2,sole])
        assert observed==[[464,1187],[858,1180]]
    spec=action['designSpecification'];assert spec['targetFrames']==6 and spec['targetDurationMs']==560 and spec['kind']=='oneshot' and spec['events']==[dict(name='custom:reveal',atMs=240)]
    assert not (ROOT/PLAN).exists();frames=[]
    for i,(phase,duration,pose) in enumerate(zip(PHASES,DURATIONS,POSES),1):
        prompt=f'prompts/continuation-20261127/zhangfei-enter/native-frame-{i:02d}-{phase}-v1.txt';p=ROOT/prompt;assert not p.exists();p.parent.mkdir(parents=True,exist_ok=True);p.write_text(BASE.replace('POSE_REQUEST',f'Action enter,frame{i}/6,start{sum(DURATIONS[:i-1])}ms,duration{duration}ms. '+pose),encoding='utf-8')
        frames.append(dict(frame=i,phase=phase,durationMs=duration,startMs=sum(DURATIONS[:i-1]),prompt=prompt,promptSha256=sha(prompt),source=f'animations/{EID}/front3q/enter/source/frame-{i:02d}-v1.png',referenceInputRecord=f'{REC}/zhangfei-enter-native-frame-{i:02d}-reference-inputs.json'))
    p=dict(entityId=EID,entityName='张飞',actionId='enter',contractActionId=action['id'],recordedAt=datetime.now(timezone.utc).isoformat(),tool='image_gen.imagegen',route='builtin_image_gen',artSource='host_image',actualModel=None,actualQuality=None,approvedMaster=dict(path=MASTER,absolutePath=str(ROOT/MASTER),sha256=sha(MASTER),approval='user_accepted_native_master'),formalApprovedMaster=dict(path=FORMAL,sha256=sha(FORMAL)),inventorySourceDesignPath=MASTER,sharedRootRegistration=REG,sharedRootRegistrationSha256=sha(REG),rootIndependentlyRecomputedBeforeGeneration=True,actualNativeSizePolicy='Preserve actual returned native size; never resize native.',sourceNativeCanvas=[1254,1254],deliveryCanvas=[1344,1344],sourceOffset=[45,45],sourceScale=1,sourceAnchorTopLeft=[661,1187],anchorTopLeft=[706,1232],anchorBasis=reg['anchorBasis'],perFrameTransformsForbidden=True,uniformAlphaCleanupThresholdInclusive=8,frames=frames,durationsMs=DURATIONS,totalDurationMs=560,loop=False,events=spec['events'],maxAttemptsPerFrame=2,status='candidate_pending_user_review',artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started',protectedClassicFiles=[dict(path=x.relative_to(ROOT).as_posix(),sha256=sha(x)) for x in sorted((ROOT/'classic-expansion-20261129').rglob('*')) if x.is_file()],notes=['Only enter owned paths; no Git/global-index/other action/master mutation.','Fresh tools.view_image native before every actual absolute-path attached builtin call.','Same-exec byte-identical raw copy+gen+receipt before generatedImage; no successful frame regeneration.','Onlyalpha<=8cleanup+45padding; no fit/scale/mirror/warp/duplicate/reverse.','Shared own-character frozen registration independently verified; no GuanYu root copied.','Originalspeed human review and Unity remain pending.'])
    (ROOT/PLAN).write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(plan=PLAN,sha256=sha(PLAN),frames=6,recomputedBoots=observed,root=[706,1232],protectedClassicFiles=len(p['protectedClassicFiles'])),ensure_ascii=False))
if __name__=='__main__':main()
