"""Create review-only composites/thumbnails, geometry audit and immutable provenance links."""
import hashlib
import html
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
BATCH = "continuation-20261127"
PREVIEW = f"previews/{BATCH}/board01-layers"
QA = f"qa/{BATCH}"
REC = f"records/{BATCH}"
FILES = {"table": "art/scenes/board-01-table-v1.png", "foreground": "art/scenes/board-01-foreground-v3.png", "props": "art/scenes/board-01-props-v1.png"}


def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def load(p):
    return json.loads((ROOT / p).read_text(encoding="utf-8-sig"))


def write(p, d):
    path = ROOT / p
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def save(p, im, sources, operation):
    path = ROOT / p
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)
    write(p + ".processing.json", dict(file=p, sha256=sha(p), operation=operation, sources=[dict(file=x, sha256=sha(x)) for x in sources],
        previewOnly=True, productionAsset=False, noSourceArtRepainted=True, recordedAt=STAMP))


def flatten(im, color):
    bg = Image.new("RGBA", im.size, color)
    return Image.alpha_composite(bg, im).convert("RGB")


def rect_pixels(a, rect):
    x0,y0,x1,y1=rect
    return int((a[y0:y1,x0:x1] > 0).sum())


STAMP = datetime.now(timezone.utc).isoformat()
entries = []
qa_records = []
references = []
all_checks = []
core = [350, 290, 1570, 800]
# Native composition guide mapped exactly by export offset; neither guide has client acceptance.
mapped = [325, 248, 1595, 887]
requested = [230, 205, 1690, 940]
for layer, file in FILES.items():
    processing = load(file + ".processing.json")
    gen = load(processing["generationRecord"])
    source = processing["source"]
    im = Image.open(ROOT / file).convert("RGBA")
    native = np.array(Image.open(ROOT / source).convert("RGBA"))
    native_alpha = native[:,:,3]
    data = np.array(im)
    a = data[:,:,3]
    cleaned_native_a = native_alpha.copy()
    cleaned_native_a[cleaned_native_a <= 8] = 0
    sides = dict(top=int((cleaned_native_a[0] > 0).sum()), bottom=int((cleaned_native_a[-1] > 0).sum()),
                 left=int((cleaned_native_a[:,0] > 0).sum()), right=int((cleaned_native_a[:,-1] > 0).sum()))
    groups, _ = ndimage.label(cleaned_native_a > 32)
    components=[]
    for index, sl in enumerate(ndimage.find_objects(groups),1):
        if sl is None: continue
        count=int((groups[sl]==index).sum())
        if count < 100: continue
        y,x=sl
        box=[x.start,y.start,x.stop,y.stop]
        components.append(dict(nativeBoundingBox=box, pixels=count, widthFraction=(x.stop-x.start)/native.shape[1],
            heightFraction=(y.stop-y.start)/native.shape[0]))
    checks=[dict(id="native_canvas", status="FAIL", value=processing["sourceNativeSize"], threshold=[1920,1080], files=[source]),
        dict(id="real_generated_alpha",status="PASS" if int(native_alpha.min())==0 and int(native_alpha.max())==255 else "FAIL",value=[int(native_alpha.min()),int(native_alpha.max())],threshold=[0,255],files=[source]),
        dict(id="source_contour_edge_contact",status="PASS" if not any(sides.values()) else "FAIL",value=sides,threshold="0 nontransparent pixels on all native borders after permitted alpha<=8 cleanup",files=[source]),
        dict(id="export_no_resize",status="PASS",value=dict(canvas=processing["canvas"],scale=processing["scale"],offset=processing["offset"]),threshold="1:1 only, centered [124,69] transparent padding",files=[file])]
    if layer != "table":
        mapped_count=rect_pixels(a,mapped)
        request_count=rect_pixels(a,requested)
        checks.extend([dict(id="native_guide_mapped_clearance",status="PASS" if mapped_count==0 else "FAIL",value=mapped_count,threshold=0,rectangle=mapped,files=[file]),
            dict(id="requested_viewport_gameplay_clearance",status="PASS" if request_count==0 else "WARN",value=request_count,threshold=0,rectangle=requested,
                note="The smaller native source was padded, so its mapped guide differs from the originally requested full-viewport guide. Client slot validation is pending.",files=[file])])
    else:
        core_alpha=a[core[1]:core[3],core[0]:core[2]]
        checks.append(dict(id="table_core_opaque",status="PASS" if int(core_alpha.min())==255 else "WARN",value=dict(min=int(core_alpha.min()),median=float(np.median(core_alpha)),max=int(core_alpha.max())),threshold="all255 for fully opaque core",rectangle=core,files=[file]))
    if layer == "props":
        checks.append(dict(id="props_major_object_count",status="PASS" if len(components)==3 else "FAIL",value=len(components),threshold=3,files=[source]))
        oversize=[c for c in components if c["widthFraction"]>=.09 or c["heightFraction"]>=.14]
        checks.append(dict(id="props_requested_max_size",status="PASS" if not oversize else "WARN",value=oversize,threshold="each bounding box width<9% and height<14% of native canvas",files=[source]))
    if layer == "foreground":
        checks.append(dict(id="foreground_local_edit_native_canvas_lock",status="WARN",value=processing["sourceNativeSize"],threshold=[1672,941],
            note="The host returned1671x941 for the local leaf repair, one native column narrower. No resizing was applied; left/top padding remains124/69 and right padding125.",files=[source]))
    checks.extend([dict(id="native_edge_color_fringe_review",status="WARN",value="Visible warm/yellow-green edge tint on dark preview; only alpha<=8 residue cleanup was applied. No color-key extraction or repaint.",threshold="art review of light/dark edge quality",files=[file]),
        dict(id="client_slot_validation",status="WARN",value="not_started",threshold="actual client two rows of seven, heroes, hand and relic/qi clearance validated",files=[file]),
        dict(id="color_encoding_and_actual_model_quality",status="WARN",value=dict(colorEncodingVerified=False,actualModel=None,actualQuality=None),threshold="client color rendering verified; actual host model/quality not disclosed",files=[source])])
    previews=[]
    for name,col in [("light",(246,240,224,255)),("dark",(24,42,37,255))]:
        p=f"{PREVIEW}/board-01-{layer}-{name}-thumb.png"
        thumb=flatten(im,col).resize((480,270),Image.Resampling.LANCZOS)
        save(p,thumb,[file],"review_only_RGBA_flatten_to_light_or_dark_then_thumbnail_downsample")
        previews.append(dict(file=p,sha256=sha(p)))
    processing["previews"]=previews
    processing["warnings"]=processing.get("warnings",[])[:2]+[f'{x["id"]}: {x["value"]}' for x in checks if x["status"] in ("WARN","FAIL")]
    write(file+".processing.json",processing)
    qa=f"{QA}/board-01-{layer}-layers-review.json"
    report=dict(id=f"board-01-{layer}::default",file=file,sha256=sha(file),source=source,sourceSha256=sha(source),
        generationRecord=processing["generationRecord"],processingRecord=file+".processing.json",actualNativeCanvas=processing["sourceNativeSize"],
        outputCanvas=processing["canvas"],status="candidate_pending_user_review",artAcceptance="pending",userReviewConfirmed=False,
        checks=checks,majorComponents=components,referenceInputs=gen["references"],previews=previews,
        completedBoards=0,animation=False,clientSlotValidation="not_started",recordedAt=STAMP)
    if layer=="foreground":
        report["supersededCandidates"]=[dict(file="art/scenes/board-01-foreground-v1.png",sha256=sha("art/scenes/board-01-foreground-v1.png"),
            reason="Native leaf/branch contours touched source borders; retained as WIP."),
            dict(file="art/scenes/board-01-foreground-v2.png",sha256=sha("art/scenes/board-01-foreground-v2.png"),
            reason="AI repaired clipped contours, but79 real leaf-edge pixels intruded into unchanged mapped guide. Local AI v3 reduces intrusion to9 pixels; FAIL remains, no code erasure.")]
    write(qa,report)
    qa_records.append(qa)
    all_checks.extend(checks)
    entry=dict(id=f"board-01-{layer}::default",file=file,sha256=sha(file),source=source,sourceSha256=sha(source),
        generationRecord=processing["generationRecord"],processingRecord=file+".processing.json",qaRecord=qa,
        actualProcessing=dict(operation=processing["operation"],scale=processing["scale"],offset=processing["offset"],
            weakAlphaThreshold=8,weakAlphaPixelsCleared=processing["weakAlphaPixelsCleared"],source=source,sourceSha256=sha(source),
            sourceNativeCanvas=processing["sourceNativeSize"],outputCanvas=processing["canvas"]),
        actualModel=None,actualQuality=None,status="candidate_pending_user_review",artAcceptance="pending",userReviewConfirmed=False,
        previews=previews,warnings=[x for x in checks if x["status"] in ("WARN","FAIL")])
    entries.append(entry)
    references.append(dict(file=file,absolutePath=str(ROOT/file),source=source,sourceAbsolutePath=str(ROOT/source),
        generationRecord=processing["generationRecord"],references=gen["references"],compositeReferenceUsed=False,status="current_candidate"))

