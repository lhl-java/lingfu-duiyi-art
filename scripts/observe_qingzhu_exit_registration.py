"""Record inspected exit poses and their actual inputs; never fit or change art."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, math
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ENTITY = 'collectible-f01-minion-02'
BASE = 'records/continuation-20261127/'
STATUS = 'candidate_pending_user_review'

def sha(path): return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
def read(path): return json.loads((ROOT / path).read_text(encoding='utf-8-sig'))
def write(path, data):
    p = ROOT / path
    assert not p.exists(), f'Refuse overwrite: {p}'
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

plan = read(BASE + 'qingzhu-exit-generation-plan-v1.json')
grid = 'qa/continuation-20261127/qingzhu-exit-boot-grid.png'
idle = 'qa/continuation-20261127/collectible-f01-minion-02-idle-registration.json'
assert read(idle)['sourceAnchorTopLeft'] == [642, 1211]
master = f'delivery/characters/{ENTITY}/master.png'
# Manual source-pixel approximations from the full returned poses and labelled
# boot-grid. These are observations, never translations, fitting or new pivots.
boots = [([391,1240],[908,1205]),([421,1238],[825,1204]),
         ([389,1234],[754,1120]),([420,1243],[949,1125]),
         ([459,1234],[835,1133]),([588,1239],[804,1217])]
swords = [([170,1005],[800,740]),([197,880],[810,660]),
          ([115,790],[840,610]),([156,1080],[820,680]),
          ([112,756],[855,610]),([180,1020],[800,720])]
warnings = [
 {'id':'exit_boot_contact_and_stance_variation','frames':[1,2,3,4,5,6],
  'detail':'Actual six-source boot grid shows the viewer-right boot raised in03, followed by a distinct04/05 plant and06 compact stance. Approximate viewer-left sole centers vary sourcex389..588; contact heights also vary. These are unmodified generated steps/stance changes, not sole-locked animation. No per-frame translation or alpha-bbox registration hides them.'},
 {'id':'exit_sword_projection_and_lowering_variation','frames':[1,2,3,4,5,6],
  'detail':'The same single sword and two-hand order remain visible, but projected tip/guard length and pitch vary. In03 and05 the guard/blade rise relative to the requested low carry. These independently drawn poses are retained for whole-action choreography review, not claimed perfectly continuous.'},
 {'id':'exit_head_body_and_hat_projection_variation','frames':[1,2,3,4,5,6],
  'detail':'Actual head turn, face angle, ponytail outline, shoulder breadth, hat ellipse and robe volume vary between native redraws.06 has the intended compact planted end stance; its different apparent body outline is not corrected by scaling. User review and client transition checks remain necessary.'},
 {'id':'native_source_identity_vs_game_anchor_unverified','frames':[1,2,3,4,5,6],
  'detail':'A fixed same-character accepted-idle root hypothesis is used for the entire clip. The source canvases are never shifted to this root; cross-action visual contact and Unity integration have not been verified.'},
 {'id':'atlas_filtering_unity_unverified','detail':'Atlas uses fixed full-canvas cells with8px outer padding and16px gaps, no extrusion. Mip/filter/alpha-edge behavior needs client import verification.'}
]
observations=[]
for i,(b,s) in enumerate(zip(boots,swords),1):
    src=f'animations/{ENTITY}/front3q/exit/source/frame-{i:02d}-v1.png'
    im=Image.open(ROOT/src); alpha=im.getchannel('A')
    box=alpha.point(lambda v:255 if v>8 else 0).getbbox()
    observations.append({'frame':i,'source':src,'sourceSHA256':sha(src),
       'viewerLeftBootContactApproxSource':b[0],'viewerRightBootContactApproxSource':b[1],
       'contactObservationTolerancePixels':20,'swordTipApproxSource':s[0],
       'swordGuardApproxSource':s[1],'projectedSwordTipToGuardApproxPixels':round(math.dist(s[0],s[1])),
       'swordObservationTolerancePixels':25,'visibleAlphaAbove8BBox':list(box),
       'perFrameCorrectionApplied':[0,0],'sourceCanvas':list(im.size)})
record={'recordedAt':datetime.now(timezone.utc).isoformat(),'entityId':ENTITY,'actionId':'exit',
 'master':master,'masterSha256':sha(master),'nativeMaster':plan['nativeIdentityMaster'],
 'observationMethod':'Actual tools.view_image of approved native identity/accepted attack06 before each successful call; all6 returned source poses and the labelled native-coordinate boot grid inspected. Approximate sole and sword points are manual diagnostics, not per-frame registration. No GUI/CUA.',
 'viewedBootGrid':str(ROOT/grid),'bootGridSHA256':sha(grid),
 'sameEntityAcceptedIdleRootReference':idle,'sameEntityAcceptedIdleRootReferenceSHA256':sha(idle),
 'sourceToOutputOffset':[45,45],'sourceScale':1,'sourceAnchorApproxTopLeft':[642,1211],
 'anchorTopLeft':[687,1256],
 'anchorChoice':'Retain the same-character accepted-idle neutral stance-center hypothesis for every exit frame. This is fixed through turns and steps, not remeasured from each silhouette or snapped to the soles.',
 'observations':observations,'warnings':warnings,'artAcceptance':STATUS,'userReviewConfirmed':False,
 'unityValidation':'not_started'}
write(f'animations/{ENTITY}/front3q/exit/manual-root-observation-v1.json',record)
derived=[{'path':o['source'],'sha256':o['sourceSHA256']} for o in observations]
write(grid+'.processing.json',{'file':grid,'sha256':sha(grid),
 'operation':'native_coordinate_boot_crop_grid_downsample_labels_diagnostic_only',
 'derivedFrom':derived,'sourceCrop':[75,850,1175,1254],
 'sourceFilesUnmodified':True,'actualModel':None,'actualQuality':None,
 'artAcceptance':STATUS,'userReviewConfirmed':False})

frames=[]
lines=['# 青竹剑客退场：逐帧实际参考图','',
 '6张原生关键姿势均为内置 image_gen 的真实返回；这是待审候选，不代表用户验收或 Unity 接入。',
 '每次实际打开并提交的两张图如下；未使用参考拼图。源图保持1254×1254原始字节。',
 '','帧02首轮 moderation_blocked 未返回图片，第二轮准确描述和平离场后成功。',
 '帧06首轮在 runtime 刷新时 exec 返回 aborted，结果未确认；独立恢复记录保留事实，第二次实际成功返回用于交付。',
 '这不把未确认调用算成成功或网络失败。','']
for f in plan['actions']['exit']['frames']:
    i=f['frame']; src=f['source']; gen=read(src+'.generation.json')
    assert gen['sha256']==sha(src)
    assert gen['prompt']==f['prompt']
    assert gen['submittedParameters']['referenced_image_paths']==[r['absolutePath'] for r in gen['references']]
    for r in gen['references']:
        assert r['sha256']==sha(r['path']) and r['actuallyViewedBeforeCall'] and r['actuallyAttached']
    item={'frame':i,'phase':f['phase'],'file':src,'absolutePath':str(ROOT/src),
          'sha256':sha(src),'generationRecord':src+'.generation.json',
          'generationRecordSHA256':sha(src+'.generation.json'),
          'prompt':gen['prompt'],'promptSHA256':sha(gen['prompt']),
          'selectedSuccessfulAttempt':gen['networkAttempt'],'references':gen['references'],
          'referenceCollage':None,'referenceCollageOriginals':[]}
    frames.append(item)
    lines += [f'## 成图 {i:02d} · {f["phase"]}', '', f'- 成图：`{ROOT/src}`',
              f'- 实际提示词：`{ROOT/gen["prompt"]}`','']
    for r in gen['references']:
        lines += [f'- 参考图：`{r["absolutePath"]}`',f'  用途：{r["role"]}',f'  SHA256：`{r["sha256"]}`']
    lines += ['- 参考拼图：无。','']
calls=[]
for p in sorted((ROOT/BASE).glob('qingzhu-exit-frame-*-v1-call*.json')):
    d=json.loads(p.read_text(encoding='utf-8-sig'))
    calls.append({'file':p.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
                  'frame':d['frame'],'networkAttempt':d['networkAttempt'],'status':d['status']})
write(BASE+'qingzhu-exit-reference-list.json',{'recordedAt':datetime.now(timezone.utc).isoformat(),
 'entityId':ENTITY,'actionId':'exit','artAcceptance':STATUS,'userReviewConfirmed':False,
 'actualTool':'image_gen.imagegen','route':'builtin','actualModel':None,'actualQuality':None,
 'frames':frames,'actualCallReceipts':calls,
 'confirmedSuccessfulReturnedSources':6,'failedModerationCalls':1,'unconfirmedAbortedCalls':1,
 'unconfirmedAttemptRecoveryRecord':BASE+'qingzhu-exit-frame06-runtime-recovery-v1.json',
 'referenceCollagesUsed':False,'acceptedEnterModified':False})
p=ROOT/(BASE+'qingzhu-exit-reference-list.md');assert not p.exists()
p.write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps({'registration':f'animations/{ENTITY}/front3q/exit/manual-root-observation-v1.json',
 'referenceList':BASE+'qingzhu-exit-reference-list.json','sources':len(frames),'callReceipts':len(calls)},ensure_ascii=False))
