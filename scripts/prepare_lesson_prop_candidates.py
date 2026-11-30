"""Prepare and package nine original lesson-map prop contracts without accepting them."""
import argparse
from datetime import datetime, timezone
import hashlib
import html
import json
from pathlib import Path
import subprocess
import sys
from PIL import Image, ImageDraw, PngImagePlugin

ROOT = Path(__file__).resolve().parents[1]
REC = 'records/continuation-20261127/lesson-props'
PRO = 'prompts/continuation-20261127/lesson-props'
QA = 'qa/continuation-20261127/lesson-props'
ART = 'art/scenes/lesson-props'

def read(p):
    return json.loads((ROOT / p).read_text(encoding='utf-8-sig'))

def write(p, value):
    q = ROOT / p
    q.parent.mkdir(parents=True, exist_ok=True)
    q.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()

def stamp():
    return datetime.now(timezone.utc).isoformat()

def contracts():
    return [(r, v) for r in read('records/art-inventory.json')['items']
            if r['id'].startswith('lesson-prop-') for v in r['variants']]

def key(v):
    return v['id'].replace('::', '--')

def source(v):
    revised=f'{ART}/{key(v)}-v2.png'
    return revised if (ROOT/revised).exists() else f'{ART}/{key(v)}-v1.png'

SUBJECTS = {
 'lesson-prop-01::available': 'AVAILABLE LESSON NODE. A single upright circular jade-green medallion: softly bevelled warm gold outer rim, small symmetrical ivory ruyi-cloud curls at its lower left and right, a clean ivory-and-jade taiji emblem inset in the center, one short restrained cinnabar-red tassel at bottom. Fully available and calm: jade surface bright but no external aura, lock or completion badge. The full node occupies about 75 percent of canvas width and 78 percent of height, centered at (50%,50%). Front view, a very slight visible lower bevel only, no tilted or isometric face. This is a reusable standalone map node, no terrain or character.',
 'lesson-prop-01::selected': 'SELECTED LESSON NODE. Use the supplied available-node source as strict geometry/identity reference: keep the same circular taiji face, gold rim, both ivory cloud curls and bottom red tassel, same camera, same pixel scale and anchor. Independently redraw only the selected treatment: slightly brighter jade, a clearly brighter warm-gold double edge and a narrow soft turquoise rim light hugging its silhouette. No detached halo ring because that is another asset. No lock or check badge. Keep the same 75%-width/78%-height layout and center (50%,50%).',
 'lesson-prop-01::locked': 'LOCKED LESSON NODE. Use the supplied available-node source as strict geometry/identity reference: same circular taiji face, gold rim, ivory cloud curls, bottom red tassel, exact camera/scale/anchor. Redraw in muted gray-jade and soft antique gold, reduced internal light, the taiji still visible. Add ONE small closed jade-and-gold padlock attached over the lower front of the circular face, with recognizable shackle/keyhole inspired by the accepted lock icon. No gray opaque overlay, words, chains across the whole image, aura or check badge. Keep same 75%-width/78%-height centered layout.',
 'lesson-prop-01::completed': 'COMPLETED LESSON NODE. Use supplied available-node source as strict geometry/identity reference: same circular taiji face, gold rim, both ivory cloud curls and bottom red tassel, exact camera/scale/anchor. Independently redraw a subtly richer polished jade face with warm gold edge. Attach ONE small rounded jade completion seal badge with a simple ivory check shape at lower right of the rim; preserve the central taiji. No readable letters, crown, stars, lock or external aura. Keep same 75%-width/78%-height centered layout.',
 'lesson-prop-02::default': 'LESSON PATH CONNECTOR. A single delicate gently curving S-shaped trail made of nine evenly spaced rounded ivory-jade stepping-stone beads with soft warm-gold bevels. Trail starts at lower-left (20%,78%) and ends upper-right (80%,22%), stays inside 15% safe margins. Small cloud-scroll terminals at each end in the same ivory-jade-gold material family. Each bead has enough separation to read as a dotted progress path at native 256px. Thin elegant connector, not a road patch, arrow, necklace, rope, UI panel or giant solid ribbon. No terrain, floor, glow wash, characters, numbers or lettering.',
 'lesson-prop-03::default': 'LOCKING SEAL. ONE isolated Daoist closed padlock with a jade-green softly rounded shield body, thick curved warm-gold shackle, crisp keyhole and ivory-gold ruyi cloud ornaments, faithfully following the accepted lock-icon input. Behind its center sit exactly two short crossed ivory-yellow talisman paper slips bearing only a few abstract cinnabar decorative strokes, no legible characters. The padlock remains the main large readable silhouette. Front view, centered, entire object 72% width/78% height. No chain, frame, background, scene, extra locks or aura.',
 'lesson-prop-04::default': 'LESSON COMPLETION JADE SEAL. ONE cute squat jade stamp/seal in gentle front three-quarter view: square polished pale-jade base with bevelled corners, darker green cloud-carved rounded handle rising from top, fine warm-gold edge fittings and a tiny red cord loop at side. On its broad front face, a small ivory check-shaped inlay inside a simple gold circle communicates completion, no letters or carved text. Chunky rounded Daoist prop, refined hand-painted jade translucency, readable simple silhouette. Centered, 72% width/76% height, fully visible with generous margins. No ink pad, scroll, ground, shadow, floor, duplicate seal or particles.',
 'lesson-prop-05::default': 'CURRENT NODE HALO OVERLAY ONLY. A single delicate circular ring of soft jade-turquoise light around an EMPTY FULLY TRANSPARENT center, centered in square canvas. Diameter 78% of canvas. Thin warm-gold hand-painted rim with four restrained ivory ruyi-cloud curls at diagonal quadrants, a few tiny gold motes closely hugging the ring, and subtle soft alpha-fading teal luminance. Broad transparent central aperture at least 56% canvas diameter so a lesson node can be placed beneath. Face-on circular view, no perspective ellipse. No solid disc, taiji emblem, padlock, trophy, platform, UI button, floor or opaque haze. Transparent inside and outside ring.',
 'lesson-prop-06::default': 'LESSON REWARD CHEST. ONE adorable squat closed reward chest, same accepted-game jade/ivory/gold/cinnabar craft finish as the supplied sealed-pack material reference, NOT a packet. Rounded warm ivory wooden/silk lacquer box with jade-green domed lid, softly sculpted gold corner bands and cloud curls, a central small gold taiji clasp, a short red cord tassel at right. Gentle front three-quarter view showing top/front/right side, chunky chibi proportions, width about1.2 times height. Lid firmly closed, no light rays, cards, coins spilling, separate reward objects or ribbons obstructing clasp. Centered, 76% width/70% height, complete within generous transparent margins; no floor or cast shadow.'
}

