"""Prepare explicit remaining hero03 poses for the host tool, without rendering."""
from hero03_motion_plan import ROOT, read, write, CONFIG, MASTER, prompt_name, refs_name, source_name

base=(ROOT/prompt_name('idle',1)).read_text(encoding='utf-8-sig').split('ACTION idle,')[0]
poses={
 'enter':[
 'Gather stance: upper body slightly lowered, knees softly bent, elbows folded inward securing gourd near viewer-left chest and closed censer near viewer-right waist. Alert kind eyes, small anticipatory smile. Both soles grounded and complete; no disappearance or smoke.',
 'Rise: straighten knees halfway and lift chin from the low preparation, elbows begin opening, gourd remains viewer-left upright, censer level viewer-right. Newly articulated coat lapels and beard follow the rising chest, boots stay grounded.',
 'Reveal: reach upright height, look outward with warm open smile. Right elbow opens viewer-left presenting upright gourd at shoulder, left forearm shows the closed censer viewer-right. Visible confident arrival gesture, no magical effects.',
 'Open gesture: shoulders open slightly more, wrist turns gourd a little toward camera without changing its grip or mirrored hand. Left palm keeps censer level. Beard and sleeve cuffs lag outward from the previous rise, both feet remain planted.',
 'Settle: relax the presentation, knees and shoulders soften toward neutral, gourd lowers a little, censer remains supported. Warm closed-mouth smile, robe hem and beard begin settling naturally.',
 'Ready: finish in a balanced attentive resting stance with gourd upright viewer-left and closed censer viewer-right; a soft friendly smile. Redtassel and beard settle with a final newly drawn gentle bend.'],
 'attack':[
 'Ready for a short physical gourd strike: focused friendly brow, bend both elbows and secure the closed censer against viewer-right waist; bring the upright gourd viewer-left near chest. No new weapon or FX.',
 'Windup: draw right elbow with gourd slightly backward toward viewer-left shoulder, upper torso coils a little without changing front3q camera. Knees flex, left palm steadies the closed censer close to viewer-right ribs. Brows determined, no rage.',
 'Strike: right forearm delivers a short forceful forward/downward gourd shove toward camera-left center, gourd remains gripped and closed. Right shoulder extends, torso leans only moderately, knees absorb force, left hand secures censer. No projectile, duplicate gourd, motion trail or impact FX.',
 'Follow-through: right elbow extends a little beyond strike, wrist angles closed gourd downward, torso follows subtly with new sleeve/beard fold shapes. Censer is still in left palm viewer-right, stable and closed. Keep complete hands and props inside frame.',
 'Recover: bend right elbow to draw gourd back toward viewer-left chest, torso uncurls and knees extend halfway. Beard and coat hem follow recovery, left palm restores level censer at viewer-right waist. This is a new recovery drawing, not a reversed strike.',
 'Guard: finish balanced and upright, gourd upright viewer-left shoulder, censer level viewer-right waist, determined brow relaxes into soft small smile. Both boots grounded; all accessories settle in a newly drawn final guard.'],
 'victory':[
 'Notice victory: eyes widen slightly and eyebrows lift in pleasant surprise; gourd and closed censer still held in their original hands, body upright with a tiny elbow reaction. Both boots planted.',
 'Smile: broad joyful smile develops, cheeks lift and warm eyes narrow; bend right elbow to bring gourd viewer-left toward the face, left palm keeps censer steady viewer-right. Chest expands with a proud friendly laugh.',
 'Cheer: right arm raises closed jade gourd to about ear height at viewer-left as a celebratory toast, left arm presents closed censer slightly forward viewer-right. Mouth open in a merry laugh, beard lifts with head, both boots stay on ground.',
 'Lift: complete celebratory gourd lift a little higher at viewer-left, whole gourd and tassel fully framed; right elbow remains bent, left palm holds censer securely. Head tilts back slightly with delighted eyes, no confetti or particles.',
 'Victory pose: hold a distinct proud celebratory toast with gourd viewer-left and censer viewer-right, cheerful closed-eye grin, elbows and shoulders settle. Feet grounded, no second gourd or missing cauldron.',
 'Hold: gently ease the toast downward a little into a composed happy final pose, closed-mouth smile with lifted cheeks, beard/tassel settle; distinct new body articulation, not repeated identical frame.'],
 'defeat':[
 'Reaction: eyebrows rise in dismayed surprise, mouth a small open oval; shoulders draw inward while gourd and closed censer remain secure in original hands. Upper body recoils a little, both boots planted.',
 'Sink: knees soften and shoulders drop, eyebrows tilt in concern and mouth closes; right elbow lowers gourd toward viewer-left hip while left palm brings censer closer to viewer-right waist, lid closed.',
 'Lower gourd: head dips, right wrist lowers closed gourd beside viewer-left upper thigh without cropping tassel; left palm still level under censer near viewer-right abdomen. Long white beard bends forward with the bow.',
 'Bow: torso bows modestly from hips with disappointed lowered eyes, gourd remains viewer-left low and censer is supported viewer-right close to body; knees flex slightly, boots stay complete and grounded. No death, violence or dropped props.',
 'Defeated: reach gentle sad final stance, chin lowered and shoulders slumped, gourd held low viewer-left, closed censer secure viewer-right. A kind old man looking disappointed, not injured or bloodied.',
 'Hold: settle the sad bow slightly, eyes remain downcast, elbows relax but both props stay attached in correct hands. Beard, coat tails and tassel settle in new distinct folds; no disappearing body or opacity fade.']}
for action, phases in poses.items():
    for frame, pose in enumerate(phases,1):
        name=prompt_name(action,frame)
        target=ROOT/name
        assert not target.exists(),name
        target.parent.mkdir(parents=True,exist_ok=True)
        config=CONFIG[action]
        text=base+f'ACTION {action}, FRAME {frame} of {len(phases)}, PHASE {config["phases"][frame-1]}, displayed {config["durations"][frame-1]}ms.\nPOSE: '+pose+'\n'
        if frame==1:
            text+='No accepted hero03 action pose exists yet; accepted master is this first frame\'s only pose/identity input.\n'
        target.write_text(text,encoding='utf-8')
        references=[dict(path=MASTER,role='accepted hero03 identity, equipment hand ownership, camera and fixed body scale')]
        if frame>1:
            references.append(dict(path=source_name(action,frame-1),role='previous independently redrawn frame CANDIDATE for pose progression and scale continuity only; not accepted'))
        references.extend([dict(path=f'references/art/{style}-ui.png',role='actual primary Daoist jade ivory gold 2D painted finish only; no UI copying') for style in ['mail','team']])
        for reference in references:
            reference.update(actuallyViewedBeforeThisCall=True,actuallyViewedBeforeCall=True,actuallyAttached=True)
        write(refs_name(action,frame),references)
print({'remainingActionPromptsPrepared':24,'imagesGenerated':0})
