"""Apply a real human reply bound to an exact complete-action snapshot."""
from copy import deepcopy
from PIL import Image
from review_batch_utils import ROOT,read,write,sha,stamp,rel
from check_user_review_batch import check_animation
from motion_review_utils import media_path,sequence_digest
from accept_continuation_master import json_bytes,apply_changes
from action_review_metadata import synchronize_review_aliases

import argparse
import re
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--human-review',required=True,help='Actual received human reply bound to one immutable action overview')
args=parser.parse_args()
receipt_name=rel(ROOT/args.human_review);receipt=read(receipt_name)
assert receipt['source']=='user_message_in_current_chat' and receipt['reviewerType']=='human_user'
assert receipt['decision']=='approved_all_actions_in_exact_snapshot' and receipt['explicitUserConfirmation'] is True
assert re.fullmatch(r'[a-z0-9_-]+',receipt['id'])
quote=receipt['userQuote'];question=receipt['userQuestion']
assert quote.strip() and question.strip() and receipt['sourceQuestionCallId'].startswith('call_')
overview_name=receipt['reviewedOverview'];overview=read(overview_name)
assert sha(overview_name)==receipt['reviewedOverviewSha256']
assert overview['count']==len(overview['actions'])==receipt['actionCount']>0
assert sha(overview['page'])==overview['pageSha256']==receipt['reviewedPageSha256']
review_dir=rel((ROOT/receipt_name).parent)
assert re.fullmatch(r'records/user-reviews/\d{8}',review_dir)
inventory=read('records/art-inventory.json');rows={r['id']:r for r in inventory['items']}
contract_name='animations/action-contract.json';contract=read(contract_name);actions={a['id']:a for a in contract['actions']}
old_passed={a['id']:deepcopy(a) for a in contract['actions'] if a.get('acceptanceStatus','').startswith('passed_')}
observed=stamp();originals={};changes={};evidence_entries=[];approved=[]
def queue(name,data):
    path=ROOT/name if isinstance(name,str) else name
    path=path.resolve();assert path.is_relative_to(ROOT)
    originals.setdefault(path,path.read_bytes());changes[path]=json_bytes(data,originals[path])
