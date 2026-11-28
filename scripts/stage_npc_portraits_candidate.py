"""Export NPC portrait candidates with a fixed full-canvas transform; no approval."""
from PIL import Image, ImageDraw
from review_batch_utils import ROOT, read, write, sha, stamp
from stage_character_master import alpha_measure

inventory = read('records/art-inventory.json')
items = []
for row in [r for r in inventory['items'] if r['id'].startswith('npc-')]:
    for variant in row['variants']:
        state = variant['state']
        source = f"art/characters/{row['id']}-{state}-v1.png"
        if not (ROOT/source).exists():
            continue
        generation = read(source+'.generation.json')
        assert sha(source)==generation['sha256']
        output = variant['outputPath']
        preview = f"qa/continuation-20261127/{row['id']}-{state}-light-dark.png"
        qa_path = f"qa/continuation-20261127/{row['id']}-{state}-candidate.json"
        warnings = ['Source has neither an sRGB chunk nor an ICC profile; sRGB encoding is unverified.',
            'Expression redraw identity, facial scale, object shape and state-to-state registration await user review. One fixed full-canvas transform is used, without per-state bbox fitting.',
            'Static portrait states do not complete character animation; Unity integration is not performed.']
        if not (ROOT/output).exists():
            with Image.open(ROOT/source) as opened:
                opened.load()
                assert opened.mode=='RGBA' and opened.size==(1254,1254)
                measured=alpha_measure(opened,8)
                assert measured['marginsLTRBPixels'] and min(measured['marginsLTRBPixels'])>=4
                small=opened.convert('RGBa').resize((768,768),Image.Resampling.LANCZOS).convert('RGBA')
                formal=Image.new('RGBA',(768,896))
                formal.paste(small,(0,64))
            (ROOT/output).parent.mkdir(parents=True,exist_ok=True)
            formal.save(ROOT/output)
            contact=Image.new('RGB',(768,500),'#eee6d4')
            contact.paste('#123c36',(384,0,768,500))
            thumb=formal.convert('RGBa').resize((384,448),Image.Resampling.LANCZOS).convert('RGBA')
            for x in (0,384):
                contact.paste(thumb,(x,0),thumb)
                ImageDraw.Draw(contact).text((x+8,468),row['id']+' '+state+' / pending user review',fill='#21604e' if x==0 else '#eee6d4')
            (ROOT/preview).parent.mkdir(parents=True,exist_ok=True)
            contact.save(ROOT/preview)
            processing=dict(file=output,sha256=sha(output),canvas=[768,896],source=source,
                generationRecord=source+'.generation.json',derivedFrom=[dict(path=source,sha256=sha(source),
                    generationRecord=source+'.generation.json',generationRecordSha256=sha(source+'.generation.json'))],
                sourceNativeSize=[1254,1254],sourceScale=768/1254,sourceOffset=[0,64],upscaled=False,
                operation='same_full_canvas_premultiplied_downsample_and_transparent_padding_for_all_npc_states',
                pivotNormalized=[.5,.5],alpha=alpha_measure(formal),artAcceptance='candidate_pending_user_review',
                userReviewConfirmed=False,warnings=warnings,unityValidation='not_started')
            write(output+'.processing.json',processing)
            write(preview+'.processing.json',dict(file=preview,sha256=sha(preview),operation='light_dark_preview_only',
                formalAsset=False,derivedFrom=[dict(path=output,sha256=sha(output))]))
        item=dict(id=variant['id'],name=row['name']+' '+state,category='npc-portrait',file=output,
            sha256=sha(output),qaRecord=qa_path,previews=[preview],status='candidate_pending_user_review',
            generationRecord=source+'.generation.json',warnings=warnings)
        items.append(item)
        write(qa_path,dict(recordedAt=stamp(),id=variant['id'],category='npc-portrait',
            candidate=item,sourceGenerationRecords=[source+'.generation.json'],outputCanvas=[768,896],
            processingRecord=output+'.processing.json',sourceScale=768/1254,sourceOffset=[0,64],
            sharedTransform=True,userVisualReviewStatus='pending',artAcceptance='candidate_pending_user_review',
            checkScope='Source hashes, RGBA, native size, transparent margins and fixed transform only; no visual approval.',
            allGameArtComplete=False))
write('records/continuation-20261127/review-npc-items.json',dict(props=items,recordedAt=stamp(),
    userReviewStatus='pending',allGameArtComplete=False))
print(dict(npcStatesExported=len(items),newAcceptances=0,userVisualReviewStatus='pending'))
