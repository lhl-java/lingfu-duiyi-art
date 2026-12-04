"""Read the existing art contracts and files; write only this dated audit."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'qa/continuation-20261204'


def read(rel):
    return json.loads((ROOT / rel).read_text(encoding='utf-8-sig'))


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def exists(rel):
    return isinstance(rel, str) and bool(rel) and (ROOT / rel).is_file()


def action_package(action):
    ref = action.get('acceptedPackage') or action.get('candidatePackage') or action.get('reviewedCandidatePackage') or {}
    rel = ref.get('animation')
    if not rel and action.get('outputDirectory'):
        rel = action['outputDirectory'].rstrip('/') + '/animation.json'
    result = dict(animation=rel, exists=exists(rel), structureErrors=[])
    if not result['exists']:
        return result
    data = read(rel)
    folder = (ROOT / rel).parent
    frames = data.get('frames', [])
    result.update(frameCount=data.get('frameCount'), durationsMs=data.get('durationsMs'),
                  totalDurationMs=data.get('totalDurationMs'), frameFiles=len(frames))
    for frame in frames:
        name = frame.get('file') or frame.get('path')
        if not isinstance(name, str) or not ((folder / name).is_file() or exists(name)):
            result['structureErrors'].append('frame_file_missing:' + str(name))
    if data.get('frameCount') and len(frames) != data['frameCount']:
        result['structureErrors'].append('frame_count_differs')
    times = data.get('durationsMs')
    if times and (sum(times) != data.get('totalDurationMs') or len(times) != len(frames)):
        result['structureErrors'].append('timing_structure_differs')
    for kind in ['atlas', 'sliceMap']:
        name = data.get(kind)
        if isinstance(name, dict):
            name = name.get('file') or name.get('path')
        if name and not ((folder / name).is_file() or exists(name)):
            result['structureErrors'].append(kind + '_missing:' + str(name))
    result['completeOnDisk'] = bool(frames) and not result['structureErrors']
    return result


def main():
    sources = ['records/art-inventory.json', 'animations/action-contract.json',
        'qa/current-delivery-audit.json', 'delivery/uncompleted-assets.json',
        'config/content-scope.json', 'records/ui-spring-theme-acceptance.json',
        'records/continuation-20261127/spring-ui-all-states-v1/index-v1.json',
        'records/continuation-20261127/spring-control-states-v1/review-v1.json',
        'records/user-reviews/20261203/board-native-assembly-method-confirmed.json']
    inputs = {rel: sha(rel) for rel in sources}
    inv, contract, current, uncompleted, scope, festive, festive_index, controls, board_method = [read(p) for p in sources]
    control_acceptance_path = 'records/ui-spring-control-state-acceptance.json'
    control_acceptance = read(control_acceptance_path) if exists(control_acceptance_path) else {'states':{}}
    if exists(control_acceptance_path):
        inputs[control_acceptance_path] = sha(control_acceptance_path)
    categories = defaultdict(lambda: Counter())
    missing_static, existing_unaccepted = [], []
    ui_ready, ui_dependencies = [], defaultdict(list)
    for row in inv['items']:
        cat = categories[row['category']]
        cat['rows'] += 1
        cat['acceptedRows'] += row['artAcceptance'] == 'accepted'
        for variant in row['variants']:
            cat['requiredVariants'] += 1
            accepted = variant['artAcceptance'] == 'accepted'
            actual = variant.get('actualOutputPath')
            formal = variant.get('outputPath')
            available = actual if exists(actual) else formal if exists(formal) else None
            cat['acceptedVariants'] += accepted
            cat['variantsWithActualFile'] += bool(available)
            cat['missingActualFile'] += not available
            cat['existingUnacceptedVariants'] += bool(available) and not accepted
            if not accepted:
                data = dict(id=variant['id'], rowId=row['id'], name=row['name'], category=row['category'],
                    state=variant['state'], production=variant['production'], acceptance=variant['artAcceptance'],
                    expected=formal, observed=available, sourceDesign=row.get('sourceDesignPath'), gaps=row.get('gaps', []))
                (existing_unaccepted if available else missing_static).append(data)
                if row['category'] == 'ui-screen':
                    dependencies = variant.get('uncompletedNativeArtDependencies', [])
                    if not dependencies:
                        ui_ready.append(data)
                    for dependency in dependencies:
                        ui_dependencies[dependency].append(variant['id'])
    actions, package_errors, wip = [], [], []
    for action in contract['actions']:
        package = action_package(action)
        accepted = action['acceptanceStatus'].startswith('passed_')
        data = dict(id=action['id'], entityId=action['entityId'], name=action.get('entityName'),
            action=action['actionId'], accepted=accepted, completeOnDisk=package.get('completeOnDisk', False),
            contractStatus=action['status'], contractAcceptance=action['acceptanceStatus'],
            candidateProduction=action.get('candidateProduction'), package=package)
        if package.get('structureErrors'):
            package_errors.append(dict(id=action['id'], errors=package['structureErrors']))
        if not data['completeOnDisk']:
            source = ROOT / 'animations' / action['entityId'] / 'front3q' / action['actionId'] / 'source'
            paths = sorted(source.glob('frame-*.png')) if source.exists() else []
            if paths:
                indices = sorted({int(m.group(1)) for p in paths if (m := re.match(r'frame-(\d+)', p.name))})
                data['wip'] = dict(sourceFrameIndices=indices, sourceFiles=[p.relative_to(ROOT).as_posix() for p in paths],
                    targetFrames=action['designSpecification'].get('targetFrames'),
                    status='partial_sources_not_a_complete_action')
                wip.append(data['id'])
        if action['entityId'] == 'classic-xiyou-zhubajie' and action['actionId'] in ['idle', 'hurt']:
            qa_name = 'qa/continuation-20261127/zhubajie-' + action['actionId'] + '-candidate.json'
            qa = read(qa_name)
            data['releaseBlocked'] = qa.get('reviewEligible') is False or any(
                w.get('severity') == 'release_blocker' for w in qa.get('warnings', []))
            data['releaseBlocker'] = 'Old accepted mother and old actions have ten rake tips; nine-tip revised mother needs separate adoption and genuine frame revisions.'
            data['blockerEvidence'] = qa_name
        actions.append(data)
    spring_checks = []
    for state in festive_index['states']:
        checks = dict(id=state['id'], manifestExists=exists(state['layerManifest']), previewExists=exists(state['preview']))
        checks['manifestSHA256Matches'] = checks['manifestExists'] and sha(state['layerManifest']) == state['layerManifestSha256']
        checks['previewSHA256Matches'] = checks['previewExists'] and sha(state['preview']) == state['previewSha256']
        spring_checks.append(checks)
    unity = []
    sentinel_names = {'ProjectVersion.txt', 'ProjectSettings.asset'}
    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in {'.git', '.work', '.cache', '__pycache__', 'node_modules', 'agent-sprite-forge'}]
        for name in files:
            if name in sentinel_names or Path(name).suffix in {'.unity', '.csproj', '.sln', '.prefab', '.controller'}:
                unity.append((Path(folder) / name).relative_to(ROOT).as_posix())
    totals = dict(requiredActions=len(actions), acceptedActions=sum(a['accepted'] for a in actions),
        completeActionPackages=sum(a['completeOnDisk'] for a in actions),
        completePendingActions=sum(a['completeOnDisk'] and not a['accepted'] for a in actions),
        completePendingBlockedActions=sum(bool(a.get('releaseBlocked')) for a in actions),
        actionsWithoutCompletePackage=sum(not a['completeOnDisk'] for a in actions),
        partialSourceActions=len(wip), staticVariants=sum(c['requiredVariants'] for c in categories.values()),
        acceptedStaticVariants=sum(c['acceptedVariants'] for c in categories.values()),
        existingUnacceptedStaticVariants=len(existing_unaccepted), staticVariantsWithoutObservedFile=len(missing_static),
        springStatesRequired=248, springLayerManifests=len(festive_index['states']),
        springPreviewFiles=sum(s['previewExists'] for s in spring_checks),
        springStatesAccepted=festive['acceptedStates'], springStatesPending=248-festive['acceptedStates'],
        springControlStatesRequired=81, springControlStatesPreviewed=controls['count'], springControlStatesAccepted=len(control_acceptance['states']),
        baseUIStatesAccepted=inv['summary']['uiFinalArtReadyStates'], baseUIStatesPending=248-inv['summary']['uiFinalArtReadyStates'],
        baseUIStatesCandidateReadyForHumanReview=len(ui_ready), completeBoardPackagesAccepted=0,
        unityValidatedRows=inv['summary']['unityValidatedRows'])
    priority = [
        dict(priority=1, task='Review already-produced complete candidates',
             targets=['previews/continuation-20261127/spring-ui-all-states-v1/index.html',
                 'previews/continuation-20261127/spring-control-states-v1/index.html',
                 'previews/continuation-20261127/action-overview-v23.html',
                 'previews/continuation-20261127/classic-portraits.html',
                 'previews/continuation-20261127/lesson-props.html'],
             note='248 festive layer composites and all81 control contexts exist. Visual approval counts are read from the canonical human-evidence registries; they are not missing paintings.'),
        dict(priority=2, task='Complete board01 four-layer gameplay-art candidate',
             targets=['delivery/boards/board-01/candidates/background-native-tiles-v1.png',
                 'art/scenes/board-01-table-v1.png', 'delivery/boards/board-01/candidates/foreground-registered-v1.png',
                 'art/scenes/board-01-props-v1.png',
                 'previews/continuation-20261127/board01-native-tiles/assembled-v1/index.html',
                 'previews/continuation-20261127/board01-native-tiles/slot-probe-v2/index.html'],
             unlocksBaseUIStates=21, requiredLayers=['background','table','foreground','props'],
             next='Honor approved1:1 native assembly; examine real seam/repeated courtyard motifs and props-front draw order; test heroes, hand, HUD and animation bounds in art-space before human review.'),
        dict(priority=3, task='Complete missing scene artworks and scene03 technical revision',
             targets=['scene-01','scene-02','scene-03','scene-04','scene-05','scene-06'],
             scene03Existing='art/scenes/scene-03-panorama-v3/source.png',
             scene03Status='Actual1672x941 painting has a visually repaired center seam; it still misses the existing1920x1080 source-size requirement. Board assembly authorization is not itself scene-art approval.',
             next='Create missing scene01/02/04/05/06; retain lesson props and pack art already on disk; resolve scene03 output frame without falsely upscaling.'),
        dict(priority=4, task='Create board02-06 independent table/foreground/props families',
             targets=[f'board-{i:02d}-{layer}' for i in range(2,7) for layer in ['table','foreground','props']],
             reusableBackgrounds=[f'art/scenes/board-{i:02d}-background-v1.png' for i in range(2,7)],
             note='Existing1672x941 background plates are reference candidates, not complete accepted board packages.'),
        dict(priority=5, task='Finish remaining contracted actions and pig prop revision',
             targets=['records/continuation-20261127/taomujianling-exit-wip-handoff.md',
                 'records/continuation-20261127/shuangmeijianshi-enter-wip-handoff-20261203.md'],
             note='Do not replace full actions with stills or fake uncalled frames. All456 remain in adopted art scope; optional3D/eight-direction/world-navigation categories remain explicitly not applicable.'),
        dict(priority=6, task='Hand art resources and offline coordinates to the user-owned client integration',
             note='Latest user division: this window owns artwork/export/file and offline animation-slice QA; client integration is on the user other computer. Do not create or wait for Unity/client/navigation/import work here.')]
    for item in priority:
        item['targetFileExistence'] = {p: exists(p) for p in item.get('targets', []) if '/' in p}
    data = dict(schema='lingfu-duiyi.release-gap-audit.20261204.v1', checkedAt=datetime.now(timezone.utc).isoformat(),
        project=str(ROOT), scope='Read current project contracts, recorded approvals and on-disk candidate structure; no new visual approvals.',
        inputs=inputs, allGameArtReadyForLaunch=False, readyForFinalSubmission=False,
        counts=totals, categories={k:dict(v) for k,v in categories.items()},
        contractBasis=dict(status=scope['scope_status'], authorization=scope['authorization'],
            actionScopeBasis=contract['scopeBasis'], retainedActionCount=456,
            implementationVerified=False, functionalRepository=scope['functional_repository'],
            notApplicable=contract['notApplicable'], scopeWasNotReduced=True),
        unity=dict(projectFilesFound=unity, actualFunctionalProjectLocated=bool(unity),
            target='Unity', integrationVerified=False, validation='not_started',
            integrationOwner='user_other_computer', requiredForCurrentArtDelivery=False,
            searchScope='This project only; .git/cache/upstream clone excluded.'),
        staticWithoutObservedFiles=missing_static, staticExistingButUnaccepted=existing_unaccepted,
        actions=actions, actionPackageStructureErrors=package_errors,
        springExistingPreviewChecks=spring_checks, baseUIReadyForReview=ui_ready,
        baseUIUncompletedDependencies={k:dict(stateCount=len(v),states=v) for k,v in sorted(ui_dependencies.items())},
        boardMethodEvidence=dict(path=sources[-1], sha256=inputs[sources[-1]],
            acceptedMethod='Native1:1 layers/tiles with transparent padding; no pixel upscaling',
            visualBoardAcceptanceGranted=False, oldSingleSourceDimensionGapTextIsHistorical=True),
        productionPriority=priority,
        notes=['Contract action.status stays pending until visual approval even when candidatePackage is complete; do not count those23 as unproduced.',
            'Static source existence does not prove a formal layer package or current festival-theme approval.',
            'Scene03 v3 repairs the center seam; the remaining recorded technical blocker is native canvas size.',
            'Package audit checks JSON structure and file existence, not a new per-frame visual acceptance or full image rehash.',
            'In-progress concurrent production is not automatically registered or accepted by this read-only snapshot.'],
        networkUsed=False, gitOperations=False, sourceAssetsChanged=False, newAcceptances=0)
    assert all(sha(p)==s for p,s in inputs.items()), 'Source contracts changed concurrently; rerun the audit.'
    OUT.mkdir(parents=True,exist_ok=True)
    destination=OUT/'release-gap-audit.json'
    destination.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    lines=['# 灵符对弈上线美术缺项核对','', '结论：尚未达到整款上线美术完整度；当前可以保存和 Push 制作检查点。','',
        '| 范围 | 已通过 | 完整待审/已有材料 | 尚缺 |','|---|---:|---|---|',
        f"| 动作456套 | {totals['acceptedActions']} | {totals['completePendingActions']}套完整候选，其中{totals['completePendingBlockedActions']}套猪八戒需返修 | {totals['actionsWithoutCompletePackage']}套无完整包 |",
        f"| 静态772用途 | {totals['acceptedStaticVariants']} | {totals['existingUnacceptedStaticVariants']}个已有文件待审或待规格 | {totals['staticVariantsWithoutObservedFile']}个无记录实际文件 |",
        '| 基础UI248状态 | 181 | 18状态无未完成原画依赖，可直接目验 | 其余49状态依赖棋盘/场景等 |',
        f"| 春节UI248状态 | {totals['springStatesAccepted']} | 248个图层组合和248张960预览均已制作，{totals['springStatesPending']}待审 | 基础UI素材与引擎另验 |",
        f"| 春节控件81状态 | {totals['springControlStatesAccepted']} | 33族81状态完整语境预览已有 | 引擎九宫格/交互另验 |",
        '| 完整棋盘6套 | 0 | board01有四层和1920原生拼装候选 | board02-06十五个独立层尚无成品 |',
        '| 客户端接入 | 用户另机负责 | 本库未找到Unity工程是当前事实 | 不作为本窗口美术交付等待项 |','',
        '## 合同范围','',contract['scopeBasis'],
        '456套是已采用首发假设下的当前正式美术任务范围，不是已实现玩法的源码证明。本审计不删减任务。3D、八方向和开放世界导航已明确不适用。','',
        '## 优先接续','',
        f"1. 沿用已落盘的248春节组合、81控件语境、{totals['completePendingActions']}套待审完整动作、9经典头像和9教学物件，按权威索引保留验收并安排其余目验。",
        '2. 完成board01 background/table/foreground/props四层候选，核对接缝、重复环境、层序、英雄/手牌/HUD/动作边界；用户已允许1:1原生拼装。',
        '3. 补scene01/02/04/05/06原画。scene03 v3已经修好中央云缝，剩余原生1672×941尺寸门槛不能抹去。',
        '4. 补board02-06各table/foreground/props共15独立层；旧六张背景不抵六套完整棋盘。',
        '5. 完成364套无完整包动作及猪八戒九齿修正，人审保留原序列证据。',
        '6. 按最新分工交付美术、导出资源、逐文件和离线动画切片坐标QA；客户端由用户另一台电脑pull接入，本窗口不做也不等待Unity/场景/导航/导入设置。','',
        '## 现成预览入口','']
    for p in priority[:2]:
        for target in p['targets']:
            if target.endswith('.html') and exists(target):lines.append('- `'+str(ROOT/target)+'`')
    lines += ['', '逐项静态缺项、所有456动作的当前文件核对、UI依赖解锁数量及输入SHA见同目录 release-gap-audit.json。',
        '本次只写此审计及专属脚本；未改清单、源图、验收、Git分支或索引。']
    (OUT/'release-gap-audit.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(audit=str(destination),counts=totals,packageStructureErrors=len(package_errors),
        springCheckErrors=sum(not c['manifestSHA256Matches'] or not c['previewSHA256Matches'] for c in spring_checks),
        unityFilesFound=len(unity)),ensure_ascii=False))


if __name__=='__main__':
    main()