for entry in overview['actions']:
    action=actions[entry['id']]
    if action.get('acceptanceStatus','').startswith('passed_'): continue
    assert sha(entry['animation'])==entry['animationSha256']
    check_animation(entry);manifest=read(entry['animation'])
    assert manifest['entityId']==action['entityId'] and manifest['actionId']==action['actionId']
    master=rows[action['masterAssetId']];assert master['artAcceptance']=='accepted'
    variant,=master['variants']
    assert manifest['approvedMaster']==dict(file=variant['actualOutputPath'],sha256=variant['sha256'])
    assert sha(manifest['approvedMaster']['file'])==manifest['approvedMaster']['sha256']
    assert manifest['motionSource']=='direct_ai_drawn_2d_keyframes' and manifest['exportCanvasSize']==[1344,1344]
    assert len(manifest['frames'])==manifest['frameCount'] and len(set(f['source']['sha256'] for f in manifest['frames']))==manifest['frameCount']
    for frame in manifest['frames']:
        source=frame['source'];generation=read(source['generationRecord'])
        assert any(r['path'] in {variant['actualOutputPath'],master['sourceDesignPath']} and sha(r['path'])==r['sha256'] for r in generation['references'])
        processing=read(rel(media_path(entry['animation'],frame['file']))+'.processing.json')
        assert processing['sourceScale']==1 and processing['sourceOffset']==[45,45]
        assert 'upscaled' not in processing or processing['upscaled'] is False
        with Image.open(ROOT/source['path']) as raw,Image.open(media_path(entry['animation'],frame['file'])) as formal:
            assert raw.size==(1254,1254) and raw.mode=='RGBA'
            image=raw.copy()
            operation=processing.get('operation','')
            if operation=='uniform45px_transparent_padding_only_no_native_pixel_change':
                assert processing.get('alphaCleanupChangedPixelCount')==0
            else:
                assert operation in {
                    'alpha_le8_cleanup_then_uniform45px_padding_no_scaling_no_perframe_registration',
                    'alpha_le8_cleanup_then_uniform45px_transparent_padding_no_scale_or_per_frame_fit',
                    'uniform_alpha_le8_cleanup_then45px_transparent_padding_only_no_fit_shift_scale',
                    'uniform_alpha_le8_cleanup_then45px_transparent_padding_only',
                    'uniform_alpha_le8_cleanup_then45px_padding_only_no_fit_shift_scale',
                }, 'Unknown declared native-alpha operation'
                image.putalpha(image.getchannel('A').point(lambda p:0 if p<=8 else p))
            expected=Image.new('RGBA',(1344,1344));expected.paste(image,(45,45))
            assert expected.tobytes()==formal.tobytes()
    atlas=rel(media_path(entry['animation'],manifest['atlas']))
    mapping=read(media_path(entry['animation'],manifest['sliceMap']))
    assert sha(atlas)==mapping.get('sha256',mapping.get('atlasSha256'))
    archive=f'{review_dir}/action-manifests/{action["id"]}-before-approval.json'
    target=ROOT/archive;target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists(): assert sha(archive)==entry['animationSha256']
    else: target.write_bytes((ROOT/entry['animation']).read_bytes())
    evidence_name=f'{review_dir}/{action["id"]}.json'
    digest=sequence_digest(entry['animation'],manifest)
    evidence=dict(schema='lingfu-duiyi.human-complete-2d-action-review.v1',actionId=action['id'],entityId=action['entityId'],
        decision='approved',reviewerType='human_user',explicitUserConfirmation=True,source='user_message_in_current_chat',
        userQuote=quote,userQuestion=question,sourceQuestionCallId=receipt['sourceQuestionCallId'],receivedUserReply=receipt_name,receivedUserReplySha256=sha(receipt_name),
        observedAt=observed,timestampEvidence='recorded_observation_time_not_message_service_time',messageId=None,
        reviewedOverview=overview_name,reviewedOverviewSha256=sha(overview_name),reviewedManifestArchive=archive,
        reviewedManifestSha256=entry['animationSha256'],reviewedSequenceSha256=digest,
        candidate=dict(path=atlas,sha256=sha(atlas)),scope='complete_rendered_2D_keyframe_animation_art_only_not_UI_board_or_Unity')
    if (ROOT/evidence_name).exists(): assert read(evidence_name)['reviewedSequenceSha256']==digest
    else: write(evidence_name,evidence)
    review=dict(status='confirmed',reviewerType='human_user',source='user_message_in_current_chat',quote=quote,
        evidence=evidence_name,evidenceSha256=sha(evidence_name),observedAt=read(evidence_name)['observedAt'],
        candidate=evidence['candidate'],reviewedSequenceSha256=digest,scope=evidence['scope'])
    generation_hashes={}
    for frame in manifest['frames']:
        source=frame['source'];generation=read(source['generationRecord'])
        generation.update(acceptance='source_frame_for_user_accepted_2D_action_art',userReview=deepcopy(review),userVisualReviewPending=False)
        synchronize_review_aliases(generation,review)
        queue(source['generationRecord'],generation)
        import hashlib
        generation_hashes[source['generationRecord']]=hashlib.sha256(changes[ROOT/source['generationRecord']]).hexdigest()
        source['generationRecordSha256']=generation_hashes[source['generationRecord']]
    base=(ROOT/entry['animation']).parent
    for sidecar in base.rglob('*.processing.json'):
        data=read(sidecar)
        if data.get('file') and data.get('sha256'): assert sha(data['file'])==data['sha256']
        for dependency in data.get('derivedFrom',[]):
            if dependency.get('generationRecord') in generation_hashes:
                dependency['generationRecordSha256']=generation_hashes[dependency['generationRecord']]
        data.update(artAcceptance='accepted_2d_action_art_stage',userReview=deepcopy(review),userVisualReviewPending=False)
        synchronize_review_aliases(data,review)
        queue(sidecar,data)
    manifest.update(artAcceptance='accepted_2d_action_art_stage',userReviewConfirmed=True,userReview=deepcopy(review),
        acceptanceScope=evidence['scope'],warningsRecordedBeforeUserApproval=True)
    synchronize_review_aliases(manifest,review)
    assert sequence_digest(entry['animation'],manifest)==digest
    queue(entry['animation'],manifest)
    accepted_manifest_sha=hashlib.sha256(changes[ROOT/entry['animation']]).hexdigest()
    qa=read(entry['qaRecord'])
    qa.update(artAcceptance='accepted_2d_action_art_stage',status='accepted',userReviewConfirmed=True,userReview=deepcopy(review),
        animationSha256=accepted_manifest_sha,preUserVisualReview=qa.get('visualReview'),
        visualReview=dict(source='user_message_in_current_chat',quote=quote,scope=evidence['scope']),warningsRecordedBeforeUserApproval=True)
    synchronize_review_aliases(qa,review)
    queue(entry['qaRecord'],qa)
    if action.get('candidatePackage'): action['reviewedCandidatePackage']=action.pop('candidatePackage')
    previews=[p['file'] if isinstance(p,dict) else p for p in entry['previews']]
    action.update(status='completed_2d_keyframe_art',acceptanceStatus='passed_stage_2d_keyframe_art_review_pending_unity',
        actualFrames=manifest['frameCount'],actualDurationMs=manifest['totalDurationMs'],actualSourceCanvas=manifest['sourceNativeCanvas'],
        actualOutputCanvas=manifest['exportCanvasSize'],actualAnchor=manifest['anchorTopLeft'],actualFps=None,
        outputDirectory=rel(base),rgbaSequence=[rel(media_path(entry['animation'],f['file'])) for f in manifest['frames']],
        atlas=atlas,sliceMap=rel(media_path(entry['animation'],manifest['sliceMap'])),
        playbackPreview=next(p for p in previews if p.endswith('-light-512.gif')),
        generationRecord=[f['source']['generationRecord'] for f in manifest['frames']],model=None,quality=None,blockers=[],
        unityValidation='not_started',motionSource='direct_ai_drawn_2d_keyframes',frameDurationsMs=manifest['durationsMs'],
        actualPresentation='full_body_2d_keyframe_master',timingMode='variable_integer_frame_durations',
        acceptanceRecord=entry['qaRecord'],portraitDerivativeStatus='not_generated',userReview=deepcopy(review),candidateProduction='art_accepted',
        acceptedPackage=dict(animation=entry['animation'],sha256=accepted_manifest_sha,reviewedSequenceSha256=digest,previews=previews))
    evidence_entries.append(dict(actionId=action['id'],evidence=evidence_name,sha256=sha(evidence_name),reviewedSequenceSha256=digest))
    approved.append(action['id'])
assert all(actions[name]==value for name,value in old_passed.items()),'Historical accepted actions must remain unchanged'
completed=sum(a.get('acceptanceStatus','').startswith('passed_') for a in contract['actions'])
contract['summary'].update(completed=completed,accepted=completed);contract['updatedAt']=stamp()
queue(contract_name,contract)
apply_changes(changes,originals)
aggregate=f'{review_dir}/approved-{receipt["id"]}-actions.json'
if approved: write(aggregate,dict(recordedAt=observed,source='user_message_in_current_chat',userQuote=quote,userQuestion=question,entries=evidence_entries,scope='Only the exact complete 2D action-art clips in this received human reply; Unity/UI/boards remain separate.'))
else: assert len(read(aggregate)['entries'])==receipt['actionCount']
print({'newHumanApprovedActions':approved,'completeActionArtAccepted':completed,'requiredActions':len(contract['actions']),'pixelsOrTimingChanged':False,'unityValidated':False})
