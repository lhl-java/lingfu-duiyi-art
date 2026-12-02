"""Inspect/package ZhugeLiang attack and exit native candidates; never grants acceptance."""
import argparse, hashlib, html, json, os, re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, unquote
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
EID='classic-sanguo-zhugeliang'
MASTER='classic-expansion-20261129/zhugeliang-master-v1/source.png'
FORMAL='classic-expansion-20261129/zhugeliang-master-v1/master.png'
NATIVE=(1254,1254); CANVAS=(1344,1344); OFFSET=(45,45); ANCHOR=[631,1261]
STATUS='candidate_pending_user_review'
SPECS={'attack':dict(name='攻击',durations=[100,140,70,90,100,140],phases=['ready','windup','strike','followthrough','retract','recover'],event=dict(name='hit',atMs=240),eventFrame=2)}

def stamp():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def rel(p):return p.resolve().relative_to(ROOT).as_posix()
def write(p,d):
 q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def font(size):return ImageFont.truetype(str(ROOT/'delivery/fonts/NotoSansSC-Variable.ttf'),size)
def paths(action):
 prefix=f'qa/continuation-20261127/zhugeliang-{action}'
 return dict(plan=f'records/continuation-20261127/zhugeliang-{action}-native-plan.json',prefix=prefix,
 source=f'animations/{EID}/front3q/{action}/source',output=f'delivery/animations/{EID}/front3q/{action}',
 measure=prefix+'-native-measurements.json',obs=prefix+'-manual-observation.json',qa=prefix+'-candidate.json',reg=prefix+'-registration.json',
 refs=f'records/continuation-20261127/zhugeliang-{action}-reference-list.json',refmd=f'records/continuation-20261127/zhugeliang-{action}-reference-list.md',
 review=f'records/continuation-20261127/review-zhugeliang-{action}-items.json',owned=f'records/continuation-20261127/zhugeliang-{action}-owned-files.json')
def protected(action):
 p=read(paths(action)['plan']); files=[paths(action)['plan'],p['sharedRootRegistration'],'scripts/prepare_zhugeliang_attack_native.py','scripts/build_zhugeliang_attack_packager.py',f'scripts/capture_zhugeliang_{action}_native.py']
 for f in p['frames']:
  files += [f['source'],f['source']+'.generation.json',f['prompt'],f['referenceInputRecord'],f'records/continuation-20261127/zhugeliang-{action}-native-frame-{f["frame"]:02d}-imagegen-receipt.json']
  files += [rel(q) for q in (ROOT/'records/continuation-20261127').glob(f'zhugeliang-{action}-native-frame-{f["frame"]:02d}-call*.json')]
 return [dict(path=f,sha256=sha(f)) for f in sorted(set(files))]
def clean(im):
 im=im.copy();im.putalpha(im.getchannel('A').point(lambda v:0 if v<=8 else v));return im
def shown(im,color,size):
 b=Image.new('RGBA',im.size,color);b.alpha_composite(im);return b.convert('RGB').resize((size,size),Image.Resampling.LANCZOS)
