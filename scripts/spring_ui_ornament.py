"""Prepare, capture and package one builtin-painted Spring Festival UI ornament.

Does not invoke an image service. Raw native pixels are never overwritten.
"""
import argparse, hashlib, html, json, shutil
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
REC="records/continuation-20261127/spring-ui-ornament"
PLAN=f"{REC}/plan-v1.json"
RAW="art/ui/spring-ornaments/lantern-knot-v1.png"
OUT="delivery/ui/candidates/continuation-20261127/spring-ornaments"
REFROOT="references/art/continuation-20261127/spring-ui"
PROMPT="prompts/continuation-20261127/spring-ui-ornament/lantern-knot-v1.txt"
REFS=[
 ("delivery/ui/controls/panel_main.png",None,"Accepted same-project UI panel; ivory paper, jade and warm gold material family, hand-painted soft thick cloud trim. This reference is not a lantern silhouette."),
 (f"{REFROOT}/team-ui-v2.png","F:/work/image/designs/team-ui-v2/team-ui-v2.png","User-provided UI style: rounded jade/gold/ivory cloud trim, soft painted volume and small red tassels; material and finish only, not claimed as Spring Festival motif."),
 (f"{REFROOT}/client-19003-spring.png","F:/work/image/designs/client-19003-festivals-20261123-v001/spring.png","Shared original Spring Festival reference: plump round vermilion lanterns, gold cloud caps, jade beads, red Chinese knots and short tassels. The source README explicitly defines spring as 春节. Use lantern/knot form only, not scene layout, text, food or stage.")
]
PROMPT_TEXT="""Use case: stylized-concept
Asset type: one isolated reusable Spring Festival hanging ornament for the Daoist Q game 灵符对弈, placed near UI title corners around 110 by 126 display pixels.
Input images: Image 1 is the already accepted same-project panel for the ivory/jade/warm-gold material family. Image 2 is the user's actual team UI reference for soft painted rounded cloud trim and jewel finish. Image 3 is a matching original Spring Festival scene: study only the red round lantern, cloud caps, jade beads, traditional red Chinese knot and short tassel shapes. Do not reproduce the scene or any words.
Draw one NEW original ornament as a single coherent object: one chubby vermilion-red round Chinese New Year lantern with a few generous curved gold ribs, a small thick warm-gold cloud cap on top, tiny jade-green bead, an easy-to-read red Chinese knot beneath, and one short gold-tipped red tassel. A small discreet gold cloud relief on the front makes it belong to this Daoist Q UI. The main lantern remains broad and plump, the knot simplified and round, the tassel short and chunky. No face, no human, no extra lanterns.
Style: high-quality hand-painted 2D game UI illustration, cute rounded Q proportions, warm ivory-gold bevels, sage/jade green jewel, rich but soft vermilion red; restrained hand-painted texture and soft daylight from top-left, confident clean edges, readable at 128 pixels. Match the attached UI artwork's soft material and detailing density. Keep gold, jade and lantern highlights restrained and matte, with NO emitted light, bloom, bright white flare, neon edge, glow or luminous particles. Avoid photorealism or flat vector shapes.
Composition: isolated single hanging object, front-facing with just slight volume, centered on a square native canvas, total visible bounds comfortably inside all edges by at least 24 pixels. Keep it vertically compact enough for a 110 by 126 UI corner. Transparent background, preserve true alpha, no scenery, no frame, no poster, no floor, no floor shadow or halo.
No text or letters, no numerals, no year, no 福/春 calligraphy, no watermark/signature, no coins, no moon/rabbit/mooncakes, no duplicate accessories. Deliver only this one painted lantern-knot ornament with actual transparency.
"""

def stamp(): return datetime.now(timezone.utc).isoformat()
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): return json.loads((ROOT/p).read_text(encoding="utf-8"))
def write(p,d):
 q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def rel(p): return str(Path(p).relative_to(ROOT)).replace("\\","/")