for version,reason in [("v1","superseded_WIP_native_contour_clipped"),("v2","superseded_WIP_79_real_leaf_edge_pixels_intruded")]:
    old_fg=f"art/scenes/board-01-foreground-{version}.png"
    old_fg_processing=load(old_fg+".processing.json")
    old_fg_gen=load(old_fg_processing["generationRecord"])
    references.append(dict(file=old_fg,absolutePath=str(ROOT/old_fg),source=old_fg_processing["source"],
        sourceAbsolutePath=str(ROOT/old_fg_processing["source"]),generationRecord=old_fg_processing["generationRecord"],
        references=old_fg_gen["references"],compositeReferenceUsed=False,status=reason))

bg="art/scenes/board-01-background-v2.png"
background=Image.new("RGBA",(1920,1080),(0,0,0,0))
background.paste(Image.open(ROOT/bg).convert("RGBA"),(124,69))
composite=background
for name in ("table","props","foreground"):
    composite=Image.alpha_composite(composite,Image.open(ROOT/FILES[name]).convert("RGBA"))
comp_path=f"{PREVIEW}/board-01-full-stack-candidate.png"
save(comp_path,composite,[bg]+[FILES[x] for x in ("table","props","foreground")],"review_only_native_background_centered1to1_pad_then_RGBA_layer_composite_no_resize")
for name,col in [("light",(246,240,224,255)),("dark",(24,42,37,255))]:
    p=f"{PREVIEW}/board-01-full-stack-{name}-thumb.png"
    save(p,flatten(composite,col).resize((960,540),Image.Resampling.LANCZOS),[comp_path],"review_only_flatten_then_thumbnail_downsample")

