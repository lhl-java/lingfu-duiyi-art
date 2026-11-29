"""Apply the actual user's approval of the exact 28 reviewed FX packages."""
import hashlib,json
from copy import deepcopy
from pathlib import Path
from review_batch_utils import ROOT,read,write,sha,stamp
from check_user_review_batch import check_animation

quote='全部通过'
question='请审核这 28 套新特效的逐帧／明暗实速预览：E:/work/lingfu-duiyi-art/previews/continuation-20261127/fx-overview.html。哪些通过、哪些需修改？本次包含抽牌循环 v2，已通过的 fx006/008 不在内；只审核这 28 套特效，不含角色动作、棋盘或 UI。'
overview_name='records/continuation-20261127/fx-overview.json';overview=read(overview_name)
assert overview['count']==28 and sha(overview['page'])==overview['pageSha256']
inventory=read('records/art-inventory.json');rows={r['id']:r for r in inventory['items']}
contract_before=sha('animations/action-contract.json');observed=stamp();prepared=[];evidence_entries=[]
def sequence_digest(manifest):
    values={k:manifest.get(k) for k in ('assetId','sourceNativeCanvas','nativeCellCanvas','frameCanvas','atlas','atlasSha256','atlasCanvas','frameCount','frames','durationsMs','totalDurationMs','loop','blend','pivotNormalized','coordinateOrigin')}
    return hashlib.sha256(json.dumps(values,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')).hexdigest()
for entry in overview['fx']:
    row=rows[entry['id']]
    assert row['category']=='fx-sequence'
    if row['artAcceptance']=='accepted': continue
    assert sha(entry['animation'])==entry['animationSha256']
    check_animation(entry)
    manifest=read(entry['animation']);variant,=row['variants']
    assert manifest['assetId']==entry['id'] and manifest['loop']==row['animation']['loop']
    assert manifest['atlas']==variant['actualOutputPath'] and sha(manifest['atlas'])==variant['sha256']==manifest['atlasSha256']
    archive=f'records/user-reviews/20261128/fx-manifests/{entry["id"]}-before-approval.json'
    target=ROOT/archive;target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists(): assert sha(archive)==entry['animationSha256']
    else: target.write_bytes((ROOT/entry['animation']).read_bytes())
    evidence_name=f'records/user-reviews/20261128/{entry["id"]}-sequence.json'
    evidence=dict(schema='lingfu-duiyi.human-FX-sequence-review.v1',assetId=entry['id'],reviewerType='human_user',
        decision='approved',explicitUserConfirmation=True,source='user_message_in_current_chat',userQuote=quote,userQuestion=question,
        sourceQuestionCallId='call_399cc29b11b548a18202d2dd27022c31',observedAt=observed,
        timestampEvidence='recorded_observation_time_not_message_service_time',messageId=None,
        scope='exact_rendered_FX_frames_order_timings_alpha_light_dark_and_loop_visuals_only_not_character_motion_UI_board_or_Unity',
        candidate=dict(path=manifest['atlas'],sha256=manifest['atlasSha256']),reviewedOverview=overview_name,
        reviewedOverviewSha256=sha(overview_name),reviewedManifestArchive=archive,reviewedManifestSha256=entry['animationSha256'],
        reviewedSequenceSha256=sequence_digest(manifest))
    if (ROOT/evidence_name).exists():
        assert read(evidence_name)['candidate']==evidence['candidate'] and read(evidence_name)['reviewedSequenceSha256']==evidence['reviewedSequenceSha256']
    else: write(evidence_name,evidence)
    review=dict(status='confirmed',reviewerType='human_user',source='user_message_in_current_chat',quote=quote,
        evidence=evidence_name,evidenceSha256=sha(evidence_name),observedAt=read(evidence_name)['observedAt'],
        candidate=evidence['candidate'],reviewedSequenceSha256=evidence['reviewedSequenceSha256'],scope=evidence['scope'])
    prepared.append((entry,row,variant,manifest,review,evidence))
    evidence_entries.append(dict(assetId=entry['id'],evidence=evidence_name,sha256=sha(evidence_name),candidate=evidence['candidate']))
print({'allFXPreflightPassed':len(prepared),'alreadyAccepted':28-len(prepared)},flush=True)
for entry,row,variant,manifest,review,evidence in prepared:
    source=manifest['source'];generation=read(source['generationRecord'])
    generation.update(acceptance='source_for_user_accepted_FX_sequence',artAcceptance='accepted_rendered_sequence_source_scope',
        userReview=deepcopy(review),userVisualReviewPending=False,acceptanceScope=review['scope'])
    write(source['generationRecord'],generation)
    source['generationRecordSha256']=sha(source['generationRecord'])
    manifest.update(artAcceptance='accepted',userReviewConfirmed=True,userReview=deepcopy(review),acceptanceScope=review['scope'],
        loopContractResolved=True,loopSeamUserReview='confirmed_by_user' if manifest['loop'] else 'not_applicable',warningsRecordedBeforeUserApproval=True)
    if manifest.get('loopGeometryObservation'):
        manifest['loopGeometryObservation']['phase4ToPhase1UserReview']='confirmed_by_user' if manifest['loop'] else 'not_applicable'
    assert sequence_digest(manifest)==evidence['reviewedSequenceSha256'],'Approval must not alter actual frame pixels/order/rects/timing/loop'
    base=(ROOT/entry['animation']).parent
    for sidecar in base.rglob('*.processing.json'):
        data=read(sidecar)
        if data.get('file') and data.get('sha256'): assert sha(data['file'])==data['sha256']
        for dependency in data.get('derivedFrom',[]):
            if dependency.get('generationRecord')==source['generationRecord']:
                dependency['generationRecordSha256']=source['generationRecordSha256']
        data.update(artAcceptance='accepted',userReview=deepcopy(review),userVisualReviewPending=False,acceptanceScope=review['scope'])
        write(sidecar,data)
    write(entry['animation'],manifest)
    qa=read(entry['qaRecord'])
    qa.update(artAcceptance='accepted',status='accepted',userReviewConfirmed=True,userReview=deepcopy(review),
        animationSha256=sha(entry['animation']),loopContractResolved=True,
        loopSeamUserReview=manifest['loopSeamUserReview'],warningsRecordedBeforeUserApproval=True,
        preUserReviewLimits=qa.get('limits',[]),limits=['Unity runtime/blend/trigger validation remains separate.','Original source color profile remains unverified.'])
    write(entry['qaRecord'],qa)
    if row['formalOutputPath']!=manifest['atlas']:
        row.setdefault('originalFormalOutputPath',row['formalOutputPath']);row['formalOutputPath']=manifest['atlas']
        variant.setdefault('originalOutputPath',variant['outputPath']);variant['outputPath']=manifest['atlas']
    row.update(artAcceptance='accepted',acceptanceScope=review['scope'],userVisualReviewPending=False,
        userReview=deepcopy(review),gaps=['待Unity混合、触发时序与设备显示验证；特效序列美术已获用户确认'])
    variant.update(artAcceptance='accepted',acceptanceScope=review['scope'],userVisualReviewPending=False,userReview=deepcopy(review))
    if row['animation'].get('candidatePackage'):
        row['animation']['reviewedCandidatePackage']=row['animation'].pop('candidatePackage')
    row['animation']['acceptedPackage']=dict(manifestPath=entry['animation'],sha256=sha(entry['animation']),
        frameCount=manifest['frameCount'],durationsMs=manifest['durationsMs'],totalDurationMs=manifest['totalDurationMs'],
        loop=manifest['loop'],userReview=deepcopy(review),reviewedSequenceSha256=evidence['reviewedSequenceSha256'])
inventory['updatedAt']=stamp();write('records/art-inventory.json',inventory)
aggregate='records/user-reviews/20261128/approved-28-fx-sequences.json'
if prepared:
    write(aggregate,dict(recordedAt=observed,source='user_message_in_current_chat',userQuote=quote,userQuestion=question,
        entries=evidence_entries,scope='Only these 28 complete rendered FX sequences; character actions, UI, boards and Unity are separate.'))
else: assert len(read(aggregate)['entries'])==28
assert sha('animations/action-contract.json')==contract_before
print({'receivedFXApprovalsApplied':len(prepared),'newCharacterActionApprovals':0,'pixelOrTimingChanges':False},flush=True)
