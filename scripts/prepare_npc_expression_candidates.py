"""Prepare true image edits for NPC expression states, without generating or approving."""
from review_batch_utils import ROOT, write

for entity in ('npc-01','npc-02','npc-03','npc-04'):
    normal=f'art/characters/{entity}-normal-v1.png'
    for state, change in (
        ('happy', 'Change ONLY the expression to clearly happy: smiling eyes with relaxed crescent lids and a delighted open smile. Preserve age and facial identity. For the merchant and steward keep the existing moustache/beard in the same shape; let the mouth read through the beard naturally. Do not add tears, hearts, effects or a different pose.'),
        ('concerned', 'Change ONLY the expression to mild concern: inner eyebrows subtly raised and drawn together, open attentive eyes and a small worried closed mouth. Concern is gentle and helpful, not crying, frightened, enraged or injured. Preserve age and facial identity. For merchant and steward preserve the existing moustache/beard shape. Do not add sweat drops, tears, effects or a different pose.')
    ):
        prompt=('Use case: precise-object-edit / identity-preserve. Asset type: ONE static NPC dialogue portrait for 灵符对弈, '+entity+' '+state+' state. '
            'Input1 is the actual normal-expression NPC portrait candidate EDIT TARGET, not an approved asset. Inputs2/3 are the approved primary jade/ivory/gold Daoist game art direction only. '
            +change+'\n'
            'Lock all other features to input1: same person, head/hair shape, topknot or buns, ribbons, hairpin, skin tone, iris color, ears, nose, face contour, torso and body pose, hands, fingers, held object, robe silhouette and silk motifs, ornament positions, camera facing, lighting, image scale, central alignment, transparent margins and bottom-waist hem. Do not zoom, crop, rotate, shift the body, introduce legs or redraw another costume. Do not change the held bamboo scroll/abacus/paper crane/task tablet. Keep every visible fingertip, ribbon and hair extremity complete. '
            'Deliver exactly ONE isolated portrait, the same native square canvas as input1, high-definition hand-painted soft Daoist chibi finish and REAL transparent alpha. No scenery, floor, shadow, halo, frame, text, numbers, written runes, watermark, sheet or multiple expressions. This is a still expression edit, not an animation.\n')
        path=ROOT/f'prompts/continuation-20261127/{entity}-{state}-v1.txt'
        assert not path.exists()
        path.write_text(prompt,encoding='utf-8')
        write(f'records/continuation-20261127/{entity}-{state}-reference-inputs.json',[
            dict(path=normal,role='actual normal NPC candidate edit target; preserve identity, costume, object, camera and registration; change facial expression only; not accepted'),
            dict(path='references/art/mail-ui.png',role='approved primary Daoist jade/ivory/warm-gold hand-painted material and color direction; no interface copied'),
            dict(path='references/art/team-ui.png',role='approved primary chibi facial rendering and silk/jade finish; no interface copied')])
print({'preparedExpressionEdits':8,'newAcceptances':0})