def prepare():
    rows = contracts()
    assert len(rows) == 9
    base = [
        dict(path='delivery/ui/screens/lesson_map--available.png', role='accepted same-game lesson selection layout: intended small-map gameplay context and material hierarchy only; its native prop dependencies remain incomplete'),
        dict(path='references/art/mail-ui.png', role='primary user-mandated Daoist chibi jade/ivory/warm-gold hand-painted palette, soft sculpted material and cloud finish; do not copy UI or text'),
        dict(path='references/art/team-ui.png', role='primary user-mandated rounded cloud/ruyi ornament, material hierarchy and refined hand-painted finish; do not copy UI or text'),
        dict(path='references/art/continuation-20261127/world-map-style.png', role='user-mandated Q-style map painting: soft rounded shapes, bright clean environmental palette and prop-scale coherence; no landscape or labels copied')
    ]
    items = []
    for row, v in rows:
        assert row['specification']['requestedCanvas'] == [256, 256]
        refs = list(base)
        if v['id'] in ('lesson-prop-01::selected','lesson-prop-01::locked','lesson-prop-01::completed'):
            refs.insert(0, dict(path=f'{ART}/lesson-prop-01--available-v1.png', role='candidate available-node identity/geometry/scale anchor for the four-state family; not yet accepted'))
        if v['id'] in ('lesson-prop-01::locked','lesson-prop-03::default'):
            refs.insert(0,dict(path='delivery/ui/icons/icon-046.png',role='accepted same-game jade/gold Daoist lock identity: shackle, keyhole, cloud silhouette and material'))
        if v['id'] in ('lesson-prop-04::default','lesson-prop-06::default'):
            refs.insert(0,dict(path='art/props/pack-01-sealed-v1.png',role='user-accepted same-game rounded jade/ivory/warm-gold/red-cord prop material and hand-painted detail density only; do not copy packet silhouette'))
        for i,r in enumerate(refs,1):
            r['inputImageIndex'] = i
            r['absolutePath'] = str(ROOT / r['path'])
            if (ROOT/r['path']).is_file():r['sha256'] = sha(r['path'])
        prompt = ('Use case: stylized-concept.\nAsset type: ONE independent transparent hand-painted lesson-map prop for 灵符对弈, a Daoist chibi card game.\n'
            + '\n'.join(f"Input image {r['inputImageIndex']}: {r['role']}." for r in refs)
            + '\nPrimary request: ' + SUBJECTS[v['id']] + '\n'
            + 'Art direction: faithful high-definition Daoist Q-version, rounded full forms, jade green and teal, warm ivory/cream, refined warm-gold bevels, restrained cinnabar-red accents, soft hand-painted volume and fine cloud/ruyi details. Maintain same light direction upper-left. This asset will be downsampled to256x256: strong clean silhouette, moderate detail that survives native scale.\n'
            + 'Technical output: native square requested1344x1344 or1254x1254, minimum1024; actual TRANSPARENT RGBA background including all object gaps. Keep all tips, curls, tassels and highlights at least8% canvas from edges, centered anchor. No clipping. One object/use only.\n'
            + 'Exclude: text, labels, numbers, readable letters or characters, logo, watermark, border, sheet, contact sheet, multiple variants, duplicated objects, backdrop, opaque checkerboard, terrain, ground plane, cast shadow, photorealism, plastic toy3D or thick cartoon outline. Do not reproduce any UI from references.\n')
        prompt_path = f'{PRO}/{key(v)}-v1.txt'
        (ROOT/prompt_path).parent.mkdir(parents=True,exist_ok=True)
        if not (ROOT/prompt_path).exists():(ROOT/prompt_path).write_text(prompt,encoding='utf-8')
        ref_path = f'{REC}/{key(v)}-reference-inputs.json'
        write(ref_path,refs)
        items.append(dict(id=v['id'], name=row['name'], state=v['state'], source=source(v), file=v['outputPath'],
                          specification=row['specification'],prompt=prompt_path,referenceRecord=ref_path, status='prepared_not_generated'))
    write(f'{REC}/production-plan.json',dict(recordedAt=stamp(),contractsSource='records/art-inventory.json',
        contractsSourceSha256=sha('records/art-inventory.json'),contractRows=6,expectedUses=9,items=items,
        artAcceptance='pending',allGameArtComplete=False,sharedInventoryModified=False))
    print(json.dumps({'prepared':len(items),'plan':f'{REC}/production-plan.json'}))