def prepare():
 assert not (ROOT/RAW).exists(),"Do not regenerate an existing native source"
 refs=[]
 source_metadata=Path("F:/work/image/designs/client-19003-festivals-20261123-v001/spring.png.derived.json")
 sd=json.loads(source_metadata.read_text(encoding="utf-8-sig"))
 write(f"{REFROOT}/client-19003-spring-source-evidence.json",dict(schema="lingfu-duiyi.safe-selected-reference-source-evidence.v1",recordedAt=stamp(),sourceMetadataAbsolutePath=str(source_metadata),sourceMetadataSha256=sha(source_metadata),sourceMetadataKind=sd["kind"],selectedFile=sd["file"],selectedCanvas=sd["pixels"],selectedMode=sd["mode"],exportOperation=sd["operation"]["export"],upstreamVerification=sd["operation"]["verifiedUpstreamLocalAdoption"]["verification"],newAICallsForSourceExport=sd.get("newAICalls"),note="Selected safe provenance fields only; no other project's files, upstream staging content, credentials or request payloads are copied. This selected image is a shared art-style reference, not a whole-package adoption."))
 for target,source,purpose in REFS:
  q=ROOT/target
  if source:
   s=Path(source);q.parent.mkdir(parents=True,exist_ok=True)
   if q.exists(): assert sha(q)==sha(s)
   else: shutil.copy2(s,q)
   with Image.open(q) as im: size=list(im.size);mode=im.mode
   write(target+".reference.json",dict(schema="lingfu-duiyi.selected-local-reference.v1",file=target,sha256=sha(q),originalAbsolutePath=source,purpose=purpose,selection="User-authorized shared local original reference; source file read only",snapshotOperation="byte_identical_copy",nativeCanvas=size,mode=mode,recordedAt=stamp(),newImageGeneration=False))
  refs.append(dict(path=target,absolutePath=str(q),originalAbsolutePath=source or str(q),sha256=sha(q),purpose=purpose,sourceApproval="accepted_same_project_static_control" if not source else "shared_style_reference_not_this_asset_approval"))
 prompt=ROOT/PROMPT;prompt.parent.mkdir(parents=True,exist_ok=True);prompt.write_text(PROMPT_TEXT,encoding="utf-8")
 write(PLAN,dict(schema="lingfu-duiyi.spring-ui-ornament-generation-plan.v1",recordedAt=stamp(),raw=RAW,prompt=PROMPT,promptSha256=sha(prompt),references=refs,tool="image_gen.imagegen",route="builtin",transparentBackground=True,requestedNativeCanvas=[1254,1254],nativeDimensionsNeedVerification=True,actualModel=None,actualQuality=None,displayIntent=[110,126],maxSuccessfulCalls=1,maxNetworkAttempts=2,artAcceptance="candidate_pending_user_review",unityValidation="not_started",forbiddenOperations=["script-painted new illustration","recolor existing ornament as new original","claiming an unseen image was viewed","paid API fallback","overwriting accepted art"],springReferenceSourceEvidence=dict(readmeAbsolutePath="F:/work/image/designs/client-19003-festivals-20261123-v001/README.zh-CN.md",readmeSha256=sha(Path("F:/work/image/designs/client-19003-festivals-20261123-v001/README.zh-CN.md")),readmeMeaning="spring 表示春节，中秋为 midautumn",derivedRecordAbsolutePath="F:/work/image/designs/client-19003-festivals-20261123-v001/spring.png.derived.json",derivedRecordSha256=sha(Path("F:/work/image/designs/client-19003-festivals-20261123-v001/spring.png.derived.json")))))
 print(json.dumps(dict(plan=PLAN,references=refs),ensure_ascii=False))

def mark_viewed():
 p=read(PLAN)
 for r in p["references"]:
  assert sha(ROOT/r["path"])==r["sha256"]
  r.update(actuallyViewedBeforeCall=True,viewTool="tools.view_image",viewedAt=stamp(),actuallyAttached=True)
 write(f"{REC}/actual-reference-inputs-v1.json",dict(recordedAt=stamp(),references=p["references"],viewEvidence="All three exact project paths were opened with tools.view_image immediately before this call record; these exact paths are passed as referenced_image_paths.",prompt=PROMPT,promptSha256=sha(ROOT/PROMPT)))
 print(json.dumps(dict(prompt=(ROOT/PROMPT).read_text(encoding="utf-8"),referenced_image_paths=[r["absolutePath"] for r in p["references"]],transparent_background=True),ensure_ascii=False))

