"""Finalize hero02 defeat provenance, pending review and exact owned SHA list. No Git."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json

ROOT=Path(__file__).resolve().parents[1]
BASE='records/continuation-20261127/'
STATUS='candidate_pending_user_review'
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def write(p,v):
    target=ROOT/p;target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

now=datetime.now(timezone.utc).isoformat()
qa_path='qa/continuation-20261127/hero-02-defeat-candidate.json'
review_path=BASE+'review-hero02-defeat-items.json'
qa=read(qa_path)
assert qa['frameCount']==6 and qa['sourceCount']==6 and qa['totalDurationMs']==720
assert qa['durationsMs']==[120]*6 and qa['events']==[{'name':'custom:defeated','atMs':480}]
qa['agentVisualInspection']={
 'recordedAt':now,
 'method':'Actual tools.view_image of native accepted master and actual source01 before every new call02..06, every returned native source, source-coordinate boot-grid, and final512 light/dark contact sheet. Source01 prior own generation record also confirms viewed/attached native master. No GUI/browser automation.',
 'viewedEvidence':['qa/continuation-20261127/hero-02-defeat-boot-grid.png','delivery/animations/hero-02/front3q/defeat/previews/contact-light-dark.png'],
 'observations':[
  '6 independently redrawn nonviolent defeat stages: surprise, droop, sink, crouch, bow, sad hold. Daoist Q-version face, twin buns, jade/ivory/gold costume, two yellow talismans held in viewer-left/anatomical-right hand remain visible. No temporary attack ruyi.',
  'Every full source shows complete head, body, hands, two boots, ribbons and talismans. No blood, pedestal, mist, magic light, labels or other characters.',
  'Weak alpha<=8 residue was cleared only in derived delivery frames. Immutable original native PNG bytes are preserved. Alpha>8 native minimum clearance is31px.',
  'Boot-grid shows stance narrowing in04/06 and a wider viewer-left foot in05;04/06 contacts are about15–20px higher than initial boots. These native deviations remain visible; no per-frame root correction or sole snapping.',
  'Head-angle/volume, cloth folds and ribbon direction vary between independent draws. The later crouches have a large apparent head. User must review whole-action continuity.'
 ],
 'gifPlaybackObservation':'Four GIF files are decoded and6 exact120ms frames each are verified programmatically. Actual whole-action real-speed visual approval remains with user; no claim of watching animation through static image tool.',
 'artAcceptance':STATUS,'userReviewConfirmed':False}
write(qa_path,qa)
refs=qa['perFrameActualInputs']
ref_json=BASE+'hero-02-defeat-actual-reference-inputs-v2.json'
write(ref_json,{'recordedAt':now,'entityId':'hero-02','actionId':'defeat','allInputsActuallyViewedBeforeEachGeneration':True,'allInputsActuallyAttached':True,'referenceCollage':None,'referenceCollageOriginals':[],'frames':refs})
lines=['# 苏小铃 · 战败6帧候选 · 实际参考图','','内置 `image_gen.imagegen` 路线。第1帧沿用已真实落盘的本动作源图与原生成记录；本次补齐02—06，5次成功、0次网络失败、无网络重试。工具未披露实际模型/质量，均记 null。未使用拼图、视频、付费API或CLI。','','每次调用前实际打开本次全部参考图，再通过 referenced_image_paths 真实提交。身份权威为项目已验收原生母图；第02—06帧另用真实第1帧约束镜头、体积、色彩与画布位置，独立重绘新动作。','','整套状态：candidate_pending_user_review。完整候选包已落盘；动作视觉仍待用户验收，Unity未验证。','','原生1254×1254 RGBA源图保留原始字节。交付仅统一清理 alpha≤8 并加(45,45)透明补边至1344×1344，无逐帧fit/scale、平移或脚底吸附。','','逐帧120/120/120/120/120/120ms，共720ms；custom:defeated@480ms，单次动作。','']
for f in refs:
    lines += [f'## 成图{f["frame"]} · {f["phase"]}','',f'- 成图源文件：`{ROOT/f["source"]["path"]}`',f'- 提示词：`{ROOT/f["prompt"]}`','- 参考图：']
    for r in f['references']:lines.append(f'  - `{r["absolutePath"]}` — {r["role"]}；实际输入序号{r["inputImageIndex"]}。')
    lines += ['- 参考拼图：无。','']
lines += ['## 恢复与接续','','宿主刷新接续时只核实第1帧源图和侧录。旧在途02—06无可核对回包，历史状态记为 unconfirmed_due_host_refresh，未猜测旧图或伪造成功。此次真实返回的5张原图已另行接续保存。第2帧首次本地复制路径解析失败后，重新解析同一已成功图像回包保存，未重生图，未记为网络失败。','','六帧源图、逐帧提示词/参考/成功回执、图集与映射、512/128明暗实速GIF、止于末帧的HTML播放器、脚点观察和技术QA均齐全。原生脚位、体积与飘带差异保留为可见待审项。Git/发布由主窗口统一处理，本制作子任务未读写Git。','']
ref_md=BASE+'hero-02-defeat-actual-reference-inputs-v2.md'
(ROOT/ref_md).write_text('\n'.join(lines),encoding='utf-8')

receipt=BASE+'hero-02-defeat-frame-02-v2-resume2-call01.json'
r=read(receipt)
r['localSaveRecovery']={'initialCopyFailure':'Output hint parser initially combined directory and full PNG path; no source copied on failed assertion.','recoveredFromSameSuccessfulToolReturn':True,'regenerated':False,'networkFailure':False,'sourceOriginalToolOutput':r['sourceOriginalToolOutput']}
write(receipt,r)

manifest='delivery/animations/hero-02/front3q/defeat/animation.json'
chain_path=BASE+'hero02-defeat-source-chain-v2.json'
write(chain_path,{'recordedAt':now,'entityId':'hero-02','actionId':'defeat','motionSource':'direct_ai_drawn_2d_keyframes','tool':'image_gen.imagegen','route':'builtin','actualModel':None,'actualQuality':None,'completeIndependentSourceCount':6,'confirmedSuccessfulSourceGenerationCount':6,'newConfirmedCallsInResume2':5,'newNetworkFailuresInResume2':0,'networkRetriesInResume2':0,'previousUnconfirmedHostCallsNotInvented':True,'hostRecoveryRecord':BASE+'hero-02-defeat-resume2-recovery.json','manifest':manifest,'manifestSHA256':sha(manifest),'sourceToOutputTransform':{'sourceScale':1,'uniformOffset':[45,45],'alphaCleanup':'only alpha<=8 set to0 in derived deliverables','perFrameFitting':False,'perFrameTranslation':False,'sourceBytesUnchanged':True},'frames':refs,'qa':qa_path,'referenceList':ref_md,'artAcceptance':STATUS,'userReviewConfirmed':False})
review=read(review_path)
assert len(review['actions'])==1 and review['actions'][0]['actionId']=='defeat'
review.update(completeActionsOnly=True,completeCandidateActionCount=1,allGameArtComplete=False)
review['actions'][0].update(candidatePackageComplete=True,sourceCount=6,actualReferenceInputRecord=ref_json,actualReferenceList=ref_md,sourceChain=chain_path)
write(review_path,review)

owned=[]
for base in ['animations/hero-02/front3q/defeat','delivery/animations/hero-02/front3q/defeat']:
    owned.extend(p.relative_to(ROOT).as_posix() for p in (ROOT/base).rglob('*') if p.is_file() and p.suffix!='.tmp')
owned.extend(p.relative_to(ROOT).as_posix() for p in (ROOT/'prompts/continuation-20261127/hero-02-defeat').glob('*-v2.txt'))
owned.extend(p.relative_to(ROOT).as_posix() for p in (ROOT/'qa/continuation-20261127').glob('hero-02-defeat-*') if p.is_file())
owned.extend(p.relative_to(ROOT).as_posix() for p in (ROOT/'records/continuation-20261127').glob('hero-02-defeat-frame-*-v2-*.json'))
owned.extend([review_path,ref_json,ref_md,chain_path,BASE+'hero02-defeat-generation-plan-v2.json',BASE+'hero-02-defeat-resume2-recovery.json','scripts/hero02_defeat_source_tools.py','scripts/hero02_defeat_resume2_calls.py','scripts/build_hero02_defeat_packager.py','scripts/package_hero02_defeat_candidate.py','scripts/observe_hero02_defeat_registration.py','scripts/finalize_hero02_defeat_records.py'])
owned=sorted(set(owned))
owned_path=BASE+'hero02-defeat-owned-files-v2.json'
write(owned_path,{'recordedAt':now,'projectDirectory':str(ROOT),'scope':'Only6-frame hero02 defeat direct2D candidate; all other actions/shared registries/reference caches excluded','completeCandidatePackageExists':True,'reviewItems':review_path,'referenceList':ref_md,'sourceChain':chain_path,'artAcceptance':STATUS,'userReviewConfirmed':False,'gitReadOrWritePerformed':False,'sharedInventoryModified':False,'actionContractModified':False,'files':[{'path':p,'absolutePath':str(ROOT/p),'sha256':sha(p),'bytes':(ROOT/p).stat().st_size} for p in owned],'selfPath':owned_path,'selfHashExcludedToAvoidRecursion':True,'reusedDependenciesNotOwned':[{'path':p,'sha256':sha(p)} for p in ['art/characters/hero-02-master-v1.png','delivery/characters/hero-02/master.png']]})
print(json.dumps({'ownedFiles':len(owned),'ownedManifest':owned_path,'reviewItems':review_path,'referenceList':ref_md,'sourceChain':chain_path,'status':STATUS},ensure_ascii=False))
