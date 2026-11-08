"""Fixed-crop portrait derivative of six already accepted drawn action poses."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from continue_card_production import ROOT,read,write,rel,sha,stamp

source=ROOT/'delivery/animations/hero-01/front3q/attack'
original=read(source/'animation.json')
dest=ROOT/'delivery/animations/hero-01/portrait/attack';(dest/'frames').mkdir(parents=True,exist_ok=True);(dest/'previews').mkdir(exist_ok=True)
crop=[280,45,896,896];size=512;frames=[];outputs=[]
for f in original['frames']:
    parent=source/f['file'];assert sha(parent)==f['sha256']
    with Image.open(parent) as im:
        im=im.convert('RGBA');out=im.crop((crop[0],crop[1],crop[0]+crop[2],crop[1]+crop[3])).resize((size,size),Image.Resampling.LANCZOS)
    p=dest/f'frames/frame-{f["frameIndex"]:02d}.png';out.save(p);frames.append(out)
    process={'recordedAt':stamp(),'file':rel(p),'sha256':sha(p),'operation':'same_fixed_upper_body_crop_and_downsample_for_every_frame',
        'derivedFrom':[{'path':rel(parent),'sha256':sha(parent)}],'sourceCanvas':[1344,1344],'cropRectTopLeftXYWH':crop,
        'outputCanvas':[512,512],'scale':512/896,'newImageGeneration':False,'noPerFrameTrimOrScale':True,
        'retainedMotion':'All source pose motion and foot registration inherited; no new alignment or static-image animation.',
        'intentionalPortraitCrop':'Lower body and outer sword/ribbon are cropped by one fixed viewport. Full-body action remains separately available.',
        'artAcceptance':'not_reviewed','unityValidation':'not_started'}
    write(Path(str(p)+'.processing.json'),process)
    outputs.append({'index':f['frameIndex'],'file':rel(p),'sha256':sha(p),'canvas':[512,512],
        'durationMs':f['durationMs'],'startMs':f['startMs'],'processingRecord':rel(p)+'.processing.json'})
atlas=Image.new('RGBA',(1568,1048));mapping=[]
for i,im in enumerate(frames):
    x=8+(i%3)*520;y=8+(i//3)*520;atlas.paste(im,(x,y));mapping.append({'frameIndex':i,'rectTopLeft':[x,y,512,512],
        'sourceSize':[512,512],'pivotNormalizedUnityBottomLeft':[.5,.5],'durationMs':original['durationsMs'][i],'file':outputs[i]['file']})
p=dest/'atlas.png';atlas.save(p)
write(Path(str(p)+'.processing.json'),{'recordedAt':stamp(),'file':rel(p),'sha256':sha(p),'operation':'fixed_canvas_no_trim_no_rotation_packing',
    'derivedFrom':[{'path':x['file'],'sha256':x['sha256']} for x in outputs],'newImageGeneration':False,'margin':8,'gutter':8})
write(dest/'atlas.json',{'image':'atlas.png','canvas':[1568,1048],'origin':'top-left','units':'pixels','margin':8,'gutter':8,
    'trim':False,'rotation':False,'extrusion':0,'frames':mapping})
font=ImageFont.truetype(str(ROOT/'delivery/fonts/NotoSansSC-Variable.ttf'),20)
for theme,bg in [('light','#eee6d4'),('dark','#143c36')]:
    contact=Image.new('RGB',(1024,960),bg);draw=ImageDraw.Draw(contact)
    for i,im in enumerate(frames):
        xx=(i%3)*340;yy=(i//3)*480
        small=im.resize((256,256),Image.Resampling.LANCZOS);contact.paste(small,(xx+4,yy+40),small)
        actual=im.resize((128,128),Image.Resampling.LANCZOS);contact.paste(actual,(xx+68,yy+330),actual)
        draw.text((xx+5,yy+5),f'{i+1} / {original["durationsMs"][i]} ms',font=font,fill='#eee6d4' if theme=='dark' else '#294d43')
    p=dest/f'previews/contact-{theme}.jpg';contact.save(p,quality=96)
    gifs=[]
    for im in frames:
        base=Image.new('RGB',(512,512),bg);base.paste(im,(0,0),im);gifs.append(base.quantize(colors=256))
    p=dest/f'previews/attack-{theme}-512.gif';gifs[0].save(p,save_all=True,append_images=gifs[1:],duration=original['durationsMs'],loop=0,disposal=2,optimize=False)
    with Image.open(p) as gif:
        assert gif.n_frames==6
        timing=[]
        for i in range(6):gif.seek(i);timing.append(gif.info['duration'])
        assert timing==original['durationsMs']
    write(Path(str(p)+'.processing.json'),{'file':rel(p),'sha256':sha(p),'operation':'actual_speed_preview_on_solid_background',
        'derivedFrom':[{'path':x['file'],'sha256':x['sha256']} for x in outputs],'durationMs':timing,
        'runtimeLoop':False,'previewRepeatsForInspection':True,'formalRGBASequence':False})
write(dest/'animation.json',{'schema':'lingfu-duiyi.portrait-action-derivative.v1','entityId':'hero-01','action':'attack','view':'portrait-front-three-quarter',
    'sourceAcceptedAction':'delivery/animations/hero-01/front3q/attack/animation.json','sourceAcceptance':'qa/hero01-attack-art-acceptance.json',
    'newModelImages':0,'newActionCount':0,'canvas':[512,512],'coordinateOrigin':'top-left','pivotNormalizedUnityBottomLeft':[.5,.5],
    'pivotKind':'fixed_crop_viewport_center_for_UI_not_full_body_foot_anchor','cropRectTopLeftXYWH':crop,'scale':512/896,
    'durationsMs':original['durationsMs'],'totalDurationMs':650,'loop':False,'events':original['events'],'frames':outputs,
    'atlas':'atlas.png','sliceMap':'atlas.json','actualSpeedPreviews':['previews/attack-light-512.gif','previews/attack-dark-512.gif'],
    'portraitCropLimit':'Intentionally cropped outer sword/ribbon and lower body; use in a UI viewport/mask. This does not replace full-body frames.',
    'artAcceptance':'not_reviewed','unityValidated':False})
(dest/'previews/player.html').write_text('''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>沈青岚 · 卡内攻击派生检查</title><style>body{margin:24px;background:#eee6d4;color:#214d42;font:18px system-ui}img{width:512px;height:512px;display:block;background:#eee6d4}button,select{font:inherit;margin:8px;padding:8px}p{max-width:800px}</style><h1>卡内半身攻击 / 六帧 / 650ms</h1><p>来源为已验收全身动作的固定裁切降采样；没有新生成动作。外侧剑尖、飘带和下身为刻意裁切。逐帧时长不变。</p><img id="sprite" alt="沈青岚攻击半身序列" src="../frames/frame-00.png"><button id="play">原速播放一次</button><button id="theme">切换明暗</button><label>显示尺寸 <select id="scale"><option>512</option><option>256</option><option>128</option></select></label><p id="status">第1帧 · 待播放</p><script>const files=Array.from({length:6},(_,i)=>'../frames/frame-'+String(i).padStart(2,'0')+'.png'),starts=[0,100,220,290,390,510],ims=files.map(src=>{const im=new Image;im.src=src;return im}),ready=Promise.all(ims.map(im=>im.decode()));let playing=false,start=0,dark=false;play.onclick=async()=>{await ready;start=performance.now();playing=true;requestAnimationFrame(tick)};function tick(t){if(!playing)return;const ms=t-start,i=ms>=650?5:starts.findLastIndex(x=>x<=ms);sprite.src=files[i];status.textContent='第'+(i+1)+'帧 / '+Math.round(Math.min(ms,650))+'ms'+(ms>=650?' / 单次结束':'');if(ms>=650){playing=false;return}requestAnimationFrame(tick)}theme.onclick=()=>{dark=!dark;sprite.style.background=dark?'#143c36':'#eee6d4'};scale.onchange=()=>{sprite.style.width=scale.value+'px';sprite.style.height=scale.value+'px'};</script></html>''',encoding='utf-8')
p=dest/'previews/player.html'
page=p.read_text(encoding='utf-8').split('<script>')[0]
page+='''<script>
const sprite=document.getElementById('sprite'),label=document.getElementById('status');
const playButton=document.getElementById('play'),themeButton=document.getElementById('theme'),scaleSelect=document.getElementById('scale');
const files=Array.from({length:6},(_,i)=>'../frames/frame-'+String(i).padStart(2,'0')+'.png');
const starts=[0,100,220,290,390,510],images=[];let playing=false,start=0,dark=false;
async function preload(){
  playButton.disabled=true;
  for(let i=0;i<files.length;i++){
    label.textContent='载入 '+(i+1)+'/6';const im=new Image();
    await new Promise((resolve,reject)=>{im.onload=resolve;im.onerror=()=>reject(new Error('第'+(i+1)+'帧载入失败'));im.src=files[i]});
    images.push(im);
  }
  label.textContent='第1帧 / 已载入6帧 / 待播放';playButton.disabled=false;
}
const ready=preload().catch(error=>{label.textContent=error.message;throw error});
playButton.onclick=async()=>{await ready;start=performance.now();playing=true;requestAnimationFrame(tick)};
function tick(t){if(!playing)return;const ms=t-start,i=ms>=650?5:starts.findLastIndex(x=>x<=ms);
  sprite.src=files[i];label.textContent='第'+(i+1)+'帧 / '+Math.round(Math.min(ms,650))+'ms'+(ms>=650?' / 单次结束':'');
  if(ms>=650){playing=false;return}requestAnimationFrame(tick);
}
themeButton.onclick=()=>{dark=!dark;sprite.style.background=dark?'#143c36':'#eee6d4'};
scaleSelect.onchange=()=>{sprite.style.width=scaleSelect.value+'px';sprite.style.height=scaleSelect.value+'px'};
</script></html>'''
p.write_text(page,encoding='utf-8')
(dest/'README.md').write_text('''# 沈青岚 · 攻击的卡内半身派生

六帧直接来源于已验收的全身动作，不是新增生成/新增动作。所有帧从1344画布使用同一[280,45,896,896]裁切框，统一降采样512方；不逐帧按透明边裁切或放大。外部剑尖/飘带及下身是肖像视窗的刻意裁切，完整武器在原全身动作中保留。

时长[100,120,70,100,120,140]ms，共650ms，impact290ms，loop=false。图集1568×1048、3×2、margin/gutter8、不旋转/Trim；Pivot为固定UI视窗中心(0.5,0.5)，不是全身脚点。PNG是真RGBA，GIF有明暗实底仅用于检查并重复播放。Unity遮罩、图集采样、压缩和业务触发待验证。验收以animation.json和独立QA为准。
''',encoding='utf-8')
print({'frames':6,'newModelImages':0,'newActionCount':0,'artAcceptance':'not_reviewed','directory':str(dest)})