def capture(payload):
 write(f"{REC}/imagegen-receipt-v1.json",dict(**payload,recordedAt=stamp(),target=RAW,actualModel=None,actualQuality=None))
 native=Path(payload["nativeCacheFile"]);assert native.is_file(),"Keep receipt, recover the SAME returned file; do not regenerate"
 q=ROOT/RAW;q.parent.mkdir(parents=True,exist_ok=True)
 if q.exists(): assert sha(q)==sha(native)
 else: shutil.copy2(native,q)
 assert sha(q)==sha(native)
 with Image.open(q) as im: size=list(im.size);mode=im.mode;info=list(im.info)
 refs=read(f"{REC}/actual-reference-inputs-v1.json")["references"]
 write(RAW+".generation.json",dict(schemaVersion=1,file=RAW,sha256=sha(q),generatedAt=stamp(),timeEvidence="captured immediately in the same functions.exec as builtin return; service timestamp undisclosed",tool="image_gen.imagegen",route="builtin",artSource="host_image",actualModel=None,actualQuality=None,modelQualityDisclosure="Host tool exposes neither model nor quality selector; no version claim.",prompt=PROMPT,promptSha256=sha(ROOT/PROMPT),actualPrompt=(ROOT/PROMPT).read_text(encoding="utf-8"),submittedParameters=dict(transparent_background=True,referenced_image_paths=[r["absolutePath"] for r in refs]),references=refs,referenceInputRecord=f"{REC}/actual-reference-inputs-v1.json",generationPlan=PLAN,generationPlanSha256=sha(ROOT/PLAN),evidence=dict(receipt=f"{REC}/imagegen-receipt-v1.json",nativeCacheFile=str(native),outputHint=payload["outputHint"],toolReturnKeys=payload["toolReturnKeys"],pngMetadataKeys=info),nativeCanvas=size,width=size[0],height=size[1],mode=mode,format="PNG",outputKind="direct_ai_drawn_original_ui_ornament",operation="byte_identical_copy_of_native_returned_image",artAcceptance="candidate_pending_user_review",userReviewConfirmed=False,unityValidation="not_started"))
 print(json.dumps(dict(raw=RAW,sha256=sha(q),nativeCanvas=size,mode=mode),ensure_ascii=False))