thumb_sources=[]
contact=Image.new("RGB",(960,810),(246,240,224))
for row,layer in enumerate(FILES):
    for col,theme in enumerate(("light","dark")):
        p=f"{PREVIEW}/board-01-{layer}-{theme}-thumb.png"
        contact.paste(Image.open(ROOT/p),(col*480,row*270))
        thumb_sources.append(p)
contact_path=f"{PREVIEW}/board-01-layer-light-dark-contact.png"
save(contact_path,contact,thumb_sources,"review_only_contact_sheet_paste_of_existing_thumbnails_no_new_art")
prop_alpha=np.array(Image.open(ROOT/FILES["props"]))[:,:,3]
fg_alpha=np.array(Image.open(ROOT/FILES["foreground"]))[:,:,3]
overlap=int(((prop_alpha>32)&(fg_alpha>32)).sum())
stack_checks=[dict(id="foreground_props_stack_occlusion",status="WARN",value=dict(overlapPixelsAlphaAbove32=overlap,
    note="Upper-left foreground overlaps the censer in specified props-then-foreground draw order. Placement/visibility needs art and client review."),
    threshold="interactive edge objects readable in agreed draw order",files=[FILES["props"],FILES["foreground"],comp_path]),
    dict(id="background_table_outer_rim_cohesion",status="WARN",value="Existing unaccepted background includes its own ornamental court rim; table overlay creates nested rims in full stack.",
    threshold="full-board art direction review; background resolution and layering unresolved",files=[bg,FILES["table"],comp_path])]
