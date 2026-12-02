"""Write future prompt/birth plans only; never generate or accept an image."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REC = 'records/continuation-20261127'
ACTORS = ['sunwukong', 'zhubajie', 'tangsanzang']
TIMING = {
    'idle': (['rest', 'inhale', 'blink', 'exhale'], [500, 420, 180, 500], True, []),
    'hurt': (['impact', 'recoil', 'ease', 'recover'], [70, 90, 100, 140], False, [{'name': 'custom:recoil', 'atMs': 160}]),
    'enter': (['gather', 'prepare', 'present', 'reveal', 'recover', 'ready'], [80, 80, 80, 120, 100, 100], False, [{'name': 'custom:reveal', 'atMs': 240}]),
    'attack': (['ready', 'windup', 'strike', 'followthrough', 'retract', 'recover'], [100, 140, 70, 90, 100, 140], False, [{'name': 'custom:hit', 'atMs': 240}]),
    'exit': (['lower', 'prepare', 'acknowledge', 'farewell', 'collect', 'settle'], [80, 80, 80, 80, 80, 160], False, [{'name': 'custom:leave', 'atMs': 400}]),
}
SPECIAL = {
    'sunwukong': {
        'general': 'Keep the ONE gold furry curled tail on viewer-right fully visible and attached. Keep the gold forehead circlet,red scarf and thick red/gold staff. No twin helmet feathers or human ears. Preserve the monkey face and fur volume.',
        'enter': 'Friendly agile monkey arrival: gather knees slightly,raise alert gaze,show the empty LEFT hand briefly,present a confident grin,lower the hand,return to balanced guard. RIGHT hand continuously holds the single staff. No jump or airborne exit.',
        'attack': 'A compact staff action:ready,small wrist/shoulder windup,short forward-downward staff strike,elbow/knee followthrough,retract staff,settle guard. Keep the long straight staff mostly upright with a modest diagonal; do not perform an over-wide horizontal sweep or stretch it. Tail remains fully in frame.',
        'exit': 'Cheeky small nod and an empty LEFT-hand farewell,then collect the hand and settle. RIGHT keeps the staff. No shrinking,fading,turning away or clipping tail/weapon.',
    },
    'zhubajie': {
        'general': 'Maintain the very rotund body,bare belly and large pig cheeks. Keep both floppy pig ears,nose,black cap/right ties and small pink corkscrew tail. The one gold rake head and its visible curved teeth remain intact. The rake is not a silver spear.',
        'enter': 'A genial heavy arrival:tiny knee gather,proud belly/chest preparation,empty LEFT hand greeting from near the belly,happy reveal,hand returns to belly,stable cheerful rest. Keep both shoes grounded; no exaggerated lifted-foot stride.',
        'attack': 'A compact heavy rake action:ready,small knee/hip load,short controlled forward-downward rake thrust,body absorbs followthrough,retract,settle. Keep rake head within the upper-left safe envelope and the lower ferrule away from shoe soles. No horizontal rake sweep,no growth or global body shrink.',
        'exit': 'Gentle nod,small empty LEFT-hand farewell,hand collects to belly,stable complete final stance. Preserve plump proportions and rake height; no large sidestep,body slimming,vanishing or shrinking.',
    },
    'tangsanzang': {
        'general': 'Keep the original monk identity,red/gold lotus crown,ivory head streamers and red/gold kasaya. RIGHT holds one dark-wood gold lotus/ring-topped Buddhist staff. LEFT has the brown wrist rosary and one-handed prayer/blessing gesture. Never merge both hands in prayer and thereby drop the staff. No moon-blade staff or Daoist topknot.',
        'enter': 'A calm monk greeting:slight knee gather,soft attentive gaze,small LEFT-palm blessing presentation,serene reveal,palm returns toward chest,balanced prayer rest. Staff remains upright and all crown/streamer tips stay in frame. No raised overhead staff.',
        'attack': 'A gentle warding gesture for the normal card-game attack:ready,small LEFT-elbow preparation,controlled forward LEFT-palm seal with a slight shoulder emphasis,palm followthrough,retract,serene prayer rest. RIGHT continuously holds the upright staff. No sword,punch,wide staff swing,new standalone effect or aggressive costume change.',
        'exit': 'Serene nod and small one-handed LEFT blessing farewell,collect palm toward chest and settle. RIGHT retains the staff; crown,ring finial,head streamers and shoes remain complete. No disappearance or scale change baked into frames.',
    },
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def main():
    contract = read(ROOT / 'animations/action-contract.json')
    actions = {action['id']: action for action in contract['actions']}
    outputs = {}
    entries = []
    recorded = datetime.now(timezone.utc).isoformat()
    for actor in ACTORS:
        registration = f'{REC}/{actor}-registration-plan.json'
        reg = read(ROOT / registration)
        assert reg['status'] == 'frozen_metadata_only'
        native, formal = reg['nativeMaster'], reg['formalApprovedMaster']
        assert sha(ROOT / native['path']) == native['sha256']
        assert sha(ROOT / formal['path']) == formal['sha256']
        for action_id, (phases, durations, loop, events) in TIMING.items():
            contract_id = f'anim-{reg["entityId"]}-portrait-{action_id}'
            action = actions[contract_id]
            spec = action['designSpecification']
            assert len(phases) == spec['targetFrames'] and sum(durations) == spec['targetDurationMs']
            assert events == spec.get('events', [])
            assert not action.get('acceptanceStatus', '').startswith('passed_')
            assert not action.get('candidatePackage'), 'Do not replace an existing produced action.'
            frames = []
            for index, (phase, duration) in enumerate(zip(phases, durations), 1):
                prompt_path = f'prompts/continuation-20261127/{actor}-{action_id}/native-frame-{index:02d}-{phase}-v1.txt'
                source = f'animations/{reg["entityId"]}/front3q/{action_id}/source/frame-{index:02d}-v1.png'
                assert not (ROOT / source).exists()
                if action_id == 'idle':
                    motion = 'Four independently drawn breathing poses:rest,small inhale,brief closed-eye blink,small exhale. Keep the original stance,prop grip and body scale; forward loop closes naturally without duplicated/reversed frames.'
                elif action_id == 'hurt':
                    motion = 'Four independently drawn hurt poses:brief impact expression,small joint/shoulder recoil,ease,recover. Preserve the weapon grip and identity. No wounds,blood,falling,new props or whole-image translation.'
                else:
                    motion = SPECIAL[actor][action_id]
                prompt = f'''Use case: identity-preserve
Asset type: original Daoist Q-version card game Lingfu Duiyi, {reg['entityName']} / {action_id}, ONE independent complete 2D keyframe.
Input image1 RECOMMENDATION: {Path(native['absolutePath']).as_posix()} — the actual human-approved same-character native master, PRIMARY identity,soft hand-painted DaoistQ style,proportions,palette,camera,clothing and held-side reference. The producer MUST actually open this selected image again immediately before this frame's call and attach it via referenced_image_paths. This prompt plan does not claim any image input has been submitted yet.
Identity: {reg['identityObservation']}
Additional locks: {SPECIAL[actor]['general']}
Full action intent: {motion}
This output is frame{index}/{len(phases)},phase={phase},duration={duration}ms,start={sum(durations[:index-1])}ms. Draw this phase as a distinct real posture,not a contact sheet or a copy of another output. Read this phase in the whole action above; do not swap neighboring phases.
Framing: one fully visible character on a truly transparent background,request native1254x1254RGBA. Preserve the approved body's height and front-three-quarter camera. Keep all extremities,prop tips,crown/hair/tail/ribbons and shoes complete,with approximately24px safe outer margin when possible. Never shrink the whole character to fit an oversized prop swing.
Frozen metadata root: native{reg['sourceAnchorTopLeft']} and uniform45px padding gives1344canvas root{reg['anchorTopLeft']}. These are registration metadata,not permission to shift,fit,trim or scale pixels. Keep intentional small joint motion,with coherent stance and recovery. Never use weapon ferrule,tail or robe hem as ground.
Rendering: same soft painterly DaoistQ illustration,ivory/jade/gold material language and actual mother's colors. No imported game design,Three Kingdoms11 material,extra character,extra weapon,text,labels,logo,watermark,border,checkerboard,floor plane,shadow disc or standalone trail/FX. Preserve genuine alpha.
Technical: this is ONE native whole-body keyframe only. No atlas,grid,multi-view,mirroring,reversal,procedural deformation or program-moved static image. Every future generated result must be copied into the project with its actual receipt and references before display; model/quality remain unknown unless the tool discloses them.
'''
                outputs[prompt_path] = prompt.encode('utf-8')
                frames.append(dict(frame=index, phase=phase, durationMs=duration, startMs=sum(durations[:index-1]),
                    prompt=prompt_path, promptSha256=hashlib.sha256(outputs[prompt_path]).hexdigest(), source=source,
                    referenceInputRecord=f'{REC}/{actor}-{action_id}-native-frame-{index:02d}-reference-inputs.json'))
            plan_path = f'{REC}/{actor}-{action_id}-native-plan.json'
            plan = dict(entityId=reg['entityId'], entityName=reg['entityName'], actionId=action_id,
                contractActionId=contract_id, recordedAt=recorded, tool='image_gen.imagegen', route='builtin_image_gen',
                actualModel=None, actualQuality=None, approvedMaster=native, formalApprovedMaster=formal,
                sharedRootRegistration=registration, sharedRootRegistrationSha256=sha(ROOT / registration),
                sourceNativeCanvas=[1254,1254], deliveryCanvas=[1344,1344], sourceOffset=[45,45], sourceScale=1,
                sourceAnchorTopLeft=reg['sourceAnchorTopLeft'], anchorTopLeft=reg['anchorTopLeft'],
                perFrameTransformsForbidden=True, uniformAlphaCleanupThresholdInclusive=8,
                frames=frames, durationsMs=durations, totalDurationMs=sum(durations), loop=loop, events=events,
                maxAttemptsPerFrame=2, statusAtPlanCreation='prompt_plan_only_no_generation_or_runtime_package',
                generationCallsAtPlanCreation=0, actualImageInputsAtPlanCreation=[],
                recommendedReferenceImages=[dict(path=native['path'],absolutePath=native['absolutePath'],sha256=native['sha256'],
                    purpose='Same approved character identity,DaoistQ style,proportions,camera,costume and held props; actual fresh view and real tool attachment required per future call.')],
                userReviewConfirmed=False, unityValidation='not_started')
            outputs[plan_path] = (json.dumps(plan,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
            entries.append(dict(entityId=reg['entityId'],actionId=action_id,plan=plan_path,frameCount=len(frames),newImageCalls=0))
    for name in outputs:
        assert not (ROOT / name).exists(), 'Keep existing plans/prompts immutable: '+name
    for name, content in outputs.items():
        path=ROOT/name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(content)
    record = ROOT / f'{REC}/xiyou-future-action-plans-v1.json'
    assert not record.exists()
    record.write_text(json.dumps(dict(recordedAt=recorded,entries=entries,promptFiles=sum(e['frameCount'] for e in entries),
        newImageCalls=0,newProducedActions=0,newAcceptances=0,scope='Future preparation only; every actual generation still needs a fresh real view and attached image reference.'),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(plannedActions=len(entries),promptFiles=sum(e['frameCount'] for e in entries),newImageCalls=0,newProducedActions=0)))


if __name__ == '__main__':
    main()
