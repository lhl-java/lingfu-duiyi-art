"""Prepare only board01 table/foreground/props sources and immutable reference snapshots."""
import shutil
from pathlib import Path
from PIL import Image
from review_batch_utils import ROOT,read,write,sha,stamp

REFDIR='references/art/board01-layers-20261129'
originals={'mail-ui.png':r'F:\work\image\designs\mail-ui-v1\01-mail-event.png',
           'team-ui.png':r'F:\work\image\designs\team-ui-v2\team-ui-v2.png'}
for filename, original in originals.items():
    target=ROOT/REFDIR/filename
    assert not target.exists()
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(original,target)
    import hashlib
    assert hashlib.sha256(Path(original).read_bytes()).hexdigest()==sha(target)
    with Image.open(target) as im:
        size=list(im.size); mode=im.mode
    write(str(target.relative_to(ROOT)).replace('\\','/')+'.processing.json',dict(file=str(target.relative_to(ROOT)).replace('\\','/'),sha256=sha(target),
        operation='byte_identical_user_reference_snapshot_no_pixel_processing',sourceAbsolutePath=original,sourceSha256=sha(target),
        recordedAt=stamp(),sourceNativeCanvas=size,sourceMode=mode,artSource='existing_user_supplied_reference',
        note='Current F original snapshot; historical references/art/mail-ui.png and team-ui.png are different files.'))

background='art/scenes/board-01-background-v2.png'
world='references/art/continuation-20261127/world-map-style.png'
table='art/scenes/board-01-table-v1.png'
roles=[dict(path=background,role='Existing board01 courtyard layout/camera/environment CANDIDATE only; native1672x941 RGB, NOT accepted and below requested1920x1080 background minimum.'),
       dict(path=REFDIR+'/mail-ui.png',role='Current user-specified mail UI: accepted Daoist jade green/ivory/warm gold color/material and hand-painted finish only; never copy UI, text, characters.'),
       dict(path=REFDIR+'/team-ui.png',role='Current user-specified team UI: rounded Daoist gold-cloud carving, jade/ivory materials and clean hand-painted edges only; no UI controls or text.'),
       dict(path=world,role='User world map reference: calm environment greens, rounded architecture, hand-painted light and coherent map brushwork only; no map geometry, labels or symbols.')]
