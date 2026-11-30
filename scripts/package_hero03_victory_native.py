"""Package only the six real hero03 victory poses, retaining every native source pixel."""
import hashlib, html, json, os, re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, unquote
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
PLAN="records/continuation-20261127/hero03-victory-native-plan.json"
MEASURE="qa/continuation-20261127/hero-03-victory-observed-measurements.json"
OBSERVATION="qa/continuation-20261127/hero-03-victory-manual-observation.json"
OUTPUT="delivery/animations/hero-03/front3q/victory"
QA="qa/continuation-20261127/hero-03-victory-candidate.json"
REVIEW="records/continuation-20261127/review-hero03-victory-items.json"
REF_JSON="records/continuation-20261127/hero-03-victory-native-reference-list.json"
REF_MD="records/continuation-20261127/hero-03-victory-native-reference-list.md"
OWNED="records/continuation-20261127/hero03-victory-native-owned-files.json"
STATUS="candidate_pending_user_review"
CANVAS=(1344,1344); NATIVE=(1254,1254); ATLAS=(4096,2736); OFFSET=(45,45)

def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def read(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def stamp():return datetime.now(timezone.utc).isoformat()
def rel(p):return Path(p).resolve().relative_to(ROOT).as_posix()
def write(p,d):
    q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def need(test,message):
    if not test:raise RuntimeError(message)
def meta(path,operation,derived,**extra):
    write(path+".processing.json",dict(file=path,sha256=sha(path),operation=operation,derivedFrom=derived,actualModel=None,actualQuality=None,artAcceptance=STATUS,userReviewConfirmed=False,**extra))
def composite(im,color,size):
    bg=Image.new("RGBA",CANVAS,color);bg.alpha_composite(im)
    return bg.convert("RGB").resize((size,size),Image.Resampling.LANCZOS)

def manifest_owned():
    exact=[PLAN,MEASURE,OBSERVATION,QA,REVIEW,REF_JSON,REF_MD,
           "qa/continuation-20261127/hero-03-victory-native-contact.png",
           "qa/continuation-20261127/hero-03-victory-foot-observation.png",
           "scripts/prepare_hero03_victory_native.py","scripts/capture_hero03_victory_native.py",
           "scripts/inspect_hero03_victory_native.py","scripts/package_hero03_victory_native.py"]
    plan=read(PLAN)
    for f in plan["frames"]:
        exact += [f["prompt"],f["source"],f["source"]+".generation.json",f["referenceInputRecord"],f"records/continuation-20261127/hero-03-victory-native-frame-{f['frame']:02d}-imagegen-receipt.json"]
    exact += [rel(p) for p in (ROOT/OUTPUT).rglob("*") if p.is_file()]
    exact=sorted(set(exact));need(all((ROOT/p).is_file() for p in exact),"Owned file missing")
    write(OWNED,dict(entityId="hero-03",actionId="victory",recordedAt=stamp(),scope="Only this independent hero03 victory native candidate task; no Git or shared inventory/index mutation",status=STATUS,sha256Algorithm="SHA-256",selfExcludedBecause="A manifest cannot contain its own final content hash; report its SHA separately.",files=[dict(path=p,absolutePath=str(ROOT/p),sha256=sha(p),bytes=(ROOT/p).stat().st_size) for p in exact],fileCount=len(exact)))
    return len(exact)

def package():
    p=read(PLAN); m=read(MEASURE); obs=read(OBSERVATION)
    need(p["entityId"]=="hero-03" and p["actionId"]=="victory","Wrong plan")
    need(not (ROOT/OUTPUT).exists(),"Refuse to overwrite an existing action package")
    contract=read("animations/action-contract.json")
    c=next(x for x in contract["actions"] if x["id"]=="anim-hero-03-portrait-victory")
    master=p["approvedMaster"]["path"]
    need(c["approvedMaster"]["file"]==master and c["approvedMaster"]["sha256"]==sha(master),"Master contract/hash mismatch")
    durations=p["durationsMs"]; events=p["events"]
    need(durations==[160,160,160,160,160,160] and sum(durations)==960,"Wrong action durations")
    need(events==[{"name":"custom:victory_pose","atMs":640}],"Wrong victory event")
    need(obs["actuallyInspectedContactAndFootGrid"] is True,"Record actual observations before packaging")
    anchor=obs["anchorTopLeft"];need(anchor==[648,1262],"Unexpected independent master foot anchor")
    pivot=[anchor[0]/1344,1-anchor[1]/1344]
    frames=[];sources=[];refs=[];warnings=list(obs["warnings"])
    for f,measure in zip(p["frames"],m["rows"][1:]):
        src=f["source"];g=read(src+".generation.json"); ri=read(f["referenceInputRecord"])
        need(g["entityId"]=="hero-03" and g["actionId"]=="victory" and g["frame"]==f["frame"] and g["phase"]==f["phase"],"Source provenance mismatch")
        need(g["sha256"]==sha(src)==measure["sha256"],"Source hash mismatch")
        need(g["actualPrompt"]==(ROOT/f["prompt"]).read_text(encoding="utf-8") and g["promptSha256"]==sha(f["prompt"]),"Prompt mismatch")
        need(g["actualModel"] is None and g["actualQuality"] is None,"Actual model/quality must stay undisclosed")
        need(g["references"]==ri["referenceImages"] and len(g["references"])==1,"Wrong input list")
        for r in g["references"]:
            need(r["path"]==master and r["sha256"]==sha(r["path"]),"Reference hash mismatch")
            need(r["actuallyViewedBeforeCall"] and r["actuallyAttached"] and Path(r["absolutePath"]).is_absolute(),"Missing actual viewed/input evidence")
        need(g["submittedParameters"]==dict(transparent_background=True,referenced_image_paths=[str(ROOT/master)]),"Input parameter mismatch")
        with Image.open(ROOT/src) as im:
            im.load();need(im.size==NATIVE and im.mode=="RGBA" and im.format=="PNG","Wrong native source")
            native=im.copy();a=im.getchannel("A");h=a.histogram()
            need(h[0]>0 and h[255]>0,"Missing real transparency")
            need(min(measure["visibleMarginsLTRBPx"])>=4,"Visible silhouette clipped; source redraw required")
            if not measure["colorEncodingTagged"]:
                warnings.append(dict(id="color_encoding_unverified",frame=f["frame"],value="no sRGB chunk or ICC profile",threshold="source color encoding should be documented",files=[src]))
            raw=measure["rawNonzeroAlphaBBox"]
            if min(raw[0],raw[1],1254-raw[2],1254-raw[3])==0:
                warnings.append(dict(id="low_alpha_edge_pixels_retained",frame=f["frame"],value=dict(nonzeroAlphaBBox=raw,visibleMargins=measure["visibleMarginsLTRBPx"],alpha1To8Pixels=measure["alpha1To8Pixels"]),threshold="no visible alpha>8 within4px of edge; raw lower alpha is preserved",files=[src]))
        out=Image.new("RGBA",CANVAS);out.paste(native,OFFSET)
        need(out.crop((45,45,1299,1299)).tobytes()==native.tobytes(),"Padding altered native pixels")
        frames.append(out)
        source=dict(path=src,sha256=sha(src),generationRecord=src+".generation.json",generationRecordSha256=sha(src+".generation.json"),phase=f["phase"],nativeCanvas=[1254,1254],nativePixelHash=hashlib.sha256(native.tobytes()).hexdigest(),measurement=measure,alphaCleanupChangedPixelCount=0)
        sources.append(source);refs.append(dict(frame=f["frame"],phase=f["phase"],outputSource=src,outputSourceAbsolutePath=str(ROOT/src),outputSourceSha256=sha(src),actualPrompt=f["prompt"],actualPromptAbsolutePath=str(ROOT/f["prompt"]),promptSha256=sha(f["prompt"]),references=g["references"],submittedParameters=g["submittedParameters"],generationRecord=src+".generation.json",receipt=g["evidence"]["receipt"],referenceComposite=None))
    need(len(set(s["sha256"] for s in sources))==6 and len(set(s["nativePixelHash"] for s in sources))==6,"Duplicate native poses")
    output=ROOT/OUTPUT;(output/"frames").mkdir(parents=True)
    atlas=Image.new("RGBA",ATLAS);entries=[]
    for i,(im,s,duration) in enumerate(zip(frames,sources,durations)):
        file=f"{OUTPUT}/frames/frame-{i:02d}.png";im.save(ROOT/file)
        need(Image.open(ROOT/file).crop((45,45,1299,1299)).tobytes()==Image.open(ROOT/s["path"]).tobytes(),"Saved source pixels changed")
        x,y=8+(i%3)*1360,8+(i//3)*1360;atlas.paste(im,(x,y))
        entries.append(dict(frameIndex=i,file=f"frames/frame-{i:02d}.png",sha256=sha(file),phase=s["phase"],durationMs=duration,startMs=sum(durations[:i]),atlasRectTopLeft=[x,y,1344,1344],atlasRectBottomLeft=[x,2736-y-1344,1344,1344],source=s,registration=dict(sourceOffset=[45,45],sourceScale=1,perFrameTranslation=[0,0],perFrameTrim=False,alphaCleanup=False,anchorTopLeft=anchor,pivotNormalizedBottomLeft=pivot)))
        meta(file,"uniform45px_transparent_padding_only_no_native_pixel_change",[s],sourceOffset=[45,45],sourceScale=1,canvas=[1344,1344],alphaCleanupChangedPixelCount=0,upscaled=False)
    atlasfile=OUTPUT+"/atlas.png";atlas.save(ROOT/atlasfile)
    with Image.open(ROOT/atlasfile) as atlascheck:
        for im,e in zip(frames,entries):
            x,y,w,h=e["atlasRectTopLeft"];need(atlascheck.crop((x,y,x+w,y+h)).tobytes()==im.tobytes(),"Atlas rect reconstruction mismatch")
    derived=[dict(path=f"{OUTPUT}/{e['file']}",sha256=e["sha256"]) for e in entries]
    meta(atlasfile,"3x2_fixed_untrimmed_canvas_atlas_no_rotation_no_scaling",derived)
    write(OUTPUT+"/atlas.json",dict(file="atlas.png",sha256=sha(atlasfile),canvas=list(ATLAS),coordinateOrigin="top-left",units="pixels",rotation=False,trim=False,outerPaddingPixels=8,innerGapPixels=16,extrusionPixels=0,frames=[dict(frameIndex=e["frameIndex"],rect=e["atlasRectTopLeft"],unityRectBottomLeft=e["atlasRectBottomLeft"],pivotNormalizedBottomLeft=pivot) for e in entries]))
    warnings.append(dict(id="atlas_filtering_unverified",value="16px gaps and8px outer padding; no extrusion",threshold="Unity filtering/compression and runtime import verification pending",files=[atlasfile]))
    previews=output/"previews";previews.mkdir();gifs=[]
    contact=Image.new("RGB",(1536,2200));small=Image.new("RGB",(768,320))
    for ti,(theme,color,top) in enumerate([("light","#eee6d4",0),("dark","#123c36",1100)]):
        contact.paste(color,(0,top,1536,top+1100));small.paste(color,(0,ti*160,768,(ti+1)*160))
        for size in [512,128]:
            shown=[composite(im,color,size) for im in frames]
            file=f"{OUTPUT}/previews/victory-{theme}-{size}.gif"
            shown[0].save(ROOT/file,save_all=True,append_images=shown[1:],duration=durations,loop=0,disposal=2,optimize=False)
            actual=[]
            with Image.open(ROOT/file) as check:
                need(check.n_frames==6 and check.size==(size,size),"Wrong GIF frames/size")
                for i in range(6):check.seek(i);actual.append(check.info["duration"])
            need(actual==durations,"GIF duration mismatch")
            gr=dict(file=file,sha256=sha(file),canvas=[size,size],frameCount=6,durationsMs=actual,totalDurationMs=960,previewRepeats=True,clipLoop=False);gifs.append(gr)
            meta(file,"actual_speed_light_dark_composite_and_lanczos_downsample_preview_only",derived,**{k:v for k,v in gr.items() if k not in ["file","sha256"]})
            for i,img in enumerate(shown):
                if size==512:
                    x,y=i%3*512,top+i//3*550;contact.paste(img,(x,y));ImageDraw.Draw(contact).text((x+8,y+518),f"{i+1} {p['frames'][i]['phase']} {durations[i]}ms / pending review",fill="#eee6d4" if theme=="dark" else "#123c36")
                else:
                    small.paste(img,(i*128,ti*160));ImageDraw.Draw(small).text((i*128+4,ti*160+132),f"{i+1} {durations[i]}ms",fill="#eee6d4" if theme=="dark" else "#123c36")
    for name,im in [("contact-light-dark.png",contact),("contact-128-light-dark.png",small)]:
        file=f"{OUTPUT}/previews/{name}";im.save(ROOT/file);meta(file,"light_dark_contact_preview_only",derived)
    write(REF_JSON,dict(entityId="hero-03",actionId="victory",recordedAt=stamp(),route="builtin_image_gen",actualModel=None,actualQuality=None,referenceCompositesUsed=False,frames=refs))
    md=["# 胡百草喜悦庆贺候选 · 逐图实际参考图","","六张图都使用本项目已验收同角色全身母图。每次生成前均实际 tools.view_image 打开，且通过 referenced_image_paths 真正输入。没有参考拼图、公共现代游戏或三国志11参考。","",f"母图原生源（同SHA）：`{ROOT/'art/characters/hero-03-master-v1.png'}`；母图与原生源均已实际打开。","","实际模型、质量未由宿主工具披露，记录为 null。"]
    for f in refs:
        md += ["",f"## 成图 {f['frame']} · {f['phase']}","",f"- 成图绝对路径：`{f['outputSourceAbsolutePath']}`",f"- 成图 SHA-256：`{f['outputSourceSha256']}`",f"- 实际提示词：`{f['actualPromptAbsolutePath']}`"]
        for r in f["references"]:md += [f"- 参考图：`{r['absolutePath']}`",f"- 用途：{r['role']}",f"- 参考 SHA-256：`{r['sha256']}`"]
        md += ["- 拼图：未使用。"]
    (ROOT/REF_MD).write_text("\n".join(md)+"\n",encoding="utf-8")
    manifest=dict(entityId="hero-03",entityName="胡百草",actionId="victory",contractActionId="anim-hero-03-portrait-victory",view="front3q",presentation="full_body_direct_2d_keyframe_candidate",motionSource="direct_ai_drawn_2d_keyframes",sourceNativeCanvas=[1254,1254],exportCanvasSize=[1344,1344],frameCount=6,durationsMs=durations,totalDurationMs=960,loop=False,timingMode="variable_integer_frame_durations",events=events,eventNote="Planned custom:victory_pose at640ms at the start of frame5; celebration body pose only, game event execution unverified.",anchorTopLeft=anchor,pivotNormalizedBottomLeft=pivot,registrationObservation=OBSERVATION,frames=entries,atlas="atlas.png",sliceMap="atlas.json",approvedMaster=dict(file=master,sha256=sha(master)),generationPlan=PLAN,generationPlanSha256=sha(PLAN),referenceList=REF_JSON,actualModel=None,actualQuality=None,artAcceptance=STATUS,status=STATUS,userReviewConfirmed=False,unityValidation="not_started",qaRecord=QA,warnings=warnings)
    write(OUTPUT+"/animation.json",manifest)
    # Human review page: preload original padded PNGs; one-shot stops on final pose.
    page=previews/"index.html"
    link=lambda path:quote(os.path.relpath(ROOT/path,page.parent).replace("\\","/"),safe="/:")
    refs_html="".join(f"<li>成图{i['frame']} {html.escape(i['phase'])}：<a href='{link(i['outputSource'])}'>原生图</a>；<a href='{link(i['references'][0]['path'])}'>实际参考母图</a>；<a href='{link(i['actualPrompt'])}'>实际提示词</a><br>{html.escape(i['references'][0]['absolutePath'])} · {html.escape(i['references'][0]['role'])}</li>" for i in refs)
    doc='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>胡百草 · 喜悦庆贺候选</title><style>body{margin:24px;font:17px system-ui;background:#eee6d4;color:#123c36;line-height:1.6}img{max-width:100%}.row{display:flex;gap:16px;flex-wrap:wrap}.row img,#single{width:min(512px,90vw)}#single{background:#123c36}button{font:inherit;padding:8px;margin:8px}li{margin:10px 0;overflow-wrap:anywhere}</style><h1>胡百草 · 喜悦庆贺候选</h1><p>六张独立原生喜悦姿势：喜上眉梢、含笑举葫、扬袖庆贺、轻快提踵、献炉致意、满足定格。单次960ms，逐帧160 /160 /160 /160 /160 /160ms；custom:victory_pose事件640ms。尚待整段视觉验收，Unity未验证。</p><p>可见注意项：脚点与头部位置、道具体积及表情连贯性；小道具与服饰细节也需检查。以下GIF仅为原速重复预览。</p><div class="row"><img src="victory-light-512.gif" alt="浅底512原速"><img src="victory-dark-512.gif" alt="深底512原速"></div><p>128实际显示：</p><img src="victory-light-128.gif" width="128" alt="浅底128原速"><img src="victory-dark-128.gif" width="128" alt="深底128原速"><p><button id="play">播放单次960ms</button><button id="stop">回到第一帧</button><span id="readout"></span><br>事件：<span id="events">未播放</span></p><img id="single" src="../frames/frame-00.png" alt="单次PNG播放器"><p>每帧1254原生RGBA统一(45,45)透明补边为1344；原生像素完整保留，未逐帧移动或缩放。</p><img src="contact-light-dark.png" alt="六帧明暗联系表"><img src="contact-128-light-dark.png" alt="128明暗联系表"><h2>逐图实际参考图</h2><ul>REFS</ul><script>const clip={durations:[160,160,160,160,160,160],total:960,events:[{name:'custom:victory_pose',atMs:640}],paths:Array.from({length:6},(_,i)=>'../frames/frame-'+String(i).padStart(2,'0')+'.png')};clip.paths.forEach(p=>{const i=new Image();i.src=p});let token=0;document.querySelector('#play').onclick=()=>{const id=++token,start=performance.now();function tick(now){if(id!==token)return;const elapsed=now-start;let sum=0,index=5;for(let i=0;i<6;i++){sum+=clip.durations[i];if(elapsed<sum){index=i;break}}document.querySelector('#single').src=clip.paths[index];document.querySelector('#readout').textContent='帧'+(index+1)+' · '+Math.min(960,Math.round(elapsed))+'ms';document.querySelector('#events').textContent=elapsed>=640?'custom:victory_pose @640ms':'无';if(elapsed<960)requestAnimationFrame(tick)}requestAnimationFrame(tick)};document.querySelector('#stop').onclick=()=>{token++;document.querySelector('#single').src=clip.paths[0];document.querySelector('#readout').textContent='已暂停';document.querySelector('#events').textContent='未播放'};</script></html>'''.replace("REFS",refs_html)
    page.write_text(doc,encoding="utf-8")
    targets=re.findall(r"(?:href|src)=[\"']([^\"']+)[\"']",doc)
    need(all((page.parent/unquote(t)).is_file() for t in targets),"HTML broken link")
    previews_list=[g["file"] for g in gifs]+[f"{OUTPUT}/previews/contact-light-dark.png",f"{OUTPUT}/previews/contact-128-light-dark.png",rel(page)]
    report=dict(id=manifest["contractActionId"],entityId="hero-03",entityName="胡百草",actionId="victory",recordedAt=stamp(),animation=OUTPUT+"/animation.json",animationSha256=sha(OUTPUT+"/animation.json"),artAcceptance=STATUS,status=STATUS,userReviewConfirmed=False,internalChecksOnly=True,sourceCount=6,frameCount=6,durationsMs=durations,totalDurationMs=960,events=events,loop=False,contactSheet=f"{OUTPUT}/previews/contact-light-dark.png",playbackPreview=f"{OUTPUT}/previews/victory-light-512.gif",previews=previews_list,gifTechnicalChecks=gifs,footMeasurement=MEASURE,manualObservation=OBSERVATION,perFrameActualReferences=refs,referenceList=REF_JSON,technicalChecks=dict(sixRealOriginalGenerations=True,sixDistinctNativeHashesAndDecodedPixels=True,promptsAndActualReferencesHashVerified=True,source1254RGBAOutput1344RGBA=True,sourcePixelsByteIdenticalInsidePadding=True,uniformPadding45Only=True,sourceScaleOne=True,noPerFrameTranslationOrFit=True,noAlphaCleanup=True,atlasSlicesByteIdentical=True,allFourGIFsExactDurations=True,minimumVisibleSourceMarginAtLeast4px=True,allHTMLLinksExist=True),htmlLinkCount=len(targets),warnings=warnings,visualReview="Actual master+sixframe contact and foot-grid inspection recorded; identity and motion observations are advisory, user whole-action original-speed approval remains pending. No GUI/browser automation used.",actualModel=None,actualQuality=None,unityValidation="not_started",sharedInventoryModified=False,actionContractModified=False,allGameArtComplete=False,remaining=["User complete-action visual approval","Potential true AI fixes for foot/head/volume continuity after review","Unity import/runtime verification"])
    write(QA,report)
    item=dict(id=manifest["contractActionId"],entityId="hero-03",entityName="胡百草",actionId="victory",name="胡百草喜悦庆贺",category="character-action",manifest=OUTPUT+"/animation.json",animation=OUTPUT+"/animation.json",animationSha256=sha(OUTPUT+"/animation.json"),file=atlasfile,sha256=sha(atlasfile),qaRecord=QA,contactSheet=report["contactSheet"],playbackPreview=report["playbackPreview"],previews=previews_list,referenceList=REF_JSON,referenceListMarkdown=REF_MD,status=STATUS,artAcceptance=STATUS,userReviewConfirmed=False,frameCount=6,durationsMs=durations,totalDurationMs=960,events=events,loop=False,exportCanvasSize=[1344,1344],unityValidation="not_started",warnings=warnings)
    write(REVIEW,dict(recordedAt=stamp(),scope="One independent hero03 victory complete action candidate; no shared review/acceptance mutation",actions=[item],newAcceptedActions=0,allGameArtComplete=False,unityValidation="not_started"))
    count=manifest_owned()
    print(json.dumps(dict(animation=OUTPUT+"/animation.json",reviewItems=REVIEW,qa=QA,referenceList=REF_MD,ownedFiles=OWNED,ownedFileCount=count,ownedManifestSha256=sha(OWNED),frameCount=6,durationMs=960,status=STATUS,warningCount=len(warnings)),ensure_ascii=False,indent=2))

if __name__=="__main__":package()
