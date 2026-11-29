"""Record the actual human reply approving the two corrected held-prop masters."""
from review_batch_utils import ROOT,read,write,sha,stamp
from accept_continuation_master import build_changes,apply_changes

quote='通过'
question='请审核最后两张角色母图的持侧修正版：E:/work/lingfu-duiyi-art/previews/continuation-20261127/master-overview-v2.html。醉葫芦仙已改为画面左抱葫芦、右举杯；九转炉君已改为画面左持杖、右摊掌，均为实际图像重绘。是否通过这两张静态母图？动作仍另审。'
overview_name='records/continuation-20261127/master-overview-v2.json';overview=read(overview_name)
assert {e['entityId'] for e in overview['masters']}=={'collectible-f03-minion-11','collectible-f03-minion-13'}
assert sha(overview['page'])==overview['pageSha256'];observed=stamp();entries=[]
for entry in overview['masters']:
    name=f'records/user-reviews/20261128/{entry["entityId"]}-master.json'
    evidence=dict(schema='lingfu-duiyi.human-master-review.v1',entityId=entry['entityId'],
        scope='static_character_master_identity_and_silhouette_only',reviewerType='human_user',decision='approved',
        explicitUserConfirmation=True,source='user_message_in_current_chat',userQuote=quote,userQuestion=question,
        sourceQuestionCallId='call_33322b1be19644a1bd68ed10e46048ee',observedAt=observed,
        timestampEvidence='recorded_observation_time_not_message_service_time',messageId=None,
        reviewedOverview=overview_name,reviewedOverviewSha256=sha(overview_name),candidate=dict(path=entry['file'],sha256=entry['sha256']))
    if (ROOT/name).exists(): assert read(name)['candidate']==evidence['candidate']
    else: write(name,evidence)
    entries.append(dict(entityId=entry['entityId'],evidence=name,sha256=sha(name),candidate=evidence['candidate']))
rows={r['entityId']:r for r in read('records/art-inventory.json')['items'] if r['category']=='character-master'}
pending=[e for e in entries if rows[e['entityId']]['artAcceptance']!='accepted']
note='用户在本聊天实际审核两张持侧修正版页面后明确回复“通过”，只采用静态母图，动作另审。'
for entry in pending: build_changes(entry['entityId'],note,entry['evidence'],'20261127')
for entry in pending:
    changes,originals,_=build_changes(entry['entityId'],note,entry['evidence'],'20261127')
    apply_changes(changes,originals)
if pending:
    write('records/user-reviews/20261128/approved-last-two-masters.json',dict(recordedAt=observed,source='user_message_in_current_chat',userQuote=quote,userQuestion=question,entries=entries,scope='Only the two corrected static masters. No action/UI/board approval.'))
print({'newApprovedMasters':len(pending),'totalSelected':2,'newActionApprovals':0})
