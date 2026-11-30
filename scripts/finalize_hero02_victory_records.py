"""Finalize only hero02 victory provenance, review notes and owned-file list. No Git."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json

ROOT=Path(__file__).resolve().parents[1]
BASE='records/continuation-20261127/'
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def write(p,v):
    target=ROOT/p;target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
now=datetime.now(timezone.utc).isoformat()
qa_path='qa/continuation-20261127/hero-02-victory-candidate.json'
review_path=BASE+'review-hero02-victory-items.json'
qa=read(qa_path)
assert qa['frameCount']==6 and qa['sourceCount']==6 and qa['totalDurationMs']==960
qa['agentVisualInspection']={'recordedAt':now,'method':'Actual tools.view_image of native approved mother, every submitted reference before each imagegen invocation, all generated full-body source outputs, boot-grid and final512-size light/dark contact sheet. No GUI/browser automation.','viewedEvidence':['qa/continuation-20261127/hero-02-victory-boot-grid.png','delivery/animations/hero-02/front3q/victory/previews/contact-light-dark.png'],'observations':['6 independently redrawn victory stages are distinct; source images keep the native Daoist Q-version identity and two yellow talismans in viewer-left/anatomical-right hand. No temporary attack ruyi.','Full body, fingers, ribbons and talismans are visibly complete, without pedestal, environment, mist or text.','Faint alpha<=8 background residue was cleared only in delivery frames; all immutable original native source bytes are preserved.','Source silhouette alpha>8 clearances are24px or greater on every side; observed actual minimum is26px.','Frame03 has a lifted/wider left foot and lateral shift; frame04 has lower boot contacts. These actual source differences remain uncorrected and are recorded warnings.','Some independently drawn lighting, head-angle and clothing-volume variation remains for user review.'],'gifPlaybackObservation':'Four GIF files were decoded and exact6-frame durations verified programmatically. Whole-action real-speed visual approval remains with the user.','artAcceptance':'candidate_pending_user_review','userReviewConfirmed':False}
write(qa_path,qa)
refs=qa['perFrameActualInputs']
ref_json=BASE+'hero-02-victory-actual-reference-inputs-v2.json'
write(ref_json,{'recordedAt':now,'entityId':'hero-02','actionId':'victory','allInputsActuallyViewedBeforeEachGeneration':True,'allInputsActuallyAttached':True,'referenceCollage':None,'frames':refs})
lines=['# 苏小铃 · 胜利6帧候选 · 实际参考图','','本轮使用内置 `image_gen.imagegen`，6次成功调用，无网络重试。每次调用前实际打开全部本次输入，再用 referenced_image_paths 提交。模型/质量未由工具披露，均记 null。未使用拼图、视频或CLI。','','整套状态：candidate_pending_user_review；技术打包完成，未获用户动作验收，Unity未验证。','','原生1254×1254 RGBA源图不修改；交付仅统一清理 alpha≤8 后加(45,45)透明补边至1344×1344，无逐帧fit/scale、平移或脚底吸附。','','逐帧时长120/140/160/180/180/180ms，共960ms；custom:victory_pose@640ms。','']
for f in refs:
    lines += [f'## 成图{f["frame"]} · {f["phase"]}', '',f'- 成图源文件：`{ROOT/f["source"]["path"]}`',f'- 提示词：`{ROOT/f["prompt"]}`','- 参考图：']
    for r in f['references']:lines.append(f'  - `{r["absolutePath"]}` — {r["role"]}；实际输入序号{r["inputImageIndex"]}。')
    lines += ['- 参考拼图：无。','']
lines += ['## 接续与风险','','六帧原生源图和生成凭证齐全，整套只待用户审核。第3/4帧脚位移、少量头身和受光差异保留为警告；没有通过逐帧变换隐藏。明暗512/128 GIF、停止于末帧的HTML播放器、图集/切图映射、QA、root观察及原始链路均已落盘。','']
ref_md=BASE+'hero-02-victory-actual-reference-inputs-v2.md'
(ROOT/ref_md).write_text('\n'.join(lines),encoding='utf-8')
manifest='delivery/animations/hero-02/front3q/victory/animation.json'
chain_path=BASE+'hero02-victory-source-chain-v2.json'
write(chain_path,{'recordedAt':now,'entityId':'hero-02','actionId':'victory','motionSource':'direct_ai_drawn_2d_keyframes','tool':'image_gen.imagegen','route':'builtin','actualModel':None,'actualQuality':None,'completeIndependentSourceCount':6,'generationSucceededCount':6,'failedCalls':0,'manifest':manifest,'manifestSHA256':sha(manifest),'sourceToOutputTransform':{'sourceScale':1,'uniformOffset':[45,45],'alphaCleanup':'only alpha<=8 set to0 in derived deliverables','perFrameFitting':False,'perFrameTranslation':False,'sourceBytesUnchanged':True},'frames':refs,'qa':qa_path,'referenceList':ref_md,'artAcceptance':'candidate_pending_user_review','userReviewConfirmed':False})
review=read(review_path);assert len(review['actions'])==1 and review['actions'][0]['actionId']=='victory'
review.update(completeActionsOnly=True,completeCandidateActionCount=1,allGameArtComplete=False)
review['actions'][0].update(candidatePackageComplete=True,sourceCount=6,actualReferenceInputRecord=ref_json,actualReferenceList=ref_md,sourceChain=chain_path)
write(review_path,review)
owned=[]
for base in ['animations/hero-02/front3q/victory','delivery/animations/hero-02/front3q/victory']:
    owned.extend(p.relative_to(ROOT).as_posix() for p in (ROOT/base).rglob('*') if p.is_file())
owned.extend(p.relative_to(ROOT).as_posix() for p in (ROOT/'prompts/continuation-20261127/hero-02-victory').glob('*-v2.txt'))
owned.extend(p.relative_to(ROOT).as_posix() for p in (ROOT/'qa/continuation-20261127').glob('hero-02-victory-*') if p.is_file())
owned.extend(p.relative_to(ROOT).as_posix() for p in (ROOT/'records/continuation-20261127').glob('hero-02-victory-frame-*-v2-*.json'))
owned.extend([review_path,ref_json,ref_md,chain_path,BASE+'hero02-victory-generation-plan-v2.json','scripts/hero02_victory_source_tools.py','scripts/build_hero02_victory_packager.py','scripts/package_hero02_victory_candidate.py','scripts/observe_hero02_victory_registration.py','scripts/finalize_hero02_victory_records.py'])
owned=sorted(set(owned))
owned_path=BASE+'hero02-victory-owned-files-v2.json'
write(owned_path,{'recordedAt':now,'projectDirectory':str(ROOT),'scope':'Only6-frame hero02 victory direct2D candidate; all other files/actions/shared registries excluded','completeCandidatePackageExists':True,'reviewItems':review_path,'referenceList':ref_md,'sourceChain':chain_path,'artAcceptance':'candidate_pending_user_review','userReviewConfirmed':False,'gitReadOrWritePerformed':False,'sharedInventoryModified':False,'actionContractModified':False,'files':[{'path':p,'absolutePath':str(ROOT/p),'sha256':sha(p),'bytes':(ROOT/p).stat().st_size} for p in owned],'selfPath':owned_path,'selfHashExcludedToAvoidRecursion':True,'reusedDependenciesNotOwned':[{'path':p,'sha256':sha(p)} for p in ['art/characters/hero-02-master-v1.png','delivery/characters/hero-02/master.png']]})
print(json.dumps({'ownedFiles':len(owned),'ownedManifest':owned_path,'reviewItems':review_path,'referenceList':ref_md,'sourceChain':chain_path,'status':'candidate_pending_user_review'},ensure_ascii=False))
