"""Package only the independently reviewed-in-chat nine-tip static candidate, never adopt it."""
import argparse,hashlib,html,json,os,re,shutil
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import quote,unquote
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'classic-expansion-20261129/zhubajie-master-v2-nine-tines';ATT=BASE/'attempt-01'
STATUS='pending_prop_revision_user_review'
def stamp():return datetime.now(timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.relative_to(ROOT).as_posix()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,o):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def processing(p,operation,derived,**extra):write(Path(str(p)+'.processing.json'),dict(file=rel(p),sha256=sha(p),operation=operation,derivedFrom=derived,newAiCalls=0,status=STATUS,userReviewConfirmed=False,releaseReady=False,**extra))
def clean(im):
 im=im.copy();im.putalpha(im.getchannel('A').point(lambda v:0 if v<=8 else v));return im
def composite(im,color,size):
 out=Image.new('RGBA',im.size,color);out.alpha_composite(im);return out.convert('RGB').resize((size,size),Image.Resampling.LANCZOS)
def package():
 source=ATT/'source.png';g=read(Path(str(source)+'.generation.json'));receipt=read(ATT/'imagegen-receipt.json');refs=read(ATT/'reference-inputs.json');obs=read(ATT/'qa/manual-observation.json')
 assert obs['actuallyInspectedFullBodyAndNativeRakeCrops'] and obs['observedTineCount']==9 and obs['observedOpenGapCount']==8 and obs['outerTeethIncluded'] and obs['innerTeethCount']==7
 assert g['sha256']==sha(source) and g['references']==refs['referenceImages'] and len(g['references'])==2 and receipt['captureSameExec'] is True and receipt['target']==rel(source)
 assert g['actualPrompt']==(ROOT/g['prompt']).read_text(encoding='utf-8') and g['promptSha256']==sha(ROOT/g['prompt'])
 assert all(x['actuallyViewedBeforeCall'] and x['actuallyAttached'] and sha(ROOT/x['path'])==x['sha256'] for x in g['references'])
 assert g['submittedParameters']==dict(transparent_background=True,referenced_image_paths=[x['absolutePath'] for x in g['references']])
 original=ROOT/'classic-expansion-20261129/zhubajie-master-v1/source.png';oldformal=ROOT/'classic-expansion-20261129/zhubajie-master-v1/master.png'
 assert sha(original)=='a5fda772f0960cd2dc0bcda427fea2a5a9320a22c57a85fe2a61af1e4fce5055' and sha(oldformal)=='9fdc47b6186cba168b730f42e3692d4545b48f59f5547df0032e5c22212dfe40'
 protected=[dict(path=rel(p),sha256=sha(p)) for p in [source,Path(str(source)+'.generation.json'),ATT/'imagegen-receipt.json',ATT/'call.json',ATT/'reference-inputs.json',ATT/'prompt.txt',BASE/'candidate-plan.json',original,oldformal]]
 with Image.open(source) as im:
  im.load();assert im.size==(1254,1254) and im.mode=='RGBA' and im.format=='PNG';raw=im.copy();info=list(im.info)
 alpha=raw.getchannel('A');hist=alpha.histogram();fixed=clean(raw);bbox=fixed.getchannel('A').getbbox();assert bbox
 margins=[bbox[0],bbox[1],1254-bbox[2],1254-bbox[3]];assert min(margins)>0
 selected=BASE/'source.png';master=BASE/'master.png';assert not selected.exists() and not master.exists();shutil.copy2(source,selected);assert sha(selected)==sha(source)
 selectedGen=dict(g);selectedGen.update(file=rel(selected),selectedAt=stamp(),actualNativeCaptureFile=rel(source),actualNativeCaptureGenerationRecord=rel(Path(str(source)+'.generation.json')),operation='byte_identical_selected_native_copy_no_additional_generation',selectedFrom=rel(source))
 write(Path(str(selected)+'.generation.json'),selectedGen)
 out=Image.new('RGBA',(1344,1344));out.paste(fixed,(45,45));out.save(master)
 assert out.crop((45,45,1299,1299)).tobytes()==fixed.tobytes()
 for box in [(0,0,1344,45),(0,1299,1344,1344),(0,45,45,1299),(1299,45,1344,1299)]:assert out.crop(box).getchannel('A').getbbox() is None
 derived=[dict(path=rel(source),sha256=sha(source),generationRecord=rel(Path(str(source)+'.generation.json')))]
 processing(master,'uniform_alpha_le8_cleanup_then45px_transparent_padding_only',derived,sourceOffset=[45,45],sourceScale=1,nativeCanvas=[1254,1254],deliveryCanvas=[1344,1344],RGBUnchanged=True,upscaled=False)
 previews=BASE/'previews';previews.mkdir();font=ImageFont.truetype(str(ROOT/'delivery/fonts/NotoSansSC-Variable.ttf'),16)
 imagePaths=[selected,master]
 for size in [512,128]:
  images=[]
  for theme,color in [('light','#eee6d4'),('dark','#123c36')]:
   p=previews/f'{theme}-{size}.png';image=composite(out,color,size);image.save(p);images.append(image);imagePaths.append(p)
   processing(p,'static_composite_and_downsample_preview_only',[dict(path=rel(master),sha256=sha(master))],previewSize=[size,size])
  p=BASE/f'light-dark-{size}.png';contact=Image.new('RGB',(size*2,size+32),'#eee6d4');contact.paste(images[0],(0,0));contact.paste(images[1],(size,0));d=ImageDraw.Draw(contact);d.text((4,size+3),'LIGHT' if size==128 else 'LIGHT · nine-tine candidate',font=font,fill='#123c36');d.text((size+4,size+3),'DARK' if size==128 else 'DARK · pending review',font=font,fill='#123c36');contact.save(p);imagePaths.append(p);processing(p,'technical_light_dark_contact_preview_only',[dict(path=rel(master),sha256=sha(master))],individualCellSize=size)
 imagePaths += sorted((ATT/'qa').glob('*.png'))
 referenceList=dict(entityId='classic-xiyou-zhubajie',candidate='zhubajie-master-v2-nine-tines',route='builtin_image_gen',actualModel=None,actualQuality=None,actualBuiltinImageCalls=1,referenceCompositeUsed=False,generatedImages=[dict(file=rel(source),absolutePath=str(source),sha256=sha(source),generationRecord=rel(Path(str(source)+'.generation.json')),promptAbsolutePath=str(ATT/'prompt.txt'),actualReferences=g['references'],submittedParameters=g['submittedParameters'])],derivedImages=[dict(file=rel(p),absolutePath=str(p),sha256=sha(p),actualGenerationReferencesInherited=g['references'],directGenerationCall=False,derivedFromAbsolutePath=str(source),purpose='Selected byte-identical source,45px-padded master,static scale preview or native1:1 technical count inspection; see processing sidecar.') for p in imagePaths],inputReferenceDerivatives=[read(BASE/'references/rake-head-native-crop.png.processing.json')],status=STATUS,userReviewConfirmed=False)
 write(BASE/'references.json',referenceList)
 lines=['# 猪八戒九齿母图修正版候选：逐图实际参考','','实际仅1次builtin图像编辑，生成前实际打开旧母图和无标注原生耙头crop，并真实传入两个绝对路径。两图都显示旧十齿，仅用于身份/材质/缺陷定位，正确九齿由本次AI重绘；无数字标注作为输入、无拼图、无API/CLI。全部派生预览不新增图像调用。actualModel/quality未披露，均null。']
 for i,p in enumerate([source]+imagePaths,1):
  lines += ['',f'## 成图/派生图{i} · {p.name}','',f'- 图片：`{p}`',f'- SHA-256：`{sha(p)}`',f'- 提示词：`{ATT/"prompt.txt"}`',f'- 来源：{"本次实际builtin原生返回" if p==source else "同一原生图的字节一致选定副本或技术派生，非新生成"}。']
  for x in g['references']:lines += [f'- 实际生成参考图：`{x["absolutePath"]}`',f'- 用途：{x["role"]}']
  lines += ['- 拼图：未使用。']
 lines += ['', '## 无标注参考crop的原图记录','',f'- crop：`{BASE/"references/rake-head-native-crop.png"}`',f'- 原图：`{original}`','- 原生裁区：[80,100,500,390]；原生1:1、无标注、无重绘、无缩放。只用于本次编辑输入。']
 (BASE/'references.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 warnings=[dict(id='prop_revision_user_review_pending',severity='review_required',value='Nine tips/eight gaps manually observed in native light/dark crops by production agent; root/user must separately review this concrete prop revision. Existing accepted v1 has not been replaced.'),dict(id='not_an_animation_or_registered_input_yet',severity='review_required',value='Static candidate only. Frozen global registration/plans/contracts unchanged; do not use it to silently replace sources or auto-pass old ten-tine actions.'),dict(id='native_alpha_color_unverified',severity='review_required',value='Raw faint alpha<=8 residue retained in native. Padded master uniformly clears only alpha<=8 with RGB unchanged; no verified sRGB/ICC declaration.'),dict(id='nonprop_subpixel_paint_variation_review',severity='review_required',value='Visual whole-body pose/identity/costume retained; builtin edit is not claimed pixel-identical outside rake head. User must review fine face/fingers/ears/tail/cloth/scale consistency.'),dict(id='unity_import_unverified',severity='review_required',value='Static1344 master/native1254 sources and512/128 previews only. Unity import/filtering/compression and all actions not validated.')]
 feet=[];mask=fixed.getchannel('A')
 for side,roi in [('viewer-left-boot',(360,1100,570,1245)),('viewer-right-boot',(680,1100,910,1245))]:
  bb=mask.crop(roi).getbbox();bottom=bb[3]+roi[1];band=mask.crop((roi[0],bottom-7,roi[2],bottom)).getbbox();feet.append(dict(side=side,roi=list(roi),soleBottomYExclusive=bottom,bottom7pxSupportXProxy=roi[0]+(band[0]+band[2])/2,observationalOnly=True))
 qa=dict(entityId='classic-xiyou-zhubajie',candidate='zhubajie-master-v2-nine-tines',recordedAt=stamp(),status=STATUS,artAcceptance=STATUS,userReviewConfirmed=False,releaseReady=False,unityValidation='not_started',actualBuiltinImageCalls=1,maximumActualAttempts=2,secondAttemptUsed=False,source=dict(file=rel(source),sha256=sha(source),canvas=[1254,1254],mode='RGBA',alphaExtrema=list(alpha.getextrema()),alpha1To8Pixels=sum(hist[1:9]),fullyTransparentPixels=hist[0],fullyOpaquePixels=hist[255],visibleAlphaAbove8BBox=list(bbox),visibleMarginsLTRBPx=margins,nativeColorMetadataKeys=info),selectedSource=dict(file=rel(selected),sha256=sha(selected),byteIdenticalToActualNative=True),master=dict(file=rel(master),sha256=sha(master),canvas=[1344,1344],uniformAlpha8And45PaddingPixelExact=True,RGBPreserved=True,sourceScale=1,sourceOffset=[45,45],artTransformsApplied=False),manualNativeInspection=obs,observationalBootContours=feet,originalAcceptedV1=dict(source=rel(original),sha256=sha(original),formal=rel(oldformal),formalSha256=sha(oldformal),unchanged=True),protectedOriginalCaptureHashes=protected,references=rel(BASE/'references.json'),referenceMarkdown=rel(BASE/'references.md'),warnings=warnings,releaseBlockerCount=0,newApprovals=0,globalContractInventoryRegistrationPlansModified=False,oldActionSourcesModified=False,noGitOperation=True)
 write(BASE/'qa.json',qa)
 manifest=dict(entityId='classic-xiyou-zhubajie',candidate='zhubajie-master-v2-nine-tines',source='source.png',sourceSha256=sha(selected),sourceGenerationRecord='source.png.generation.json',actualNativeCapture='attempt-01/source.png',actualNativeCaptureGenerationRecord='attempt-01/source.png.generation.json',master='master.png',masterSha256=sha(master),nativeCanvas=[1254,1254],deliveryCanvas=[1344,1344],sourceScale=1,sourceOffset=[45,45],actualBuiltinImageCalls=1,requiredTines=9,observedTines=9,observedOpenGaps=8,outerTeethIncluded=True,innerTeeth=7,qaRecord='qa.json',qaRecordSha256=sha(BASE/'qa.json'),references='references.json',referenceMarkdown='references.md',preview='preview.html',status=STATUS,artAcceptance=STATUS,userReviewConfirmed=False,releaseReady=False,unityValidation='not_started',replacesAcceptedV1=False,newApprovals=0)
 write(BASE/'package-manifest.json',manifest)
 urls=[]
 for x in g['references']:
  url=quote(os.path.relpath(ROOT/x['path'],BASE).replace('\\','/'),safe='/');urls.append(f'<li><a href="{url}">{html.escape(x["absolutePath"])}</a><br>{html.escape(x["role"])}</li>')
 doc=f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>猪八戒九齿母图候选</title><style>body{{margin:24px;background:#eee6d4;color:#123c36;font:17px system-ui;line-height:1.6}}img{{max-width:100%}}.row{{display:flex;gap:16px;flex-wrap:wrap}}.body{{width:512px}}li{{overflow-wrap:anywhere}}</style><h1>猪八戒 · 九齿母图修正版候选</h1><p><strong>pending_prop_revision_user_review</strong>；未替换已验收v1，未更新全局契约/注册/动作输入，0新增验收。既有待机/受击仍因十齿发布阻塞。</p><p>本次1次实际builtin编辑；请求只改金耙头。原生1:1明暗耙头实际静态检查：左右外齿均计入，共9个独立向下尖端、8个间隙、7内齿+2外齿。请复核胖猪身份、露腹、两耳/猪鼻、空左手、画右卷尾、服饰/比例和画左持耙侧。</p><div class="row"><img class="body" src="previews/light-512.png" alt="浅底512候选"><img class="body" src="previews/dark-512.png" alt="深底512候选"></div><div class="row"><img width="128" src="previews/light-128.png" alt="浅底128"><img width="128" src="previews/dark-128.png" alt="深底128"></div><h2>原生1:1耙头定数</h2><div class="row"><img src="attempt-01/qa/rake-head-light-native1to1.png" alt="浅底原生耙头"><img src="attempt-01/qa/rake-head-dark-native1to1.png" alt="深底原生耙头"></div><p>原生1254RGBA；仅alpha≤8清理与45px透明补边为1344母图，无缩放/平移/镜像/程序删齿或重画。工具未披露model/quality。Unity未验，releaseReady=false。</p><h2>实际参考图</h2><ul>{''.join(urls)}</ul><p><a href="references.md">逐图参考清单</a> · <a href="qa.json">静态QA</a> · <a href="package-manifest.json">候选manifest</a></p></html>'''
 (BASE/'preview.html').write_text(doc,encoding='utf-8')
 for p0 in protected:assert sha(ROOT/p0['path'])==p0['sha256']
 print(json.dumps(dict(candidate=rel(BASE),sourceSha256=sha(selected),masterSha256=sha(master),nativeVisibleMargins=margins,status=STATUS,actualCalls=1)))
def finalize():
 assert args.post_previews_viewed
 qa=read(BASE/'qa.json');manifest=read(BASE/'package-manifest.json')
 for p in qa['protectedOriginalCaptureHashes']:assert sha(ROOT/p['path'])==p['sha256']
 src=Image.open(BASE/'source.png');master=Image.open(BASE/'master.png');assert master.crop((45,45,1299,1299)).tobytes()==clean(src).tobytes()
 doc=(BASE/'preview.html').read_text(encoding='utf-8');links=re.findall(r'(?:href|src)=[\"\x27]([^\"\x27]+)[\"\x27]',doc);assert all((BASE/unquote(html.unescape(x))).is_file() for x in links)
 assert manifest['qaRecordSha256']==sha(BASE/'qa.json') and manifest['masterSha256']==sha(BASE/'master.png') and manifest['sourceSha256']==sha(BASE/'source.png')
 write(BASE/'final-verification.json',dict(recordedAt=stamp(),nativeDimensionsModeAlphaVerified=True,actualReferencePromptReceiptHashesVerified=True,byteIdenticalNativeSelection=True,uniformAlpha8And45PaddingPixelExact=True,previewDimensionsVerified=all(Image.open(BASE/f'previews/{t}-{s}.png').size==(s,s) for t in ['light','dark'] for s in [512,128]),allHTMLStaticLinksExist=True,postPackage512And128LightDarkContactsActuallyViewed=True,viewTool='tools.view_image',inspectedFiles=[str(BASE/'light-dark-512.png'),str(BASE/'light-dark-128.png'),str(BASE/'master.png')],masterSHA256=sha(BASE/'master.png'),sourceSHA256=sha(BASE/'source.png'),originalV1AndNativeCaptureHashesUnchanged=True,observedNativeTips=9,observedNativeGaps=8,status=STATUS,userReviewConfirmed=False,releaseReady=False,unityValidation='not_started',newApprovals=0,noGitOperation=True))
 handoff=f'''# 猪八戒九齿母图修正版候选接续

唯一实际builtin编辑首张即静态数到9齿8间隙，含左右外齿+7内齿，第二尝试未使用。原生source SHA `{sha(BASE/'source.png')}`；1344 master SHA `{sha(BASE/'master.png')}`。

候选预览：`{BASE/'preview.html'}`。原生明暗1:1耙头：`{ATT/'qa/rake-head-light-native1to1.png'}` 和 `{ATT/'qa/rake-head-dark-native1to1.png'}`。全身原生浅底：`{ATT/'qa/full-body-light-native1to1.png'}`。

每call前实际fresh tools.view_image打开已通过v1原生全身和无数字标注原生crop[80,100,500,390]，真实双输入；实际参考绝对路径和用途逐图见 `{BASE/'references.md'}` / references.json。crop源图/坐标/SHA另有processing记录。两输入均为旧十齿缺陷参考，正确九齿由AI真正重绘，未用软件删齿/重画/warp。返回同exec先逐字节保存原生PNG/gen/receipt/call后才展示，实际model/quality未披露null。

已实际打开全身原生图及浅底原生全身、浅/深1:1耙头，确认9个独立下尖与8个间隙；视觉保留胖粉猪/露腹/猪鼻大垂耳/黑金玉帽与画右系带/深绿敞袍象牙裤/棕绳赭围裙棕鞋/画右卷尾、解剖右手画左完整直木杆金耙和画右空左手摸肚。视觉身份与姿态保留，不声称耙头外像素完全相同；细节微差留用户复核。

只统一清alpha≤8并四周45px透明补边1254→1344，scale1、RGB保留，无裁切fit/平移/镜像/旋转/全身缩放。512/128明暗预览及联系表、静态QA、最终像素/链接/引用验证齐，已实际打开512/128联系表和master后才标post-view。当前状态 `{STATUS}`，userReviewConfirmed=false、releaseReady=false、Unity not_started、0approval。未替换已通过v1，未改变全局inventory/contract/reg/plans，也未更换旧13张动作源或f6失败/prepare记录。猪idle/hurt已有明确十齿release_blocker，继续排除当前人审；等本候选具体人工复审后再由root决定逐帧返修/新动作输入。

WARN：新候选需要root/用户单独复审；非动作或已注册输入；原生低alpha及ICC/sRGB未声明；细小脸/手/衣/耳/尾/比例需复核；Unity未验。旧v1/源gen/本次实际capture的保护哈希均未变。未操作Git或Push，本批由root按owned精确阶段保存。
'''
 (BASE/'handoff.md').write_text(handoff,encoding='utf-8')
 owned=BASE/'owned-files.json';files=[p for p in BASE.rglob('*') if p.is_file() and p!=owned]+[ROOT/'scripts/capture_zhubajie_nine_tine_master.py',Path(__file__).resolve()]
 write(owned,dict(entityId='classic-xiyou-zhubajie',candidate='zhubajie-master-v2-nine-tines',recordedAt=stamp(),scope='Only this independent static nine-tine candidate and its two dedicated scripts. No old actor/action art or global mutation.',fileCount=len(files),files=[dict(path=rel(p),absolutePath=str(p),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(files)],dependencies=[dict(path=p['path'],sha256=p['sha256']) for p in qa['protectedOriginalCaptureHashes'] if '/zhubajie-master-v1/' in p['path']],selfExcludedBecause='SHA reported separately.',status=STATUS,userReviewConfirmed=False,releaseReady=False,unityValidation='not_started',actualBuiltinImageCalls=1,noGitOperation=True,newApprovals=0))
 print(json.dumps(dict(preview=str(BASE/'preview.html'),references=str(BASE/'references.md'),owned=str(owned),ownedSha256=sha(owned),fileCount=len(files),sourceSha256=sha(BASE/'source.png'),masterSha256=sha(BASE/'master.png'),status=STATUS)))
parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['package','finalize']);parser.add_argument('--post-previews-viewed',action='store_true');args=parser.parse_args();globals()[args.mode]()
