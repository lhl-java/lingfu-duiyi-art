"""Publish the actually reviewed first 2D action; no Unity work or new generation."""
from pathlib import Path
from datetime import datetime, timezone
import json, hashlib, shutil
ROOT=Path(__file__).resolve().parents[1]
ACTION=ROOT/'animations/hero-01/front3q/attack'
FORMAL=ROOT/'delivery/animations/hero-01/front3q/attack'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
technical=read(ROOT/'qa/hero01-attack-export.json')
browser=read(ROOT/'qa/hero01-attack-browser-playback.json')
if not technical['technicalChecksPassed'] or browser['status']!='passed_browser_timing_and_preview_render_checks':
    raise ValueError('Required export or playback check has not passed')
acceptance={
    'entityId':'hero-01','action':'attack','direction':'front3q','presentation':'full_body_2d_keyframe_master',
    'status':'passed_stage_2d_keyframe_art_review_pending_unity',
    'reviewedAt':datetime.now(timezone.utc).isoformat(),'sourceFrameCount':6,'approvedSourceVersions':[1,1,1,2,1,1],
    'evidence':['qa/hero01-attack-source-contact.jpg','animations/hero-01/front3q/attack/previews/contact-light.png',
       'animations/hero-01/front3q/attack/previews/contact-dark.png','qa/hero01-attack-export.json',
       'qa/hero01-attack-browser-playback.json','qa/hero01-browser/actual-gif-playback-1.png',
       'qa/hero01-browser/actual-gif-playback-2.png'],
    'visualChecks':{'identity_and_clothes_consistent':True,'six_redrawn_body_poses':True,
       'correct_weapon_hand_and_one_sword':True,'full_visible_extremities_retained':True,
       'anticipation_windup_impact_recovery_readable':True,'ground_contact_consistent_after_manual_registration':True,
       'light_dark_edges_and_game_size_reviewed':True,'actual_browser_and_gif_playback_reviewed':True},
    'manualRegistration':{'basis':'visible boot contact points, no intended vertical airborne motion',
       'record':'qa/hero01-attack-registration.json','scaleAllFrames':1,'alphaBoundsTrim':False,
       'maxMeasuredVerticalContactErrorPx':2},
    'timing':{'durationsMs':[100,120,70,100,120,140],'totalMs':650,'impactAtMs':290,'loop':False,
       'browserObservedFinishMs':browser['measuredFinishMs'],'browserObservedImpact':browser['impactEvents']},
    'pixelContract':{'sourceNativeCanvas':[1254,1254],'exportCanvas':[1344,1344],
       'detailEnlargement':False,'atlas':[4096,2736],'atlasIsPackingNotNative4KGeneration':True},
    'limits':['Six-keypose 2D action; no generated in-between frames claimed',
       'Full-body action master accepted; card-portrait crop and remaining actions are separate unfinished assets',
       'Unity import, compression, animation controller and business events remain next phase'],
    'unityValidation':'not_started', 'scope':'This action only, not all 411 actions or full game art'
}
accept_path=ROOT/'qa/hero01-attack-art-acceptance.json';write(accept_path,acceptance)
metadata=read(ACTION/'animation.json')
metadata.update({'artAcceptance':acceptance['status'],'acceptanceRecord':str(accept_path.relative_to(ROOT)),
                 'deliveryStatus':'accepted_2d_art_pending_unity','presentation':'full_body_2d_keyframe_master'})
