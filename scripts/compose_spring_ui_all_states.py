"""Compose248 reproducible festive UI layers; preserve source pixels and human approvals."""
import argparse,hashlib,json,math,os
from datetime import datetime,timezone
from pathlib import Path
from html import escape
from PIL import Image,ImageChops,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT='delivery/ui/candidates/continuation-20261127/spring-all-states-v1'
PRE='previews/continuation-20261127/spring-ui-all-states-v1'
REC='records/continuation-20261127/spring-ui-all-states-v1'
QA='qa/continuation-20261127/spring-ui-all-states'
ORNAMENT='delivery/ui/candidates/continuation-20261127/spring-ornaments/lantern-knot-v1-display-110x126.png'
MASK='delivery/ui/controls/mask_dim.png'

def read(n):return json.loads((ROOT/n).read_text(encoding='utf-8-sig'))
def sha(n):return hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
def pixelsha(im):return hashlib.sha256(im.convert('RGBA').tobytes()).hexdigest()
def stamp():return datetime.now(timezone.utc).isoformat()
def write(n,d):
 p=ROOT/n;p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def absname(n):return str((ROOT/n).resolve())
def ornament_chain():
 entries=[];seen=set()
 def visit(name):
  if name in seen:return
  seen.add(name);entry=dict(file=name,sha256=sha(name))
  if (ROOT/(name+'.processing.json')).exists():
   process=read(name+'.processing.json');entry.update(processingRecord=name+'.processing.json',processingRecordSha256=sha(name+'.processing.json'),operation=process['operation'])
   for parent in process.get('derivedFrom',[]):
    assert sha(parent['path'])==parent['sha256'];visit(parent['path'])
  elif (ROOT/(name+'.generation.json')).exists():
   entry.update(generationRecord=name+'.generation.json',generationRecordSha256=sha(name+'.generation.json'))
  entries.append(entry)
 visit(ORNAMENT);return dict(schema='lingfu-duiyi.shared-ornament-input-chain.v1',entries=entries,scope='Exact existing native generation and declared alpha/crop/downsample processing. No new image generation.')
def href(n):return Path(os.path.relpath(ROOT/n,ROOT/PRE)).as_posix()
def alpha_count(alpha,slot,rect):
 x,y,w,h=slot;xx,yy,ww,hh=rect;l=max(x,xx);t=max(y,yy);r=min(x+w,xx+ww);b=min(y+h,yy+hh)
 if l>=r or t>=b:return 0
 return sum(alpha.crop((math.floor(l-x),math.floor(t-y),math.ceil(r-x),math.ceil(b-y))).histogram()[1:])
def compose(base,ornament,slot,dim):
 o=ornament.copy()
 if dim:
  a=o.getchannel('A');o.putalpha(255)
  mask=Image.open(ROOT/MASK).convert('RGBA').resize(o.size,Image.Resampling.NEAREST)
  o=Image.alpha_composite(o,mask);o.putalpha(a)
 result=base.convert('RGBA');result.alpha_composite(o,slot[:2]);return result
def current_theme_acceptance(identifier,state,manifest):
 registry='records/ui-spring-theme-acceptance.json';entry=read(registry).get('states',{}).get(identifier)
 if not entry:return None
 assert entry['status']=='accepted_festive_composition_art'
 assert sha(entry['file'])==entry['sha256'] and sha(entry['evidence'])==entry['evidenceSha256']
 proof=read(entry['evidence']);assert proof['source']=='user_message_in_current_chat' and proof['explicitUserConfirmation'] is True
 assert any(s['id']==identifier and s['file']==entry['file'] and s['sha256']==entry['sha256'] for s in proof['screens'])
 if entry.get('layerManifest'):
  assert entry['layerManifest']==state['layerManifest'] and entry['layerManifestSha256']==state['layerManifestSha256']
  assert entry['compositeRGBAPixelSha256']==state['compositeRGBAPixelSha256']==manifest['compositeRGBAPixelSha256']
 else:
  inherited=manifest['inheritedHumanApproval'];assert inherited and inherited['file']==entry['file'] and inherited['sha256']==entry['sha256']
 return dict(index=registry,indexSha256=sha(registry),entry=entry)

