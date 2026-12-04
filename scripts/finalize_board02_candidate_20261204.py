"""Verify the completed board candidate and reproduce only its optional motion GIF."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
REC='records/continuation-20261204/board02'
PRE='previews/continuation-20261204/board02'
QA='qa/continuation-20261204/board02'


def read(name):return json.loads((ROOT/name).read_text(encoding='utf-8-sig'))
def sha(name):return hashlib.sha256((ROOT/name).read_bytes()).hexdigest()


def main():
    qa=read(QA+'/technical-v1.json')
    selected=next(x for x in qa['motion'] if x['entityId']=='collectible-f01-minion-02' and x['action']=='attack')
    page=ROOT/PRE/'index.html';html=page.read_text(encoding='utf-8')
    data=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',html,re.S).group(1))
    for name,target in data['paths'].items():assert (page.parent/target).resolve().is_file(),name
    assert data['assets']['layers']=={x['id']:x['file'] for x in read(REC+'/package-v1.json')['layers']}
    gif=PRE+'/gameplay-attack-original-timing-960.gif';durations=[x['durationMs'] for x in selected['frames']]
    if not (ROOT/gif).exists():
        stage=Image.open(ROOT/PRE/'motion-stage-1920.png').convert('RGBA');frames=[]
        for source in selected['frames']:
            assert sha(source['file'])==source['sha256']
            original=Image.open(ROOT/source['file']).convert('RGBA')
            display=original.resize(tuple(data['assets']['motionSize']),Image.Resampling.LANCZOS)
            image=stage.copy();image.alpha_composite(display,tuple(data['assets']['motionAt']))
            frames.append(image.convert('RGB').resize((960,540),Image.Resampling.LANCZOS))
        frames[0].save(ROOT/gif,save_all=True,append_images=frames[1:],duration=durations,loop=0,disposal=2)
    with Image.open(ROOT/gif) as image:
        observed=[]
        for n in range(image.n_frames):image.seek(n);observed.append(image.info['duration'])
    assert observed==durations and sum(observed)==640
    script=re.findall(r'<script>(.*?)</script>',html,re.S)[0]
    assert (ROOT/QA/'preview-js-syntax.js').read_text(encoding='utf-8')==script
    subprocess.run(['node','--check',str(ROOT/QA/'preview-js-syntax.js')],check=True,capture_output=True)
    owned=[]
    for prefix in ['delivery/boards/board-02/candidates/complete-20261204-v1',REC,PRE,QA]:
        for file in (ROOT/prefix).rglob('*'):
            if file.is_file() and file.name!='owned-files-v1.json':
                name=file.relative_to(ROOT).as_posix();owned.append(dict(path=name,bytes=file.stat().st_size,sha256=sha(name)))
    for name in ['scripts/complete_board02_candidate_20261204.py','scripts/finalize_board02_candidate_20261204.py','scripts/prepare_board02_native_assembly_20261204.py','scripts/capture_board02_layer_20261204.py']:
        owned.append(dict(path=name,bytes=(ROOT/name).stat().st_size,sha256=sha(name)))
    native_sources=[f'art/scenes/sources/board-02-{kind}-v1-native.png' for kind in ['table','foreground','props']]
    exports=['art/scenes/board-02-background-padded-v1.png']+[f'art/scenes/board-02-{kind}-v1.png' for kind in ['table','foreground','props']]
    for name in native_sources+[p+'.generation.json' for p in native_sources]+exports+[p+'.processing.json' for p in exports]:
        owned.append(dict(path=name,bytes=(ROOT/name).stat().st_size,sha256=sha(name)))
    (ROOT/REC/'owned-files-v1.json').write_text(json.dumps(dict(files=owned,
        scope='Board01 candidate, generation-free native assembly, fixtures, references, technical reports and exclusive builders.'),
        ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(ownedFiles=len(owned),motionFrames=len(durations),durationMs=sum(durations),
        sourceImageChanges=0,newImageGeneration=0,errors=0)))


if __name__=='__main__':main()
