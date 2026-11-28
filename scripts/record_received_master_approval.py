"""Record the user's received approval of the exact ten 11/11 candidates."""
from datetime import datetime, timezone
from pathlib import Path
import subprocess
from review_batch_utils import ROOT, read, write, sha

# This exact reply was received through request_user_input_async in this chat.
quote = '这10张母图全部通过'
question = '请审核当前汇总预览中的上批10张母图（青竹剑客至藏锋老道）：E:/work/lingfu-duiyi-art/previews/continuation-20261127/index.html。哪些可以通过，哪些需要修改？我会继续制作其他独立缺项。'
recorded_at = datetime.now(timezone.utc).isoformat()
entries = []
for number in range(2, 12):
    entity = f'collectible-f01-minion-{number:02d}'
    qa = read(f'qa/continuation-20261111/{entity}-master.json')
    candidate = qa['candidate']
    path = f'records/user-reviews/20261128/{entity}-master.json'
    evidence = dict(schema='lingfu-duiyi.human-master-review.v1', entityId=entity,
        scope='static_character_master_identity_and_silhouette_only', reviewerType='human_user',
        decision='approved', explicitUserConfirmation=True, source='user_message_in_current_chat',
        userQuote=quote, userQuestion=question, sourceQuestionCallId='call_45f15c0705a0412fab6974ce520ab239',
        observedAt=recorded_at, timestampEvidence='recorded_observation_time_not_message_service_time',
        messageId=None, candidate={'path':candidate['file'], 'sha256':candidate['sha256']})
    if (ROOT / path).exists():
        assert read(path)['candidate'] == evidence['candidate'] and read(path)['userQuote'] == quote
    else:
        write(path, evidence)
    entries.append({'entityId':entity, 'reviewRecord':path, 'sha256':sha(path), 'candidate':evidence['candidate']})
write('records/user-reviews/20261128/approved-ten-masters.json', dict(recordedAt=recorded_at,
    source='user_message_in_current_chat', userQuote=quote, userQuestion=question, entries=entries,
    scope='Only the ten static masters f01-02 through f01-11. Other candidates/actions/FX/UI remain unapproved.'))
print({'receivedApprovalRecorded':len(entries), 'userQuote':quote, 'newActionApprovals':0})