common='''Use case: stylized-concept.
Asset type: ONE transparent scene component of board-01 天游道院 in the original Daoist chibi card game 灵符对弈. Draw the requested component only, not a finished composite screenshot.
VIEW/STYLE LOCK: same centered fixed elevated top-down near-orthographic tabletop camera and soft daylight as the courtyard draft reference. Refined rounded Chinese Daoist chibi hand-painted2D craft, jade/teal greens, pale ivory, restrained warm-gold cloud edges, pale warm wood; no plastic3D, photorealism or pixel art. Draft background is a camera/palette CANDIDATE, not accepted art and not resolution proof. Mail/team inputs guide color, materials and rounded craftsmanship only. World map guides environment hues and brushwork only. Never copy their text, controls, people, map layout or scenery.
TECHNICAL OUTPUT: landscape16:9, requested native1920x1080 PNG. GENUINE RGBA transparency, alpha0 outside the requested objects and in all empty areas; never paint a checkerboard, white backdrop or black backdrop. Keep every object contour complete with clear margins. Do not add a large blank extension to pretend native detail, no upsampling. No border clipping. Camera and framing remain fixed across separate layers.
GAMEPLAY LOCK: space for TWO rows of SEVEN independently rendered minion/card portraits, upper/lower hero, bottom hand fan and left/right relic/qi must remain clear. No baked cards, card slots, characters, hero disks, HUD, buttons, labels, text, numbers, runes, taiji stamp, central magic circle, grid or gameplay markers. No dramatic shadow, beam or FX across gameplay area. No floor, courtyard, sky or environmental background baked into this transparent component. No watermark/logo/signature.
'''
specs={
 'table':'''INPUT ORDER: image1=board01 background layout draft, image2=mail materials, image3=team materials, image4=world map palette.
PRIMARY REQUEST: a single very broad rounded-rectangle duel TABLETOP surface only, full wide top-down view. A thin warm pale-wood outer structure with jade inlay, ivory inner surface and restrained narrow warm-gold cloud carving at extreme corners/rim. Tabletop roughly x7%-93%,y13%-94% of the full canvas. Very shallow near-orthographic thickness, no legs or tall rail. Broad pale ivory/wood inner plane: almost uniform low contrast, very faint material grain only. Interior gameplay rectangle x12%-88%,y19%-87% completely continuous and visually quiet, large enough for all play slots. No center ornament, cracks, deep bevel or sculpture in this clear center. Restrict all gold/cloud inlay, pronounced texture and high contrast to the thin outer rim. Preserve alpha0 outside the tabletop silhouette. Table center is opaque usable surface, never transparent center hole. No foreground foliage, separate props, clouds, scenery or character; those are other layers.
''',
 'foreground':'''INPUT ORDER: image1=actual new table CANDIDATE for component registration, image2=board01 background layout draft, image3=mail materials, image4=team materials, image5=world map palette.
PRIMARY REQUEST: FOREGROUND DECORATION ONLY, sparse separated wisps of pale soft cloud and a few rounded jade bamboo leaves at the far outside upper-left/lower-right corners. Tiny warm-gold cloud flourish may accompany one corner. NOT a table, not a frame/border, no platform, no floor, no new prop. These are quiet small corner accents over the other layers. All decoration stays outside x12%-88%,y19%-87% central gameplay rectangle, preferably confined to x0%-10% or x90%-100% and outer8% top/bottom; use clean margins so nothing clips. CENTER AND ALL GAMEPLAY/HERO/HAND/RELIC/QI SPACE MUST BE TRUE ALPHA0, no mist wash, no haze sheet, no invisible colored fill. Central field occupies at least80% of canvas and stays totally empty. Do not copy or redraw the table/background inputs; output only corner leaves/cloud accents as transparent cutouts.
''',
 'props':'''INPUT ORDER: image1=actual new table CANDIDATE for component registration, image2=board01 background layout draft, image3=mail materials, image4=team materials, image5=world map palette.
PRIMARY REQUEST: INTERACTIVE EDGE DECORATION ONLY, exactly THREE small separated rounded Daoist objects: one closed small bronze/gold cloud censer at far upper-left edge, one compact jade-and-bronze hanging bell at far upper-right edge, one ivory rolled scroll with jade ties at far lower-left edge. Fixed matching top-down near-orthographic object camera and soft daylight. Each is a modest chibi-sized readable object, no pedestal or supporting floor; no fire, smoke, glow or magical particles. Their whole silhouettes with clear margins fit the outside corner zones. All object pixels stay outside x12%-88%,y19%-87% central gameplay rectangle; do not obstruct top/bottom center heroes or the center-bottom hand fan, or mid-left/mid-right relic/qi regions. Keep each object's bounding box smaller than9% of canvas width and14% height. They occupy only tiny outer corners, not a close-up prop sheet. Everything between and behind objects must be true alpha0. Do not render a table, border, background, central altar, text or labels. No repeated censer or extra object.
'''}
for layer,spec in specs.items():
    prompt=f'prompts/continuation-20261127/board-01-{layer}-v1.txt'
    assert not (ROOT/prompt).exists()
    (ROOT/prompt).parent.mkdir(parents=True,exist_ok=True)
    (ROOT/prompt).write_text(common+spec,encoding='utf-8')
    refs=roles if layer=='table' else [dict(path=table,role='Actual new board01 tabletop CANDIDATE: shared component camera/framing and gameplay clearance; not accepted')] + roles
    write(f'records/continuation-20261127/board-01-{layer}-reference-inputs.json',refs)
write('records/continuation-20261127/board01-layers-plan.json',dict(recordedAt=stamp(),boardId='board-01',sceneMode='layered_baked_duel_plate',
    authorizedLayers=['table','foreground','props'],backgroundOwnedBy='root',backgroundDraft=dict(file=background,sha256=sha(background),nativeCanvas=[1672,941],accepted=False,nativeMinimumUnresolved=True),
    viewport=[1920,1080],camera='fixed_elevated_topdown_nearorthographic',coordinateOrigin='top-left',units='image_pixels_not_client_units',
    drawOrder=['background','table','props','foreground','client_gameplay_and_UI'],
    suggestedGameplayRectangleNormalized=[0.12,0.19,0.76,0.68],suggestedOnly=True,clientSlotValidation='not_started',
    requestedNativeCanvas=[1920,1080],allowedExport='only uniform1to1 alpha padding to1920x1080 if host returns smaller1672x941; no resize/no cropping/no shape painting',
    pivotNormalized=[0.5,0.5],newArtAcceptances=0,completedBoards=0,status='planned_not_rendered'))
print(dict(preparedPrompts=3,referenceSnapshots=2,imagesGenerated=0))
