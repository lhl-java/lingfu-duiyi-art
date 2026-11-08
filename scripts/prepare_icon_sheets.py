"""Write fixed-cell icon briefs; generation remains the built-in tool's job."""
from pathlib import Path
import json
from continue_card_production import ROOT,read,write,rel,sha,stamp,POLICIES
BRIEFS=[
 'a small stack of warm-gold coins, square holes and cloud engravings',
 'a jade-tied ivory pouch spilling sparkling pale-green spirit dust',
 'one sealed ivory-and-jade card booster packet with a gold cloud seal',
 'one luminous jade sprout with three ivory-gold leaves, experience growth',
 'one round jade medal with one upward gold arrow and a small star, rating points',
 'a single elegant peachwood sword with jade hilt and small cloud curl, sword faction',
 'two ivory talismans with abstract gold cloud ornament and a little jade bell, talisman faction',
 'one plump celadon alchemy furnace with tiny gold feet and a leaf, alchemy faction',
 'one circular jade-and-ivory taiji disc with a restrained gold rim, neutral faction',
 'one round friendly ivory cloud-creature head with two tiny jade ears, minion type',
 'one unfurling ivory scroll with a concentrated jade magical swirl, spell type',
 'one smooth jade gourd with gold collar and short red tassel, relic type',
 'two crossed short peachwood swords with jade guards, attack',
 'one rounded jade heart with a small ivory glow, life',
 'one faceted luminous teal qi orb in a simple warm-gold cup, energy',
 'one small jade shield with three gold rivets, durability',
 'one rounded jade protective shield enclosing an ivory light, ward',
 'a softly translucent ivory hood and two trailing jade cloud wisps, stealth',
 'one closed ivory scroll wrapped by a clear cinnabar diagonal seal ribbon, spell lock',
 'one crisp six-armed pale-jade ice crystal with frosted ivory edges, frozen',
 'one violet poison droplet above two jade leaves, poison',
 'one jade heart surrounded by three ivory restorative sparkles, healing',
 'one short peachwood sword beside a gold upward arrow, increased attack',
 'one short peachwood sword beside a muted-blue downward arrow, reduced attack',
 'three ivory cards emerging upward from a jade cloud, draw cards',
 'one ivory card dropping into a small open jade tray, discard',
 'one friendly ivory cloud spirit emerging from a gold-edged jade oval, summon',
 'one friendly cloud spirit dissolving into a small trail of pale-gold motes, leave play',
 'one ivory card with a jade curved return arrow pointing toward an open palm, return to hand',
 'one small jade-and-gold magnifying lens over a plain ivory card, discover/search',
 'one rolled ivory quest scroll with a jade tie and a little gold check mark',
 'one small rounded gold achievement cup with jade handles and one leaf',
 'two different friendly chibi Daoist head silhouettes side by side, friends',
 'two rounded ivory speech bubbles with jade outlines, chat, empty interiors',
 'one closed ivory envelope with a jade cloud seal, mail',
 'one jade cog with a gold center and rounded teeth, settings',
 'one open ivory guidebook with a jade cloud emblem and gold bookmark, help',
 'three ivory collectible cards fanned within a jade cloud, collection',
 'one stack of ivory cards beside a small jade drafting brush, deck building',
 'three rounded jade podium blocks with a gold star on the central tallest block, leaderboard',
 'one small jade-roofed shop awning above a warm-gold coin, shop',
 'one open ivory book beside a small jade sprout, tutorial',
 'one gold laurel wreath framing an upright jade sword and bright star, victory',
 'one lowered peachwood sword beside a gently drooping ivory flag, defeat, dignified',
 'two equal jade discs connected by a horizontal gold bridge, draw result',
 'one rounded warm-gold padlock with jade center, locked',
 'one clear ivory check mark on a round jade seal, completed',
 'one open ivory reward box with a gold check seal, claimed',
 'one jade connection ring broken in two, with a small cinnabar slash, disconnected',
 'two jade connection arcs closing around a warm-gold center, reconnect'
]
inventory=read(ROOT/'records/art-inventory.json')['items'];by_id={x['id']:x for x in inventory}
jobs=[{'id':f'icon-{i:03d}','brief':brief} for i,brief in enumerate(BRIEFS,1)]
jobs += [
 {'id':'power-hero-01','brief':'one short peachwood sword rising from an ivory cloud, circled by a single jade sword-light arc, hero sword ability'},
 {'id':'power-hero-02','brief':'one jade bell between two floating ivory cloud-pattern talismans, one small coral spark, hero talisman ability'},
 {'id':'power-hero-03','brief':'one open jade gourd pouring three ivory healing drops toward a tiny jade heart, hero alchemy ability'},
 {'id':'card-rarity-01','brief':'one simple round-cut ivory gemstone in a small gold socket, common rarity'},
 {'id':'card-rarity-02','brief':'one square-cut jade-green gemstone in a small gold socket, spirit rarity'},
 {'id':'card-rarity-03','brief':'one diamond-cut lavender gemstone in a small gold socket, immortal rarity'},
 {'id':'card-rarity-04','brief':'one eight-point warm-amber gemstone in an ornate gold socket, celestial rarity'},
 {'id':'card-common-06','brief':'one oval jade-and-gold minion portrait frame, a COMPLETELY TRANSPARENT empty oval center, no portrait, no filled background'},
 {'id':'card-common-07','brief':'one protective transparent jade bubble rim with soft ivory highlights, clear alpha center, no creature'},
 {'id':'card-common-08','brief':'one small crossed peachwood-sword seal with a muted cinnabar notch, already attacked marker'},
 {'id':'card-common-09','brief':'one small ivory crescent moon partly covered by a soft jade cloud, asleep marker, no letters'},
 {'id':'card-common-10','brief':'one rounded hexagonal jade relic socket with a gold cloud rim, transparent empty center, no object'}
]
assert len(jobs)==62
for j in jobs:
    row=by_id[j['id']];j.update({'name':row['name'],'output':row['formalOutputPath'],'outputSize':row['specification']['requestedCanvas']})