all_checks.extend(stack_checks)

page=f"{PREVIEW}/index.html"
labels={"background":"背景草图（未达原生尺寸）","table":"桌面 v1","props":"摆件 v1","foreground":"前景 v3（仍有9像素侵入）"}
layer_tags=f'<img class="layer background" id="background" src="../../../{bg}" alt="background draft">'
layer_tags+=''.join(f'<img class="layer" id="{k}" src="../../../{v}" alt="{k} candidate">' for k,v in FILES.items())
controls=''.join(f'<label><input type="checkbox" data-layer="{k}" checked>{v}</label>' for k,v in labels.items())
refs_html=''
for row in references:
    refs_html+=f'<details><summary>{html.escape(row["file"])} · 实际参考图</summary><ol>'
    for r in row["references"]:
        refs_html+=f'<li><code>{html.escape(r["absolutePath"])}</code><br>{html.escape(r["role"])}'
        if r.get("originalAbsolutePath"): refs_html+=f'<br>原图：<code>{html.escape(r["originalAbsolutePath"])}</code>'
        refs_html+='</li>'
    refs_html+='</ol></details>'
warnings_html=''.join(f'<li><strong>{html.escape(x["status"]+" · "+x["id"])}</strong> {html.escape(str(x["value"]))}</li>' for x in all_checks if x['status']!='PASS')
body='''<!doctype html><html lang="zh-CN"><meta charset="UTF-8"><meta name="viewport" content="width=device-width"><title>board-01 三层待验收</title>
<style>body{font:15px/1.55 system-ui,sans-serif;background:#162721;color:#eceddd;margin:24px}main{max-width:1500px;margin:auto}h1{font-size:24px}nav{display:flex;gap:18px;flex-wrap:wrap;margin:16px 0}label{cursor:pointer}.stage{position:relative;aspect-ratio:16/9;background:repeating-conic-gradient(#ccd1c9 0 25%,#eef0e9 0 50%) 0/24px 24px;overflow:hidden}.layer{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;pointer-events:none}.background{inset:auto;left:6.458333%;top:6.388889%;width:87.083333%;height:87.129630%}#props{z-index:2}#foreground{z-index:3}#guides{position:absolute;inset:0;z-index:5;pointer-events:none}.guide{position:absolute;border:2px dashed #227dff;background:#4590ff18;box-sizing:border-box;display:grid;place-items:center;color:#123457;font-size:clamp(8px,1vw,15px);font-weight:600}.hero{border-radius:50%;border-color:#bd640e;background:#ffd58925}.hand{border-color:#8c36b6}.resource{border-color:#9b4545}.off{display:none!important}.thumbs{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px}.thumbs img{max-width:100%}details{margin:14px 0;padding:12px;border:1px solid #688779}code{overflow-wrap:anywhere}summary{cursor:pointer}a{color:#b7dcc7}.warn{background:#4a3621;padding:12px}.badge{background:#43564a;padding:3px 8px;border-radius:5px}button{padding:6px 12px}</style><main>
<h1>天游道院 · 三透明层候选</h1><p class="badge">待用户验收 · 非整块棋盘 PASS · 非动画</p>
<p class="warn">桌面/摆件原生 1672×941，前景末次AI局部修正原生1671×941；交付为 1920×1080，仅在 x124 / y69 做 1:1 透明补边（前景右边125px）。固定净空矩形内仍有9个真实叶缘像素，保留FAIL。背景草图原生尺寸同样不足，仍是独立未决项。桌面主体 alpha 主要253，暗底可见少量暖黄绿边缘待验收。</p>
<nav>CONTROLS<label><input id="show-guides" type="checkbox">示意占位（不是客户端验证）</label><button id="theme">切换明暗底</button></nav>
<div class="stage">LAYERS<div id="guides" class="off"></div></div>
<p>蓝色为两排各7个随从示意，橙色为上下英雄，紫色为底部手牌，红色为左右资源/武器区域。示意仅用于人工审图；不写入任何成图。</p>
<div class="thumbs">THUMBS</div><h2>参考图（逐成图实际输入）</h2>REFS
<h2>尚未通过的检查</h2><ul>WARNINGS</ul><p><a href="../../../records/continuation-20261127/board01-layers-reference-list-resume.json">逐图参考路径 JSON</a> · <a href="../../../records/continuation-20261127/review-board01-layers-items.json">待验收绑定记录</a></p>
<script>for(const cb of document.querySelectorAll('[data-layer]'))cb.onchange=()=>document.getElementById(cb.dataset.layer).classList.toggle('off',!cb.checked);let dark=false;document.getElementById('theme').onclick=()=>{dark=!dark;document.querySelector('.stage').style.background=dark?'#182a25':'#f6f0e0'};document.getElementById('show-guides').onchange=e=>document.getElementById('guides').classList.toggle('off',!e.target.checked);const g=document.getElementById('guides');function box(x,y,w,h,text,cls=''){const d=document.createElement('div');d.className='guide '+cls;d.style.cssText=`left:${x/19.2}%;top:${y/10.8}%;width:${w/19.2}%;height:${h/10.8}%`;d.textContent=text;g.append(d)}for(let r=0;r<2;r++)for(let c=0;c<7;c++)box(350+c*174,400+r*190,160,150,`${r?'我方':'敌方'} ${c+1}`);box(900,265,120,120,'上英雄','hero');box(900,780,120,120,'下英雄','hero');box(590,920,740,110,'底部手牌示意','hand');box(230,460,95,200,'资源/武器','resource');box(1600,460,95,200,'资源/武器','resource');</script></main></html>'''
thumb_html=''.join(f'<figure><img src="board-01-{layer}-{theme}-thumb.png" alt="{layer} {theme}"><figcaption>{layer} · {theme} · 缩略审图</figcaption></figure>' for layer in FILES for theme in ("light","dark"))
body=body.replace('CONTROLS',controls).replace('LAYERS',layer_tags).replace('THUMBS',thumb_html).replace('REFS',refs_html).replace('WARNINGS',warnings_html)
(ROOT/page).write_text(body,encoding="utf-8")
write(f"{REC}/board01-layers-reference-list-resume.json",dict(recordedAt=STAMP,images=references,
    referenceCompositesUsed=False,note="Current mail/team snapshots correspond to the F originals named in their sidecars; historical references/art/mail-ui.png and team-ui.png differ and were not inputs to these calls."))