def measure(im):
    a=im.getchannel('A'); b=a.getbbox(); visible=a.point(lambda x:255 if x>8 else 0).getbbox()
    return dict(extrema=list(a.getextrema()),fullyTransparentPixels=a.histogram()[0],
        bbox=list(b) if b else None,visibleAlphaThreshold=8,visibleBbox=list(visible) if visible else None,
        marginsLTRBPixels=[visible[0],visible[1],im.width-visible[2],im.height-visible[3]] if visible else None)

def package(variant_id):
    row,v=next((r,v) for r,v in contracts() if v['id']==variant_id)
    src=source(v); gen=read(src+'.generation.json'); assert sha(src)==gen['sha256']
    out=v['outputPath']
    if (ROOT/out).exists():
        prior=read(out+'.processing.json')
        assert prior['artAcceptance']=='candidate_pending_user_review' and prior['source'].startswith(ART+'/'),out
        assert prior['source']!=src,'Refuse to repeat identical packaging'
        write(f'{REC}/{key(v)}-superseded-delivery-record.json',prior)
    with Image.open(ROOT/src) as opened:
        opened.load(); assert opened.mode=='RGBA' and min(opened.size)>=1024 and opened.width==opened.height
        native=list(opened.size); source_alpha=measure(opened)
        assert source_alpha['extrema'][0]==0 and source_alpha['fullyTransparentPixels']>0
        assert min(source_alpha['marginsLTRBPixels'])>=4,source_alpha
        cleaned=opened.copy();cleaned.putalpha(cleaned.getchannel('A').point(lambda x:0 if x<=8 else x))
        final=cleaned.convert('RGBa').resize((256,256),Image.Resampling.LANCZOS).convert('RGBA')
    pnginfo=PngImagePlugin.PngInfo(); pnginfo.add(b'sRGB',b'\x00')
    (ROOT/out).parent.mkdir(parents=True,exist_ok=True); final.save(ROOT/out,pnginfo=pnginfo)
    preview=f'{QA}/{key(v)}-light-dark.png'; proof=Image.new('RGB',(512,288),'#eee6d4')
    proof.paste('#123c36',(256,0,512,288))
    for x in (0,256):
        proof.paste(final,(x,0),final)
        ImageDraw.Draw(proof).text((x+8,264),key(v)+' / pending', fill='#214d42' if x==0 else '#eee6d4')
    proof.save(ROOT/preview)
    processing=dict(file=out,sha256=sha(out),canvas=[256,256],source=src,
        generationRecord=src+'.generation.json',sourceNativeSize=native,
        derivedFrom=[dict(path=src,sha256=sha(src),generationRecord=src+'.generation.json',generationRecordSha256=sha(src+'.generation.json'))],
        operation='alpha_le8_cleanup_fixed_full_square_canvas_premultiplied_Lanczos_downsample_no_bbox_fit',
        sourceScale=256/native[0],sourceOffset=[0,0],sharedTransformPolicy='full_canvas_to_256_square_for_all_9_uses_no_individual_bbox_fit',
        upscaled=False,pivotNormalized=[.5,.5],alpha=measure(final),sourceAlpha=source_alpha,
        colorSpace='sRGB',colorEncoding='delivery_png_sRGB_intent_chunk_added_without_RGB_conversion_source_encoding_unverified',
        artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started')
    write(out+'.processing.json',processing)
    write(preview+'.processing.json',dict(file=preview,sha256=sha(preview),operation='native_256_light_dark_preview_only',formalAsset=False,
        derivedFrom=[dict(path=out,sha256=sha(out))]))
    qa=f'{QA}/{key(v)}-candidate.json'
    item=dict(id=v['id'],name=row['name']+' '+v['state'],category='map-prop',file=out,sha256=sha(out),previews=[preview],
              qaRecord=qa,status='candidate_pending_user_review',generationRecord=src+'.generation.json')
    write(qa,dict(recordedAt=stamp(),candidate=item,processingRecord=out+'.processing.json',sourceGenerationRecords=[src+'.generation.json'],
        mechanicalChecks=dict(canvas=[256,256],mode='RGBA',alpha=measure(final),sourceHashMatches=True,upscaled=False),
        userVisualReviewStatus='pending',artAcceptance='candidate_pending_user_review',allGameArtComplete=False,
        visualChecksPending=['Daoist Q-style cohesion','node-family geometry and state clarity','native 256 readability','light/dark edge quality','in-game integration'],
        sourceColorEncodingVerified=False,deliverySrgbIntent=True))
    build_review()
    print(json.dumps({'packaged':v['id'],'file':out,'sha256':sha(out),'sourceNativeCanvas':native}))

def build_review():
    items=[]; cards=[]; ref_md=['# 教学地图道具：实际逐图参考清单','', '全部为候选，待用户视觉验收。仅列实际成功生成的图片输入；无参考拼图。','']
    for row,v in contracts():
        qp=f'{QA}/{key(v)}-candidate.json'
        if not (ROOT/qp).exists():continue
        item=read(qp)['candidate']; gen=read(item['generationRecord']); refs=gen['references']
        item['previews'].append('previews/continuation-20261127/lesson-props.html'); items.append(item)
        ref_md += [f"## {v['id']} — {row['name']}",f"- 成图：`{ROOT/item['file']}`",f"- 源图：`{ROOT/source(v)}`",f"- 生成记录：`{ROOT/item['generationRecord']}`"]
        for r in refs:ref_md.append(f"- 参考图 {r['inputImageIndex']}：`{r['absolutePath']}`；用途：{r['role']}；SHA256：`{r['sha256']}`")
        ref_md.append('')
        refs_html=''.join(f"<li><code>{html.escape(r['absolutePath'])}</code><br>{html.escape(r['role'])}</li>" for r in refs)
        cards.append(f"<article><h2>{html.escape(row['name'])} · {html.escape(v['state'])}</h2><p>{v['id']} · 256×256 · 待用户验收</p><img src='../../{item['previews'][0]}' width='512' height='288'><p><a href='../../{item['file']}'>透明成图</a> · <a href='../../{source(v)}'>原生源图</a> · <a href='../../{item['qaRecord']}'>QA记录</a></p><details><summary>实际参考图与用途</summary><ol>{refs_html}</ol></details></article>")
    write('records/continuation-20261127/review-lesson-items.json',dict(props=items,recordedAt=stamp(),expectedUses=9,
        completedCandidates=len(items),userReviewStatus='pending',allGameArtComplete=False,sharedInventoryModified=False))
    (ROOT/f'{REC}/actual-references.md').write_text('\n'.join(ref_md),encoding='utf-8')
    document="<!doctype html><html lang='zh-CN'><meta charset='utf-8'><title>教学地图道具候选审核</title><style>body{margin:32px;background:#f4efdf;color:#16473d;font:16px system-ui}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(540px,1fr));gap:24px}article{background:#fffcf3;border:1px solid #c6ad6b;border-radius:14px;padding:18px}h1,h2{margin:8px 0}img{max-width:100%;object-fit:contain}code{overflow-wrap:anywhere}li{margin:12px 0}a{color:#286858}</style><h1>教学地图 · 9个道具用途</h1><p>当前候选 "+str(len(items))+"/9。深浅底均为256px原尺寸，无显示放大。道家Q版参照已实际打开并作为输入。生成模型/质量工具未披露，记录为null。全批待用户视觉验收；未修改共享合同，不代表整款游戏已完成或Unity已接入。</p><main>"+''.join(cards)+"</main></html>"
    hp=ROOT/'previews/continuation-20261127/lesson-props.html';hp.parent.mkdir(parents=True,exist_ok=True);hp.write_text(document,encoding='utf-8')
    if items:
        sheet=Image.new('RGB',(768,288*((len(items)+2)//3)),'#eee6d4')
        for n,it in enumerate(items):
            with Image.open(ROOT/it['file']) as im:sheet.paste(im,(n%3*256,n//3*288),im)
            ImageDraw.Draw(sheet).text((n%3*256+8,n//3*288+264),it['id'],fill='#16473d')
        sheet.save(ROOT/f'{QA}/contact-native-light.png')
        write(f'{QA}/contact-native-light.png.processing.json',dict(file=f'{QA}/contact-native-light.png',sha256=sha(f'{QA}/contact-native-light.png'),formalAsset=False,operation='native_256_contact_no_upscale',derivedFrom=[dict(path=i['file'],sha256=i['sha256']) for i in items]))

def finalize():
    build_review();review=read('records/continuation-20261127/review-lesson-items.json');items=review['props']
    assert len(items)==9
    checks=[];proof=Image.new('RGB',(1536,864),'#eee6d4')
    plan=read(f'{REC}/production-plan.json');expected={i['id']:i for i in plan['items']}
    for index,it in enumerate(items):
        g=read(it['generationRecord']);proc=read(it['file']+'.processing.json');qa=read(it['qaRecord'])
        assert sha(it['file'])==it['sha256']==proc['sha256']
        assert sha(g['file'])==g['sha256']==proc['derivedFrom'][0]['sha256']
        assert sha(g['prompt'])==g['promptSha256']
        assert sha(it['generationRecord'])==proc['derivedFrom'][0]['generationRecordSha256']
        assert g['actualModel'] is None and g['actualQuality'] is None
        assert proc['sourceOffset']==[0,0] and proc['upscaled'] is False
        assert proc['sourceScale']==256/g['width']
        refs=[]
        for r in g['references']:
            assert sha(r['path'])==r['sha256']
            assert Path(r['absolutePath']).resolve()==(ROOT/r['path']).resolve()
            ref=dict(r)
            if (ROOT/(r['path']+'.generation.json')).exists():
                ref['sourceGenerationRecord']=r['path']+'.generation.json'
                ref['sourceGenerationRecordSha256']=sha(ref['sourceGenerationRecord'])
            refs.append(ref)
        with Image.open(ROOT/it['file']) as im:
            assert im.size==(256,256) and im.mode=='RGBA' and 'srgb' in im.info
            assert measure(im)['fullyTransparentPixels']>0
            if it['id']=='lesson-prop-05::default':
                assert im.getchannel('A').getpixel((128,128))==0
            row,col=divmod(index,3)
            with Image.open(ROOT/it['previews'][0]) as p:proof.paste(p,(col*512,row*288))
        checks.append(dict(id=it['id'],file=it['file'],sha256=it['sha256'],source=g['file'],sourceSha256=g['sha256'],
            generationRecord=it['generationRecord'],generationRecordSha256=sha(it['generationRecord']),
            prompt=g['prompt'],promptSha256=g['promptSha256'],references=refs,actualModel=None,actualQuality=None,
            processingRecord=it['file']+'.processing.json',canvas=[256,256],upscaled=False,sourceScale=proc['sourceScale'],
            technicalChecksMatch=True,userVisualReviewStatus='pending',unityValidation='not_started'))
        expected[it['id']].update(status='candidate_pending_user_review',source=g['file'],file=it['file'],sha256=it['sha256'],generationRecord=it['generationRecord'])
    pp=f'{QA}/contact-native-light-dark.png';proof.save(ROOT/pp)
    write(pp+'.processing.json',dict(file=pp,sha256=sha(pp),formalAsset=False,operation='native256_light_dark_3x3_no_upscale',derivedFrom=[dict(path=i['file'],sha256=i['sha256']) for i in items]))
    plan.update(recordedAt=stamp(),completedCandidates=9,artAcceptance='candidate_pending_user_review',userVisualReviewStatus='pending')
    write(f'{REC}/production-plan.json',plan)
    audit=dict(recordedAt=stamp(),contractRows=6,uses=9,technicalSourceChainChecksMatch=True,userVisualReviewStatus='pending',
        allGameArtComplete=False,sharedInventoryModified=False,checkScope='SHA256, real PNG/RGBA, exact original contract canvas, native source sizes, fixed full-canvas transform, alpha, actual direct reference inputs, null unreported model/quality; no user approval or Unity verification',
        contactSheet=pp,items=checks)
    write(f'{QA}/source-chain-audit.json',audit)
    owned=set(['scripts/prepare_lesson_prop_candidates.py','records/continuation-20261127/review-lesson-items.json','previews/continuation-20261127/lesson-props.html'])
    for folder in [ART,REC,PRO,QA]:
        owned.update(str(p.relative_to(ROOT)).replace('\\','/') for p in (ROOT/folder).rglob('*') if p.is_file())
    for it in items:owned.update([it['file'],it['file']+'.processing.json'])
    owned.discard(f'{REC}/owned-files.json')
    write(f'{REC}/owned-files.json',dict(recordedAt=stamp(),scope='lesson-props agent exact backup allowlist; no Git actions performed',files=[dict(path=p,sha256=sha(p)) for p in sorted(owned)]))
    print(json.dumps({'candidates':9,'mechanicalChecksMatch':True,'userVisualReviewStatus':'pending','sourceChainAudit':f'{QA}/source-chain-audit.json','ownedFiles':len(owned)}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['prepare','package','review','args','finalize']);p.add_argument('id',nargs='?');a=p.parse_args()
    if a.command=='prepare':prepare()
    elif a.command=='package':package(a.id)
    elif a.command=='args':
        k=a.id.replace('::','--');refs=read(f'{REC}/{k}-reference-inputs.json')
        print(json.dumps(dict(prompt=(ROOT/f'{PRO}/{k}-v1.txt').read_text(encoding='utf-8'),referenced_image_paths=[r['absolutePath'] for r in refs],transparent_background=True)))
    elif a.command=='finalize':finalize()
    else:build_review()
