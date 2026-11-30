"""Durable hero03 idle/hurt/cast continuation status and recoverable owned scope."""
from hero03_motion_plan import ROOT, CONFIG, read, write, sha, stamp, selected_sources
selected=selected_sources()['actions']
actions=[]
for action in ('idle','hurt','cast'):
    source_records=[]
    for key,path in sorted(selected.get(action,{}).items(), key=lambda item:int(item[0])):
        generation=read(path+'.generation.json')
        assert generation['sha256']==sha(path)
        assert generation['promptSha256']==sha(generation['prompt'])
        for reference in generation['references']:
            assert reference['sha256']==sha(reference['path'])
        source_records.append(dict(frame=int(key),file=path,sha256=sha(path),generationRecord=path+'.generation.json'))
    manifest=f'delivery/animations/hero-03/front3q/{action}/animation.json'
    packaged=(ROOT/manifest).exists()
    actions.append(dict(actionId=action,sourceCount=len(source_records),targetFrameCount=len(CONFIG[action]['phases']),
        sources=source_records,missingFrames=[i for i in range(1,len(CONFIG[action]['phases'])+1) if str(i) not in selected.get(action,{})],
        completeCandidatePackage=packaged,animation=manifest if packaged else None,
        qaRecord=f'qa/continuation-20261127/hero-03-{action}-candidate.json' if packaged else None,
        referenceList=f'records/continuation-20261127/hero-03-{action}-reference-list.md' if packaged else None,
        userReviewConfirmed=False,status='candidate_pending_user_review' if packaged else 'partial_sources_preserved'))
data=dict(entityId='hero-03',entityName='胡百草',recordedAt=stamp(),
    authorizedScope=['idle4/1600ms','hurt4/400ms','cast6/720ms'],actions=actions,
    newImageRoute='builtin_image_gen_only',actualModel=None,actualQuality=None,
    noApiOrPaidRouteAdded=True,noGUIUsed=True,perFrameBboxFit=False,perFrameScale=False,perFrameSnap=False,
    sharedInventoryModifiedByThisWork=False,actionContractModifiedByThisWork=False,gitWriter='root_only',
    userReviewConfirmed=False,newArtAcceptances=0,unityValidation='not_started',allGameArtComplete=False)
write('records/continuation-20261127/hero03-three-actions-progress.json',data)
lines=['# 胡百草三套动作接续记录','',f'记录时间：{data["recordedAt"]}。全部为道家Q版候选；模型/质量实际未披露，均为 null；本工作没有自动验收或操作 Git。','']
for a in actions:
    lines += [f'- {a["actionId"]}：已保存 {a["sourceCount"]}/{a["targetFrameCount"]} 张真实独立重绘源；完整包 {a["completeCandidatePackage"]}；缺帧 {a["missingFrames"]}。']
    if a['animation']:
        lines += [f'  包：`{ROOT/a["animation"]}`；逐图参考：`{ROOT/a["referenceList"]}`。']
lines += ['', '每个源图旁的 .generation.json 记录实际输入绝对路径、用途、SHA、提示词SHA和内置调用结果；不使用参考拼图。逐帧采用本角色母图→本人上一帧候选→mail/team，原始1254RGBA以统一45px补边交付1344，不做逐帧BBox拟合/缩放/吸附。', '',
          '待用户实速视觉与Unity验收。受击原生脚点横向差异约40–50px、施法左脚展开约65–75px及部分开口表情偏离书面闭嘴目标，已保留于注册/manifest/QA/review警示。不能把自动文件检查当美术通过。']
(ROOT/'records/continuation-20261127/hero03-three-actions-progress.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(dict(savedSources=sum(a['sourceCount'] for a in actions),completeCandidatePackages=sum(a['completeCandidatePackage'] for a in actions),missingFrames=sum(len(a['missingFrames']) for a in actions),newArtAcceptances=0))
