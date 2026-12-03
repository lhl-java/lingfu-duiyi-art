"""One transport-only retry after no image returned; original capture helper unchanged."""
from pathlib import Path
import sys,json,hashlib,shutil
ROOT=Path(__file__).resolve().parents[1]
def arg(name):return sys.argv[sys.argv.index(name)+1]
action=arg('--action');frame=int(arg('--frame'));rec=ROOT/'records/continuation-20261127'
call=rec/f'zhubajie-{action}-native-frame-{frame:02d}-call01.json'
old=json.loads(call.read_text(encoding='utf-8'));assert old['status']=='failed_no_result_returned' and old['success'] is False
if '--prepare' in sys.argv:
 plan=json.loads((rec/f'zhubajie-{action}-native-plan.json').read_text(encoding='utf-8'));ref=ROOT/plan['frames'][frame-1]['referenceInputRecord']
 archive=rec/f'zhubajie-{action}-native-frame-{frame:02d}-call01-reference-inputs.json'
 assert not archive.exists();shutil.copy2(ref,archive)
 old['preparedReferenceSnapshot']=dict(path=archive.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),reason='Exact input record archived before a fresh-view transport retry; no image returned from attempt1.')
 call.write_text(json.dumps(old,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
s=(ROOT/'scripts/capture_zhubajie_native.py').read_text(encoding='utf-8')
assert s.count('-call01.json')==1;s=s.replace('-call01.json','-call02.json').replace('attempt=1,status=','attempt=2,status=')
exec(compile(s,str(Path(__file__)), 'exec'),dict(__file__=str(Path(__file__)),__name__='__main__'))
