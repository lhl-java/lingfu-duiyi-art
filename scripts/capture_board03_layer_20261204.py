"""Capture an actual built-in image return; never invent tool calls or paths."""
import argparse
from datetime import datetime,timezone
import hashlib,json,re
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
REC='records/continuation-20261204/board03'


def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--layer',choices=['table','foreground','props'],required=True)
 p.add_argument('--version',default='v1');p.add_argument('--output-hint',required=True)
 p.add_argument('--capture-after-exec-boundary',action='store_true');a=p.parse_args()
 call=ROOT/REC/(a.layer+'-'+a.version+'-call.json');plan=json.loads(call.read_text(encoding='utf-8-sig'))
 assert plan['status']=='prepared_not_called' and plan['imagegenActuallyCalled'] is False
 candidates=re.findall(r'[A-Za-z]:[\\/](?:(?![A-Za-z]:[\\/])[^\r\n"<>])*?\.png',a.output_hint)
 paths=[Path(s.strip().strip('`')) for s in candidates if Path(s.strip().strip('`')).is_file()]
 assert len(paths)==1,'Require the one actual tool-return path; never guess an output.'
 source=paths[0].resolve();assert source.is_relative_to(Path('C:/Users/luyua/.codex/generated_images').resolve())
 target=ROOT/'art/scenes/sources'/('board-03-'+a.layer+'-'+a.version+'-native.png');assert not target.exists()
 raw=source.read_bytes();target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
 digest=hashlib.sha256(raw).hexdigest();assert hashlib.sha256(target.read_bytes()).hexdigest()==digest
 with Image.open(target) as im:
  im.verify()
 with Image.open(target) as im:
  im.load();alpha=im.getchannel('A') if 'A' in im.getbands() else None
  technical=dict(size=list(im.size),mode=im.mode,alphaExtrema=list(alpha.getextrema()) if alpha else None,
   transparentPixels=alpha.histogram()[0] if alpha else 0,actualNativeNoUpscale=True)
 receipt=dict(schema='lingfu-duiyi.actual-builtin-board-layer-receipt.v1',tool='image_gen.imagegen',
  outputHint=a.output_hint,builtinOutputPath=str(source),savedProjectPath=target.relative_to(ROOT).as_posix(),
  sha256=digest,copiedByteIdentically=True,imagegenActuallyCalled=True,captureSameExecAsTool=not a.capture_after_exec_boundary,
  captureBoundaryNote='Initial capture parser rejected the hint directory prefix; actual same tool output captured after parser correction, without another image call.' if a.capture_after_exec_boundary else None,
  actualModel=None,actualQuality=None,native=technical,recordedAt=datetime.now(timezone.utc).isoformat())
 (ROOT/REC/(a.layer+'-'+a.version+'-tool-receipt.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 plan.update(status='actually_generated_and_captured',imagegenActuallyCalled=True,toolReceipt=REC+'/'+a.layer+'-'+a.version+'-tool-receipt.json',
  sourceFile=target.relative_to(ROOT).as_posix(),sourceSHA256=digest,native=technical)
 call.write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 generation=dict(schema='lingfu-duiyi.image-generation.v2',file=target.relative_to(ROOT).as_posix(),assetId='board-03-'+a.layer,
  sceneName='竹海丹房',sha256=digest,tool='image_gen.imagegen',route='builtin',art_source='host_image',
  actualModel=None,actualQuality=None,native=technical,promptFile=plan['promptFile'],promptSHA256=plan['promptSHA256'],
  submittedParameters=dict(prompt=plan['prompt'],referenced_image_paths=[r['absolutePath'] for r in plan['references']],transparent_background=True),
  references=plan['references'],evidence=receipt,acceptance='candidate_pending_technical_and_user_review',
  noSourcePixelsRescaled=True,unityValidation='not_started')
 Path(str(target)+'.generation.json').write_text(json.dumps(generation,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(dict(saved=str(target),sha256=digest,native=technical),ensure_ascii=False))


if __name__=='__main__':main()