def export_one(identifier,destination):
 data=read(f'{REC}/index-v1.json');s=next(e for e in data['states'] if e['id']==identifier)
 m=read(s['layerManifest']);assert sha(s['layerManifest'])==s['layerManifestSha256'];assert sha(m['base']['file'])==m['base']['sha256']
 assert sha(ORNAMENT)==m['ornament']['sha256']
 result=compose(Image.open(ROOT/m['base']['file']),Image.open(ROOT/ORNAMENT).convert('RGBA'),m['slotXYWH'],m['maskAppliedToOrnamentRGB'])
 assert pixelsha(result)==m['compositeRGBAPixelSha256']
 target=Path(destination).resolve();assert target.is_relative_to(ROOT) and not target.exists(),'Use a new file inside this project'
 target.parent.mkdir(parents=True,exist_ok=True);result.save(target)
 acceptance=current_theme_acceptance(identifier,s,m)
 write(str(target.relative_to(ROOT)).replace('\\','/')+'.processing.json',dict(operation='full1920_export_from_verified_festive_layer_manifest',
  file=str(target.relative_to(ROOT)).replace('\\','/'),sha256=hashlib.sha256(target.read_bytes()).hexdigest(),canvas=[1920,1080],
  layerManifest=s['layerManifest'],layerManifestSha256=sha(s['layerManifest']),newImageGeneration=False,
  derivedFrom=[dict(path=m['base']['file'],sha256=m['base']['sha256']),dict(path=ORNAMENT,sha256=m['ornament']['sha256'])]+([dict(path=MASK,sha256=sha(MASK))] if m['maskAppliedToOrnamentRGB'] else []),
  themeArtAcceptance=acceptance['entry']['status'] if acceptance else m['themeArtAcceptance'],
  themeAcceptanceEvidence=acceptance,baseArtAcceptance=m['baseArtAcceptance'],unityValidation='not_started'))
 print(json.dumps(dict(exported=str(target),state=identifier,pixelHashVerified=True),ensure_ascii=False))

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--resume',action='store_true');parser.add_argument('--export-state');parser.add_argument('--output');args=parser.parse_args()
 if args.export_state:
  assert args.output;export_one(args.export_state,args.output);return
 index_name=f'{REC}/index-v1.json';assert not (ROOT/index_name).exists(),'Preserve completed snapshots'
 assert args.resume or not (ROOT/OUT).exists(),'Use --resume for a saved partial run'
 snapshots=f'{REC}/source-snapshots'
 if not (ROOT/f'{snapshots}/ui-inventory.json').exists():
  inventory_now=read('records/art-inventory.json')
  write(f'{snapshots}/ui-inventory.json',dict(schema='lingfu-duiyi.frozen-ui-inventory-subset.v1',capturedAt=stamp(),
   originalGlobalFile='records/art-inventory.json',originalGlobalSha256AtCapture=sha('records/art-inventory.json'),
   extraction='Exact parsed UI rows and original summary; serialized subset, not claimed byte-identical to the complete global inventory.',
   summary=inventory_now['summary'],items=[r for r in inventory_now['items'] if r['category']=='ui-screen']))
  for original,name in [('delivery/ui/screen-manifest.json','screen-manifest.json'),('records/ui-spring-theme-acceptance.json','theme-acceptance-index.json')]:
   destination=ROOT/f'{snapshots}/{name}';destination.parent.mkdir(parents=True,exist_ok=True);destination.write_bytes((ROOT/original).read_bytes())
 inventory=read(f'{snapshots}/ui-inventory.json');screens=read(f'{snapshots}/screen-manifest.json');exceptions=read('records/continuation-20261127/spring-ui-exception-placement-plan-v1.json')
 theme=read(f'{snapshots}/theme-acceptance-index.json');refs=read('records/continuation-20261127/spring-ui-ornament/reference-list-v1.json')
 rows={r['id']:r for r in inventory['items'] if r['category']=='ui-screen'}
 variants={v['id']:(r,v) for r in rows.values() for v in r['variants']}
 plans={s['id']:s for s in exceptions['states']};assert len(screens['screens'])==len(variants)==248 and len(rows)==53
 frozen={'screenManifest':dict(file=f'{snapshots}/screen-manifest.json',sha256=sha(f'{snapshots}/screen-manifest.json')),
  'inventoryUISubset':dict(file=f'{snapshots}/ui-inventory.json',sha256=sha(f'{snapshots}/ui-inventory.json')),
  'themeAcceptanceIndex':dict(file=f'{snapshots}/theme-acceptance-index.json',sha256=sha(f'{snapshots}/theme-acceptance-index.json')),
  'exceptionPlan':dict(file='records/continuation-20261127/spring-ui-exception-placement-plan-v1.json',sha256=sha('records/continuation-20261127/spring-ui-exception-placement-plan-v1.json'))}
 if (ROOT/f'{REC}/input-snapshot-v1.json').exists():assert read(f'{REC}/input-snapshot-v1.json')==frozen,'Partial run inputs changed; preserve it and use a new version'
 else:write(f'{REC}/input-snapshot-v1.json',frozen)
 ornament=Image.open(ROOT/ORNAMENT).convert('RGBA');alpha=ornament.getchannel('A');assert ornament.size==(110,126)
 assert sha(ORNAMENT)==exceptions['ornamentSha256']
 for r in refs['actualReferences']:assert sha(r['path'])==r['sha256']
 generation_refs=[dict(file=r['path'],absolutePath=absname(r['path']),sha256=r['sha256'],purpose=r['purpose'],originalAbsolutePath=r.get('originalAbsolutePath')) for r in refs['actualReferences']]
 chain_name=f'{REC}/ornament-input-chain-v1.json';write(chain_name,ornament_chain())
 input_hashes={ORNAMENT:sha(ORNAMENT),ORNAMENT+'.processing.json':sha(ORNAMENT+'.processing.json'),MASK:sha(MASK)}
 states=[];ref_entries=[];system_groups={};now=stamp()
 for position,screen in enumerate(screens['screens'],1):
  identifier=screen['id'];row,v=variants[identifier];layout=read(screen['layout']);base_name=screen['file'];base_digest=sha(base_name)
  assert screen['sha256']==base_digest==v['sha256'],identifier
  assert v.get('actualOutputPath',v['outputPath'])==base_name
  input_hashes[base_name]=base_digest;input_hashes[screen['layout']]=sha(screen['layout'])
  p=plans.get(identifier);slot=p['slotXYWH'] if p else [330,24,110,126];dim=bool(p and p['existingMaskLayerIndex'] is not None)
  if p:assert p['geometryStatus']=='ready_for_candidate_composition' and p['baseSha256']==base_digest and p['layoutSha256']==sha(screen['layout'])
  overlaps=[]
  for group in ['textLayers','actions','layers']:
   for i,item in enumerate(layout[group]):
    if group=='layers' and (item.get('file')==MASK or item.get('kind')=='control' and item.get('id') in {'ctrl-001','ctrl-002','ctrl-003','ctrl-004'}):continue
    rect=item.get('actualPlacedRect',item.get('rect'))
    count=alpha_count(alpha,slot,rect) if rect else 0
    if count:overlaps.append(dict(group=group,index=i,rect=rect,alphaPixels=count))
  assert not overlaps,(identifier,overlaps)
  with Image.open(ROOT/base_name) as raw:
   assert raw.size==(1920,1080) and raw.convert('RGBA').getchannel('A').getextrema()==(255,255)
   base=raw.convert('RGBA');result=compose(base,ornament,slot,dim)
  changed=ImageChops.difference(base.convert('RGB'),result.convert('RGB')).getbbox();assert changed
  expected_alpha=alpha.getbbox();bounds=[slot[0]+expected_alpha[0],slot[1]+expected_alpha[1],slot[0]+expected_alpha[2],slot[1]+expected_alpha[3]]
  assert changed[0]>=bounds[0] and changed[1]>=bounds[1] and changed[2]<=bounds[2] and changed[3]<=bounds[3]
  composite_digest=pixelsha(result);inherit=None
  if identifier in theme['states']:
   approved=theme['states'][identifier];assert sha(approved['file'])==approved['sha256'] and sha(approved['evidence'])==approved['evidenceSha256']
   with Image.open(ROOT/approved['file']) as accepted:
    if result.tobytes()==accepted.convert('RGBA').tobytes():inherit=dict(**approved,pixelIdenticalToReviewed1920Composite=True,comparison='all1920x1080RGBAbytes_equal',compositeRGBAPixelSha256=composite_digest)
  slug=identifier.replace('::','--');manifest_name=f'{OUT}/{slug}.layers.json';preview=f'{PRE}/states/{slug}.png'
  small=result.convert('RGB').resize((960,540),Image.Resampling.LANCZOS);target=ROOT/preview;target.parent.mkdir(parents=True,exist_ok=True);small.save(target)
  status='accepted_festive_composition_art' if inherit else 'candidate_pending_user_review'
  deps=dict(nativeArtDependencies=v.get('nativeArtDependencies',screen.get('nativeArtDependencies',[])),
   uncompletedNativeArtDependencies=v.get('uncompletedNativeArtDependencies',screen.get('uncompletedNativeArtDependencies',[])),
   unadoptedNativeArtDependencies=v.get('unadoptedNativeArtDependencies',screen.get('unadoptedNativeArtDependencies',[])))
  manifest=dict(schema='lingfu-duiyi.spring-ui-layer-composition.v1',recordedAt=now,id=identifier,name=row['name'],state=v['state'],
   canvas=[1920,1080],coordinateOrigin='top-left',sourceStateSnapshots=frozen,base=dict(file=base_name,absolutePath=absname(base_name),sha256=base_digest,layout=screen['layout'],layoutSha256=sha(screen['layout']),artAcceptance=v['artAcceptance'],layoutAcceptance=v.get('layoutAcceptance')),
   baseArtAcceptance=v['artAcceptance'],themeArtAcceptance=status,themePending=not bool(inherit),inheritedHumanApproval=inherit,
   dependencies=deps,ornament=dict(file=ORNAMENT,absolutePath=absname(ORNAMENT),sha256=sha(ORNAMENT),processingRecord=ORNAMENT+'.processing.json',processingRecordSha256=sha(ORNAMENT+'.processing.json'),nativeOriginal='art/ui/spring-ornaments/lantern-knot-v1.png',nativeOriginalCanvas=[1131,1391],actualAIReferences=generation_refs,provenanceChain=chain_name,provenanceChainSha256=sha(chain_name)),
   slotXYWH=slot,ornamentNoAdditionalScale=True,maskAppliedToOrnamentRGB=dim,
   actualRenderOrder=['existing_baked_base_including_existing_mask','ornament_rgb_mixed_with_same_mask_alpha_unchanged'] if dim else ['existing_baked_base','unchanged_display_ornament'],
   preferredEditableLayerOrder=['base_before_mask','unchanged_ornament','existing_dim_mask','existing_modal_foreground'] if dim else ['existing_base','ornament'],
   mask=dict(file=MASK,sha256=sha(MASK),rgba=[10,35,30,150],rgbFormula='Onew=(105*O+150*[10,35,30])/255',alphaOperation='preserve_original_ornament_alpha',implementation='PIL alpha_composite(ornament_with_temporary_opaque_alpha, NEAREST-expanded_actual_mask); restore_original_alpha',maximumDifferenceFromFullBeforeMaskRecompositionRGBLSB=1,exactEquivalenceClaimed=False) if dim else None,
   geometryCheck=dict(actualNonzeroAlphaBoundsXYXY=bounds,changedPixelBoundsXYXY=list(changed),textActionAndNonContainerArtAlphaOverlaps=overlaps,postMaskForegroundOverlaps=[] if dim else None),
   compositeRGBAPixelSha256=composite_digest,preview=dict(file=preview,sha256=sha(preview),canvas=[960,540],scale=.5,resampling='LANCZOS'),
   newImageGeneration=False,newHumanApprovalGranted=False,unityValidation='not_started',allGameArtComplete=False)
  write(manifest_name,manifest)
  write(preview+'.processing.json',dict(schemaVersion=1,file=preview,sha256=sha(preview),canvas=[960,540],operation='half_scale_LANCZOS_preview_of_verified1920_festive_layer_composition',
   derivedFrom=[dict(path=base_name,sha256=base_digest),dict(path=ORNAMENT,sha256=sha(ORNAMENT))]+([dict(path=MASK,sha256=sha(MASK))] if dim else []),
   layerManifest=manifest_name,layerManifestSha256=sha(manifest_name),compositeRGBAPixelSha256=composite_digest,themeArtAcceptance=status,newImageGeneration=False,userReviewConfirmed=bool(inherit),unityValidation='not_started'))
  entry=dict(id=identifier,name=row['name'],system=row['system'],state=v['state'],baseArtAcceptance=v['artAcceptance'],themeArtAcceptance=status,
   inheritedHumanApproval=inherit,**deps,layerManifest=manifest_name,layerManifestSha256=sha(manifest_name),preview=preview,previewSha256=sha(preview),slotXYWH=slot,maskRGBMix=dim,compositeRGBAPixelSha256=composite_digest)
  states.append(entry);system_groups.setdefault(row['id'],dict(id=row['id'],name=row['name'],states=[]))['states'].append(entry)
  ref_entries.append(dict(id=identifier,preview=preview,layerManifest=manifest_name,assemblyInputs=[dict(file=base_name,absolutePath=absname(base_name),sha256=base_digest,purpose='Existing exact UI base; original art acceptance and dependencies stay separate.'),dict(file=ORNAMENT,absolutePath=absname(ORNAMENT),sha256=sha(ORNAMENT),purpose='Real generated lantern-knot display layer; no new image generation for this state.')]+([dict(file=MASK,absolutePath=absname(MASK),sha256=sha(MASK),purpose='Existing exact technical dim color and opacity, applied to ornament RGB only with original alpha restored.')] if dim else []),ornamentActualAIImageInputs=generation_refs,referenceCollageUsed=False,newImageGeneration=False))
  if position%25==0:print(json.dumps(dict(savedStates=position,total=248),ensure_ascii=False),flush=True)
 assert len(states)==248
 inherited=sum(s['themeArtAcceptance']=='accepted_festive_composition_art' for s in states)
 assert inherited==8,'All eight exact approved samples must remain pixel-identical'
 # Contact pages contain every preview once, at480x270, with explicit state labels.
 font=ImageFont.truetype(str(ROOT/'delivery/fonts/NotoSansSC-Variable.ttf'),21);contacts=[]
 for page_number,start in enumerate(range(0,len(states),18),1):
  subset=states[start:start+18];columns=3;rows_count=math.ceil(len(subset)/columns);sheet=Image.new('RGB',(1440,rows_count*306),'#eee6d4');draw=ImageDraw.Draw(sheet)
  for i,s in enumerate(subset):
   x=(i%columns)*480;y=(i//columns)*306;draw.text((x+8,y+3),s['id'],font=font,fill='#163e35')
   with Image.open(ROOT/s['preview']) as im:sheet.paste(im.resize((480,270),Image.Resampling.LANCZOS),(x,y+34))
  contact=f'{PRE}/contacts/page-{page_number:02d}.jpg';q=ROOT/contact;q.parent.mkdir(parents=True,exist_ok=True);sheet.save(q,quality=94)
  write(contact+'.processing.json',dict(file=contact,sha256=sha(contact),operation='labeled_480x270_contact_preview_assembly',canvas=list(sheet.size),newImageGeneration=False,derivedFrom=[dict(path=s['preview'],sha256=s['previewSha256']) for s in subset],font='delivery/fonts/NotoSansSC-Variable.ttf',fontSha256=sha('delivery/fonts/NotoSansSC-Variable.ttf')))
  contacts.append(dict(file=contact,sha256=sha(contact),stateIds=[s['id'] for s in subset],perStateDisplay=[480,270]))
 for n,d in input_hashes.items():assert sha(n)==d,'Source changed during composition: '+n
 data=dict(schema='lingfu-duiyi.spring-ui-all-states-index.v1',recordedAt=now,sourceSnapshots=frozen,states=states,systems=list(system_groups.values()),contacts=contacts,
  counts=dict(systems=53,states=248,baseAccepted=sum(s['baseArtAcceptance']=='accepted' for s in states),baseUnaccepted=sum(s['baseArtAcceptance']!='accepted' for s in states),themeInheritedAccepted=inherited,themePending=248-inherited,layeredManifests=248,stored960Previews=248,storedFull1920PNGs=0,maskStates=sum(s['maskRGBMix'] for s in states),leftPaperBorderStates=sum(s['slotXYWH'][0]==20 for s in states)),
  newImageGenerationCalls=0,newHumanApprovals=0,unityValidation='not_started',allGameArtComplete=False)
 write(index_name,data);write(f'{REC}/references-v1.json',dict(recordedAt=now,scope='Each actual state assembly, separately listing the lantern original generation inputs. No source base generation reference claim is invented.',states=ref_entries,newImageGeneration=False,referenceCollagesUsed=False))
 lines=['# 全248春节UI组合的逐状态实际输入','','每状态为现有真实底图与已生成挂饰的确定性组合，不是248次AI生图。既有底图验收、春节主题验收、控件验收和引擎验证分别记录。没有使用参考拼图。','']
 for e in ref_entries:
  lines.extend(['## '+e['id'],'','组合清单：`'+e['layerManifest']+'`；960预览：`'+e['preview']+'`。','','本状态实际组合输入：'])
  for r in e['assemblyInputs']:lines.append('- `'+r['absolutePath']+'` — '+r['purpose'])
  lines.extend(['','挂饰原画实际AI图像输入（本状态未新调用AI）：'])
  for r in generation_refs:lines.append('- `'+r['absolutePath']+'` — '+r['purpose'])
  lines.append('')
 (ROOT/f'{REC}/references-v1.md').write_text('\n'.join(lines),encoding='utf-8')
 payload=json.dumps(dict(systems=list(system_groups.values()),counts=data['counts']),ensure_ascii=False).replace('<','\\u003c')
 html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>春节UI·全状态候选</title><style>body{max-width:1320px;margin:auto;padding:24px;background:#eee6d4;color:#163e35;font:16px/1.7 system-ui}select,button{font:inherit;padding:9px;margin:5px;border:1px solid #b6a478;background:#fffdf7;color:#163e35;border-radius:7px}img{display:block;max-width:100%;height:auto;background:#173e35;margin:18px auto}a{color:#17634e}#status{padding:14px;background:#fffdf7;border:1px solid #c4ae7a;border-radius:9px}.warn{color:#964b26}</style><h1>道家Q版春节UI · 53系统248状态</h1><p>8个已审核样例仅在1920×1080 RGBA像素完全相同时继承原通过证据；其余240个春节组合候选待审。底图已通过181、未通过67，各状态的未完成/未采用依赖继续保留。81控件状态的春节整族验收尚未通过。本页960预览来自实际1920内存组合；不代表248次原画生成、全游戏完成或Unity验证。</p><p><label>系统<select id="system"></select></label><label>状态<select id="state"></select></label><button id="previous">上一状态</button><button id="next">下一状态</button></p><div id="status"></div><img id="image" width="960" height="540" alt="当前状态实际960预览"><p><a id="manifest" target="_blank">1920图层与源链清单</a> · <a href="'''+href(f'{REC}/references-v1.md')+'''">逐状态参考图路径与用途</a></p><script type="application/json" id="data">'''+payload+'''</script><script>const d=JSON.parse(document.querySelector('#data').textContent),sys=document.querySelector('#system'),st=document.querySelector('#state');for(const s of d.systems){const o=document.createElement('option');o.value=s.id;o.textContent=s.id+' · '+s.name;sys.append(o)}function system(){st.replaceChildren();const s=d.systems.find(x=>x.id===sys.value);for(const a of s.states){const o=document.createElement('option');o.value=a.id;o.textContent=a.state;st.append(o)}show()}function show(){const s=d.systems.find(x=>x.id===sys.value).states.find(x=>x.id===st.value);document.querySelector('#image').src='../../..'+'/'+s.preview;document.querySelector('#manifest').href='../../..'+'/'+s.layerManifest;const status=document.querySelector('#status');status.replaceChildren();for(const text of [s.id+' · 底图 '+(s.baseArtAcceptance==='accepted'?'已验收':'待验收：'+s.baseArtAcceptance)+' · 春节主题 '+(s.themeArtAcceptance==='accepted_festive_composition_art'?'与已通过样例像素一致':'待审核'), '未完成原生依赖：'+(s.uncompletedNativeArtDependencies.join('、')||'无已登记项')+'；未采用依赖：'+(s.unadoptedNativeArtDependencies.join('、')||'无已登记项'),s.maskRGBMix?'挂饰受既有遮罩压暗；平面合成与完整重分层最多有1档RGB舍入差。':'挂饰按已核验空槽合成，未改底图。']){const p=document.createElement('p');p.textContent=text;status.append(p)}}sys.onchange=system;st.onchange=show;document.querySelector('#previous').onclick=()=>{st.selectedIndex=(st.selectedIndex-1+st.options.length)%st.options.length;show()};document.querySelector('#next').onclick=()=>{st.selectedIndex=(st.selectedIndex+1)%st.options.length;show()};system()</script></html>'''
 (ROOT/f'{PRE}/index.html').write_text(html,encoding='utf-8')
 write(f'{QA}/technical-v1.json',dict(recordedAt=stamp(),counts=data['counts'],index=index_name,indexSha256=sha(index_name),sourceSnapshots=frozen,
  protectedSourceFileCount=len(input_hashes),allProtectedSourcePixelsAndLayoutsUnchanged=True,alphaProtectionErrors=0,errors=[],
  inheritedApprovalsCheckedByExactRGBABytes=8,contacts=contacts,visualInspection='pending_actual_contact_and_typical1920_view',
  newImageGenerationCalls=0,newHumanApprovals=0,noGUI=True,noGitOperations=True,allGameArtComplete=False))
 print(json.dumps(dict(index=index_name,page=f'{PRE}/index.html',counts=data['counts'],contacts=len(contacts)),ensure_ascii=False))

if __name__=='__main__':main()
