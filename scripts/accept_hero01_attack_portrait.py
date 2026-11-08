"""Record actual inspected fixed-crop animation derivative; never add a new action."""
from pathlib import Path
import hashlib
from PIL import Image
from continue_card_production import ROOT,read,write,rel,sha,stamp

folder=ROOT/'delivery/animations/hero-01/portrait/attack';meta=read(folder/'animation.json')
original=read(ROOT/meta['sourceAcceptedAction']);atlas=Image.open(folder/'atlas.png').convert('RGBA');mapping=read(folder/'atlas.json')
hashes=[]
for f,source,m in zip(meta['frames'],original['frames'],mapping['frames']):
    p=ROOT/f['file'];r=read(ROOT/f['processingRecord']);parent=ROOT/r['derivedFrom'][0]['path']
    assert sha(p)==f['sha256'] and sha(parent)==source['sha256']
    im=Image.open(p).convert('RGBA');crop=meta['cropRectTopLeftXYWH'];x,y,w,h=crop
    expected=Image.open(parent).convert('RGBA').crop((x,y,x+w,y+h)).resize((512,512),Image.Resampling.LANCZOS)
    assert im.tobytes()==expected.tobytes() and im.getchannel('A').getextrema()==(0,255)
    x,y,w,h=m['rectTopLeft'];assert atlas.crop((x,y,x+w,y+h)).tobytes()==im.tobytes()
    hashes.append(hashlib.sha256(im.tobytes()).hexdigest())
    r.update({'artAcceptance':'passed_fixed_crop_actual_speed_portrait_review_pending_unity','qaRecord':'qa/hero01-attack-portrait-acceptance.json'})
    write(ROOT/f['processingRecord'],r)
assert len(set(hashes))==6
for theme in ['light','dark']:
    p=folder/f'previews/contact-{theme}.jpg'
    write(Path(str(p)+'.processing.json'),{'recordedAt':stamp(),'file':rel(p),'sha256':sha(p),
        'operation':'six_actual_pose_contacts_at256_and128_on_solid_review_background','formalAsset':False,
        'newImageGeneration':False,'derivedFrom':[{'path':f['file'],'sha256':f['sha256']} for f in meta['frames']]})
    with Image.open(folder/f'previews/attack-{theme}-512.gif') as gif:
        assert gif.n_frames==6
        timing=[]
        for i in range(6):gif.seek(i);timing.append(gif.info['duration'])
        assert timing==[100,120,70,100,120,140]
meta.update({'artAcceptance':'passed_fixed_crop_actual_speed_portrait_review_pending_unity','acceptanceRecord':'qa/hero01-attack-portrait-acceptance.json'})
write(folder/'animation.json',meta)
record={'checkedAt':stamp(),'entityId':'hero-01','action':'attack','newActionCount':0,'newModelImages':0,
    'acceptedDerivativeFrames':meta['frames'],'atlas':{'file':rel(folder/'atlas.png'),'sha256':sha(folder/'atlas.png'),'size':[1568,1048],
        'sliceMap':rel(folder/'atlas.json'),'sliceMapSha256':sha(folder/'atlas.json'),'pixelMatchEverySlice':True},
    'actualVisualReview':'Viewed both light/dark six-frame contacts at256 and128px, plus512px and128px browser playback. Face, hairstyle and clothing remain identifiable. Same crop/scale for every pose. Outer sword/ribbon and lower torso are intentional portrait clipping; use within a UI viewport, full-body original retains extremities.',
    'browserObservation':[{'display':512,'theme':'light','observedStatus':['第3帧 /242ms','第6帧 /650ms /单次结束']},
        {'display':128,'theme':'dark','observedStatus':['第3帧 /225ms','第6帧 /650ms /单次结束']}],
    'timingScope':'Visible playback counters and pose advancement observed; no exact wall-clock completion latency measurement claimed. GIF6-frame integer timing separately decoded and checked.',
    'canvas':[512,512],'fixedCropTopLeft':[280,45,896,896],'scale':512/896,'pivotNormalized':[.5,.5],
    'durationMs':[100,120,70,100,120,140],'loop':False,'impactAtMs':290,
    'sourceAcceptance':'qa/hero01-attack-art-acceptance.json','unityValidated':False,'allGameArtComplete':False}
write(ROOT/'qa/hero01-attack-portrait-acceptance.json',record)
contract=read(ROOT/'animations/action-contract.json');a=next(a for a in contract['actions'] if a['id']=='anim-hero-01-portrait-attack')
a.update({'portraitDerivativeStatus':'accepted_fixed_crop_pending_unity','portraitDerivative':{'animation':'delivery/animations/hero-01/portrait/attack/animation.json',
    'atlas':'delivery/animations/hero-01/portrait/attack/atlas.png','sliceMap':'delivery/animations/hero-01/portrait/attack/atlas.json',
    'qa':'qa/hero01-attack-portrait-acceptance.json','newActionCount':0,'newModelImages':0},
    'viewSpecificationOverride':'Accepted full-body 2D action plus fixed-crop512 upper-body UI derivative. Each has its own canvas/pivot; no new action counted.'})
write(ROOT/'animations/action-contract.json',contract)
(folder/'README.md').write_text((folder/'README.md').read_text(encoding='utf-8')+'\n2026-10-30已通过本阶段固定裁切、明暗底、128/512实际速度及图集像素检查，见 `qa/hero01-attack-portrait-acceptance.json`。此状态不增加动作数量；Unity仍待验证。\n',encoding='utf-8')
print({'acceptedDerivativeFrames':6,'newActions':0,'newModelImages':0,'wholeAcceptedActions':1})
