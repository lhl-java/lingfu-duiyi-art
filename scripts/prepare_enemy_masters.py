"""Create this project's six original tutorial-opponent identity briefs."""
import json
from continue_card_production import ROOT,read,write,rel,sha,stamp,POLICIES
IDENTITIES=[
 ('enemy-01','守门小道','Young boy gatekeeper, about ten, round warm face, short dark-brown topknot under a small plain jade cap, curious friendly eyebrows, simple mint-jade vest and ivory puffed trousers, short gold cloud edging, one small brass key charm at his belt. Hold one short bamboo staff in anatomical right hand, left hand relaxed open. Simple cloth shoes. Not the sword hero, no sword.'),
 ('enemy-02','竹影剑客','Adult female bamboo swordswoman, confident narrow dark eyes and oval face, long black hair in a single tightly braided high ponytail, bamboo leaf hairpin, reed-green short cape and ivory split robe over trousers, a small round bamboo rain hat tied to her back. Anatomical right hand holds one complete short bamboo sword angled down, left hand near the empty jade scabbard at her left hip. No duplicate blade, no long trailing scarf.'),
 ('enemy-03','云铃符师','Middle-aged female cloud-bell talisman master, plump oval face, kind curved eyes, short dark-teal bob gathered into ONE high side bun with ivory pearl hairpins. Rounded jade-and-cream robes, restrained coral waist cord. Anatomical right hand holds one small jade bell; left hand holds three plain ivory cloud-pattern talismans with no written glyphs. Different face and single-bun hairstyle from the young heroine.'),
 ('enemy-04','赤炉药翁','Stout elderly male red-furnace herbalist, rosy broad nose, balding crown with a short grey topknot, short auburn-and-grey moustache and squared beard. Warm brick-red alchemist apron over muted jade sleeves, ivory trousers, leather sandals, small herb satchel at hip. Anatomical right hand holds a squat dark-bronze alchemy furnace by its complete handle, left hand supports one lingzhi mushroom. Clearly different from white-bearded hero Hu Baicao.'),
 ('enemy-05','雷台守将','Stocky middle-aged male thunder-platform guardian, tan round face, short dark moustache, strong friendly brows, dark hair under a rounded jade cloud helmet. Layered deep-teal and ivory lamellar armor with warm-gold fittings, short jade cape. Anatomical right hand holds one blunt short ceremonial thunder staff with a rounded gold cloud head, left hand holds one round jade buckler. Full feet in simple armored boots. No sharp axe, no extra arms.'),
 ('enemy-06','星坛掌教','Elderly female star-altar teacher, serene slender oval face, gentle age lines and dark eyes, long silver hair braided into one high coiled bun with a small gold star-and-jade hairpin. Long ivory robe and layered sage-jade cloud cloak, restrained golden star embroidery, a small red tassel at her sash. Anatomical right hand holds one short peachwood ruyi scepter, left palm supports one small jade celestial disc. No letters, no numbers. Graceful elderly woman, not the alchemist elder.')
]
requests=[]
for cid,name,brief in IDENTITIES:
    for p in POLICIES:p.read_text(encoding='utf-8-sig')
    prompt=('Use case: stylized-concept. Asset type: ONE original 2D full-body character MASTER for the Daoist chibi card game 灵符对弈, not an illustration scene, not an animation sheet. '
      'Reference images 1 and 2 are the actual primary jade/ivory/warm-gold hand-painted style guides. Reference 3 is the already accepted hero rendering and body proportion finish only. '
      'Create this different identity, do not copy the reference hero face, hair or clothing. Large expressive head, short rounded body, clean finely painted fabric and jade/peachwood details, about 2.5 heads tall, age and gender identifiable, no plastic 3D rendering. '
      'Front three-quarter view, facing slightly toward image right, neutral ready pose with clear separation of arms and props, complete silhouette for later independent redraw animation. '
      'The entire figure including head, hair, staff/sword ends, sleeves, hands, feet and tassels fits inside generous 12 percent margins. No edge cropping. Feet around 87 percent canvas height, stable standing stance. '
      'True transparent RGBA background including all space between limbs; no floor, no opaque shadow puddle, no scene, no label, no border, no letters, written runes or watermark. Highest available native square resolution, minimum1024, no enlargement. '
      'Identity: '+brief)
    pp=ROOT/f'prompts/characters/{cid}-master-v1.txt';pp.parent.mkdir(parents=True,exist_ok=True);pp.write_text(prompt,encoding='utf-8')
    req={'id':cid,'name':name,'identity':brief,'target':f'art/characters/{cid}-master-v1.png','formal':f'delivery/characters/{cid}/master.png',
      'promptFile':rel(pp),'prompt':prompt,'references':['references/art/mail-ui.png','references/art/team-ui.png','art/characters/hero-01-master-v1.png'],
      'transparent':True,'preparedAt':stamp(),'configSnapshot':read(ROOT/'config/image-generation.json'),
      'policyRead':[{'path':str(p),'sha256':sha(p)} for p in POLICIES]}
    write(ROOT/f'records/characters/requests/{cid}-master-v1.json',req);requests.append(req)
print(json.dumps(requests,ensure_ascii=False))
