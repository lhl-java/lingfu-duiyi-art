"""Place real board02 native images at unit scale with recorded transparent padding."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
REC='records/continuation-20261204/board02'
QA='qa/continuation-20261204/board02'


def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def write(name,data):
 p=ROOT/name;assert not p.exists();p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def main():
 entries=[]
 sources=[('background','art/scenes/board-02-background-v1.png','art/scenes/board-02-background-padded-v1.png',[124,69]),
  ('table','art/scenes/sources/board-02-table-v1-native.png','art/scenes/board-02-table-v1.png',[124,69]),
  ('foreground','art/scenes/sources/board-02-foreground-v1-native.png','art/scenes/board-02-foreground-v1.png',[116,69]),
  ('props','art/scenes/sources/board-02-props-v1-native.png','art/scenes/board-02-props-v1.png',[124,0])]
 for kind,source,target,offset in sources:
  p=ROOT/target;assert not p.exists()
  with Image.open(ROOT/source) as opened:
   image=opened.convert('RGBA');assert image.size==(1672,941)
  original=image.copy();weak=0
  if kind!='background':
   alpha=image.getchannel('A');weak=sum(alpha.histogram()[1:9]);image.putalpha(alpha.point(lambda v:0 if v<=8 else v))
  out=Image.new('RGBA',(1920,1080));out.paste(image,tuple(offset));out.save(p)
  crop=out.crop((offset[0],offset[1],offset[0]+1672,offset[1]+941));assert crop.tobytes()==image.tobytes()
  assert crop.convert('RGB').tobytes()==original.convert('RGB').tobytes()
  clear=sum(out.getchannel('A').crop((325,248,1595,887)).histogram()[1:])
  if kind in ['foreground','props']:assert clear==0,(kind,clear)
  record=dict(file=target,sha256=sha(target),source=source,sourceSha256=sha(source),
   generationRecord=source+'.generation.json',generationRecordSha256=sha(source+'.generation.json'),
   sourceNativeSize=[1672,941],canvas=[1920,1080],scale=[1,1],offset=offset,
   operation='native_rgba_alpha_le8_cleanup_and_explicit_unit_scale_transparent_padding' if kind!='background' else 'native_opaque_background_unit_scale_transparent_padding',
   weakAlphaThreshold=8,weakAlphaPixelsCleared=weak,RGBPixelsUnchanged=True,nativePixelsUpscaled=False,
   withinCanvasNoSourceCrop=True,alphaPixelsInsideFixedClearRect=clear,
   placementNote='Foreground source translated as one scene layer by-8px relative to centered padding; props placed69px above centered padding. This is scene assembly placement, not character pose registration.',
   assemblyMethodEvidence='records/user-reviews/20261203/board-native-assembly-method-confirmed.json',
   actualModel=None,actualQuality=None,artAcceptance='pending_human_complete_board_review',
   scope='Art export and offline coordinates only; client integration belongs to the user on another computer.',recordedAt=datetime.now(timezone.utc).isoformat())
  write(target+'.processing.json',record);entries.append(record)
 write(REC+'/native-assembly-v1.json',dict(canvas=[1920,1080],layers=entries,sourcePixelsUpscaled=False,
  sourceRGBChanges=0,newBuiltinCalls=3,clientCodeCreated=False))
 write(REC+'/background-layout-v1.json',dict(canvas=[1920,1080],items=[dict(side='existing-background',
  source=sources[0][1],sha256=sha(sources[0][1]),actualNativeSize=[1672,941],cropHalfOpen=[0,0,1672,941],
  outputRegion=[124,69,1796,1010],scale=[1,1],generationRecord=sources[0][1]+'.generation.json')],
  transparentPaddingAllowed=True,noNewBackgroundGenerated=True))
 print(json.dumps(dict(layers=4,realNewNativeLayers=3,foregroundPropsClearAlphaPixels=0,nativeScaleOne=True,RGBChanges=0)))


if __name__=='__main__':main()
