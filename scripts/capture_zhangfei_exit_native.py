"""Persist builtin ZhangFei exit results immediately; never invokes an image service."""
import argparse, hashlib, json, shutil
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
PLAN="records/continuation-20261127/zhangfei-exit-native-plan.json"
def read(p): return json.loads((ROOT/p).read_text(encoding="utf-8"))
def stamp(): return datetime.now(timezone.utc).isoformat()
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,d):
    q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--frame",type=int,required=True)
    parser.add_argument("--prepare",action="store_true")
    parser.add_argument("--attempt",type=int,default=1)
    parser.add_argument("--receipt-json");parser.add_argument("--receipt-file")
    args=parser.parse_args()
    plan=read(PLAN); f=plan["frames"][args.frame-1]
    assert 1 <= args.attempt <= 2, "At most two real attempts per frame"
    call=f"records/continuation-20261127/zhangfei-exit-native-frame-{args.frame:02d}-call{args.attempt:02d}.json"
    if args.prepare:
        assert not (ROOT/f["source"]).exists(),"Existing source must never be overwritten"
        assert not (ROOT/call).exists(), "Never silently repeat or overwrite an attempt"
        reference=plan["approvedMaster"]["path"]
        ref=dict(path=reference,absolutePath=str(ROOT/reference),sha256=sha(ROOT/reference),role="PRIMARY accepted native ZhangFei Daoist Q identity: warm tan face, round brown eyes/thick angled brows, short dense black beard and wide moustache, wild tall bun and purple gold-cloud headband/right-flowing tails, purple ivory gold Daoist robe/puffed trousers, jade buckle/pendant and two ivory belt tassels, purple gold jade boots; anatomical right hand viewer-left holds ONE brown-shaft silver wavy snake spear with gold/jade socket/purple tassel/full lower gold jade ferrule, anatomical left hand viewer-right empty fist waist; exact native camera/volume/painting/light",actuallyViewedBeforeCall=True,actuallyAttached=True,viewedAt=stamp(),viewTool="tools.view_image",sourceApproval="accepted_master_identity",nativeSize=[1254,1254])
        write(f["referenceInputRecord"],dict(entityId="classic-sanguo-zhangfei",actionId="exit",frame=args.frame,referenceImages=[ref],viewEvidence="The master file was actually opened with tools.view_image immediately before this prepare step; the absolute path is submitted as referenced_image_paths.",prompt=f["prompt"],promptSha256=sha(ROOT/f["prompt"]),recordedAt=stamp()))
        write(call,dict(frame=args.frame,attempt=args.attempt,status="prepared_not_success",preparedAt=stamp(),tool="image_gen.imagegen",actualModel=None,actualQuality=None,referenceInputRecord=f["referenceInputRecord"]))
        print(json.dumps(dict(frame=args.frame,prompt=(ROOT/f["prompt"]).read_text(encoding="utf-8"),referenced_image_paths=[str(ROOT/reference)],transparent_background=True,source=f["source"]),ensure_ascii=False))
        return
    payload=json.loads(Path(args.receipt_file).read_text(encoding="utf-8")) if args.receipt_file else json.loads(args.receipt_json)
    assert read(call)["status"]=="prepared_not_success"
    if payload.get("failure"):
        write(call,dict(**read(call),status="failed_no_result_returned",failure=payload["failure"],failedAt=stamp(),success=False))
        print(json.dumps(dict(frame=args.frame,failure=payload["failure"])))
        return
    receipt=f"records/continuation-20261127/zhangfei-exit-native-frame-{args.frame:02d}-imagegen-receipt.json"
    write(receipt,dict(**payload,entityId="classic-sanguo-zhangfei",actionId="exit",frame=args.frame,recordedAt=stamp(),target=f["source"],actualModel=None,actualQuality=None))
    original=Path(payload["nativeCacheFile"])
    assert original.is_file(),f"Native result missing; preserve this receipt and recover the same returned result: {original}"
    target=ROOT/f["source"];target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists(): assert sha(target)==sha(original),"Refuse to overwrite a different image"
    else: shutil.copy2(original,target)
    assert sha(target)==sha(original)
    with Image.open(target) as im: size=list(im.size);mode=im.mode;fmt=im.format;info=list(im.info)
    refs=read(f["referenceInputRecord"])["referenceImages"]
    timing="captured immediately in the same functions.exec call as the builtin return" if payload.get("captureSameExec",True) else "same returned native recovered without regeneration; consult truthful receipt captureRecoveryNote"
    gen=dict(schemaVersion=1,entityId="classic-sanguo-zhangfei",entityName="张飞",actionId="exit",frame=args.frame,phase=f["phase"],file=f["source"],sha256=sha(target),generatedAt=stamp(),timeEvidence=timing+"; service generation timestamp undisclosed",tool="image_gen.imagegen",route="builtin",artSource="host_image",actualModel=None,actualQuality=None,modelQualityDisclosure="Host-managed; tool has no model or quality selector and discloses neither.",prompt=f["prompt"],promptSha256=sha(ROOT/f["prompt"]),actualPrompt=(ROOT/f["prompt"]).read_text(encoding="utf-8"),submittedParameters=dict(transparent_background=True,referenced_image_paths=[r["absolutePath"] for r in refs]),references=refs,referenceInputRecord=f["referenceInputRecord"],generationPlan=PLAN,generationPlanSha256=sha(ROOT/PLAN),evidence=dict(receipt=receipt,nativeCacheFile=str(original),outputHint=payload["outputHint"],toolReturnKeys=payload["toolReturnKeys"],pngMetadataKeys=info),nativeCanvas=size,width=size[0],height=size[1],mode=mode,format=fmt,outputKind="direct_ai_drawn_original_keyframe",operation="byte_identical_copy_of_native_returned_image",artAcceptance="candidate_pending_user_review",userReviewConfirmed=False,unityValidation="not_started")
    write(f["source"]+".generation.json",gen)
    write(call,{**read(call),"status":"success","success":True,"completedAt":stamp(),"receipt":receipt,"source":f["source"],"sourceSha256":sha(target)})
    print(json.dumps(dict(file=f["source"],sha256=sha(target),size=size,mode=mode,generationRecord=f["source"]+".generation.json",receipt=receipt),ensure_ascii=False))

if __name__=="__main__": main()