def meta(file,operation,derived,**extra):
 write(file+'.processing.json',dict(file=file,sha256=sha(file),operation=operation,derivedFrom=derived,artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started',actualModel=None,actualQuality=None,**extra))

def inspect(action):
 ps=paths(action);spec=SPECS[action];plan=read(ps['plan']);pro=protected(action)
 if (ROOT/ps['measure']).exists():assert read(ps['measure'])['protectedSourceHashes']==pro
 contact=Image.new('RGB',(2240,720));grid=Image.new('RGB',(1100,2170),'#eee6d4');rows=[]
 for i,path in enumerate([MASTER]+[f['source'] for f in plan['frames']]):
  im=Image.open(ROOT/path);im.load();assert im.size==NATIVE and im.mode=='RGBA' and im.format=='PNG'
  a=im.getchannel('A');h=a.histogram();mask=a.point(lambda v:255 if v>8 else 0);box=mask.getbbox();assert box
  feet=[]
  # Fixed observation regions deliberately exclude feather fan and central robe hem from shoe root.
  # Attack shoes can change contour/position; proxies are never snapping instructions.
  for side,roi in [('viewer-left-boot',(290,1145,570,1240)),('viewer-right-boot',(610,1145,910,1240))]:
   bb=mask.crop(roi).getbbox()
   if bb:
    bottom=bb[3]+roi[1];band=mask.crop((roi[0],bottom-7,roi[2],bottom)).getbbox()
    feet.append(dict(side=side,region=list(roi),soleBottomYExclusive=bottom,bottom7pxSupportXProxy=roi[0]+(band[0]+band[2])/2))
  margins=[box[0],box[1],1254-box[2],1254-box[3]]
  rows.append(dict(file=path,sha256=sha(path),canvas=list(im.size),mode=im.mode,visibleAlphaAbove8BBox=list(box),visibleMarginsLTRBPx=margins,rawNonzeroAlphaBBox=list(a.getbbox()),alpha1To8Pixels=sum(h[1:9]),fullyTransparentPixels=h[0],fullyOpaquePixels=h[255],alphaExtrema=list(a.getextrema()),colorEncodingTagged=bool(im.info.get('icc_profile') or 'srgb' in im.info),feet=feet,visibleEdgeContact=min(margins)==0,requested24pxMarginSatisfied=min(margins)>=24))
  fixed=clean(im)
  for ti,(color,ink) in enumerate([('#eee6d4','#123c36'),('#123c36','#eee6d4')]):
   y=ti*360;contact.paste(color,(i*320,y,(i+1)*320,y+360));contact.paste(shown(fixed,color,320),(i*320,y));ImageDraw.Draw(contact).text((i*320+8,y+328),'MASTER' if not i else f'{i} {spec["phases"][i-1]} {spec["durations"][i-1]}ms',font=font(15),fill=ink)
  y=i*310;grid.paste(shown(fixed,'#eee6d4',1254).crop((150,980,1250,1254)),(0,y+26));d=ImageDraw.Draw(grid);d.text((8,y+3),'MASTER | native1:1 boot crop' if not i else f'FRAME{i} {spec["phases"][i-1]} | native1:1 boot crop',font=font(15),fill='#123c36')
  for gx in range(150,1251,20):
   x=gx-150;d.line((x,y+26,x,y+299),fill='#9ab2a3');
   if gx%100==0:d.text((x+2,y+300),str(gx),font=font(10),fill='#123c36')
  for gy in range(980,1255,20):
   yy=y+26+gy-980;d.line((0,yy,1099,yy),fill='#9ab2a3');d.text((2,yy+1),str(gy),font=font(10),fill='#123c36')
  for gy,color in [(1216,'#c24938'),(1214,'#7964ad')]:yy=y+26+gy-980;d.line((0,yy,1099,yy),fill=color,width=2)
  for f in feet:
   x=f['bottom7pxSupportXProxy']-150;yy=y+26+f['soleBottomYExclusive']-981;d.line((x-8,yy,x+8,yy),fill='#d82f21',width=3);d.line((x,yy-7,x,yy+6),fill='#d82f21',width=3)
 cp=ps['prefix']+'-native-contact.png';gp=ps['prefix']+'-native-boot-grid.png';contact.save(ROOT/cp);grid.save(ROOT/gp)
 derived=[dict(path=r['file'],sha256=r['sha256']) for r in rows]
 for f in [cp,gp]:meta(f,'technical_alpha8_composite_or_native1to1_boot_crop_grid_only_no_native_mutation',derived,notDeliveryArt=True,newAiCalls=0)
 write(ps['measure'],dict(entityId=EID,actionId=action,recordedAt=stamp(),frames=rows,contact=cp,bootGrid=gp,protectedSourceHashes=pro,technicalMeasurementsOnly=True,sourceAnchorTopLeft=[586,1216],anchorTopLeft=ANCHOR,sourceOffset=list(OFFSET),sourceScale=1,perFrameTranslation=[0,0],footProxyCaveat='Own broad attack shoe observation ROIs left29011455701240/right61011459101240. Frozen master shoe-root uses424.5/747.5and1216/1214. Central robehem1172is not ground. ROIs observe all actual shoes without redefining root. Bottom7px contour proxies alone do not establish whole-foot/root motion. No artwork was aligned or transformed.',userReviewConfirmed=False,unityValidation='not_started'))
 print(json.dumps(dict(action=action,measure=ps['measure'],contact=cp,bootGrid=gp,margins=[r['visibleMarginsLTRBPx'] for r in rows[1:]])))

def package(action):
 ps=paths(action);spec=SPECS[action];plan=read(ps['plan']);m=read(ps['measure']);obs=read(ps['obs']);dur=spec['durations'];total=sum(dur)
 assert obs['actuallyInspectedNativeContactAndBootGrid'] and obs['anchorTopLeft']==ANCHOR and protected(action)==m['protectedSourceHashes']
 assert not (ROOT/ps['output']).exists() and not (ROOT/ps['qa']).exists()
 c=next(x for x in read('animations/action-contract.json')['actions'] if x['id']==f'anim-{EID}-portrait-{action}')
 ds=c['designSpecification'];assert ds['targetFrames']==6 and ds['targetDurationMs']==total and ds['events']==[spec['event']]
 assert c['approvedMaster']['file']==FORMAL and c['approvedMaster']['sha256']==sha(FORMAL) and plan['approvedMaster']['sha256']==sha(MASTER)
 warnings=list(obs['warnings']);frames=[];entries=[];refs=[];sources=[]
 for f,mm in zip(plan['frames'],m['frames'][1:]):
  src=f['source'];g=read(src+'.generation.json');ri=read(f['referenceInputRecord']);rc=read(g['evidence']['receipt']);rr=g['references']
  assert g['entityId']==EID and g['actionId']==action and g['frame']==f['frame'] and g['sha256']==sha(src)==mm['sha256']
  assert g['actualPrompt']==(ROOT/f['prompt']).read_text(encoding='utf-8') and g['promptSha256']==sha(f['prompt'])
  assert g['references']==ri['referenceImages'] and len(rr)==1 and rr[0]['path']==MASTER and rr[0]['sha256']==sha(MASTER) and rr[0]['actuallyViewedBeforeCall'] and rr[0]['actuallyAttached']
  assert g['submittedParameters']==dict(transparent_background=True,referenced_image_paths=[str(ROOT/MASTER)]) and rc['captureSameExec'] and rc['target']==src
  assert g['actualModel'] is None and g['actualQuality'] is None and mm['fullyTransparentPixels']>0 and mm['fullyOpaquePixels']>0
  if not mm['requested24pxMarginSatisfied']:warnings.append(dict(id='native_visible_margin_below_requested24',frame=f['frame'],severity='release_blocker' if mm['visibleEdgeContact'] else 'review_required',value=mm['visibleMarginsLTRBPx'],files=[src],threshold='Visible alpha>8 must have at least24nativepx margin; never shrink or fit artwork.',note='Raw source retained. Padding does not restore any off-canvas blade pixels. No art acceptance.'))
  if not mm['colorEncodingTagged']:warnings.append(dict(id='source_color_encoding_unverified',frame=f['frame'],value='Native has no ICC/sRGB tag; no verified sRGB claim.',threshold='Color encoding remains unverified; source bytes retained without color conversion.',files=[src]))
  rb=mm['rawNonzeroAlphaBBox']
  if min(rb[0],rb[1],1254-rb[2],1254-rb[3])==0:warnings.append(dict(id='faint_native_alpha_edge',frame=f['frame'],value=dict(rawNonzeroAlphaBBox=rb,alpha1To8Pixels=mm['alpha1To8Pixels'],visibleMargins=mm['visibleMarginsLTRBPx']),threshold='Only native alpha<=8 is uniformly cleared; visible alpha>8 must remain at least24px inside. Native source unchanged.',files=[src]))
  im=Image.open(ROOT/src);im.load();fixed=clean(im);out=Image.new('RGBA',CANVAS);out.paste(fixed,OFFSET);assert out.crop((45,45,1299,1299)).tobytes()==fixed.tobytes();frames.append(out)
  s=dict(path=src,sha256=sha(src),generationRecord=src+'.generation.json',generationRecordSha256=sha(src+'.generation.json'),nativePixelHash=hashlib.sha256(im.tobytes()).hexdigest(),phase=f['phase'],measurement=mm,alphaCleanupChangedPixelCount=mm['alpha1To8Pixels']);sources.append(s)
  refs.append(dict(frame=f['frame'],phase=f['phase'],deliveryFrame=ps['output']+f'/frames/frame-{f["frame"]-1:02d}.png',deliveryFrameAbsolutePath=str(ROOT/ps['output']/f'frames/frame-{f["frame"]-1:02d}.png'),outputSource=src,outputSourceAbsolutePath=str(ROOT/src),outputSourceSha256=sha(src),prompt=f['prompt'],promptAbsolutePath=str(ROOT/f['prompt']),promptSha256=sha(f['prompt']),references=rr,submittedParameters=g['submittedParameters'],referenceInputRecord=f['referenceInputRecord'],generationRecord=src+'.generation.json',receipt=g['evidence']['receipt'],referenceComposite=None))
 assert len({s['sha256'] for s in sources})==6 and len({s['nativePixelHash'] for s in sources})==6
 output=ROOT/ps['output'];(output/'frames').mkdir(parents=True);atlas=Image.new('RGBA',(4080,2720));pivot=[ANCHOR[0]/1344,1-ANCHOR[1]/1344]
 for i,(f,s) in enumerate(zip(frames,sources)):
  file=ps['output']+f'/frames/frame-{i:02d}.png';f.save(ROOT/file);x,y=8+i%3*1360,8+i//3*1360;atlas.paste(f,(x,y));entry=dict(frameIndex=i,file=f'frames/frame-{i:02d}.png',sha256=sha(file),phase=spec['phases'][i],durationMs=dur[i],startMs=sum(dur[:i]),atlasRectTopLeft=[x,y,1344,1344],atlasRectBottomLeft=[x,2720-y-1344,1344,1344],source=s,registration=dict(sourceOffset=list(OFFSET),sourceScale=1,perFrameTranslation=[0,0],perFrameTrim=False,alphaCleanupThresholdInclusive=8,anchorTopLeft=ANCHOR,pivotNormalizedBottomLeft=pivot));entries.append(entry)
  meta(file,'uniform_alpha_le8_cleanup_then45px_transparent_padding_only',[s],canvas=list(CANVAS),upscaled=False,sourceOffset=list(OFFSET),sourceScale=1)
 af=ps['output']+'/atlas.png';atlas.save(ROOT/af)
 with Image.open(ROOT/af) as check:
  for f,e in zip(frames,entries):x,y,w,h=e['atlasRectTopLeft'];assert check.crop((x,y,x+w,y+h)).tobytes()==f.tobytes()
 derived=[dict(path=ps['output']+'/'+e['file'],sha256=e['sha256']) for e in entries];meta(af,'3x2_fixed_canvas_atlas_no_trim_no_rotate_no_scale',derived)
 write(ps['output']+'/atlas.json',dict(file='atlas.png',sha256=sha(af),canvas=[4080,2720],coordinateOrigin='top-left',outerPaddingPixels=8,innerGapPixels=16,extrusionPixels=0,rotation=False,trim=False,frames=[dict(frameIndex=e['frameIndex'],rect=e['atlasRectTopLeft'],unityRectBottomLeft=e['atlasRectBottomLeft'],pivotNormalizedBottomLeft=pivot) for e in entries]))
 (output/'previews').mkdir();gifs=[];contact=Image.new('RGB',(3072,1100));small=Image.new('RGB',(768,320))
 for ti,(theme,color,ink) in enumerate([('light','#eee6d4','#123c36'),('dark','#123c36','#eee6d4')]):
  contact.paste(color,(0,ti*550,3072,(ti+1)*550));small.paste(color,(0,ti*160,768,(ti+1)*160))
  for size in [512,128]:
   images=[shown(f,color,size) for f in frames];file=ps['output']+f'/previews/{action}-{theme}-{size}.gif';images[0].save(ROOT/file,save_all=True,append_images=images[1:],duration=dur,loop=0,disposal=2,optimize=False)
   with Image.open(ROOT/file) as check:
    assert check.n_frames==6;actual=[]
    for i in range(6):check.seek(i);actual.append(check.info['duration'])
   assert actual==dur;gifs.append(dict(file=file,sha256=sha(file),frameCount=6,durationsMs=actual,totalDurationMs=total,previewRepeats=True,clipLoop=False));meta(file,'actual_speed_composite_downsample_preview_only',derived)
   for i,img in enumerate(images):
    target,xy,fs=(contact,(i*512,ti*550),16) if size==512 else (small,(i*128,ti*160),10);target.paste(img,xy);ImageDraw.Draw(target).text((xy[0]+4,xy[1]+size+4),f'{i+1} {spec["phases"][i]} {dur[i]}ms',font=font(fs),fill=ink)
 for name,im in [('contact-light-dark.png',contact),('contact-128-light-dark.png',small)]:file=ps['output']+'/previews/'+name;im.save(ROOT/file);meta(file,'fixedcell_light_dark_contact_preview_only',derived)
 write(ps['refs'],dict(entityId=EID,actionId=action,recordedAt=stamp(),route='builtin_image_gen',actualModel=None,actualQuality=None,referenceCompositesUsed=False,frames=refs))
 lines=[f'# 诸葛亮{spec["name"]}候选：逐图实际参考图','','每帧均实际使用tools.view_image打开已验收诸葛亮原生母图后，将同一绝对路径传入内置image_gen.imagegen。原图、回执、generation同exec保存。无拼图，未使用其他角色或动作候选作输入。模型和质量由宿主管理，未披露，记录null。']
 for f in refs:
  lines += ['',f'## 成图{f["frame"]} · {f["phase"]}','',f'- 原图：`{f["outputSourceAbsolutePath"]}`',f'- 交付帧：`{f["deliveryFrameAbsolutePath"]}`',f'- 提示词：`{f["promptAbsolutePath"]}`',f'- SHA-256：`{f["outputSourceSha256"]}`',f'- 参考图：`{f["references"][0]["absolutePath"]}`',f'- 用途：{f["references"][0]["role"]}','- 拼图：未使用。']
 (ROOT/ps['refmd']).write_text('\n'.join(lines)+'\n',encoding='utf-8')
 write(ps['reg'],dict(entityId=EID,actionId=action,sourceAnchorTopLeft=[586,1216],anchorTopLeft=ANCHOR,sourceOffset=list(OFFSET),sourceScale=1,perFrameTranslation=[0,0],anchorBasis=plan['anchorBasis'],measurement=ps['measure'],manualObservation=ps['obs'],artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started'))
 warnings.append(dict(id='atlas_filtering_unverified',value='4080x2720 untrimmed3x2 atlas,8px outer padding,16px gaps,no extrusion.',threshold='Unity import/maxTextureSize/filtering/compression/runtime validation remains not_started.',files=[af]))
 blockers=[w for w in warnings if w.get('severity')=='release_blocker'];manifest=dict(entityId=EID,entityName='诸葛亮',actionId=action,contractActionId=f'anim-{EID}-portrait-{action}',view='front3q',motionSource='direct_ai_drawn_2d_keyframes',sourceNativeCanvas=list(NATIVE),exportCanvasSize=list(CANVAS),frameCount=6,durationsMs=dur,totalDurationMs=total,loop=False,events=[spec['event']],anchorTopLeft=ANCHOR,pivotNormalizedBottomLeft=pivot,frames=entries,atlas='atlas.png',sliceMap='atlas.json',approvedMaster=dict(file=FORMAL,sha256=sha(FORMAL)),actualNativeMaster=dict(file=MASTER,sha256=sha(MASTER)),generationPlan=ps['plan'],referenceList=ps['refs'],referenceListMarkdown=ps['refmd'],actualModel=None,actualQuality=None,status=STATUS,artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started',warnings=warnings,releaseReady=False,releaseBlockerCount=len(blockers),qaRecord=ps['qa'])
 write(ps['output']+'/animation.json',manifest);write(ps['output']+'/timing.json',dict(durationsMs=dur,frameStartsMs=[sum(dur[:i]) for i in range(6)],totalDurationMs=total,loop=False));write(ps['output']+'/events.json',dict(events=[spec['event']],eventAtFrameIndex=spec['eventFrame'],unityValidation='not_started'))
 page=output/'previews/index.html';links=[]
 for f in refs:
  r=f['references'][0];url=quote(os.path.relpath(ROOT/r['path'],page.parent).replace('\\','/'),safe='/');links.append(f'<li>成图{f["frame"]} {f["phase"]}<br><a href="{url}">{html.escape(r["absolutePath"])}</a><br>{html.escape(r["role"])}</li>')
 doc=f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>诸葛亮{spec['name']}候选</title><style>body{{margin:24px;font:17px system-ui;background:#eee6d4;color:#123c36;line-height:1.6}}img{{max-width:100%}}.row{{display:flex;gap:16px;flex-wrap:wrap}}.row img,#single{{width:min(512px,90vw)}}#single{{background:#123c36}}li{{overflow-wrap:anywhere}}button{{font:inherit;padding:8px;margin:8px}}.warning{{color:#8e3025}}</style><h1>诸葛亮 · {spec['name']}候选</h1><p>六张独立原生姿势，单次{total}ms；{'/'.join(map(str,dur))}ms。事件{spec['event']['name']}在{spec['event']['atMs']}ms触发。待用户整段审核；Unity未验证。</p><p class="warning">候选诊断包，终版未通过。发布阻塞{len(blockers)}项；具体脚步、体量、武器与衣纹连贯性问题见QA记录。</p><div class="row"><img src="{action}-light-512.gif" alt="浅底512原速"><img src="{action}-dark-512.gif" alt="深底512原速"></div><img src="{action}-light-128.gif" width="128" alt="浅底128"><img src="{action}-dark-128.gif" width="128" alt="深底128"><p><button id="play">单次播放{total}ms</button><button id="stop">回第一帧</button><span id="readout"></span></p><img id="single" src="../frames/frame-00.png" alt="单轮PNG播放器"><p>原生1254RGBA统一清理alpha≤8，加45px透明边至1344。固定逻辑根[631,1261]；无逐帧平移、缩放、旋转或脚点吸附。</p><img src="contact-light-dark.png" alt="明暗联系表"><img src="contact-128-light-dark.png" alt="128联系表"><h2>参考图</h2><ul>{''.join(links)}</ul><script>const durations={json.dumps(dur)},paths=Array.from({{length:6}},(_,i)=>'../frames/frame-0'+i+'.png');paths.forEach(p=>{{const im=new Image();im.src=p}});let token=0;document.querySelector('#play').onclick=()=>{{const id=++token,start=performance.now();function tick(now){{if(id!==token)return;const t=now-start;let sum=0,index=5;for(let i=0;i<6;i++){{sum+=durations[i];if(t<sum){{index=i;break}}}}document.querySelector('#single').src=paths[index];document.querySelector('#readout').textContent='帧'+(index+1)+' · '+Math.min({total},Math.round(t))+'ms'+(t>={spec['event']['atMs']}?' · {spec['event']['name']} @{spec['event']['atMs']}ms':'');if(t<{total})requestAnimationFrame(tick)}}requestAnimationFrame(tick)}};document.querySelector('#stop').onclick=()=>{{token++;document.querySelector('#single').src=paths[0];document.querySelector('#readout').textContent='已暂停'}};</script></html>'''
 page.write_text(doc,encoding='utf-8');targets=re.findall(r'(?:href|src)=[\"\x27]([^\"\x27]+)[\"\x27]',doc);assert all((page.parent/unquote(html.unescape(t))).is_file() for t in targets)
 report=dict(entityId=EID,actionId=action,recordedAt=stamp(),animation=ps['output']+'/animation.json',animationSha256=sha(ps['output']+'/animation.json'),sourceCount=6,frameCount=6,durationsMs=dur,totalDurationMs=total,events=[spec['event']],status=STATUS,artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started',releaseReady=False,releaseBlockerCount=len(blockers),warnings=warnings,measurements=ps['measure'],manualObservation=ps['obs'],registration=ps['reg'],referenceList=ps['refs'],referenceListMarkdown=ps['refmd'],contactSheet=ps['output']+'/previews/contact-light-dark.png',playbackPreview=gifs[0]['file'],previews=[g['file'] for g in gifs]+[rel(page)],gifTechnicalChecks=gifs,technicalChecks=dict(sixDistinctNativeGenerations=True,allPromptReferenceAndReceiptHashesVerified=True,uniformAlpha8And45PaddingOnly=True,atlasSlicesPixelExact=True,fourGIFsExactIntegerTiming=True,allHTMLStaticLinksExist=True,nativeInputsUnchanged=protected(action)==m['protectedSourceHashes']),sharedInventoryModified=False,actionContractModified=False,allGameArtComplete=False)
 write(ps['qa'],report);write(ps['review'],dict(scope='Independent ZhugeLiang complete action candidate only; no acceptance/shared-index mutation.',actions=[dict(id=manifest['contractActionId'],name='诸葛亮'+spec['name'],entityId=EID,actionId=action,manifest=report['animation'],file=af,qaRecord=ps['qa'],referenceList=ps['refs'],referenceListMarkdown=ps['refmd'],contactSheet=report['contactSheet'],playbackPreview=report['playbackPreview'],status=STATUS,artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started',releaseReady=False)],newAcceptedActions=0,allGameArtComplete=False))
 print(json.dumps(dict(action=action,animation=report['animation'],qa=ps['qa'],referenceList=ps['refmd'],releaseBlockerCount=len(blockers),status=STATUS)))

def owned(action):
 ps=paths(action);files=['scripts/prepare_zhugeliang_attack_native.py','scripts/build_zhugeliang_attack_packager.py',f'scripts/capture_zhugeliang_{action}_native.py','scripts/package_zhugeliang_attack_candidate.py','scripts/record_zhugeliang_attack_observation.py','scripts/verify_zhugeliang_attack_candidate.py',ps['plan'],ps['refs'],ps['refmd'],ps['review']]
 for folder in [ps['source'],ps['output'],f'prompts/continuation-20261127/zhugeliang-{action}']:
  files += [rel(f) for f in (ROOT/folder).rglob('*') if f.is_file()]
 files += [rel(f) for f in (ROOT/'qa/continuation-20261127').glob(f'zhugeliang-{action}-*') if f.is_file()]
 files += [rel(f) for f in (ROOT/'records/continuation-20261127').glob(f'zhugeliang-{action}-native-frame-*') if f.is_file()]
 files += [rel(f) for f in (ROOT/'records/continuation-20261127').glob('zhugeliang-attack-*') if f.is_file()]
 files=sorted(set(files)-{ps['owned']});assert all((ROOT/f).is_file() for f in files)
 deps=[MASTER,MASTER+'.generation.json',FORMAL,'records/continuation-20261127/zhugeliang-registration-plan.json','animations/action-contract.json','delivery/fonts/NotoSansSC-Variable.ttf']
 write(ps['owned'],dict(entityId=EID,actionId=action,recordedAt=stamp(),scope='Only NEW ZhugeLiang attack independent files. Actor registration, prior idle/hurt, enter and all other actions read only. No shared inventory or Git mutation.',status=STATUS,fileCount=len(files),files=[dict(path=f,absolutePath=str(ROOT/f),sha256=sha(f),bytes=(ROOT/f).stat().st_size) for f in files],dependencies=[dict(path=f,sha256=sha(f)) for f in deps],selfExcludedBecause='Manifest SHA reported separately.',userReviewConfirmed=False,unityValidation='not_started'))
 print(json.dumps(dict(action=action,ownedFiles=ps['owned'],fileCount=len(files),sha256=sha(ps['owned']))))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('action',choices=list(SPECS));p.add_argument('mode',choices=['inspect','package','owned']);a=p.parse_args();globals()[a.mode](a.action)
