"""Record and apply the actual user reply approving the selected 56 masters."""
from datetime import datetime, timezone
from review_batch_utils import ROOT, read, write, sha
from accept_continuation_master import build_changes, apply_changes

quote='都通过'
question='请审核这一批 56 张新角色母图：E:/work/lingfu-duiyi-art/previews/continuation-20261127/master-overview.html。哪些通过、哪些需修改？本页不含已通过的上批 10 张，也不含正在修正持侧的醉葫芦仙和九转炉君；动作另审。我会继续做独立缺项。'
overview='records/continuation-20261127/master-overview.json'
batch=read(overview)
assert batch['count']==56 and len(batch['masters'])==56
assert sha(batch['page'])==batch['pageSha256']
assert set(batch['excludedEntities'])=={'collectible-f03-minion-11','collectible-f03-minion-13'}
observed=datetime.now(timezone.utc).isoformat()
entries=[]
for entry in batch['masters']:
    entity=entry['entityId']
    assert sha(entry['file'])==entry['sha256']
    evidence_name=f'records/user-reviews/20261128/{entity}-master.json'
    evidence=dict(schema='lingfu-duiyi.human-master-review.v1',entityId=entity,
        scope='static_character_master_identity_and_silhouette_only',reviewerType='human_user',
        decision='approved',explicitUserConfirmation=True,source='user_message_in_current_chat',
        userQuote=quote,userQuestion=question,sourceQuestionCallId='call_bc40ed3920444e2ebf726f2a0dc60564',
        observedAt=observed,timestampEvidence='recorded_observation_time_not_message_service_time',messageId=None,
        reviewedOverview=overview,reviewedOverviewSha256=sha(overview),
        candidate={'path':entry['file'],'sha256':entry['sha256']})
    if (ROOT/evidence_name).exists():
        assert read(evidence_name)['candidate']==evidence['candidate'] and read(evidence_name)['userQuote']==quote
    else:
        write(evidence_name,evidence)
    entries.append(dict(entityId=entity,reviewRecord=evidence_name,sha256=sha(evidence_name),candidate=evidence['candidate']))
aggregate='records/user-reviews/20261128/approved-56-masters.json'
write(aggregate,dict(recordedAt=observed,source='user_message_in_current_chat',userQuote=quote,userQuestion=question,
    reviewedOverview=overview,reviewedOverviewSha256=sha(overview),entries=entries,
    scope='Only these 56 static masters. The two excluded repairs, all action/FX/UI/NPC/pack candidates remain unapproved.'))
note='用户在本聊天审核56张分组母图页面后明确回复“都通过”；仅应用静态母图验收，动作和Unity仍独立。'
inventory=read('records/art-inventory.json')
accepted={r.get('entityId') for r in inventory['items'] if r['category']=='character-master' and r['artAcceptance']=='accepted'}
todo=[e for e in entries if e['entityId'] not in accepted]
# Preflight every selected item before changing shared acceptance data.
for entry in todo:
    build_changes(entry['entityId'],note,entry['reviewRecord'],'20261127')
print({'allSelectedPreflightPassed':len(todo),'alreadyAccepted':56-len(todo)},flush=True)
for entry in todo:
    changes,originals,result=build_changes(entry['entityId'],note,entry['reviewRecord'],'20261127')
    apply_changes(changes,originals)
    print({'acceptedStaticMaster':entry['entityId'],'newActionApprovals':0},flush=True)
print({'receivedApprovalApplied':len(todo),'selectionCount':56,'newActionApprovals':0},flush=True)
