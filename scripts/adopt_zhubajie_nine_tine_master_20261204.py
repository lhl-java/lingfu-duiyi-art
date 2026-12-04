"""Version the approved nine-tine static master without accepting old actions."""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from PIL import Image
from accept_continuation_master import apply_changes, json_bytes

ROOT = Path(__file__).resolve().parents[1]
EID = 'classic-xiyou-zhubajie'
BASE = 'classic-expansion-20261129/zhubajie-master-v2-nine-tines'
REVIEW = 'records/user-reviews/20261204'
BRIDGE = 'records/continuation-20261204/zhubajie-master-v2'


def read(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8-sig'))


def sha(name):
    return hashlib.sha256((ROOT / name).read_bytes()).hexdigest()


def create(name, data):
    path = ROOT / name
    assert not path.exists(), name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return name


def main():
    reply_file = REVIEW + '/received-second-three-review-replies.json'
    reply = read(reply_file)['replies'][2]
    assert reply['source'] == 'user_message_in_current_chat'
    assert reply['sourceQuestionCallId'] == 'call_8465cd726daa4a23b04485fa7ec2938a'
    assert reply['questionItemId'] == '["request_user_input_async","call_8465cd726daa4a23b04485fa7ec2938a",2]'
    assert reply['userQuote'] == '九齿母图修正版通过' and reply['explicitUserConfirmation']
    assert (ROOT / (BASE + '/preview.html')).read_bytes() == (ROOT / (REVIEW + '/zhubajie-nine-tines-static-preview-snapshot.html')).read_bytes()
    package = read(BASE + '/package-manifest.json')
    source, formal = BASE + '/source.png', BASE + '/master.png'
    assert sha(source) == package['sourceSha256'] == '01374d32ebaa9d6e617f840e0e21b2b8af5580e255fb22ccbcc56e12ee1fcd7b'
    assert sha(formal) == package['masterSha256'] == '9dc92bc836c2d253659146e1c15c9459103aba3f16307ec2d80fe219af117da8'
    with Image.open(ROOT / source) as raw, Image.open(ROOT / formal) as output:
        assert raw.size == (1254,1254) and output.size == (1344,1344)
        expected = raw.copy(); expected.putalpha(expected.getchannel('A').point(lambda a: 0 if a <= 8 else a))
        padded = Image.new('RGBA', (1344,1344)); padded.paste(expected,(45,45))
        assert padded.tobytes() == output.tobytes()
    inv_file, contract_file = 'records/art-inventory.json', 'animations/action-contract.json'
    originals = {ROOT / name:(ROOT/name).read_bytes() for name in (inv_file, contract_file)}
    inventory, contract = read(inv_file), read(contract_file)
    old_inventory, old_contract = deepcopy(inventory), deepcopy(contract)
    row = next(x for x in inventory['items'] if x['id'] == 'master-' + EID)
    entity = next(x for x in contract['entities'] if x['id'] == EID)
    assert row['artAcceptance'] == 'accepted' and row['sourceDesignPath'].endswith('zhubajie-master-v1/source.png')
    pig_actions = [x for x in contract['actions'] if x['entityId'] == EID]
    assert len(pig_actions) == 5 and not any(x.get('acceptanceStatus','').startswith('passed_') for x in pig_actions)
    create(BRIDGE+'/before-master-row.json', row)
    create(BRIDGE+'/before-contract-entity.json', entity)
    create(BRIDGE+'/before-contract-actions.json', pig_actions)
    evidence_name = REVIEW + '/approved-zhubajie-nine-tine-static-master.json'
    evidence = dict(reply,schema='lingfu-duiyi.human-master-review.v1',entityId=EID,
        decision='approved',scope='static_character_master_identity_and_silhouette_only',
        receivedReply=reply_file,receivedReplySHA256=sha(reply_file),
        candidate=dict(path=formal,sha256=sha(formal)),nativeSource=dict(path=source,sha256=sha(source)),
        reviewedPreview=BASE+'/preview.html',reviewedPreviewSHA256=sha(BASE+'/preview.html'),
        observedRequiredTines=9,oldActionsAccepted=False,unityValidated=False)
    create(evidence_name, evidence)
    human = dict(status='confirmed',reviewerType='human_user',source='user_message_in_current_chat',
        evidence=evidence_name,evidenceSha256=sha(evidence_name),quote=reply['userQuote'],
        questionItemId=reply['questionItemId'],observedAt=reply['observedAt'],
        timestampEvidence=reply['timestampEvidence'],candidate=evidence['candidate'])
    gen_name, process_name, qa_name = BRIDGE+'/source-link.json', BRIDGE+'/processing.json', 'qa/continuation-20261204/classic-xiyou-zhubajie-master-v2.json'
    gen = read(source+'.generation.json')
    assert gen['file'] == source and gen['sha256'] == sha(source)
    gen.update(acceptance='accepted_static_master_visual_scope',artAcceptance='accepted',
        status='accepted_static_master_identity',userReviewConfirmed=True,
        userReview=deepcopy(human),userVisualReview=deepcopy(human),userVisualReviewPending=False,
        immutableOriginalGenerationRecord=source+'.generation.json',
        immutableOriginalGenerationRecordSHA256=sha(source+'.generation.json'))
    create(gen_name, gen)
    processing = read(formal+'.processing.json')
    processing.update(artAcceptance='accepted',status='accepted_static_master_identity',
        userReviewConfirmed=True,userReview=deepcopy(human),
        userVisualReview=deepcopy(human),userVisualReviewPending=False,
        generationRecord=gen_name,source=source,sourceNativeSize=[1254,1254],canvas=[1344,1344],
        immutableOriginalProcessingRecord=formal+'.processing.json')
    processing['derivedFrom']=[dict(path=source,sha256=sha(source),generationRecord=gen_name,generationRecordSha256=sha(gen_name))]
    create(process_name,processing)
    create(qa_name,dict(entityId=EID,assetId=row['id'],status='accepted_static_master_identity',
        artAcceptance='accepted',candidate=processing,userReview=human,userReviewConfirmed=True,
        supersededFormalMaster=old_inventory['items'][inventory['items'].index(row)]['formalOutputPath'],
        nativeUniformAlphaAnd45PaddingExact=True,requiredTines=9,reviewedCandidatePackage=BASE+'/package-manifest.json',
        oldPackageIsImmutableHistoricalSnapshot=True,oldActionsRemainBlocked=True,unityValidation='not_started'))
    common=dict(artAcceptance='accepted',acceptanceScope=evidence['scope'],userReview=deepcopy(human),
        visualReview=dict(at=reply['observedAt'],scope=evidence['scope'],humanReview=deepcopy(human)),
        userVisualReview=deepcopy(human),userVisualReviewPending=False,
        generationRecord=gen_name,generationRecordSha256=sha(gen_name),
        processingRecord=process_name,processingRecordSha256=sha(process_name),qaEvidence=[qa_name,BASE+'/qa.json'])
    row.update(deepcopy(common),sourceDesignPath=source,formalOutputPath=formal,actualOutputPath=formal,
        sha256=sha(formal),previewPath=BASE+'/preview.html',masterVersion=2,
        supersededAcceptedMaster=deepcopy(old_inventory['items'][inventory['items'].index(row)]),
        gaps=['九齿静态母图已通过；旧十齿待机/受击必须真实逐帧重绘，其他动作仍待制作','待Unity导入与显示核验'])
    variant,=row['variants'];variant.update(deepcopy(common),outputPath=formal,actualOutputPath=formal,
        sha256=sha(formal),formalFileExists=True,actualFileExists=True,masterVersion=2)
    approved=deepcopy(entity['approvedMaster']);approved.update(file=formal,sha256=sha(formal),source=source,
        sourceSha256=sha(source),generationRecord=gen_name,generationRecordSha256=sha(gen_name),
        processingRecord=process_name,processingRecordSha256=sha(process_name),qaRecord=qa_name,
        originalPackageManifest=BASE+'/package-manifest.json',originalPackageManifestSha256=sha(BASE+'/package-manifest.json'),
        userReview=deepcopy(human),masterVersion=2,requiredTines=9)
    entity.update(approvedMaster=deepcopy(approved),identityEvidence=qa_name,masterVersion=2)
    for action in pig_actions:
        action['approvedMaster']=deepcopy(approved)
        action['masterRevisionRecord']=evidence_name
    assert [x for x in inventory['items'] if x.get('entityId')!=EID] == [x for x in old_inventory['items'] if x.get('entityId')!=EID]
    assert [x for x in contract['actions'] if x['entityId']!=EID] == [x for x in old_contract['actions'] if x['entityId']!=EID]
    assert sum(x.get('acceptanceStatus','').startswith('passed_') for x in contract['actions']) == 92
    changes={ROOT/inv_file:json_bytes(inventory,originals[ROOT/inv_file]),ROOT/contract_file:json_bytes(contract,originals[ROOT/contract_file])}
    apply_changes(changes,originals)
    print(json.dumps(dict(entityId=EID,approvedStaticMaster=formal,requiredTines=9,
        masterCountUnchanged=90,actionsNewlyApproved=0,completeActionsAccepted=92,oldVersionFilesPreserved=True)))


if __name__ == '__main__':
    main()
