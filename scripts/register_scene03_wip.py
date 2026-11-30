"""Record recoverable seam-repair WIP without presenting it as ready or accepted."""
from copy import deepcopy
from review_batch_utils import ROOT,read,write,sha,stamp

def main():
    name='records/continuation-20261127/scene03-native-tiles/export-v2.json'
    candidate=read(name)
    assert candidate['assetId']=='scene-03' and candidate['readyForUserReview'] is False
    assert candidate['status']=='needs_seam_repair_not_ready_for_user_review'
    assert sha(candidate['file'])==candidate['sha256']
    assert sha(candidate['processingRecord'])==candidate['processingRecordSha256']
    inventory=read('records/art-inventory.json')
    row=next(r for r in inventory['items'] if r['id']=='scene-03')
    variant,=row['variants']
    assert row['artAcceptance']!='accepted' and variant['artAcceptance']!='accepted'
    assert not (ROOT/row['formalOutputPath']).exists()
    audit='records/continuation-20261127/scene03-native-tiles/wip-inventory-link-v2.json'
    assert not (ROOT/audit).exists()
    before=deepcopy(row)
    row.update(production='in_progress',candidateProduction=candidate['status'],candidateReviewReady=False,
        candidatePackage=dict(record=name,sha256=sha(name),file=candidate['file'],sha256Output=candidate['sha256'],
            sourceLayout=candidate['layout'],qaRecord=candidate['qaRecord'],referenceList=candidate['referenceList'],
            readyForUserReview=False,single1920NativeImage=False),
        actualOutputCanvas=[1920,1080],gaps=['原生左右原画、一次真实AI修正及1:1全景在制包已保存；中央云纹接缝仍需修正，未交审就绪',
            '1920输出由两块原生像素组成，不称为单张1920原生AI绘画；交付方式及视觉尚未确认',
            '待Unity下一阶段接入验证'])
    variant.update(production='in_progress',artAcceptance='not_reviewed',actualOutputPath=candidate['file'],
        actualCanvas=[1920,1080],mode='RGB',sha256=candidate['sha256'],processingRecord=candidate['processingRecord'],
        candidateReviewReady=False,userVisualReviewPending=False,formalFileExists=False,
        qaEvidence=[candidate['qaRecord']],unityValidation='not_started')
    inventory['updatedAt']=stamp()
    write(audit,dict(recordedAt=stamp(),previousRow=before,currentRow=row,candidateRecord=name,
        candidateRecordSha256=sha(name),newAcceptances=0,uiDependenciesStillUnaccepted=True,
        scope='Only preserve current scene03 seam-repair work in inventory; not ready for a human review request.'))
    write('records/art-inventory.json',inventory)
    print(dict(assetId='scene-03',status=candidate['status'],readyForUserReview=False,newAcceptances=0))

if __name__=='__main__':main()