write(ACTION/'animation.json',metadata)
side=read(ACTION/'animation.json.processing.json');side['sha256']=sha(ACTION/'animation.json')
side['artAcceptanceRecord']=str(accept_path.relative_to(ROOT));write(ACTION/'animation.json.processing.json',side)
files=[ACTION/'animation.json',ACTION/'atlas.json',ACTION/'atlas.png']
files+=sorted((ACTION/'frames').glob('frame-*.png'))
files+=sorted((ACTION/'previews').glob('*.gif'))+sorted((ACTION/'previews').glob('contact-*.png'))
files+=[ACTION/'previews/player.html']
published=[]
for source in files:
    dest=FORMAL/source.relative_to(ACTION)
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(source,dest)
    record={'file':dest.relative_to(ROOT).as_posix(),'sha256':sha(dest),'operation':'byte_identical_copy_of_reviewed_action_export',
            'derivedFrom':[{'path':source.relative_to(ROOT).as_posix(),'sha256':sha(source),
                'processingRecord':str(source.relative_to(ROOT))+'.processing.json' if Path(str(source)+'.processing.json').exists() else None}],
            'acceptanceRecord':'qa/hero01-attack-art-acceptance.json','newModelGeneration':False,'unityValidated':False}
    write(Path(str(dest)+'.processing.json'),record)
    published.append({'file':record['file'],'sha256':record['sha256']})
write(FORMAL/'delivery-manifest.json',{'entity':'hero-01','action':'attack','files':published,
      'animation':'animation.json','sourceGenerationRecords':[f'animations/hero-01/front3q/attack/source/frame-{i:02}-v{2 if i==4 else 1}.png.generation.json' for i in range(1,7)],
      'acceptanceRecord':'qa/hero01-attack-art-acceptance.json','unityValidation':'not_started'})
contract_path=ROOT/'animations/action-contract.json';contract=read(contract_path)
action=next(a for a in contract['actions'] if a['entityId']=='hero-01' and a['actionId']=='attack')
action.update({'status':'completed_2d_keyframe_art','acceptanceStatus':acceptance['status'],
    'actualFrames':6,'actualDurationMs':650,'actualSourceCanvas':[1254,1254],'actualOutputCanvas':[1344,1344],
    'actualAnchor':[715,1252],'actualFps':None,'timingMode':'variable_integer_frame_durations',
    'frameDurationsMs':metadata['durationsMs'],'actualPresentation':'full_body_2d_keyframe_master',
    'viewSpecificationOverride':'User chose standard 2D frames; full-body master delivered. Card-portrait derivative remains separate and unfinished.',
    'approvedMaster':{'file':'art/characters/hero-01-master-v1.png','sha256':sha(ROOT/'art/characters/hero-01-master-v1.png')},
    'generatedClip':None,'outputDirectory':str(FORMAL.relative_to(ROOT)),
    'rgbaSequence':[f'{FORMAL.relative_to(ROOT).as_posix()}/frames/frame-{i:02}.png' for i in range(6)],
    'atlas':str((FORMAL/'atlas.png').relative_to(ROOT)), 'sliceMap':str((FORMAL/'atlas.json').relative_to(ROOT)),
    'playbackPreview':str((FORMAL/'previews/attack-light-512.gif').relative_to(ROOT)),
    'generationRecord':[f'animations/hero-01/front3q/attack/source/frame-{i:02}-v{2 if i==4 else 1}.png.generation.json' for i in range(1,7)],
    'acceptanceRecord':'qa/hero01-attack-art-acceptance.json','blockers':[],'portraitDerivativeStatus':'not_generated',
    'unityValidation':'not_started'})
for entity in contract['entities']:
    if entity['id'] in ('hero-01','hero-02','hero-03'):
        p=ROOT/f'delivery/characters/{entity["id"]}/master.png'
        entity['masterStatus']='accepted_master_identity';entity['approvedMaster']={'file':p.relative_to(ROOT).as_posix(),'sha256':sha(p)}
contract['summary']['completed']=sum(a['status']=='completed_2d_keyframe_art' for a in contract['actions'])
contract['summary']['accepted']=sum(a['acceptanceStatus']=='passed_stage_2d_keyframe_art_review_pending_unity' for a in contract['actions'])
contract['updatedAt']=datetime.now(timezone.utc).isoformat();write(contract_path,contract)
print(json.dumps({'formalDirectory':str(FORMAL),'publishedFiles':len(published),'actionAccepted':1,
      'requiredActions':len(contract['actions']),'allGameArtComplete':False},ensure_ascii=False))