def package():
 out=ROOT/OUT;out.mkdir(parents=True,exist_ok=True)
 raw=Image.open(ROOT/RAW).convert("RGBA");alpha=raw.getchannel("A")
 clean=raw.copy();clean_alpha=alpha.point(lambda x:0 if x<=8 else x);clean.putalpha(clean_alpha)
 bbox=clean_alpha.getbbox();assert bbox is not None
 assert alpha.getextrema()==(0,255),"Transparent output must contain both transparent and opaque pixels"
 assert all(v>=24 for v in [bbox[0],bbox[1],raw.width-bbox[2],raw.height-bbox[3]])
 files=[]
 def save(im,name,op,inputs,**extra):
  p=out/name;im.save(p)
  write(rel(p)+".processing.json",dict(schemaVersion=1,file=rel(p),sha256=sha(p),operation=op,derivedFrom=[dict(path=f,sha256=sha(ROOT/f)) for f in inputs],canvas=list(im.size),mode=im.mode,newImageGeneration=False,artAcceptance="candidate_pending_user_review",userReviewConfirmed=False,unityValidation="not_started",recordedAt=stamp(),**extra))
  files.extend([rel(p),rel(p)+".processing.json"])
  return rel(p)
 clean_path=save(clean,"lantern-knot-v1-native-clean.png","set_alpha_le8_to_zero_only_preserve_canvas_rgb_and_alpha_gt8",[RAW],alphaCleanupThreshold=8,cleanupPixelCount=sum(0<x<=8 for x in alpha.get_flattened_data()),nativePixelsOtherwiseUnchanged=True)
 crop=[max(0,bbox[0]-24),max(0,bbox[1]-24),min(raw.width,bbox[2]+24),min(raw.height,bbox[3]+24)]
 trimmed=clean.crop(tuple(crop))
 trimmed_path=save(trimmed,"lantern-knot-v1-trimmed.png","explicit_transparent_margin_crop_only_no_resampling",[clean_path],cropBox=crop)
 def fit(im,size):
  scale=min(size[0]/im.width,size[1]/im.height);wh=(max(1,round(im.width*scale)),max(1,round(im.height*scale)))
  result=Image.new("RGBA",size);result.alpha_composite(im.resize(wh,Image.Resampling.LANCZOS),((size[0]-wh[0])//2,(size[1]-wh[1])//2))
  return result,dict(uniformScale=scale,resizedDimensions=list(wh),offset=[(size[0]-wh[0])//2,(size[1]-wh[1])//2],resampling="LANCZOS",operation="uniform_downsample_and_transparent_padding")
 square,transform=fit(trimmed,(512,512))
 square_path=save(square,"lantern-knot-v1-512.png","uniform_downsample_of_explicit_trimmed_source_and_transparent_padding",[trimmed_path],transform=transform)
 views=[]
 for size in [128,256]:
  sprite,tf=fit(trimmed,(size,size))
  for mode,bg in [("light",(249,241,219,255)),("dark",(30,48,42,255))]:
   im=Image.new("RGBA",sprite.size,bg);im.alpha_composite(sprite)
   p=save(im.convert("RGB"),f"lantern-knot-v1-{mode}-{size}.png","technical_background_preview_of_uniform_downsample",[trimmed_path],transform=tf,backgroundRGB=list(bg[:3]),displaySize=[size,size]);views.append(p)
 intent,intent_tf=fit(trimmed,(110,126))
 intent_path=save(intent,"lantern-knot-v1-display-110x126.png","uniform_downsample_and_padding_for_intended_ui_placement_box",[trimmed_path],transform=intent_tf,intendedDisplayBox=[110,126])
 contact=Image.new("RGB",(1024,830),(239,232,213));d=ImageDraw.Draw(contact)
 d.text((16,10),"Candidate only / genuine painted source / no human approval / light and dark actual sizes",fill=(25,45,35))
 for i,p in enumerate(views):
  im=Image.open(ROOT/p);x=20+(i%2)*500;y=50+(i//2)*280
  contact.paste(im,(x,y));d.text((x+im.width+8,y+8),Path(p).stem,fill=(25,45,35))
 for i,bg in enumerate([(249,241,219,255),(30,48,42,255)]):
  pane=Image.new("RGBA",(110,126),bg);pane.alpha_composite(intent)
  contact.paste(pane.convert("RGB"),(20+i*180,650));d.text((20+i*180,790),"110x126",fill=(25,45,35))
 contact_path=save(contact,"lantern-knot-v1-scale-contact.png","technical_contact_sheet_only_no_new_illustration",views+[intent_path],gameAsset=False)
 qa=dict(schema="lingfu-duiyi.spring-ui-ornament-technical-qa.v1",recordedAt=stamp(),raw=dict(path=RAW,sha256=sha(ROOT/RAW),canvas=list(raw.size),mode="RGBA",alphaExtrema=list(alpha.getextrema()),alphaBounds=list(alpha.getbbox()),alphaGreaterThan8Bounds=list(bbox),nativeMarginPixels=[bbox[0],bbox[1],raw.width-bbox[2],raw.height-bbox[3]]),nativeCanvasRequested=[1254,1254],nativeCanvasActual=list(raw.size),nativeCanvasExactRequestMatched=list(raw.size)==[1254,1254],returnedCanvasPreserved=True,cleaning=dict(threshold=8,nonzeroPixelsCleared=sum(0<x<=8 for x in alpha.get_flattened_data()),rgbUnchanged=True,alphaGreaterThan8Unchanged=True),trimBox=crop,displayBox=[110,126],displayTransform=intent_tf,files=[dict(path=p,sha256=sha(ROOT/p)) for p in files],checks=dict(trueTransparency=True,noContentClipped=True,minimum24NativeMargin=True,allSourceAndReferenceHashesMatch=all(sha(ROOT/r["path"])==r["sha256"] for r in read(f"{REC}/actual-reference-inputs-v1.json")["references"])),warnings=["Host returned native 1131x1391 rather than requested1254x1254; no source resize or replacement to claim an exact native size.","Long lantern/knot silhouette has a narrower visible width when fitted to110x126; actual readability and placement require UI context review.","Existing181 UI approvals do not approve this ornament or any Spring Festival themed screen.","Native PNG contains no ICC/profile metadata; client color handling and Unity import remain unverified."],artAcceptance="candidate_pending_user_review",userReviewConfirmed=False,unityValidation="not_started")
 write(f"{REC}/technical-qa-v1.json",qa)
 refs=read(f"{REC}/actual-reference-inputs-v1.json")["references"]
 md=["# 春节灯笼中国结挂饰：实际参考图","","原画：`"+str(ROOT/RAW)+"`。状态：候选待用户审核；未计入整款美术验收。","","实际出图为1131×1391 RGBA；保留原始尺寸。派生图只进行显式alpha≤8清理、透明边裁切与等比缩小/衬底预览，没有脚本绘制新插画。","","## 每张原画实际输入（1次成功调用）",""]
 for r in refs: md.extend([f"- `{r['absolutePath']}`：{r['purpose']} SHA256 `{r['sha256']}`。",f"  原始参考位置：`{r['originalAbsolutePath']}`；实际送入的是前述项目路径。"])
 md.extend(["","没有使用参考拼图。F邮件中秋图未传入本次生成。","","## 派生交付逐图记录",""])
 for p in files:
  if p.endswith(".png"):md.append(f"- `{ROOT/p}`：直接/间接来源为上述真实原画，具体裁切、等比缩小与衬底操作及源SHA见同名 `.processing.json`；实际原画输入仍为以上3张参考。")
 md.extend(["","完整提示词：`"+str(ROOT/PROMPT)+"`。实际入参/图源哈希记录：`"+str(ROOT/f"{REC}/actual-reference-inputs-v1.json")+"`。","", "宿主管理模型与质量未披露，均记录null。未进行场景/文字/按钮遮挡验收，未接入Unity。"])
 (ROOT/f"{REC}/reference-list-v1.md").write_text("\n".join(md)+"\n",encoding="utf-8")
 write(f"{REC}/reference-list-v1.json",dict(recordedAt=stamp(),raw=RAW,rawSha256=sha(ROOT/RAW),actualReferences=refs,referenceCompositeUsed=False,derivedImages=[dict(path=p,sha256=sha(ROOT/p),processing=p+".processing.json",originalActualReferences=[r["absolutePath"] for r in refs]) for p in files if p.endswith(".png")],artAcceptance="candidate_pending_user_review"))
 body="".join(f'<figure><img src="{html.escape(Path(p).name)}" style="max-width:100%"><figcaption>{html.escape(Path(p).name)}</figcaption></figure>' for p in [square_path,contact_path]+views+[intent_path])
 page=f"<!doctype html><html lang='zh-CN'><meta charset='utf-8'><title>春节灯笼挂饰候选</title><style>body{{background:#eee4cc;color:#173b2e;font:16px sans-serif;margin:24px}}figure{{display:inline-block;vertical-align:top;max-width:100%;margin:12px}}figcaption{{font-size:13px}}img{{object-fit:contain}}</style><h1>道家Q版春节灯笼挂饰·候选</h1><p>真实透明原画1131×1391；尚未审核，不代表整屏UI或Unity通过。明暗128/256与110×126均按标注实际像素导出。</p>{body}</html>"
 (out/"index.html").write_text(page,encoding="utf-8")
 write(f"{REC}/review-item-v1.json",dict(schema="lingfu-duiyi.spring-ui-ornament-candidate.v1",recordedAt=stamp(),title="春节圆灯笼·金云玉珠中国结",raw=RAW,rawSha256=sha(ROOT/RAW),cleanNative=clean_path,trimmedNative=trimmed_path,sprite512=square_path,display110x126=intent_path,preview=f"{OUT}/index.html",contact=contact_path,qa=f"{REC}/technical-qa-v1.json",references=f"{REC}/reference-list-v1.md",artAcceptance="candidate_pending_user_review",userReviewConfirmed=False,unityValidation="not_started"))
 owned=set(["scripts/spring_ui_ornament.py",RAW,RAW+".generation.json",PROMPT])
 for folder in [REC,OUT,REFROOT]:owned.update(rel(p) for p in (ROOT/folder).rglob("*") if p.is_file())
 owned.discard(f"{REC}/owned-files-v1.json")
 write(f"{REC}/owned-files-v1.json",dict(schema="lingfu-duiyi.owned-files.v1",recordedAt=stamp(),scope="one native Spring Festival lantern-knot candidate and exact selected reference snapshots only",gitMutationPerformed=False,files=[dict(path=p,sha256=sha(ROOT/p),bytes=(ROOT/p).stat().st_size) for p in sorted(owned)]))
 print(json.dumps(dict(review=f"{REC}/review-item-v1.json",owned=f"{REC}/owned-files-v1.json",ownedCount=len(owned),raw=RAW,sprite512=square_path,contact=contact_path,qa=f"{REC}/technical-qa-v1.json"),ensure_ascii=False))

if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("mode",choices=["prepare","mark-viewed","capture","package"]);p.add_argument("--receipt-json");p.add_argument("--receipt-file");a=p.parse_args()
 if a.mode=="prepare": prepare()
 elif a.mode=="mark-viewed": mark_viewed()
 elif a.mode=="capture": capture(read(a.receipt_file) if a.receipt_file else json.loads(a.receipt_json))
 else: package()
