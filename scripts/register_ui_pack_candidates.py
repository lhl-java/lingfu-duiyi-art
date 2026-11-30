"""Link exact composed UI candidates without claiming any human acceptance."""
from review_batch_utils import ROOT,read,write,sha,stamp

inventory=read('records/art-inventory.json');rows={r['id']:r for r in inventory['items']}
patches=read('records/continuation-20261127/ui-pack-adoption-unapplied-inventory-patch.json')['patches']
assert len(patches)==14
for patch in patches:
    row=rows[patch['rowId']];variant=next(v for v in row['variants'] if v['id']==patch['variantId'])
    if variant['artAcceptance']=='accepted':
        assert variant['actualOutputPath']==patch['candidateFile'] and variant['sha256']==patch['candidateSha256']
        continue
    assert sha(patch['previousFile'])==patch['previousSha256']
    assert sha(patch['candidateFile'])==patch['candidateSha256']
    assert variant['sha256'] in (patch['previousSha256'],patch['candidateSha256'])
    for variant_id,digest in patch['dependencyHashes'].items():
        dependency=next(v for r in inventory['items'] for v in r['variants'] if v['id']==variant_id)
        assert dependency['artAcceptance']=='accepted' and dependency['sha256']==digest
    process=read(patch['processingRecord']);assert process['sha256']==patch['candidateSha256']
    variant.setdefault('previousStaticComposition',dict(file=patch['previousFile'],sha256=patch['previousSha256'],layoutRecord=variant.get('layoutRecord')))
    variant.update(actualOutputPath=patch['candidateFile'],sha256=patch['candidateSha256'],actualCanvas=process['canvas'],mode=process['mode'],
        production='processed',artAcceptance='in_review',layoutRecord=patch['layout'],processingRecord=patch['processingRecord'],
        nativeArtDependencies=patch['nativeArtDependencies'],nativeArtVariantDependencies=patch['nativeArtVariantDependencies'],
        uncompletedNativeArtDependencies=[],unadoptedNativeArtDependencies=[],nativeReplacementVisualReviewPending=True,
        userVisualReviewPending=True,qaEvidence=[patch['qaRecord']],candidateBatchDate='20261127',
        scopeNote='Accepted pack pixels adopted into an unchanged-business full-screen composition; whole-screen user approval still pending.')
    row.update(production='processed',artAcceptance='in_review',userVisualReviewPending=True)
for rid in sorted({patch['rowId'] for patch in patches}):
    row=rows[rid]
    pending=[v for v in row['variants'] if v['artAcceptance']!='accepted']
    row['uncompletedNativeArtDependencies']=sorted({dep for v in pending for dep in v.get('uncompletedNativeArtDependencies',[])})
    row['unadoptedNativeArtDependencies']=sorted({dep for v in pending for dep in v.get('unadoptedNativeArtDependencies',[])})
    row['gaps']=[f'已采用已通过的牌包实图；{len(pending)}个整屏状态候选待用户视觉验收',
        '待Unity实际布局、输入、文字和业务接入验证']
inventory['updatedAt']=stamp();write('records/art-inventory.json',inventory)
print({'UIStateCandidatesLinked':len(patches),'newAcceptances':0})
