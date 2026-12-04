"""Register actual complete board layers as candidates without accepting art."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT/name).read_text(encoding='utf-8-sig'))


def sha(name):
    return hashlib.sha256((ROOT/name).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--board', required=True, choices=[f'{n:02}' for n in range(1,7)])
    a=parser.parse_args();board='board-'+a.board
    record=f'records/continuation-20261204/board{a.board}/package-v1.json'
    package=read(record);assert package['boardId']==board and package['canvas']==[1920,1080]
    assert [l['id'] for l in package['layers']]==['background','table','foreground','props']
    inv=read('records/art-inventory.json');rows={r['id']:r for r in inv['items']}
    count=0
    for layer in package['layers']:
        assert sha(layer['file'])==layer['sha256'] and sha(layer['source'])==layer['sourceSha256']
        with Image.open(ROOT/layer['file']) as im:im.load();assert im.size==(1920,1080)
        row=rows[board+'-'+layer['id']]
        if row['artAcceptance']=='accepted':continue
        sidecar=layer['file']+'.processing.json'
        payload=dict(file=layer['file'],sha256=layer['sha256'],canvas=[1920,1080],
            operation='byte_identical_alias_of_existing_native_unit_scale_board_layer',
            derivedFrom=[dict(path=layer['source'],sha256=layer['sourceSha256'])],
            originalProcessingRecord=layer['processingRecord'],
            originalProcessingRecordSHA256=layer['processingRecordSha256'],
            packageRecord=record,packageRecordSHA256=sha(record),sourceScale=1,upscaled=False,
            artAcceptance='candidate_pending_user_review',clientIntegrationOwner='user_on_another_computer')
        p=ROOT/sidecar
        if p.exists():
            saved=read(sidecar)
            assert saved['file']==layer['file'] and saved['sha256']==layer['sha256']
        else:p.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        row.update(production='processed',artAcceptance='in_review',actualOutputPath=layer['file'],
            actualOutputCanvas=[1920,1080],previewPath=f'previews/continuation-20261204/board{a.board}/index.html',
            candidateReviewReady=True,candidatePackage=dict(record=record,sha256=sha(record),
                layer=layer['id'],file=layer['file'],sha256Output=layer['sha256']),
            gaps=['完整四层棋盘原生1:1候选已实际导出，等待画面及离线布局目验；不以规格批准代替画面批准'])
        variant,=row['variants'];variant.update(production='processed',artAcceptance='in_review',
            actualOutputPath=layer['file'],actualCanvas=[1920,1080],sha256=layer['sha256'],
            processingRecord=sidecar,formalFileExists=False,actualFileExists=True,userVisualReviewPending=True,
            qaEvidence=[package['qa']] if isinstance(package['qa'],str) else [package['qa']['file']])
        count+=1
    inv['updatedAt']=datetime.now(timezone.utc).isoformat()
    (ROOT/'records/art-inventory.json').write_text(json.dumps(inv,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'board':board,'actualLayerCandidatesRegistered':count,'newApprovals':0}))


if __name__=='__main__':main()
