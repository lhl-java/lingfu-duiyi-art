"""Recompute the one lantern candidate's declared deterministic operations."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image,ImageChops
ROOT=Path(__file__).resolve().parents[1]
REC="records/continuation-20261127/spring-ui-ornament"
OUT="delivery/ui/candidates/continuation-20261127/spring-ornaments"
def read(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def equal(a,b):return a.mode==b.mode and a.size==b.size and a.tobytes()==b.tobytes()
def main():
 q=read(f"{REC}/technical-qa-v1.json");raw=Image.open(ROOT/q["raw"]["path"]).convert("RGBA")
 gen=read(q["raw"]["path"]+".generation.json")
 assert sha(q["raw"]["path"])==q["raw"]["sha256"]==gen["sha256"]
 refs=read(f"{REC}/actual-reference-inputs-v1.json")["references"]
 assert len(refs)==3
 for r in refs:assert sha(r["path"])==r["sha256"] and r["actuallyViewedBeforeCall"] and r["actuallyAttached"]
 assert gen["submittedParameters"]["referenced_image_paths"]==[r["absolutePath"] for r in refs]
 assert gen["actualModel"] is None and gen["actualQuality"] is None
 clean=raw.copy();clean.putalpha(raw.getchannel("A").point(lambda x:0 if x<=8 else x))
 assert equal(clean,Image.open(ROOT/f"{OUT}/lantern-knot-v1-native-clean.png").convert("RGBA"))
 trimmed=clean.crop(tuple(q["trimBox"]));assert equal(trimmed,Image.open(ROOT/f"{OUT}/lantern-knot-v1-trimmed.png").convert("RGBA"))
 count=0
 for path in (ROOT/OUT).glob("*.png.processing.json"):
  d=json.loads(path.read_text(encoding="utf-8"));assert sha(d["file"])==d["sha256"]
  for dep in d["derivedFrom"]:assert sha(dep["path"])==dep["sha256"]
  if "transform" in d:
   tf=d["transform"];expected=Image.new("RGBA",tuple(d["canvas"]))
   expected.alpha_composite(trimmed.resize(tuple(tf["resizedDimensions"]),Image.Resampling.LANCZOS),tuple(tf["offset"]))
   if "backgroundRGB" in d:
    background=Image.new("RGBA",expected.size,tuple(d["backgroundRGB"])+(255,));background.alpha_composite(expected);expected=background.convert("RGB")
   assert equal(expected,Image.open(ROOT/d["file"]).convert(d["mode"]))
  count+=1
 for f in q["files"]:assert sha(f["path"])==f["sha256"]
 report=dict(schema="lingfu-duiyi.spring-ui-ornament-independent-recompute.v1",recordedAt=datetime.now(timezone.utc).isoformat(),rawAndReferenceHashesVerified=True,actualInputCount=3,rawNativeCanvasPreserved=list(raw.size),alphaCleanupRecomputedExactly=True,transparentCropRecomputedExactly=True,allScaledAndBackgroundPreviewsRecomputedExactly=True,processingRecordsVerified=count,artAcceptance="candidate_pending_user_review",userReviewConfirmed=False,unityValidation="not_started",errors=[])
 (ROOT/f"{REC}/verification-v1.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps(report,ensure_ascii=False))
if __name__=="__main__":main()
