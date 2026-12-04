"""Register two received human visual approvals without altering source pixels."""
import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REVIEW = 'records/user-reviews/20261204'
REC = 'records/continuation-20261127'
UI_INDEX = REC + '/spring-ui-all-states-v1/index-v1.json'
CONTROL_REVIEW = REC + '/spring-control-states-v1/review-v1.json'
UI_REG = 'records/ui-spring-theme-acceptance.json'
CONTROL_REG = 'records/ui-spring-control-state-acceptance.json'
QA = 'qa/continuation-20261204/spring-visual-acceptance-registration.json'
UI_PROOF = REVIEW + '/approved-remaining-240-spring-ui-compositions.json'
CONTROL_PROOF = REVIEW + '/approved-81-spring-control-context-states.json'
CALL = 'call_0da9c4d6293d40f6bfcf6afcabba1f76'


def read(rel):
    return json.loads((ROOT / rel).read_text(encoding='utf-8-sig'))


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def rawjson(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def write(rel, value, replace=False):
    path = (ROOT / rel).resolve()
    assert path.is_relative_to(ROOT) and not path.is_symlink()
    content = value if isinstance(value, bytes) else rawjson(value)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and not replace:
        assert path.read_bytes() == content, 'A different immutable record already exists: ' + rel
        return
    temporary = path.with_name(path.name + '.spring-registration-tmp')
    assert not temporary.exists()
    temporary.write_bytes(content)
    temporary.replace(path)


def verify():
    ui, control = read(UI_REG), read(CONTROL_REG)
    assert len(ui['states']) == ui['acceptedStates'] == 248
    assert len(control['states']) == control['acceptedStates'] == 81
    protected = {}
    for registry, key in [(ui, 'screens'), (control, 'controls')]:
        for identifier, entry in registry['states'].items():
            assert sha(entry['file']) == entry['sha256']
            assert sha(entry['evidence']) == entry['evidenceSha256']
            proof = read(entry['evidence'])
            assert proof['source'] == 'user_message_in_current_chat' and proof['explicitUserConfirmation'] is True
            assert any(x['id'] == identifier and x['file'] == entry['file'] and x['sha256'] == entry['sha256'] for x in proof[key])
            protected[entry['file']] = entry['sha256']
    return protected


def main():
    if (ROOT / QA).exists():
        old = read(QA)
        protected = verify()
        assert old['errors'] == [] and old['acceptedSpringCompositions'] == 248 and old['acceptedSpringControlContexts'] == 81
        print(json.dumps(dict(alreadyRegistered=True, acceptedSpringCompositions=248, acceptedSpringControlContexts=81,
            acceptedSourceFilesRechecked=len(protected), noPixelsChanged=True)))
        return
    replies_name = REVIEW + '/received-three-review-replies.json'
    replies = read(replies_name)['replies']
    ui_reply, control_reply = copy.deepcopy(replies[1]), copy.deepcopy(replies[2])
    for index, reply, quote in [(1, ui_reply, '其余240个春节组合全部通过'), (2, control_reply, '81个视觉状态全部通过')]:
        assert reply['source'] == 'user_message_in_current_chat' and reply['explicitUserConfirmation'] is True
        assert reply['sourceQuestionCallId'] == CALL and reply['userQuote'] == quote
        assert json.loads(reply['questionItemId']) == ['request_user_input_async', CALL, index]
    request = read(REVIEW + '/pending-review-request.json')
    ui_request = next(x for x in request['items'] if x['id'] == 'remaining-spring-ui-compositions')
    control_request = next(x for x in request['items'] if x['id'] == 'spring-control-contexts')
    for entry in [ui_request, control_request]:
        assert sha(entry['previewProjectPath']) == entry['previewSHA256'] == sha(entry['snapshot'])
    before = REVIEW + '/spring-visual-registration-before'
    old_ui_path = before + '/' + UI_REG
    old_ui = read(old_ui_path) if (ROOT / old_ui_path).exists() else read(UI_REG)
    assert len(old_ui['states']) == old_ui['acceptedStates'] == 8
    index, controls = read(UI_INDEX), read(CONTROL_REVIEW)
    assert len(index['states']) == 248 and len(controls['states']) == controls['count'] == 81
    states = {s['id']:s for s in index['states']}
    assert len(states) == 248 and set(old_ui['states']).issubset(states)
    pending = [s for s in index['states'] if s['id'] not in old_ui['states']]
    assert len(pending) == 240
    snapshots = {
        old_ui_path: (ROOT / UI_REG).read_bytes() if not (ROOT / old_ui_path).exists() else (ROOT / old_ui_path).read_bytes(),
        before + '/' + UI_INDEX: (ROOT / UI_INDEX).read_bytes(),
        before + '/' + CONTROL_REVIEW: (ROOT / CONTROL_REVIEW).read_bytes(),
    }
    source_hashes = {}
    def check(rel, expected):
        assert sha(rel) == expected, 'Approved input differs: ' + rel
        source_hashes[rel] = expected
    screens = []
    for state in pending:
        check(state['preview'], state['previewSha256'])
        check(state['layerManifest'], state['layerManifestSha256'])
        manifest = read(state['layerManifest'])
        assert manifest['id'] == state['id'] and manifest['compositeRGBAPixelSha256'] == state['compositeRGBAPixelSha256']
        for source in [manifest['base'], manifest['ornament']] + ([manifest['mask']] if manifest['maskAppliedToOrnamentRGB'] else []):
            check(source['file'], source['sha256'])
        check(manifest['base']['layout'], manifest['base']['layoutSha256'])
        screens.append(dict(id=state['id'], file=state['preview'], sha256=state['previewSha256'],
            artifactKind='reviewed960_preview_of_exact1920_layer_composition',
            reviewedPreviewCanvas=[960,540], compositionCanvas=[1920,1080],
            layerManifest=state['layerManifest'], layerManifestSha256=state['layerManifestSha256'],
            compositeRGBAPixelSha256=state['compositeRGBAPixelSha256'],
            base=copy.deepcopy(manifest['base']), ornament=dict(file=manifest['ornament']['file'],sha256=manifest['ornament']['sha256']),
            mask=copy.deepcopy(manifest['mask']), baseArtAcceptance=state['baseArtAcceptance'],
            uncompletedNativeArtDependencies=state['uncompletedNativeArtDependencies'],
            sourceIndexSnapshot=before+'/'+UI_INDEX, sourceIndexSnapshotSha256=sha(UI_INDEX)))
    control_entries = []
    for state in controls['states']:
        check(state['file'], state['sha256'])
        control_entries.append(dict(id=state['id'],file=state['file'],sha256=state['sha256'],
            familyId=state['familyId'],state=state['state'],nativeCanvas=state['nativeCanvas'],
            sourceReviewSnapshot=before+'/'+CONTROL_REVIEW,sourceReviewSnapshotSha256=sha(CONTROL_REVIEW),
            sourcePixelsChanged=False, scope='visual_context_only_not_input_business_or_Unity'))
    ui_proof = dict(ui_reply, schema='lingfu-duiyi.spring-composition-human-review.v1',
        quote=ui_reply['userQuote'], receivedReply=replies_name, receivedReplySha256=sha(replies_name),
        reviewedPreview=ui_request['previewProjectPath'],reviewedPreviewSha256=ui_request['previewSHA256'],
        reviewedPreviewSnapshot=ui_request['snapshot'],reviewedIndexSnapshot=before+'/'+UI_INDEX,
        reviewedIndexSnapshotSha256=sha(UI_INDEX),screens=screens,acceptedNewCompositions=240,
        preservedEarlierCompositions=8,scope='Only exact festive decoration compositions; underlying scenes/boards/baseUI/functions/Unity separately unaccepted.',
        sourcePixelsChanged=False,newImageGeneration=0,wholeGameArtComplete=False,unityValidation='not_started')
    control_proof = dict(control_reply,schema='lingfu-duiyi.spring-control-context-human-review.v1',
        quote=control_reply['userQuote'],receivedReply=replies_name,receivedReplySha256=sha(replies_name),
        reviewedPreview=control_request['previewProjectPath'],reviewedPreviewSha256=control_request['previewSHA256'],
        reviewedPreviewSnapshot=control_request['snapshot'],reviewedRecordSnapshot=before+'/'+CONTROL_REVIEW,
        reviewedRecordSnapshotSha256=sha(CONTROL_REVIEW),controls=control_entries,
        scope='Only81 exact control visual states in festive context; no runtime nine-slice,input,business orUnity approval.',
        acceptedContexts=81,families=33,sourcePixelsChanged=False,newControlPaintings=0,
        wholeGameArtComplete=False,unityValidation='not_started')
    ui_proof_sha = hashlib.sha256(rawjson(ui_proof)).hexdigest()
    control_proof_sha = hashlib.sha256(rawjson(control_proof)).hexdigest()
    ui = copy.deepcopy(old_ui)
    for screen in screens:
        ui['states'][screen['id']] = dict(status='accepted_festive_composition_art',file=screen['file'],sha256=screen['sha256'],
            evidence=UI_PROOF,evidenceSha256=ui_proof_sha,reviewedRecord=before+'/'+UI_INDEX,reviewedRecordSha256=sha(UI_INDEX),
            layerManifest=screen['layerManifest'],layerManifestSha256=screen['layerManifestSha256'],
            compositeRGBAPixelSha256=screen['compositeRGBAPixelSha256'],artifactKind=screen['artifactKind'])
    ui.update(updatedAt=ui_reply['observedAt'],acceptedStates=248,allUIThemeArtComplete=True,
        allBaseUIArtComplete=False,allGameArtComplete=False,completionScope='festive_composition_art_only',
        sourcePixelChanges=0,latestHumanReview=UI_PROOF)
    assert all(ui['states'][k] == v for k,v in old_ui['states'].items())
    control_registry = dict(schema='lingfu-duiyi.spring-control-context-acceptance-index.v1',
        updatedAt=control_reply['observedAt'],requiredStates=81,acceptedStates=81,families=33,
        theme='daoist-q-spring-festival',scope=control_proof['scope'],
        states={c['id']:dict(status='accepted_festive_control_context_art',file=c['file'],sha256=c['sha256'],
            evidence=CONTROL_PROOF,evidenceSha256=control_proof_sha,
            reviewedRecord=before+'/'+CONTROL_REVIEW,reviewedRecordSha256=sha(CONTROL_REVIEW)) for c in control_entries},
        allControlContextVisualArtComplete=True,inputInteractionValidated=False,runtimeNineSliceValidated=False,
        unityValidation='not_started',allGameArtComplete=False)
    accepted_index = copy.deepcopy(index)
    accepted_index.update(schema='lingfu-duiyi.spring-ui-accepted-composition-index.v1',
        acceptanceRecordedAt=ui_reply['observedAt'],canonicalAcceptanceIndex=UI_REG,
        immutableSourceIndex=before+'/'+UI_INDEX,immutableSourceIndexSha256=sha(UI_INDEX),
        latestHumanReview=UI_PROOF,unmodifiedSourceLayerManifestsRemainHistorical=True)
    for collection in [accepted_index['states']]+[g['states'] for g in accepted_index['systems']]:
        for state in collection:
            entry=ui['states'][state['id']]
            state['themeArtAcceptance']='accepted_festive_composition_art'
            state['humanAcceptance']=copy.deepcopy(entry)
    accepted_index['counts'].update(themePending=0,themeAccepted=248,themeNewlyAccepted=240)
    accepted_index['newHumanApprovals']=240
    accepted_control = copy.deepcopy(controls)
    accepted_control.update(schema='lingfu-duiyi.spring-control-accepted-context-review.v1',
        acceptedAt=control_reply['observedAt'],userReviewStatus='confirmed',canonicalAcceptanceIndex=CONTROL_REG,
        immutableSourceReview=before+'/'+CONTROL_REVIEW,immutableSourceReviewSha256=sha(CONTROL_REVIEW),
        humanReview=CONTROL_PROOF,visualStatesAccepted=81,inputInteractionValidated=False,runtimeNineSliceValidated=False)
    for state in accepted_control['states']:
        state.update(springContextAcceptance='accepted_festive_control_context_art',
            humanAcceptance=copy.deepcopy(control_registry['states'][state['id']]))
    for rel, content in snapshots.items():write(rel,content)
    for rel, content in [(UI_PROOF,ui_proof),(CONTROL_PROOF,control_proof)]:write(rel,content)
    write(UI_REG,ui,replace=True)
    write(CONTROL_REG,control_registry,replace=(ROOT/CONTROL_REG).exists())
    write(REC+'/spring-ui-all-states-v1/index-accepted-20261204.json',accepted_index)
    write(REC+'/spring-control-states-v1/review-accepted-20261204.json',accepted_control)
    protected=verify()
    assert all(sha(p)==s for p,s in source_hashes.items())
    qa=dict(schema='lingfu-duiyi.spring-visual-acceptance-registration.v1',
        checkedAt=datetime.now(timezone.utc).isoformat(),sourceReplies=replies_name,sourceRepliesSha256=sha(replies_name),
        acceptedSpringCompositions=248,newlyAcceptedSpringCompositions=240,preservedEarlierCompositions=8,
        acceptedSpringControlContexts=81,controlFamilies=33,sourceInputHashesChecked=len(source_hashes),
        acceptedSourceFilesRechecked=len(protected),sourceInputHashes=source_hashes,errors=[],
        immutableSourceIndexSha256=sha(UI_INDEX),immutableControlReviewSha256=sha(CONTROL_REVIEW),
        sourcePNGChanges=0,newImageGeneration=0,baseUIAcceptanceChanged=False,
        underlyingSceneBoardAcceptanceChanged=False,inputInteractionValidated=False,unityValidation='not_started',
        allGameArtComplete=False,gitOperations=False)
    write(QA,qa)
    print(json.dumps(dict(acceptedSpringCompositions=248,newCompositions=240,acceptedSpringControlContexts=81,
        sourceInputHashesChecked=len(source_hashes),errors=0,sourcePNGChanges=0,qa=QA)))


if __name__=='__main__':
    main()