results=[]
for start in range(0,len(jobs),16):
    number=start//16+1;cells=jobs[start:start+16]
    prompt=('Use case: stylized-concept. Asset type: one production icon sprite sheet for 灵符对弈, exactly FOUR columns and FOUR rows of equal square cells, read left-to-right then top-to-bottom. '
      'Real transparent RGBA background across the whole sheet and between all sprites. The two attached actual images define the Daoist chibi hand-painted jade/teal/ivory/warm-gold style and fine rounded craft. '
      'Draw individual clean inventory/UI icons, not a screen or poster. No scene, no enclosing card, no common background plate, no sheet lines, no labels, no numbers, letters or watermarks. '
      'Each complete icon occupies the central 70 percent of its own cell with generous transparent margin. Keep all ornaments and glows within that cell; do not connect adjacent icons. '
      'Uniform optical weight, sharp readable silhouette at 48px, detailed hand-painted surfaces at 256px, restrained warm-gold lines, no plastic 3D shine, no pixel art. '
      'Square native image, desired 2048 square or highest available native size; never upscale. Layout assignment (positions are instructions only, must not be drawn):\n')
    for index,j in enumerate(cells):prompt+=f'Row {index//4+1}, column {index%4+1}: {j["brief"]}.\n'
    for index in range(len(cells),16):prompt+=f'Row {index//4+1}, column {index%4+1}: leave completely transparent and empty.\n'
    for p in POLICIES:p.read_text(encoding='utf-8-sig')
    pp=ROOT/f'prompts/icons/ui-icons-sheet-{number:02d}-v1.txt';pp.parent.mkdir(parents=True,exist_ok=True);pp.write_text(prompt,encoding='utf-8')
    req={'id':f'ui-icons-sheet-{number:02d}','target':f'art/ui/icons/ui-icons-sheet-{number:02d}-v1.png',
      'promptFile':rel(pp),'prompt':prompt,'references':['references/art/mail-ui.png','references/art/team-ui.png'],
      'transparent':True,'grid':[4,4],'cells':cells,'preparedAt':stamp(),'configSnapshot':read(ROOT/'config/image-generation.json'),
      'policyRead':[{'path':str(p),'sha256':sha(p)} for p in POLICIES]}
    write(ROOT/f'records/icons/requests/{req["id"]}-v1.json',req);results.append(req)
print(json.dumps(results,ensure_ascii=False))
