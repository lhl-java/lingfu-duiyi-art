"""Prepare NPC portrait briefs from the adopted project scope; no generation/acceptance."""
from review_batch_utils import ROOT, write

BRIEFS = {
    'npc-01': ('引路童', 'One original small boy Daoist tutorial guide, about eight years old, jade-green short robe over ivory inner robe, rounded little face, large amber eyes, tidy dark-brown hair in one small topknot with a short jade ribbon, a small gold key hanging at his jade belt. One hand gently holds a closed bamboo guide scroll at waist level and the other relaxed. Modest approachable closed-mouth smile, attentive open eyes. He must be a distinct new NPC identity rather than a copy of the reference boy.', 'delivery/characters/enemy-01/portrait.png'),
    'npc-02': ('牌铺掌柜', 'One original stout middle-aged card-shop merchant man, broad round face and warm dark-brown eyes, shiny black hair in a compact neat bun, small neat black moustache but no long beard, ivory merchant robe with muted jade collar and fine gold trim, a small jade abacus resting between two hands at waist level. Mild polite closed-mouth smile and attentive open eyes. Ivory is dominant. Distinct merchant identity, no medicine gourd or cauldron, no white hair, not the reference elder.', 'delivery/characters/hero-03/portrait.png'),
    'npc-03': ('云笺信使', 'One original youthful teenage girl Daoist mail courier, small rounded face, large warm brown eyes, dark-brown hair in TWO compact side buns with short ivory-and-jade ribbon ties, ivory and pale-jade courier hanfu with restrained warm gold edging. She holds one folded ivory paper crane, with plain unmarked wings, gently between two hands near her waist. Calm attentive eyes and a modest closed-mouth smile. Distinct NPC, not a reproduction of the reference heroine; no bell, weapon or magical floating duplicates.', 'delivery/characters/hero-02/portrait.png'),
    'npc-04': ('山门执事', 'One original middle-aged male Daoist gate steward, compact short black beard with a few grey hairs and a neat moustache, thick straight brows, dark warm eyes, black hair in a restrained high bun with a jade pin, deeper jade outer robe and ivory inner collar, narrow gold trim, a small plain bamboo task tablet held with both hands at waist level. Calm serious attentive expression with closed neutral mouth. Mature distinct authoritative but kind face, neither an old white-haired sage nor a young swordsman; no weapons.', 'delivery/characters/collectible-f01-minion-11/master.png'),
}

for entity, (name, subject, ref) in BRIEFS.items():
    refs = [dict(path=ref, role='already accepted same-project chibi portrait rendering, facial scale and hand-painted cloth; a style reference, not the new NPC identity'),
        dict(path='references/art/mail-ui.png', role='primary approved Daoist jade/ivory/warm-gold color and rounded material direction; no interface copied'),
        dict(path='references/art/team-ui.png', role='primary approved hand-painted portrait finish, rounded details and silk/jade material cohesion; no interface copied')]
    prompt = ('Use case: stylized-concept. Asset type: one original NPC dialogue half-body portrait for 灵符对弈, entity '+entity+' '+name+', NORMAL expression. '
        'Actual input1 is the already accepted same-project portrait style reference only. Inputs2/3 are primary art direction for jade, ivory, warm gold and painted silk. '
        'There is no previously supplied NPC identity image; establish the specific original identity described here. '
        + subject + '\n'
        'Style: detailed soft hand-painted Daoist chibi fantasy, large expressive head, short upper torso, gentle warm daylight from upper left, clean silhouette and selective fine gold ornament. Not photoreal or plastic 3D. '
        'Composition: ONE isolated waist-up figure, front three-quarter facing slightly toward viewer left, face looking at viewer. All hair, ribbons, ears, elbows, fingers and held object complete, with 10 percent transparent margin on all sides. Show a clean natural lower-waist robe hem rather than a faded vignette. Consistent central face/torso scale for later expression edits. No legs or whole-body figure. '
        'Technical: square native high-definition PNG at least1024, real transparent alpha background, no floor/shadow/background/stand/scenery. No text, letters, numbers, written runes, portrait frame, card border, watermark, sheet, multiple figures or expression variants. Only ONE normal-expression portrait in this image. This static portrait does not complete character animation.\n')
    path = ROOT/f'prompts/continuation-20261127/{entity}-normal-v1.txt'
    path.parent.mkdir(parents=True,exist_ok=True)
    assert not path.exists()
    path.write_text(prompt,encoding='utf-8')
    write(f'records/continuation-20261127/{entity}-normal-reference-inputs.json', refs)

print({'preparedNormalNpcPortraits':4, 'previousNpcIdentitySupplied':False, 'newAcceptances':0})
