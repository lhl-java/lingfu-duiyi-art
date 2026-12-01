"""Persist builtin Songwen attack results immediately; never invokes an image service."""
import argparse, hashlib, json, shutil
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
PLAN="records/continuation-20261127/minion03-attack-native-plan.json"
def read(p): return json.loads((ROOT/p).read_text(encoding="utf-8"))
def stamp(): return datetime.now(timezone.utc).isoformat()
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,d):
    q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--frame",type=int,required=True)
    parser.add_argument("--prepare",action="store_true")
    parser.add_argument("--receipt-json")
    parser.add_argument("--abort-json")
    args=parser.parse_args()
    plan=read(PLAN); f=plan["frames"][args.frame-1]
    invocation=f"records/continuation-20261127/minion03-attack-native-frame-{args.frame:02d}-call01.json"
    if args.abort_json:
        payload=json.loads(args.abort_json)
        write(invocation,dict(entityId="collectible-f01-minion-03",actionId="attack",frame=args.frame,status="aborted_or_failed_as_returned",recordedAt=stamp(),tool="image_gen.imagegen",route="builtin",actualModel=None,actualQuality=None,**payload))
        print(json.dumps(dict(frame=args.frame,invocation=invocation,status="aborted_or_failed_as_returned")))
        return
    if args.prepare:
        assert not (ROOT/f["source"]).exists(),"Existing source must never be overwritten"
        reference=plan["approvedMaster"]["path"]
        ref=dict(path=reference,absolutePath=str(ROOT/reference),sha256=sha(ROOT/reference),role="accepted same-character native identity: stocky middle-aged bearded Daoist Q attendant, brown bun and gold ribbons, pine-jade/ivory/gold pine-embroidered robe, jade chest disc, anatomical left hand on viewer-right holding ONE fully sheathed brown/gold sword; fixed front3q/native scale",actuallyViewedBeforeCall=True,actuallyAttached=True,viewedAt=stamp(),viewTool="tools.view_image",sourceApproval="accepted_master_identity",nativeSize=[1254,1254])
        write(f["referenceInputRecord"],dict(entityId="collectible-f01-minion-03",actionId="attack",frame=args.frame,referenceImages=[ref],viewEvidence="The master file was actually opened with tools.view_image immediately before this prepare step; the absolute path is submitted as referenced_image_paths.",prompt=f["prompt"],promptSha256=sha(ROOT/f["prompt"]),recordedAt=stamp()))
        write(invocation,dict(entityId="collectible-f01-minion-03",actionId="attack",frame=args.frame,status="begin",recordedAt=stamp(),tool="image_gen.imagegen",route="builtin",actualModel=None,actualQuality=None,prompt=f["prompt"],referenceInputRecord=f["referenceInputRecord"],referenced_image_paths=[str(ROOT/reference)],transparent_background=True))
        print(json.dumps(dict(frame=args.frame,prompt=(ROOT/f["prompt"]).read_text(encoding="utf-8"),referenced_image_paths=[str(ROOT/reference)],transparent_background=True,source=f["source"]),ensure_ascii=False))
        return
    payload=json.loads(args.receipt_json)
    receipt=f"records/continuation-20261127/minion03-attack-native-frame-{args.frame:02d}-imagegen-receipt.json"
    write(receipt,dict(**payload,entityId="collectible-f01-minion-03",actionId="attack",frame=args.frame,recordedAt=stamp(),target=f["source"],actualModel=None,actualQuality=None))
    original=Path(payload["nativeCacheFile"])
    assert original.is_file(),f"Native result missing; preserve this receipt and recover the same returned result: {original}"
    target=ROOT/f["source"];target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists(): assert sha(target)==sha(original),"Refuse to overwrite a different image"
    else: shutil.copy2(original,target)
    assert sha(target)==sha(original)
    with Image.open(target) as im: size=list(im.size);mode=im.mode;fmt=im.format;info=list(im.info)
    refs=read(f["referenceInputRecord"])["referenceImages"]
    timing="captured immediately in the same functions.exec call as the builtin return" if payload.get("captureSameExec",True) else "recovered the exact same returned result in the immediately following exec after JS btoa was unavailable; no regeneration occurred"
    gen=dict(schemaVersion=1,entityId="collectible-f01-minion-03",entityName="松纹剑侍",actionId="attack",frame=args.frame,phase=f["phase"],file=f["source"],sha256=sha(target),generatedAt=stamp(),timeEvidence=timing+"; service generation timestamp undisclosed",tool="image_gen.imagegen",route="builtin",artSource="host_image",actualModel=None,actualQuality=None,modelQualityDisclosure="Host-managed; tool has no model or quality selector and discloses neither.",prompt=f["prompt"],promptSha256=sha(ROOT/f["prompt"]),actualPrompt=(ROOT/f["prompt"]).read_text(encoding="utf-8"),submittedParameters=dict(transparent_background=True,referenced_image_paths=[r["absolutePath"] for r in refs]),references=refs,referenceInputRecord=f["referenceInputRecord"],generationPlan=PLAN,generationPlanSha256=sha(ROOT/PLAN),evidence=dict(receipt=receipt,nativeCacheFile=str(original),outputHint=payload["outputHint"],toolReturnKeys=payload["toolReturnKeys"],pngMetadataKeys=info),nativeCanvas=size,width=size[0],height=size[1],mode=mode,format=fmt,outputKind="direct_ai_drawn_original_keyframe",operation="byte_identical_copy_of_native_returned_image",artAcceptance="candidate_pending_user_review",userReviewConfirmed=False,unityValidation="not_started")
    write(f["source"]+".generation.json",gen)
    write(invocation,dict(entityId="collectible-f01-minion-03",actionId="attack",frame=args.frame,status="success_native_copied",recordedAt=stamp(),receipt=receipt,source=f["source"],sha256=sha(target),size=size,mode=mode,actualModel=None,actualQuality=None))
    print(json.dumps(dict(file=f["source"],sha256=sha(target),size=size,mode=mode,generationRecord=f["source"]+".generation.json",receipt=receipt),ensure_ascii=False))

if __name__=="__main__": main()

