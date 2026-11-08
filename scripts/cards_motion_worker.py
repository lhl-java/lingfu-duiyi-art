"""Prepare/adopt/review this worker's 54 independently generated card illustrations."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, hashlib, json, shutil
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
HASH = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
NOW = lambda: datetime.now(timezone.utc).isoformat()

F02 = [
"A cheerful young boy talisman apprentice, cinnamon-brown hair in one small topknot, freckles, round face, ivory short robe with jade green vest, cinnabar-red scarf, holding one red-tipped calligraphy brush and a plain ivory talisman sheet with an abstract cloud motif; in a sunlit paper-making courtyard.",
"A lively little female bell apprentice with short straight black bob hair and a single small side bun, round rosy face, ivory-and-mint robe, coral-red waist cord, one small golden ritual bell held high and one empty open palm; tiny ribbons, sunlit bamboo stairway. Make her clearly different from the twin-bun hero in reference 3.",
"One magical folded ivory-paper crane, plump chibi bird proportions, expressive jade bead eyes, folded-paper wings and one long folded neck, jade ribbon tied at its neck, a tiny coral seal-shaped decoration, hovering above a miniature pine mountain trail. It is a paper creature, not a human riding a bird.",
"One adorable plump pale-gold and white fox spirit, broad furry cheeks, amber eyes, one large fluffy curled tail, jade collar with a tiny bell, hugging a rolled ivory talisman scroll with both front paws, seated beside small peach flowers; clear four-limbed anatomy.",
"An amiable young cloud-letter courier, short straight chestnut hair with a side part, almond eyes and a slightly long face, jade short cape and ivory trousers, diagonal cream messenger bag full of rolled blank letters, holding a small jade paperweight, standing on a small cloud beside a rounded mountain post pavilion.",
"A kindly comic middle-aged male Taoist judge, broad square chibi face, thick sweeping ink-black eyebrows, short neat moustache, rounded dark-jade official hat, ivory and dark teal robe, warm-gold trim, holding one large brush and a compact jade seal; a quiet scroll archive background. Friendly, not frightening.",
"A tiny floating lantern-tassel fairy girl, silver-white straight bob hair, peach cheeks, emerald eyes, ivory petal-sleeved dress with pale jade edging, a small round lantern held beside her and two short coral tassels, cloud slippers, bright soft garden light; no butterfly wings.",
"One round ancient jade-green tortoise with four stout legs, thoughtful amber eyes and a wrinkled kind face, dark teal hexagonal shell bearing one compact warm-gold-and-jade square ceremonial seal, short coral cord, resting on a small mossy stone beside a stream. No human hands or extra feet.",
"One stout folded-paper guardian with a clearly origami ivory body, big friendly jade eyes, folded square helmet, chunky paper arms and legs, jade shoulder panels and red knots, holding a small rolled plain-paper shield; round childlike silhouette against an orderly talisman workshop. No text on its paper.",
"A composed adult female talisman master, distinctive narrow chibi face, straight black hair in a tall neat bun, half-lidded dark brown eyes, jade and ivory flowing sleeves, one coral waist tassel, performing a poised ritual step with one hand raised and a blank folded talisman fan held in the other; pale sunlit ritual court, no written glyphs.",
"A sturdy male mountain-seal general, broad round face and strong black brows, short dark beard, jade helmet with soft gold cloud crest, layered ivory paper-lamellar ceremonial armor and short coral cape, wielding one compact jade seal-mallet; grounded confident stance on a bright stone pass, friendly heroic chibi proportions.",
"One sentient floating star-pattern ritual bell spirit, a round warm-gold bell body with expressive jade eyes and a smiling opening, two small cloud-like arms, jade bead clapper, three tiny star-shaped gold ornaments floating close by, pale sky and drifting ivory cloud background. It is a bell creature, not a human.",
"A wise elderly female scroll keeper, silver straight hair in one long braid, round spectacles, long soft oval face and warm brown eyes, ivory robe with sage-green sash, sitting beside an open giant blank heavenly scroll and holding one small jade bookmark; sunlit peaceful library. Large head, short body, not the male alchemist hero.",
"A dignified elderly female supreme talisman sage, full round chibi face, white hair in a high coiled bun, jade cloud crown, gentle attentive eyes, voluminous ivory and deep emerald ceremonial robe with warm gold cloud embroidery, holding an unfurled blank celestial scroll and a jade seal, a few orderly floating blank paper slips; bright heavenly archive.",
"Spell scene only: one ivory talisman with abstract red cloud decoration attracts a single vivid blue-white lightning arc downward into a jade stone focus, pale teal clouds curling in a sunlit ritual courtyard. Dynamic readable diagonal composition, controlled gold sparks. No caster or character, no written runes.",
"Spell scene only: a warm ivory talisman unfolds a rounded translucent jade heart-protection shield around a small golden core, soft cloud curls and restrained gold glints over a tranquil pale stone surface. Protective and reassuring, crisp layered energy forms; no person, no lettering or heart UI icon.",
"Spell scene only: three blank ivory talisman ribbons gently form a jade-green binding loop around a small abstract violet spirit-light wisp, clear swirling shape and restrained warm-gold clasps. The wisp has no face or anatomy. Friendly magic, not dark horror, no written symbols.",
"Spell scene only: one pale jade purification wave spreads from a blank ivory talisman across a small patch of cloudy grey magical mist, turning it into clean sparkling water droplets and white cloud curls in soft daylight. Clear before/after light contrast, no person or UI.",
"Spell scene only: three folded ivory paper cranes carry a single blank rolled letter across a small sunlit jade-roofed mountain post pavilion, elegant curved airflow and tiny gold particles, strong center focal crane, no people and no writing anywhere.",
"Spell scene only: two small blank ivory talismans exchange positions through two distinct swirling jade wind rings, a graceful S-curve of pale wind across an empty light stone court, tiny gold leaf-shaped sparks, no people or tokens, no card slots or arrows.",
"Spell scene only: five clearly separated blue-white lightning branches converge toward one jade-gold ritual focus at the center, round ivory cloud banks and controlled gold sparks, bright Taoist heavenly power, dramatic but clean composition, no caster or written glyphs.",
"Spell scene only: a rounded jade-and-ivory yin-yang stone core suspended within two interlocking smooth golden binding circles, blank ivory paper ribbons at four outer points, soft pale teal clouds and restrained gold light, bright clean sealing magic, no written runes or UI.",
"Relic still life: one beautifully crafted cinnabar talisman brush with a polished jade-green handle shaped subtly like a bamboo stem, warm gold ferrule, soft ivory bristles tipped cinnabar red, a short coral tassel and a small jade gourd bead, displayed diagonally on warm ivory silk beside a tiny red pigment dish. No characters or writing.",
"Relic still life: one rounded warm-gold ritual bell with tiny embossed star shapes and jade cloud inlays, jade handle, short coral silk tassel, jade bead clapper, polished yet hand-painted, lying on pale ivory brocade with a few soft blue-green clouds behind. No characters, no letters or numbers.",
]
NEUTRAL = [
"One cute small stone-shell turtle, four short slate-grey legs, round curious face, pale green eyes, smooth blue-grey stone shell with a few moss spots, tiny jade cord at neck, beside a shallow sunlit creek and rounded pebbles. No seal on shell, distinct from the seal-bearing tortoise.",
"One plump orange-and-cream peach-blossom cat, huge amber eyes, tiny pink nose, one fluffy tail curling around its paws, a single peach flower behind one ear, jade bell collar, seated under soft pink blossoms. Friendly cheeky expression, full animal silhouette.",
"One round chestnut-and-ivory messenger sparrow, chubby bird head, bright black eyes, small golden beak, two wings and two feet, tiny jade-green courier band and a miniature blank paper roll carried in its beak, landing on a rounded branch beside a cloud post pavilion.",
"One grey raccoon-like mountain civet with a distinct dark eye mask and striped fluffy tail, big round head, wearing a jade short vest and carrying a small bamboo basket filled with mushrooms and peach leaves, standing on a bright garden path; four-limbed animal anatomy.",
"A cheerful young male market-going Taoist apprentice, short copper hair, tiny freckles, round broad nose, oversized straw hat, jade-and-ivory short robe, a wooden carrying pole with a gourd and a small woven bag, lively walking pose in a soft sunlit market backdrop. One original figure, not the main hero.",
"One friendly squat living mountain-gate stone guardian, large rounded granite head, moss-green brows and small glowing jade eyes, chunky short stone arms and legs, pale-grey stone torso with simple cloud carvings, small fern by one shoulder, standing beside a rounded stone gate. No readable carvings.",
"One adorable cloud-wool sheep, huge fluffy ivory head and plump body, tiny jade curved horns, pink cheeks, four short dark hooves, jade bell and coral neck cord, surrounded by a few small rounded clouds on a sunlit mountain meadow. Clear friendly sheep identity.",
"One magical lantern-dumpling creature, a plump ivory rice-dumpling body nested in a round pale-jade lantern frame, large warm brown eyes and tiny smile, two small jade mitten hands, short coral tassel under body, softly glowing gold core, bright courtyard background. No written lantern characters.",
"One charming small wooden guardian puppet, oversized rounded carved cedar head, expressive dark eyes, short jointed wooden limbs, jade cloth apron and ivory shoulder wraps, warm-gold cloud-shaped chest clasp, holding a short bamboo practice staff, in a bright house courtyard.",
"One curious little treasure-seeking weasel, slender yet chubby chibi brown body, oversized round ears, cream cheeks and chest, lively dark eyes, jade scarf, small canvas treasure pouch and one shiny rounded gold coin-like blank disc held in front paws, sunlit mossy rock background.",
"One plump black-and-ivory panda cub, enormous soft round head, small black ears and eye patches, warm brown eyes, jade short jacket and a small warm-gold yin-yang medallion, seated playfully beside bamboo shoots. One creature with four limbs, no human figure.",
"One cheerful jade-green frog with a big round head, creamy belly, small gold-brown eyes and short chubby limbs, holding one large lotus leaf as a sunshade, sitting on a round lotus pad in a tiny bright pond; soft white lotus and blue-green water background.",
"One round ivory jade-rabbit spirit, large soft upright ears, amber eyes, pale pink inner ears, tiny jade collar with gold osmanthus blossom charm, holding one small osmanthus branch, seated beside a pale jade moon-shaped stone in a bright misty garden. Cute animal, not a human girl.",
"One friendly tiny river-lantern water spirit with a round pale-blue water-drop head and plump translucent turquoise body, big dark eyes, small watery arms, cradling one lotus-shaped floating ivory-and-gold river lantern, on a calm creek in bright daylight. No text on lantern.",
"A kindly elderly bridge keeper, warm tan round face, long grey moustache and short grey beard, wide straw rain hat, russet-brown robe with a jade sash and ivory sleeves, holding a simple smooth wooden walking staff, short chibi stature, standing by a rounded white stone bridge in daylight.",
"One brave little orange tiger cub, large round head, clear dark tiger stripes, cream muzzle and paws, jade patrol cap and short ivory vest, carrying a tiny gold-framed lantern with coral tassel, bright misty mountain path. Daytime, no written labels on clothing.",
"One baby Chinese cloud-sea dragon, jade-green plump body, large round head, small ivory antlers, short gold whiskers, four tiny limbs, a single curling tail, ivory cloud tufts on back, playful amber eyes, coiling above bright clouds and distant jade peaks. No wings, no extra limbs.",
"One majestic but adorable mountain guardian lion, enormous round tawny face, soft jade-tinted curled mane, compact golden-fur body and four stout paws, gold bell on a jade collar, one thick curled tail, seated on a pale stone ledge with soft sunlit mountains. Original Chinese lion-spirit, not photorealistic.",
]
TOKENS = [
"One small spectral bamboo-sword afterimage spirit: a single short jade bamboo sword with a gentle smiling glow face near the hilt, two soft ivory cloud curls like arms, translucent pale-jade echo trail, floating above a quiet courtyard; distinct spirit illustration, not a UI sword icon.",
"One protective folded-paper person, plump ivory origami head and stout folded arms and legs, friendly jade dot eyes, a small folded gourd-shaped tuft, plain jade-and-gold cloud emblem on chest and coral cord belt, standing with open palms in a soft protective jade light. No writing on paper.",
"One little living spirit-fire puff, round amber-orange flame body, large gentle dark-brown eyes and small smile, soft ivory-gold flame tips, a tiny jade-colored glow at its core, hovering over a pale stone floor. No human limbs, no person inside the flame.",
"One tiny young greenwood sprout spirit, round pale-jade seed-bulb head with big brown eyes, two fresh green leaf ears, short root-like arms and legs, ivory belly and a tiny golden dew bead, standing on a mossy stone with gentle forest light.",
"One small thunder spirit shaped as a plump pale-blue cloud with round curious amber eyes, tiny jade mitten arms, ivory cloud tail and one short yellow lightning-shaped tuft on top, floating against soft daylight clouds. Cute and harmless, no letter-shaped symbols.",
"One energetic little furnace-fire boy spirit, round amber face and flame-shaped orange hair, dark cheerful eyes, short brick-red smith apron with jade waist cord, ivory mittens, short plump legs and simple dark shoes, standing by a small rounded alchemy stove. Distinct from the faceless fire-puff token.",
"One tiny cloud crane chick, large round fluffy ivory head and plump body, short warm-gold beak, two small wings and two pale-coral feet, a jade scarf and small gold crown tuft, standing on a small cloud above sunlit mountains. Young bird, not paper origami.",
"One playful peach-blossom sprite, a tiny round cream face framed by a five-petal pink flower hood, fresh jade-green leaf dress, short leaf arms and root-like feet, bright amber eyes, holding a small peach bud, sunlit flowering branch background.",
"One newly summoned stone guard, big rounded pale-grey pebble head and squat stacked-stone body, two chunky arms and short legs, small glowing jade eyes, warm-gold cloud-shaped shoulder caps and simple jade inlays, emerging from a low ivory dust cloud on a bright stone court.",
"One friendly origami paper tiger cub, large folded ivory head and chubby paper body, jade-black curved stripes and a round yin-yang-like jade forehead motif without text, soft gold eyes, four folded paws and one curled paper tail, tiny coral collar knot, pale garden background.",
"One adorable medicinal-aroma butterfly spirit, one small round turquoise body with gentle amber eyes, two large symmetrical mint-jade and ivory wings with soft warm-gold leaf veins, two thin gold antennae, drifting among pale herbal leaves and a few tiny gold pollen dots. No human figure.",
"One tiny star-sand lantern spirit, a round ivory gourd-shaped glowing core with big jade eyes and a smile, delicate small jade lantern ribs, warm-gold star ornaments and a short coral tassel, two tiny cloud hands, floating against soft pale-blue daylight clouds with restrained gold specks. No writing.",
]

def jobs():
    inventory = json.loads((ROOT / "records/art-inventory.json").read_text(encoding="utf-8-sig"))
    cards = [item for item in inventory["items"] if item["category"] == "card-art" and (item["card"]["factionId"] == "f02" or item["card"]["factionId"] == "neutral" and item["card"]["type"] == "minion" or item["card"]["factionId"] == "token" and item["card"]["collectible"] is False)]
    cards.sort(key=lambda c: ({"f02": 0, "neutral": 1, "token": 2}[c["card"]["factionId"]], {"minion": 0, "spell": 1, "relic": 2}[c["card"]["type"]], c["card"]["cardId"]))
    assert len(cards) == 54
    assert sum(c["card"]["factionId"] == "f02" for c in cards) == 24
    briefs = F02 + NEUTRAL + TOKENS
    assert len(briefs) == 54
    return [{"resourceId": c["id"], "cardId": c["card"]["cardId"], "name": c["name"], "factionId": c["card"]["factionId"], "type": c["card"]["type"], "brief": brief, "formalOutputPath": c["formalOutputPath"]} for c, brief in zip(cards, briefs)]

def prepare(index):
    job = jobs()[index]
    out = ROOT / "records/cards-motion-worker"
    out.mkdir(parents=True, exist_ok=True)
    preflight = []
    config = None
    for path in [ROOT.parent / "AGENTS.md", ROOT.parent / "docs/IMAGE_MODEL_POLICY.md", ROOT / "config/image-generation.json"]:
        content = path.read_text(encoding="utf-8-sig")
        preflight.append({"path": str(path), "sha256": HASH(path), "charactersRead": len(content)})
        if path.name == "image-generation.json": config = json.loads(content)
    refs = ["references/art/mail-ui.png", "references/art/team-ui.png", "art/characters/hero-02-master-v1.png"]
    prompt = f'''Use case: original 2D collectible-card illustration for 灵符对弈 (Talisman Duel).
Create exactly ONE finished square high-definition hand-painted game illustration, target 1280x1280 or larger native, minimum 1024x1024. One artwork only, not a sheet, no card frame.
Artwork identity: {job["name"]}. This name is identification for the artist only: DO NOT write any title or text in the image.
Subject brief: {job["brief"]}
Reference images: image 1 and image 2 are material, brushwork, palette and quality references only. Ignore all their UI, text, numbers, borders and example business content. Image 3 is this game's talisman hero, for the same finished hand-painted chibi visual language only; do NOT copy her identity, face, hairstyle or pose onto this distinct subject.
Unified art: Taoist Chinese fantasy, jade and teal with ivory and warm beige, restrained warm gold, coral-red accents only. Round plump forms, clear delicate HD brush shading, expressive big heads and short bodies for characters and creatures, distinct face/age/body/silhouette and appropriate clothing for each identity. Refined gold-jade craft rather than plastic shine, clean crisp readable focal shapes, soft sunlit atmosphere and painterly depth. Original friendly playful fantasy, no realistic human proportions or photoreal textures.
Composition: one clear central focal subject occupying about 65-78% of the canvas, all important silhouette, hands, feet, tail, wings or relic edges inside the square with breathing room. Use a simple softly receding contextual background that fills the square and supports this subject without visual clutter. For spell cards show the actual magical scene; for relic cards show a detailed still-life object; do not replace them with a stock human portrait. Keep the readable focal subject in the central 70 percent for later card-window use.
Absolute bans: no UI, card border, card corners, title plate, logo, signature, watermark, letters, numbers, readable Chinese, written runes, caption, grid, multi-panel, sprite sheet, checkerboard, duplicate characters, extra limbs, cropped extremities, pixel art, 3D toy rendering or blurry enlargement. Any paper decoration is abstract nonlinguistic cloud curls only. Full opaque illustrated PNG background; no transparency requested.
'''
    prompt_path = ROOT / f"prompts/cards/{job['cardId']}-v1.txt"
    prompt_path.parent.mkdir(parents=True, exist_ok=True)
    prompt_path.write_text(prompt, encoding="utf-8")
    data = {**job, "preparedAt": NOW(), "preflight": preflight, "configSnapshot": config, "prompt": prompt_path.relative_to(ROOT).as_posix(), "references": [{"path": ref, "sha256": HASH(ROOT / ref), "role": "style only"} for ref in refs], "status": "prepared_not_generated"}
    (out / f"{job['cardId']}-job.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"cardId": job["cardId"], "name": job["name"], "prompt": prompt, "references": [str(ROOT / ref) for ref in refs], "existing": (ROOT / f"art/cards/{job['cardId']}-v1.png").exists()}, ensure_ascii=False))

def adopt(index, source, receipt):
    job = jobs()[index]
    job_path = ROOT / f"records/cards-motion-worker/{job['cardId']}-job.json"
    data = json.loads(job_path.read_text(encoding="utf-8"))
    src = Path(source)
    art = ROOT / f"art/cards/{job['cardId']}-v1.png"
    formal = ROOT / job["formalOutputPath"]
    if art.exists() or formal.exists(): raise SystemExit("refuse overwrite")
    formal.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, art)
    shutil.copy2(art, formal)
    with Image.open(art) as im:
        im.verify()
    with Image.open(art) as im:
        width, height, mode, meta = im.width, im.height, im.mode, list(im.info.keys())
    record = {"schema": "lingfu-duiyi.image-generation.v1", "resourceId": job["resourceId"], "cardId": job["cardId"], "name": job["name"], "file": art.relative_to(ROOT).as_posix(), "sha256": HASH(art), "generatedAt": NOW(), "generatedAtEvidence": "记录时间为宿主生成返回后复制时的UTC时间；宿主未返回精确生成时间", "tool": "image_gen.imagegen", "route": "builtin", "art_source": "host_image", "configSnapshot": data["configSnapshot"], "submittedParameters": {"model": None, "quality": None, "transparent_background": False, "promptFile": data["prompt"], "referenced_image_paths": [str(ROOT / ref["path"]) for ref in data["references"]]}, "actualModel": None, "actualQuality": None, "unverifiedReason": "宿主管理，tool无model/quality选择器；返回未披露型号质量证据", "native": {"width": width, "height": height, "format": "PNG", "mode": mode}, "prompt": data["prompt"], "references": data["references"], "evidence": {"toolReceipt": receipt, "builtinOutputPath": str(src), "pngMetadataKeys": meta, "outputFileTimeUtc": datetime.fromtimestamp(src.stat().st_mtime, timezone.utc).isoformat(), "outputFileTimeMeaning": "宿主缓存文件mtime，不等同模型返回的生成时间"}, "visualReview": {"status": "pending_review"}, "unityValidation": "not_started", "scope": "opaque independent card illustration only; not alpha portrait or animation"}
    art.with_suffix(".png.generation.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    derived = {"schema": "lingfu-duiyi.image-processing.v1", "file": formal.relative_to(ROOT).as_posix(), "sha256": HASH(formal), "processedAt": NOW(), "operation": "byte_copy", "resized": False, "nativeSize": [width, height], "exportSize": [width, height], "derivedFrom": {"file": art.relative_to(ROOT).as_posix(), "sha256": HASH(art), "generationRecord": art.with_suffix(".png.generation.json").relative_to(ROOT).as_posix()}, "actualModel": None, "actualQuality": None, "modelEvidence": "See generation record; undisclosed", "visualReview": "pending_review", "unityValidation": "not_started"}
    formal.with_suffix(".png.processing.json").write_text(json.dumps(derived, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    data.update({"status": "generated_pending_visual_review", "artPath": art.relative_to(ROOT).as_posix(), "formalPath": formal.relative_to(ROOT).as_posix(), "sha256": HASH(art), "nativeSize": [width, height]})
    job_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"cardId": job["cardId"], "name": job["name"], "artPath": str(art), "formalPath": str(formal), "nativeSize": [width, height], "squareMinimumMet": width == height and width >= 1024, "sha256": HASH(art)}, ensure_ascii=False))

def review(index, verdict, note):
    job = jobs()[index]
    art = ROOT / f"art/cards/{job['cardId']}-v1.png"
    gen_path = art.with_suffix(".png.generation.json")
    record = json.loads(gen_path.read_text(encoding="utf-8"))
    record["visualReview"] = {"status": verdict, "reviewedAt": NOW(), "method": "实际查看内置工具返回的原生成图；此记录仅美术视觉检查", "observation": note, "reviewedSha256": HASH(art), "notProven": ["alpha portrait extraction", "character animation", "Unity display and crop"]}
    gen_path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    formal = ROOT / job["formalOutputPath"]
    process_path = formal.with_suffix(".png.processing.json")
    derived = json.loads(process_path.read_text(encoding="utf-8"))
    derived["visualReview"] = record["visualReview"]
    process_path.write_text(json.dumps(derived, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    job_path = ROOT / f"records/cards-motion-worker/{job['cardId']}-job.json"
    data = json.loads(job_path.read_text(encoding="utf-8"))
    data["status"] = verdict
    data["visualReview"] = record["visualReview"]
    job_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"cardId": job["cardId"], "visualStatus": verdict}, ensure_ascii=False))

p=argparse.ArgumentParser()
p.add_argument("mode", choices=["list", "prepare", "adopt", "review"])
p.add_argument("--index",type=int)
p.add_argument("--source")
p.add_argument("--receipt")
p.add_argument("--verdict",choices=["passed_visual", "needs_revision"])
p.add_argument("--note")
a=p.parse_args()
if a.mode=="list": print(json.dumps(jobs(),ensure_ascii=False))
elif a.mode=="prepare": prepare(a.index)
elif a.mode=="adopt": adopt(a.index,a.source,a.receipt)
else: review(a.index,a.verdict,a.note)
