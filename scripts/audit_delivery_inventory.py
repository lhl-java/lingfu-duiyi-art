"""Read actual formal files; report inconsistencies without granting acceptance."""
from collections import Counter
from pathlib import Path
from PIL import Image
from continue_card_production import ROOT,read,write,rel,sha,stamp

d=read(ROOT/'records/art-inventory.json')
errors=[];warnings=[];checked=[];unaccepted=[];categories={}
for row in d['items']:
    cat=categories.setdefault(row['category'],{'rows':0,'requiredVariants':0,'acceptedRows':0,'acceptedVariants':0,'observedVariantFiles':0})
    cat['rows']+=1;cat['requiredVariants']+=len(row['variants']);cat['acceptedRows']+=row.get('artAcceptance')=='accepted'
    for v in row['variants']:
        expected=ROOT/v['outputPath'];actual=ROOT/v.get('actualOutputPath',v['outputPath'])
        exists=actual.is_file();accepted=v.get('artAcceptance')=='accepted'
        cat['observedVariantFiles']+=exists;cat['acceptedVariants']+=accepted
        if not accepted:
            unaccepted.append({'rowId':row['id'],'variantId':v['id'],'name':row['name'],'category':row['category'],'state':v['state'],
                'production':v.get('production'),'artAcceptance':v.get('artAcceptance'),'expectedFile':v['outputPath'],
                'actualFile':rel(actual) if exists else None,'gaps':row.get('gaps',[])})
            continue
        if not exists:
            errors.append({'id':v['id'],'error':'accepted_file_missing','file':rel(actual)});continue
        digest=sha(actual)
        if digest!=v.get('sha256'):errors.append({'id':v['id'],'error':'variant_sha_mismatch','recorded':v.get('sha256'),'actual':digest})
        if actual!=expected:warnings.append({'id':v['id'],'issue':'formal_path_alias','expected':v['outputPath'],'actual':rel(actual)})
        size=None;mode=None;alpha=None
        if actual.suffix.lower()=='.png':
            with Image.open(actual) as im:
                im.load();size=list(im.size);mode=im.mode;alpha=list(im.getchannel('A').getextrema()) if 'A' in im.getbands() else None
            if v.get('actualCanvas')!=size:errors.append({'id':v['id'],'error':'canvas_metadata_mismatch','recorded':v.get('actualCanvas'),'actual':size})
        for field in ['processingRecord','generationRecord','layoutRecord']:
            rp=v.get(field)
            if not rp:continue
            p=ROOT/rp
            if not p.is_file():errors.append({'id':v['id'],'error':'missing_'+field,'file':rp});continue
            record=read(p)
            if field=='processingRecord' and record.get('sha256') not in [None,digest]:
                errors.append({'id':v['id'],'error':'processing_sha_mismatch','file':rp,'recorded':record['sha256'],'actual':digest})
        for rp in v.get('qaEvidence',[]):
            if not (ROOT/rp).is_file():errors.append({'id':v['id'],'error':'missing_qa_evidence','file':rp})
        checked.append({'id':v['id'],'file':rel(actual),'sha256':digest,'canvas':size,'mode':mode,'alphaExtrema':alpha})
    if row.get('artAcceptance')=='accepted' and any(v.get('artAcceptance')!='accepted' for v in row['variants']):
        errors.append({'id':row['id'],'error':'row_accepted_with_unaccepted_variants'})
    rp=ROOT/row['formalOutputPath']
    if row.get('artAcceptance')=='accepted' and row.get('sha256') and rp.is_file() and sha(rp)!=row['sha256']:
        warnings.append({'id':row['id'],'issue':'stale_row_sha','recorded':row['sha256'],'actual':sha(rp),'file':rel(rp)})
report={'checkedAt':stamp(),'resourceRows':len(d['items']),'requiredVariants':sum(len(x['variants']) for x in d['items']),
    'byCategory':categories,'acceptedVariantsChecked':len(checked),'errors':errors,'warnings':warnings,
    'checkedAcceptedFiles':checked,'unacceptedVariants':unaccepted,'allGameArtComplete':False,'unityValidated':False,
    'note':'Use-case counts include aliases/derived outputs and do not equal native model images. File/metadata audit is not new visual approval.'}
write(ROOT/'qa/delivery-file-audit.json',report)
print({'rows':report['resourceRows'],'variants':report['requiredVariants'],'acceptedVariantsChecked':len(checked),'errors':errors,'warnings':warnings})