write(f"{REC}/review-board01-layers-items.json",dict(recordedAt=STAMP,boards=entries,previewPage=page,previewPageSha256=sha(page),fullStackPreview=comp_path,contactSheet=contact_path,stackWarnings=stack_checks,
    originalPlan=f"{REC}/board01-layers-plan.json",status="candidate_pending_user_review",newArtAcceptances=0,completedBoards=0,
    backgroundNativeMinimumUnresolved=True,clientSlotValidation="not_started",allGameArtComplete=False,
    note="Only explicit per-layer candidates. No entry implies a board passed; no image implies animation. Root owns shared inventory registration."))
write(f"{QA}/board01-layers-package-review.json",dict(recordedAt=STAMP,status="needs_visual_review",nativeMinimumMet=False,
    layerCount=3,qaRecords=qa_records,previewPage=page,previewPageSha256=sha(page),fullStackPreview=comp_path,fullStackPreviewSha256=sha(comp_path),
    checks=all_checks,completedBoards=0,userReviewConfirmed=False,contactSheet=contact_path))
print(json.dumps(dict(boards=len(entries),reviewItems=f"{REC}/review-board01-layers-items.json",previewPage=page,
    checks={s:sum(x["status"]==s for x in all_checks) for s in ("PASS","WARN","FAIL")},completedBoards=0),ensure_ascii=False))
