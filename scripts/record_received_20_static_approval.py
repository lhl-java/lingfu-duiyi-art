"""Apply the actual human approval of the exact 12 NPC and 8 pack states."""
from copy import deepcopy
from PIL import Image
from review_batch_utils import ROOT, read, write, sha, stamp
from check_user_review_batch import check_animation

quote='审核通过'
question='请审核这一批 20 张静态状态：NPC 四位×三表情（E:/work/lingfu-duiyi-art/previews/continuation-20261127/npc-portraits.html），以及四种牌包×封口/开壳（E:/work/lingfu-duiyi-art/previews/continuation-20261127/pack-states.html）。哪些通过、哪些需修改？这次只审核这 20 张静态图，不包含动作或特效。'
items=read('records/continuation-20261127/review-npc-items.json')['props']+read('records/continuation-20261127/review-prop-items.json')['props']
assert len(items)==20 and len({e['id'] for e in items})==20
assert sum(e['id'].startswith('npc-') for e in items)==12 and sum(e['id'].startswith('pack-') for e in items)==8
inventory=read('records/art-inventory.json'); rows={r['id']:r for r in inventory['items']}
contract_before=sha('animations/action-contract.json')
observed=stamp(); evidence_entries=[]; prepared=[]
for entry in items:
    rid,state=entry['id'].split('::'); row=rows[rid]
    variant=next(v for v in row['variants'] if v['state']==state)
    assert sha(entry['file'])==entry['sha256']==variant['sha256']
    assert variant['actualOutputPath']==entry['file']
    if variant['artAcceptance']=='accepted':
        continue
    check_animation(entry)
    processing_name=entry['file']+'.processing.json'; processing=read(processing_name)
    generation_name=processing['generationRecord']; generation=read(generation_name)
    assert processing['canvas']==[768,896] and processing['sourceNativeSize']==[1254,1254]
    assert processing['sourceScale']==768/1254 and processing['sourceOffset']==[0,64]
    with Image.open(ROOT/processing['source']) as source,Image.open(ROOT/entry['file']) as formal:
        small=source.convert('RGBa').resize((768,768),Image.Resampling.LANCZOS).convert('RGBA')
        expected=Image.new('RGBA',(768,896)); expected.paste(small,(0,64))
        assert expected.tobytes()==formal.tobytes()
    evidence_name=f'records/user-reviews/20261128/{rid}-{state}.json'
    evidence=dict(schema='lingfu-duiyi.human-static-use-case-review.v1',assetId=rid,variantId=entry['id'],
        reviewerType='human_user',decision='approved',explicitUserConfirmation=True,source='user_message_in_current_chat',
        userQuote=quote,userQuestion=question,sourceQuestionCallId='call_b467afd1016b4c0a90ffe0397d384e7f',
        observedAt=observed,timestampEvidence='recorded_observation_time_not_message_service_time',messageId=None,
        scope='these_static_NPC_portrait_or_pack_states_only',candidate={'path':entry['file'],'sha256':entry['sha256']})
    if (ROOT/evidence_name).exists():
        assert read(evidence_name)['candidate']==evidence['candidate'] and read(evidence_name)['userQuote']==quote
    else: write(evidence_name,evidence)
    review=dict(status='confirmed',reviewerType='human_user',source='user_message_in_current_chat',
        evidence=evidence_name,evidenceSha256=sha(evidence_name),quote=quote,observedAt=read(evidence_name)['observedAt'],
        candidate=evidence['candidate'],scope=evidence['scope'])
    prepared.append((entry,row,variant,processing_name,processing,generation_name,generation,review))
    evidence_entries.append(dict(variantId=entry['id'],evidence=evidence_name,sha256=sha(evidence_name),candidate=evidence['candidate']))
print({'allSelectedPreflightPassed':len(prepared),'alreadyAccepted':20-len(prepared)},flush=True)
for entry,row,variant,pname,processing,gname,generation,review in prepared:
    generation.update(acceptance='accepted_static_use_case_visual_scope',userReview=deepcopy(review),
        userVisualReview=deepcopy(review),userVisualReviewPending=False,
        acceptanceScope='static_NPC_portrait_or_pack_state_only_not_motion_FX_UI_or_Unity')
    write(gname,generation)
    processing.update(artAcceptance='accepted',userReview=deepcopy(review),userVisualReviewPending=False,
        acceptanceScope=generation['acceptanceScope'])
    for dependency in processing['derivedFrom']:
        if dependency.get('generationRecord')==gname:
            dependency['generationRecordSha256']=sha(gname)
    write(pname,processing)
    variant.update(artAcceptance='accepted',acceptanceScope=generation['acceptanceScope'],
        userReview=deepcopy(review),userVisualReviewPending=False)
    qa=read(entry['qaRecord'])
    if row['id'].startswith('npc-'):
        qa.update(artAcceptance='accepted',userVisualReviewStatus='confirmed',userReview=deepcopy(review))
    else:
        for state_entry in qa['states']:
            if state_entry['id']==entry['id']:
                state_entry.update(status='accepted',userReview=deepcopy(review))
        if all(e['status']=='accepted' for e in qa['states']):
            qa.update(artAcceptance='accepted',userVisualReviewStatus='confirmed')
    write(entry['qaRecord'],qa)
for rid in {e['id'].split('::')[0] for e in items}:
    row=rows[rid]
    if all(v['artAcceptance']=='accepted' for v in row['variants']):
        row.update(artAcceptance='accepted',acceptanceScope='static_NPC_portraits_or_pack_states_only',
            userVisualReviewPending=False,userReview=dict(status='confirmed',reviewerType='human_user',
                source='user_message_in_current_chat',quote=quote,variantEvidence=[v['userReview']['evidence'] for v in row['variants']]),
            gaps=['静态用途已获用户确认；动作、特效及Unity分别验收'])
inventory['updatedAt']=stamp(); write('records/art-inventory.json',inventory)
aggregate='records/user-reviews/20261128/approved-20-static-states.json'
if prepared:
    write(aggregate,dict(recordedAt=observed,source='user_message_in_current_chat',userQuote=quote,
        userQuestion=question,entries=evidence_entries,
        scope='Only the 12 NPC portrait states and 8 pack states. No character-motion/FX/UI/Unity approval.'))
else:
    assert len(read(aggregate)['entries'])==20
assert sha('animations/action-contract.json')==contract_before
print({'receivedStaticApprovalsApplied':len(prepared),'newActionApprovals':0,'newFXApprovals':0,'pixelFilesChanged':False},flush=True)
