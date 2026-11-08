"""Prepare prompts and record/copy native f01 card art. No image API or image drawing."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import argparse, hashlib, json, shutil
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
TZ=timezone(timedelta(hours=-4))
DESIGNS=[
('minion-01','A young boy sword apprentice with a round cheerful face, short straight chestnut hair in a tiny topknot, mint-jade training tunic, ivory trousers, gold headband, one short peachwood practice sword held diagonally in both hands. He listens to the wind with an alert smile, standing on a mossy round training stone; a few bamboo leaves move past. Full body, three-quarter front; exactly two arms and two legs.'),
('minion-02','A lean young adult male bamboo swordsman, long narrow smiling face, black high ponytail tied with a bamboo-green ribbon, darker jade sleeveless robe over ivory sleeves, green bamboo hat hanging on his back, one straight steel jian with bamboo-node hilt. Calm diagonal guard in a sunlit bamboo courtyard. Full body three-quarter front, a different older face from the child apprentice.'),
('minion-03','A broad-shouldered middle-aged male sword attendant with a square friendly face, thick straight eyebrows, short black beard, neat dark bun, pine-green layered padded tunic with pale embroidered pine sprigs and a round jade chest clasp. He holds one sheathed stout peachwood sword upright; an ancient pine and gray stone stair are behind. Full body front three-quarter, compact chibi build, dignified and sturdy.'),
('minion-04','A confident young female cloud-treading swordswoman with an oval face, bright dark eyes, long straight dark-blue hair in a high tail, jade-and-ivory short riding robe, gold cloud pins and soft boots. One silver straight jian extended sideways; the other hand forms a balancing gesture. She lightly steps onto a low cloud curling above a stone bridge, full body with both boots and sword tip fully visible. Friendly heroic chibi proportions.'),
('minion-05','A tiny sentient peachwood sword spirit, not a human: a plump carved peachwood sword with a rounded face in its hilt, lively jade eyes, tiny branch-like arms, two short wooden feet, pink blossom bud on its pommel and a jade ribbon around its grip. Floating just above a mossy peach grove stump, soft peach petals and pale jade mist. Complete one-piece body and all little limbs visible; charming Daoist chibi magical creature.'),
('minion-06','A youthful male wandering sword courier with a heart-shaped tan face, short tied auburn hair and a pale teal travel scarf, jade short coat, ivory cross-body satchel, compact rolled cloak. His straight jian is safely sheathed at his left hip; he points toward two distant returning wild geese above layered pale mountains. Full-body chibi traveler on a stone mountain path, energetic open posture; no weapon cropped.'),
('minion-07','An elderly female sword teacher with a softly angular kindly face, thick white frost-like eyebrows, silver hair in a compact bun, a short ivory fur-edged jade robe and dark warm jade trousers. She rests both hands on the pommel of one sheathed sword planted beside her, among delicate frost on stone and a small pine. Full-body broad chibi proportions, thoughtful smile, clear age and identity distinct from all younger sword users.'),
('minion-08','An impish teenage junior swordswoman with a round mischievous face, black hair in two short straight pigtails, jade ribbon bows, ivory tunic under a mint vest, gold belt and cinnabar cord. She holds exactly TWO short matching silver straight swords, one in each hand, in a playful outward guard; full body and both sword tips inside the frame. Training yard with peach petals, cute compact chibi proportions, two natural arms only.'),
('minion-09','A living mountain-guard stone lion cub: plump pale gray-green carved stone body, enormous round head with soft curled stone mane, kind amber eyes, jade forehead ornament, small gold bells on a cinnabar collar. Four short sturdy paws, one front paw on a little stone ball, curled tail visible. Full creature on a mossy Daoist temple step with a softly suggested round jade roof behind; stylized painted stone, not realistic animal fur.'),
('minion-10','A plump sword crane spirit with fluffy ivory body, long but rounded neck, peach-red crown, big intelligent dark eyes, jade-tinted feather tips and two short golden legs. A tiny jade sword-shaped amulet hangs from its neck; folded wings relaxed while standing on a rounded mountain rock. Full crane including feet, beak and tail visible, airy pale turquoise clouds and distant pine peaks; adorable Daoist chibi creature, not realistic bird.'),
('minion-11','An old male hidden-blade Daoist with a wide wrinkled face, tiny amused eyes, white sideburns and short tied beard, soft ochre-ivory hat, faded dark-jade robe patched neatly with ivory cloth, round belly and short legs. He carries a plain wooden walking staff that conceals a sword, with only an elegant warm-gold pommel detail. Full-body cheerful stance beside a quiet mountain tea hut and bamboo basket; very distinct from the heroic young male.'),
('minion-12','A small morning-star sword fox spirit with exactly ONE fluffy tail, oversized head, pointed ears, bright jade-green eyes, ivory fur with soft warm-gray ear tips, one tiny gold star forehead marking and a jade-and-gold collar. A small sheathed peachwood sword is tied along its back without covering the tail. Four visible short paws on a dew-covered stone terrace at pale dawn; friendly wise expression, no extra tails or limbs.'),
('minion-13','A commanding adult female wind-sword master, tall within compact chibi proportions, almond-shaped confident eyes, long black hair in a single high bun with a jade wind pin, deep emerald outer robe, ivory wide trousers and gold ruyi edging. One elegant steel jian held lowered in her right hand; her left hand guides a soft spiral of mint wind and two falling leaves. Full body standing on a wind-swept cliff terrace, weapon and feet fully visible.'),
('minion-14','A serene elderly male sword immortal with a long rounded forehead, bright gentle eyes, white hair in a topknot, flowing straight white moustache and short beard, ivory robe with pale-jade sleeves and understated gold taiji belt. One slender jade-green sword floats vertically beside his open hand, entirely inside the frame. He stands on a tiny soft ruyi cloud above a tranquil mountain lake, full body, large head and short chibi torso, warm humane expression.'),
('spell-01','A single brilliant jade-green crescent sword stroke sweeping diagonally from lower left to upper right through clear air above a bamboo courtyard stone path. A small complete peachwood jian at the origin of the stroke, a few bright cut leaves and soft ivory wind ribbons; one decisive clean attack moment, strong readable silhouette. No human is necessary, no enemy wounds or gore.'),
('spell-02','Three large fresh bamboo leaves form a staggered stepping path above a shallow bright stream, while one jade-silver sword streak darts forward between them, leaving three clear curved ivory wind afterimages. Suggest agile pursuit through motion and scenery, no repeated humanoid copies. Rounded rocks and bamboo foliage, playful Daoist magic, focused readable diagonal action scene.'),
('spell-03','Exactly seven short jade-and-silver straight swords forming an elegant circular defensive sword array over a pale-gray stone roundel, each blade spaced clearly, with soft swirling ivory snowflakes and a mint vortex joining them. No runic writing or numbers, no character. Strong readable ring of swords, restrained cool blue accent inside the jade/ivory/gold palette.'),
('spell-04','A single sheathed peachwood sword resting horizontally on a rounded meditation stone, with a warm jade glow gathering into one calm luminous orb above its hilt. Gentle ivory breath-like ribbons circle the sword and a nearby bamboo leaf; quiet mountain pavilion courtyard behind. Clearly a recovery/restoration spell scene, serene and readable, no person required.'),
('spell-05','One translucent upright jade sword at the center of a rounded ivory-and-jade magical shield, warm-gold curved guard lines suggesting protective sword intent. The shield turns aside two small dark stone fragments without violence; soft ruyi clouds beneath, quiet blurred temple terrace behind. Protection is immediately legible, no text, no human and no weapon bundle.'),
('spell-06','Three distinct sweeping jade sword arcs cross in a controlled rhythm against softly glowing peach-and-gold evening clouds above a Daoist stone platform, with one complete steel jian tracing the final low arc. The arcs remain separate and readable, warm sunset accents restrained, magical consecutive slash moment, no humanoid duplication, no blood or damage numerals.'),
('spell-07','A circular gust of translucent jade wind threads through a grove of rounded bamboo stalks, lifting a neat spiral of bamboo leaves around one suspended ivory-green sword. Depth layers show foreground leaves and a calm distant stone path. The spell feels like a bamboo forest listening and answering with wind; clean high-definition brushwork, magical and lively, no person or text.'),
('spell-08','A majestic yet friendly Daoist unification spell: many small jade sword lights converge into ONE complete luminous jade jian above a soft ivory taiji-shaped cloud, with a restrained warm-gold halo and distant pale green immortal peaks. One clear central sword silhouette, layered calm radiance rather than dense particles, no written talismans or letters. Premium powerful spell card illustration.'),
('relic-01','A single complete closed bamboo sword case, three-quarter view diagonally across a clean ivory silk-covered stone pedestal. Rounded jade-green bamboo node structure, subtle warm-gold hinges and latch, ivory cloth wrap, one small cinnabar tassel and a tiny jade bead. One case only, no visible extra swords or people; soft bamboo courtyard background kept secondary. High-definition hand-painted collectible magical artifact still life.'),
('relic-02','A single complete peachwood straight sword displayed diagonally on a low pale-gray carved stone rest, tip and pommel fully inside the frame. Warm peachwood grain, a subtle carved pine-needle pattern on the blade, jade pommel disk, restrained warm-gold guard, one short deep-jade cord. Soft moss and out-of-focus pine courtyard background; one weapon only, no person, no writing or card border. Rounded friendly Daoist hand-painted artifact still life.')]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def wr(p,data):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def relative(p):return p.relative_to(ROOT).as_posix()
def preflight(index):
    key,design=DESIGNS[index-1];card_id='collectible-f01-'+key
    inventory=json.loads((ROOT/'records/art-inventory.json').read_text(encoding='utf-8-sig'))
    item=next(x for x in inventory['items'] if x.get('card',{}).get('cardId')==card_id)
    reads=[]
    for path in [ROOT.parent/'AGENTS.md',ROOT.parent/'docs/IMAGE_MODEL_POLICY.md',ROOT/'config/image-generation.json']:
        content=path.read_text(encoding='utf-8-sig')
        reads.append({'path':str(path),'sha256':sha(path),'charactersRead':len(content)})
    config=json.loads((ROOT/'config/image-generation.json').read_text(encoding='utf-8-sig'))
    refs=['references/art/mail-ui.png','references/art/team-ui.png']
    previous=ROOT/'art/cards/collectible-f01-minion-01-v1.png'
    if index==1:refs.append('art/characters/hero-01-master-v1.png')
    elif index<=14:refs.append('art/cards/collectible-f01-minion-01-v1.png')
    elif index==15:refs.append('art/cards/collectible-f01-minion-01-v1.png')
    elif index<=22:refs.append('art/cards/collectible-f01-spell-01-v1.png')
    elif index==23:refs.append('art/cards/collectible-f01-minion-01-v1.png')
    else:refs.append('art/cards/collectible-f01-relic-01-v1.png')
    prompt=('Use case: stylized-concept / collectible card illustration.\n'
        'Create ONE complete original square card artwork for 灵符对弈, independent high-definition painted image, not a sprite sheet. '
        'Input images 1 and 2 are style references only: follow their rounded Daoist chibi forms, fine jade-green/ivory/warm-gold hand-painted materials and refined finish. '
        'Image 3 is a same-project character/card rendering reference for style and paint quality only; do not copy its face, pose, layout or subject identity. '
        'New subject: '+design+'\n'
        'Art direction: rounded plump shapes, expressive large heads and short bodies for characters, softly painted shading, delicate but clear outlines, rich jade/teal/ivory palette, modest warm-gold detail and tiny cinnabar accents. '
        'One readable focal subject fills about 65-80 percent of the frame; keep the entire character/creature or key weapon inside with breathing room. '
        'Use a complete softly detailed matching environment with controlled depth, clear value separation and a quiet central silhouette, full-bleed square scene. '
        'Not photorealistic, not 3D plastic, not pixel art; no dense noise, no blurred upscale. '
        'No UI panel, card frame, decorative border, title, numbers, letters, readable writing, logo or watermark. '
        'Opaque scene background. Desired native 1536x1536 square, at least 1024x1024; actual native output dimensions must be recorded and never upscaled.')
    path=ROOT/f'prompts/{card_id}-v1.txt';path.parent.mkdir(parents=True,exist_ok=True);path.write_text(prompt,encoding='utf-8')
    pre={'cardId':card_id,'name':item['name'],'index':index,'preparedAt':datetime.now(TZ).isoformat(),
         'rulesRead':reads,'configSnapshot':config,'prompt':relative(path),'promptSha256':sha(path),
         'references':[{'path':r,'sha256':sha(ROOT/r),'role':'style reference' if i<2 else 'same project rendering reference, not identity'} for i,r in enumerate(refs)]}
    wr(ROOT/f'records/f01-production/{card_id}.preflight.json',pre)
    print(json.dumps({'cardId':card_id,'name':item['name'],'prompt':prompt,'references':[str(ROOT/r) for r in refs],
                      'preflight':'records/f01-production/'+card_id+'.preflight.json','rulesRead':reads},ensure_ascii=False))
def record(index,source):
    key,_=DESIGNS[index-1];card_id='collectible-f01-'+key
    pre=json.loads((ROOT/f'records/f01-production/{card_id}.preflight.json').read_text(encoding='utf-8'))
    src=Path(source);target=ROOT/f'art/cards/{card_id}-v1.png';target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():raise RuntimeError('Refuse overwriting existing card art')
    shutil.copyfile(src,target);im=Image.open(target);im.verify();im=Image.open(target)
    stamp=getattr(src.stat(),'st_birthtime',src.stat().st_ctime)
    generated_at=datetime.fromtimestamp(stamp,TZ).isoformat()
    data={'file':relative(target),'sha256':sha(target),'generatedAt':generated_at,'recordedAt':datetime.now(TZ).isoformat(),
          'width':im.width,'height':im.height,'format':im.format,'mode':im.mode,
          'tool':'image_gen.imagegen','route':'builtin','callId':src.stem,
          'configSnapshot':pre['configSnapshot'],
          'submittedParameters':{'model':None,'quality':None,'transparent_background':False,
                                 'referenced_image_paths':[str(ROOT/r['path']) for r in pre['references']]},
          'actualModel':None,'actualQuality':None,
          'unverifiedReason':'宿主管理，工具无model/quality选择器且未披露实际型号与质量。',
          'evidence':{'returnedFields':['image_url','output_hint'],'returnedNativePath':str(src),'resultId':src.stem,
                      'imageMetadataKeys':list(im.info),'timestampEvidence':{'kind':'file_creation_time_not_service_timestamp',
                        'sourceFileBirthTimeUnix':stamp,'sourceFileCreationTimeUtc':datetime.fromtimestamp(stamp,timezone.utc).isoformat(),
                        'serviceTimestampDisclosed':False}},
          'prompt':pre['prompt'],'promptSha256':pre['promptSha256'],'references':pre['references'],
          'preflightRecord':f'records/f01-production/{card_id}.preflight.json',
          'nativePixelsUnscaled':True,'acceptance':'needs_visual_review',
          'scope':'card illustration only, not transparent battlefield portrait or animation'}
    wr(Path(str(target)+'.generation.json'),data)
    delivery=ROOT/f'delivery/cards/art/{card_id}.png';delivery.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(target,delivery)
    proc={'file':relative(delivery),'sha256':sha(delivery),'width':im.width,'height':im.height,'format':im.format,'mode':im.mode,
          'processedAt':datetime.now(TZ).isoformat(),'tool':'filesystem copy','modelInvoked':False,
          'derivedFrom':[{'file':relative(target),'sha256':sha(target),'generationRecord':relative(Path(str(target)+'.generation.json'))}],
          'operation':'byte_identical_copy','resized':False,'sourceAndOutputHashIdentical':sha(delivery)==sha(target),
          'acceptance':'needs_visual_review'}
    wr(Path(str(delivery)+'.processing.json'),proc)
    print(json.dumps({'cardId':card_id,'name':pre['name'],'nativePath':relative(target),'deliveryPath':relative(delivery),
                      'size':list(im.size),'sha256':sha(target),'generationRecord':relative(Path(str(target)+'.generation.json'))},ensure_ascii=False))
def accept(index,note):
    key,_=DESIGNS[index-1];card_id='collectible-f01-'+key
    gen=ROOT/f'art/cards/{card_id}-v1.png.generation.json';r=json.loads(gen.read_text(encoding='utf-8'));r['acceptance']='passed_static_card_art_review_pending_unity';r['visualReview']={'reviewedAt':datetime.now(TZ).isoformat(),'method':'actual tool image output visually inspected','note':note,'battlefieldPortraitComplete':False,'animationComplete':False};wr(gen,r)
    proc=ROOT/f'delivery/cards/art/{card_id}.png.processing.json';p=json.loads(proc.read_text(encoding='utf-8'));p['acceptance']=r['acceptance'];p['visualReview']=r['visualReview'];wr(proc,p)
    wr(ROOT/f'records/f01-production/{card_id}.acceptance.json',{'cardId':card_id,'name':json.loads((ROOT/f'records/f01-production/{card_id}.preflight.json').read_text(encoding='utf-8'))['name'],'file':p['file'],'sha256':p['sha256'],'size':[r['width'],r['height']],'generationRecord':relative(gen),'acceptance':r['acceptance'],'visualReview':r['visualReview']})
    print(json.dumps({'cardId':card_id,'acceptance':r['acceptance']},ensure_ascii=False))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('mode',choices=['prepare','record','accept']);a.add_argument('index',type=int);a.add_argument('--source');a.add_argument('--note');args=a.parse_args()
    if args.mode=='prepare':preflight(args.index)
    elif args.mode=='record':record(args.index,args.source)
    else:accept(args.index,args.note)
