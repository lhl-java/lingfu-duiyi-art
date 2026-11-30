"""Qingzhu attack-only final records and exact owned SHA list. No Git/GUI/network."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json

ROOT=Path(__file__).resolve().parents[1]
ENTITY='collectible-f01-minion-02'
BASE='records/continuation-20261127/'
STATUS='candidate_pending_user_review'
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def write(p,v):
 target=ROOT/p;target.parent.mkdir(parents=True,exist_ok=True)
 target.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

now=datetime.now(timezone.utc).isoformat()
qa_path='qa/continuation-20261127/qingzhu-attack-candidate.json'
review_path=BASE+'review-qingzhu-attack-items.json'
qa=read(qa_path)
assert qa['frameCount']==6 and qa['sourceCount']==6 and qa['totalDurationMs']==640
assert qa['durationsMs']==[100,140,70,90,100,140] and qa['events']==[{'name':'hit','atMs':240}]
refs=qa['perFrameActualInputs']
qa['agentVisualInspection']={
 'recordedAt':now,
 'method':'Actual tools.view_image of every one of the three accepted same-character inputs before each of6 actual imagegen calls; actual returned native sources, alpha<=8 light/dark diagnostic for04, full source-coordinate boot-grid and final512 light/dark contact sheet. No GUI/browser automation.',
 'viewedEvidence':['qa/continuation-20261127/qingzhu-attack-frame04-v1-alpha8-diagnostic.png','qa/continuation-20261127/qingzhu-attack-boot-grid.png',f'delivery/animations/{ENTITY}/front3q/attack/previews/contact-light-dark.png','qa/continuation-20261127/qingzhu-attack-label-proof-v1.png'],
 'observations':[
  'Six independently drawn articulated stages: preparation, raised sword windup, downward-left ordinary sword slash, follow-through, recovery, and returned guard. Same youthful male Daoist Q-version face, ponytail/green ribbons, woven bamboo hat, jade-green/ivory/gold outfit and one silver sword with green/gold hilt and red tassel.',
  'Whole character, ponytail, sword tip, tassel, robe and two boots remain inside all native1254 canvases. Actual alpha>8 minimum margin is10px rather than requested24px; complete silhouettes retained without per-frame rescaling or recentering.',
  'One shared same-entity inspected root is used; the rear boot moves inward during windup and outward during strike/follow-through, with differing perspective sole heights. No per-frame alignment or sole snapping conceals actual generated differences.',
  'Native manual tip-to-guard observations vary approximately650..820px compared with about744px in accepted guard. Head/pony-tail volume, sleeve motif details and material highlight warmth also vary. Preserve native pixels and flag for human whole-action cohesion review.',
  'Both arms enter the same original hilt region. Near-guard hand is partly obscured by the guard/blade in05/06; exact grip/finger continuity remains pending user review.',
  'Raw04 black-background display suggested haze, but the actual permitted alpha<=8-only diagnostic on both light and dark backgrounds was visibly clean; the external sampled native pixel1050,650 has alpha1. No extra edit, background thresholding above8, repaint or regenerated04 was performed. All source bytes are unchanged.',
  'After root review, contact labels were shortened to frame/phase/ms and pending status appears once at the bottom. Actual tools.view_image of repaired contact and native label-strip proof confirmed complete labels; all12 label bounding boxes fit their512px cells. Source, delivery frames, atlas/map, manifest/timing, GIF and HTML bytes were verified unchanged.'
 ],
 'gifPlaybackObservation':'Four exported GIFs are decoded and exact6-frame100/140/70/90/100/140ms timings are checked programmatically. Whole-action real-speed visual approval remains with user; static view_image is not claimed as actual animated playback.',
 'artAcceptance':STATUS,'userReviewConfirmed':False}
write(qa_path,qa)

# Diagnostic/measurement artefacts are deterministic QA derivatives, not generated body art.
diag='qa/continuation-20261127/qingzhu-attack-frame04-v1-alpha8-diagnostic.png'
src04=f'animations/{ENTITY}/front3q/attack/source/frame-04-v1.png'
write(diag+'.processing.json',{'recordedAt':now,'file':diag,'sha256':sha(diag),'operation':'QA_only_alpha_le8_cleanup_composite_light_dark512_preview','derivedFrom':[{'path':src04,'sha256':sha(src04)}],'sourceBytesUnchanged':True,'cleanupThresholdMaximum':8,'sourcePixel1050_650Alpha':1,'observation':'Actual tools.view_image showed no visible haze after only allowed weak-alpha cleanup on either background.','actualModel':None,'actualQuality':None,'artAcceptance':STATUS,'userReviewConfirmed':False})
grid='qa/continuation-20261127/qingzhu-attack-boot-grid.png'
write(grid+'.processing.json',{'recordedAt':now,'file':grid,'sha256':sha(grid),'operation':'QA_only_native_source_boot_region_crop_with_absolute50px_coordinate_grid_preview','cropSourceRect':[75,850,1100,404],'displayCell':[500,205],'derivedFrom':[{'path':f['source']['path'],'sha256':f['source']['sha256']} for f in refs],'notUsedToMoveOrScaleSourceFrames':True,'actualModel':None,'actualQuality':None,'artAcceptance':STATUS,'userReviewConfirmed':False})

ref_json=BASE+'qingzhu-attack-actual-reference-inputs-v1.json'
write(ref_json,{'recordedAt':now,'entityId':ENTITY,'actionId':'attack','allInputsActuallyViewedBeforeEachGeneration':True,'allInputsActuallyAttached':True,'referenceCollage':None,'referenceCollageOriginals':[],'frames':refs})
lines=['# 青竹剑客 · 普通攻击6帧候选 · 实际参考图','','本轮使用内置 `image_gen.imagegen`，6次真实成功调用，0次失败、0次网络重试；每张原生图返回后在同一exec内先复制PNG并保存generation/reference/receipt，再展示。工具未披露实际模型和质量，均记录 null。未使用视频、付费API、CLI、密钥、GUI或三国志11等现代游戏资源。','','本次每张成图均实际打开并以referenced_image_paths提交3张同角色已验收图：原生母图、待机第1帧、受击归位第4帧。前者为身份与持械权威，后两者为同角色机位、体积、服饰与普通银剑材质连续性。未使用参考拼图。','','状态：candidate_pending_user_review；完整动作候选包已完成，用户视觉验收与Unity验证尚未完成。','','真实合同为6帧/640ms/hit@240ms；本包逐帧100/140/70/90/100/140ms，单次动作。源图原生1254×1254 RGBA，交付仅统一alpha≤8清理并加(45,45)透明补边至1344×1344，无逐帧fit/scale、平移或脚底吸附。','']
for f in refs:
 lines += [f'## 成图{f["frame"]} · {f["phase"]}','',f'- 成图源文件：`{ROOT/f["source"]["path"]}`',f'- 提示词：`{ROOT/f["prompt"]}`','- 实际参考图：']
 for r in f['references']:lines.append(f'  - `{r["absolutePath"]}` — {r["role"]}；实际输入序号{r["inputImageIndex"]}；SHA256 `{r["sha256"]}`。')
 lines += ['- 参考拼图：无。','']
lines += ['## 接续与可见待审项','','6张真实源图/侧录、实际提示词与参考、成功调用回执、图集和切片映射、512/128明暗原速GIF、单次停止于末帧的HTML播放器、脚点/剑尖观察、QA和归属SHA清单均已保存。','','脚位和重心变化保留；剑刃投影长度约650—820像素，头部与马尾体积、衣纹/受光及部分握剑手遮挡差异均如实列为待审项。原生可见轮廓最小边距10像素，未达到提示词24像素但没有截断；没有通过缩放/平移掩盖。第4帧原黑底回包看似灰雾，经真实明暗alpha≤8诊断确认干净，仅按全套统一规则清理弱alpha，无额外图像编辑或重画。','','仅交付一个完整attack候选给主窗口登记；未修改共享inventory/action-contract/README或其他角色/动作。Git和发布由主窗口统一负责。','']
ref_md=BASE+'qingzhu-attack-actual-reference-inputs-v1.md';(ROOT/ref_md).write_text('\n'.join(lines),encoding='utf-8')

manifest=f'delivery/animations/{ENTITY}/front3q/attack/animation.json'
chain=BASE+'qingzhu-attack-source-chain-v1.json'
plan=read(BASE+'qingzhu-attack-generation-plan-v1.json')
write(chain,{'recordedAt':now,'entityId':ENTITY,'actionId':'attack','motionSource':'direct_ai_drawn_2d_keyframes','tool':'image_gen.imagegen','route':'builtin','actualModel':None,'actualQuality':None,'completeIndependentSourceCount':6,'confirmedSuccessfulSourceGenerationCount':6,'networkFailures':0,'networkRetries':0,'extraEdits':0,'manifest':manifest,'manifestSHA256':sha(manifest),'contractSnapshot':plan['contractSnapshot']['designSpecification'],'acceptedReferenceEvidence':plan['acceptedReferenceEvidence'],'sourceToOutputTransform':{'sourceScale':1,'uniformOffset':[45,45],'alphaCleanup':'only alpha<=8 set to0 in derived deliverables','perFrameFitting':False,'perFrameTranslation':False,'sourceBytesUnchanged':True},'frames':refs,'qa':qa_path,'referenceList':ref_md,'artAcceptance':STATUS,'userReviewConfirmed':False})
review=read(review_path);assert len(review['actions'])==1 and review['actions'][0]['id']==f'anim-{ENTITY}-portrait-attack'
review.update(completeActionsOnly=True,completeCandidateActionCount=1,allGameArtComplete=False)
review['actions'][0].update(candidatePackageComplete=True,sourceCount=6,actualReferenceInputRecord=ref_json,actualReferenceList=ref_md,sourceChain=chain)
write(review_path,review)

owned=[]
for base in [f'animations/{ENTITY}/front3q/attack',f'delivery/animations/{ENTITY}/front3q/attack','prompts/continuation-20261127/qingzhu-attack']:
 owned.extend(p.relative_to(ROOT).as_posix() for p in (ROOT/base).rglob('*') if p.is_file() and p.suffix!='.tmp')
owned.extend(p.relative_to(ROOT).as_posix() for p in (ROOT/'qa/continuation-20261127').glob('qingzhu-attack-*') if p.is_file())
owned.extend(p.relative_to(ROOT).as_posix() for p in (ROOT/'records/continuation-20261127').glob('qingzhu-attack-frame-*-v1-*.json'))
owned.extend([review_path,ref_json,ref_md,chain,BASE+'qingzhu-attack-generation-plan-v1.json','scripts/qingzhu_attack_source_tools.py','scripts/build_qingzhu_attack_packager.py','scripts/package_qingzhu_attack_candidate.py','scripts/observe_qingzhu_attack_registration.py','scripts/finalize_qingzhu_attack_records.py','scripts/repair_qingzhu_attack_preview_labels.py'])
owned=sorted(set(owned));owned_path=BASE+'qingzhu-attack-owned-files-v1.json'
dependencies=[r['path'] for r in refs[0]['references']]+[f'delivery/characters/{ENTITY}/master.png','qa/continuation-20261127/collectible-f01-minion-02-idle-registration.json']+plan['acceptedReferenceEvidence']
write(owned_path,{'recordedAt':now,'projectDirectory':str(ROOT),'scope':'Only Qingzhu6-frame ordinary sword attack candidate; no accepted idle/hurt/master or other characters/actions/shared registries/caches owned','completeCandidatePackageExists':True,'reviewItems':review_path,'referenceList':ref_md,'sourceChain':chain,'artAcceptance':STATUS,'userReviewConfirmed':False,'gitReadOrWritePerformed':False,'sharedInventoryModified':False,'actionContractModified':False,'files':[{'path':p,'absolutePath':str(ROOT/p),'sha256':sha(p),'bytes':(ROOT/p).stat().st_size} for p in owned],'selfPath':owned_path,'selfHashExcludedToAvoidRecursion':True,'reusedDependenciesNotOwned':[{'path':p,'sha256':sha(p)} for p in dependencies]})
print(json.dumps({'ownedFiles':len(owned),'ownedManifest':owned_path,'ownedManifestSHA256':sha(owned_path),'reviewItems':review_path,'referenceList':ref_md,'sourceChain':chain,'status':STATUS},ensure_ascii=False))
