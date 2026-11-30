"""Recovery receipts for hero02 defeat. Filesystem only; no network or Git."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, json, hashlib, importlib.util

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'records/continuation-20261127'

def stamp(): return datetime.now(timezone.utc).isoformat()
def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def recover():
    path=BASE/'hero-02-defeat-resume2-recovery.json'
    if path.exists(): raise RuntimeError('refuse recovery-record overwrite')
    frames=[]
    for i in range(1,7):
        p=ROOT/f'animations/hero-02/front3q/defeat/source/frame-{i:02d}-v2.png'
        frames.append({'frame':i,'source':p.relative_to(ROOT).as_posix(),'sourceExists':p.exists(),
          'generationExists':Path(str(p)+'.generation.json').exists(),
          'sha256':hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None,
          'priorHostCallStatus':'confirmed_saved' if p.exists() else 'unconfirmed_due_host_refresh',
          'priorHostCallResultNotInvented':True})
    write(path,{'recordedAt':stamp(),'scope':'hero02 defeat only','frames':frames,
       'note':'Only source01 and its complete generation sidecar existed at recovery. No returned old tool result for frames02..06 was available. No unseen image was adopted or claimed successful.',
       'gitReadOrWritePerformed':False})
    print(path)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('operation',choices=['recover','begin','success','failure'])
    ap.add_argument('--frame',type=int);ap.add_argument('--attempt',type=int,default=1)
    ap.add_argument('--generated');ap.add_argument('--error');a=ap.parse_args()
    if a.operation=='recover':return recover()
    assert 2<=a.frame<=6 and 1<=a.attempt<=2
    receipt=BASE/f'hero-02-defeat-frame-{a.frame:02d}-v2-resume2-call{a.attempt:02d}.json'
    if a.operation=='begin':
        assert not receipt.exists(),'refuse receipt overwrite'
        plan=json.loads((BASE/'hero02-defeat-generation-plan-v2.json').read_text(encoding='utf-8-sig'))
        f=plan['actions']['defeat']['frames'][a.frame-1]
        pp=ROOT/f['prompt']; refs=f['references']
        write(receipt,{'startedAt':stamp(),'frame':a.frame,'phase':f['phase'],'scope':'resume2 controlled call',
          'tool':'image_gen.imagegen','route':'builtin','actualModel':None,'actualQuality':None,
          'networkAttempt':a.attempt,'status':'in_flight_result_unconfirmed','source':f['source'],
          'prompt':f['prompt'],'parameters':{'prompt':pp.read_text(encoding='utf-8-sig').strip(),
            'referenced_image_paths':[str(ROOT/r['path']) for r in refs],'transparent_background':True},
          'allInputsActuallyViewedBeforeCall':True,'allInputsActuallyAttached':True})
    else:
        r=json.loads(receipt.read_text(encoding='utf-8-sig'));r['completedAt']=stamp()
        if a.operation=='failure':
            r.update(status='failed',error=a.error);write(receipt,r)
        else:
            generated=Path(a.generated).resolve()
            generated.relative_to(Path('C:/Users/luyua/.codex/generated_images').resolve())
            assert generated.is_file() and generated.name.startswith('exec-') and generated.suffix.lower()=='.png', 'require actual saved built-in exec PNG'
            spec=importlib.util.spec_from_file_location('defeat_source',ROOT/'scripts/hero02_defeat_source_tools.py')
            mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
            mod.adopt(a.frame,a.generated)
            p=ROOT/r['source'];r.update(status='success_saved',sourceSHA256=hashlib.sha256(p.read_bytes()).hexdigest(),sourceOriginalToolOutput=str(Path(a.generated).resolve()))
            write(receipt,r)
    print(receipt)

if __name__=='__main__':main()
