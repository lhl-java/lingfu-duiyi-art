"""Stage and explicitly accept new native tutorial masters, portraits and card backs."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from continue_card_production import ROOT, read, rel, sha, stamp, write


def stage(asset, source, crop):
    source_path = ROOT / source
    generation_path = Path(str(source_path) + '.generation.json')
    generation = read(generation_path)
    with Image.open(source_path) as original:
        assert original.format == 'PNG' and original.mode == 'RGBA'
        assert min(original.size) >= 1024 and sha(source_path) == generation['sha256']
        image = original.copy()
    native_canvas = list(image.size)
    image.putalpha(image.getchannel('A').point(lambda alpha: 0 if alpha <= 8 else alpha))
    assert image.getchannel('A').getextrema() == (0, 255)
    box = image.getchannel('A').getbbox()
    assert min(box[0], box[1], image.width-box[2], image.height-box[3]) >= 4, box
    is_master = not asset.startswith('card-back-')
    row_id = 'master-' + asset if is_master else asset
    if is_master:
        assert image.size == (1254, 1254)
        master = Image.new('RGBA', (1344, 1344))
        master.paste(image, (45, 45))
        variants = [(row_id, master, 'alpha_le8_cleanup_and_native_padding', {'sourceOffset':[45,45]})]
        if crop:
            x, y = crop
            assert 0 <= x <= image.width-768 and 0 <= y <= image.height-896
            variants.append(('portrait-'+asset, image.crop((x,y,x+768,y+896)),
                             'native_pixel_bust_crop_and_alpha_le8_cleanup', {'cropRect':[x,y,768,896]}))
    else:
        assert asset.startswith('card-back-')
        motif = image.crop(box)
        ratio = motif.width/motif.height
        assert .69 <= ratio <= .80, (asset, box, ratio)
        motif.thumbnail((1050,1410), Image.Resampling.LANCZOS)
        back = Image.new('RGBA', (1200,1600))
        offset = [(back.width-motif.width)//2,(back.height-motif.height)//2]
        back.paste(motif, tuple(offset))
        variants = [(asset, back, 'alpha_le8_cleanup_crop_and_fit_without_upscaling',
                     {'cropBox':list(box),'sourceOffset':offset,'fittedSize':list(motif.size)})]
    rows = {row['id']: row for row in read(ROOT/'records/art-inventory.json')['items']}
    sheet = Image.new('RGB', (1024, 512*len(variants)), '#eee6d4')
    sheet.paste('#123c36', (512,0,1024,sheet.height))
    proof = ROOT/f'qa/resumed-art/{asset}-light-dark.jpg'
    proof.parent.mkdir(parents=True,exist_ok=True)
    candidates = []
    for index, (rid, output, operation, metadata) in enumerate(variants):
        row = rows[rid]
        assert row['artAcceptance'] != 'accepted', rid
        path = ROOT/row['formalOutputPath']
        path.parent.mkdir(parents=True,exist_ok=True)
        output.save(path)
        processing = {
            'file':rel(path),'sha256':sha(path),'source':source,'generationRecord':rel(generation_path),
            'derivedFrom':[{'path':source,'sha256':generation['sha256'],'generationRecord':rel(generation_path)}],
            'sourceNativeSize':native_canvas,'canvas':list(output.size),'operation':operation,
            'upscaled':False,'artAcceptance':'pending_light_dark_visual_review','unityValidation':'not_started',**metadata
        }
        side = Path(str(path)+'.processing.json')
        write(side,processing)
        candidates.append({'id':rid,'processingRecord':rel(side),**processing})
        thumb = output.copy()
        thumb.thumbnail((470,470),Image.Resampling.LANCZOS)
        for x in (0,512):
            sheet.paste(thumb,(x+(512-thumb.width)//2,index*512+10),thumb)
            ImageDraw.Draw(sheet).text((x+14,index*512+489),rid,fill='#f4e9d6' if x else '#214d42')
    sheet.save(proof,quality=96)
    write(Path(str(proof)+'.processing.json'),{
        'operation':'light_dark_downsample_contact_sheet','formalAsset':False,'sha256':sha(proof),
        'derivedFrom':[{'path':x['file'],'sha256':x['sha256']} for x in candidates]
    })
    write(ROOT/f'qa/resumed-art/{asset}.json',{'stagedAt':stamp(),'proof':rel(proof),'candidates':candidates})
    print(rel(proof),box)


def accept(asset, note):
    proof_path = ROOT/f'qa/resumed-art/{asset}.json'
    report = read(proof_path)
    inventory_path = ROOT/'records/art-inventory.json'
    inventory = read(inventory_path)
    rows = {row['id']:row for row in inventory['items']}
    review = {'at':stamp(),'method':'native output and light/dark contact sheet visually inspected','note':note}
    contract_path = ROOT/'animations/action-contract.json'
    contract = read(contract_path)
    for candidate in report['candidates']:
        row = rows[candidate['id']]
        assert sha(ROOT/candidate['file']) == candidate['sha256']
        side = ROOT/candidate['processingRecord']
        generation_path = ROOT/candidate['generationRecord']
        generation = read(generation_path)
        assert sha(ROOT/candidate['source']) == generation['sha256']
        processing = read(side)
        processing.update({'artAcceptance':'accepted','visualReview':review})
        write(side,processing)
        if 'sheetSlice' in candidate:
            generation['acceptance'] = 'reviewed_per_slice'
            generation.setdefault('sliceReviews',{})[row['id']] = review
        else:
            generation.update({'acceptance':'passed_native_visual_review','visualReview':review})
        write(generation_path,generation)
        row.update({
            'production':'processed','artAcceptance':'accepted','sourceDesignPath':candidate['source'],
            'actualNativeCanvas':candidate['sourceNativeSize'],'actualOutputCanvas':candidate['canvas'],
            'previewPath':report['proof'],'sha256':candidate['sha256'],
            'generationRecord':candidate['generationRecord'],'processingRecord':candidate['processingRecord'],
            'qaEvidence':[rel(proof_path),report['proof']],'gaps':['待Unity下一阶段接入验证']
        })
        row['specification']['actualNativeCanvas'] = candidate['sourceNativeSize']
        row['specification']['actualOutputCanvas'] = candidate['canvas']
        variant, = row['variants']
        variant.update({
            'production':'processed','artAcceptance':'accepted','actualOutputPath':candidate['file'],
            'actualCanvas':candidate['canvas'],'mode':'RGBA','formalFileExists':True,
            'sha256':candidate['sha256'],'generationRecord':candidate['generationRecord'],
            'processingRecord':candidate['processingRecord'],'qaEvidence':row['qaEvidence']
        })
        if row['category'] == 'character-master':
            master = {key:candidate[key] for key in ('file','sha256','generationRecord','canvas','sourceOffset')}
            master['sourceScale'] = 1
            for entity in contract['entities']:
                if entity['id'] == asset:
                    name = row['name'].removesuffix('教学敌手母图') if asset.startswith('enemy-') else entity['name']
                    entity.update({'name':name,'masterStatus':'accepted_master_identity','approvedMaster':master})
            for action in contract['actions']:
                if action['entityId'] == asset:
                    action['approvedMaster'] = master
                    action['entityName'] = name
                    action['blockers'] = [reason for reason in action['blockers']
                                          if reason != 'approved_character_master_missing']
            contract['updatedAt'] = stamp()
            write(contract_path,contract)
    report.update({'artAcceptance':'accepted','visualReview':review})
    inventory['updatedAt'] = stamp()
    write(proof_path,report)
    write(inventory_path,inventory)
    print(asset, [item['id'] for item in report['candidates']])


def stage_empty_sheet(source, first):
    source_path = ROOT/source
    generation_path = Path(str(source_path)+'.generation.json')
    generation = read(generation_path)
    assert sha(source_path)==generation['sha256']
    with Image.open(source_path) as original:
        assert original.mode=='RGBA' and original.format=='PNG' and min(original.size)>=1024
        assert original.width%2==original.height%2==0
        sheet = original.copy()
    width,height = sheet.width//2,sheet.height//2
    inventory = read(ROOT/'records/art-inventory.json')
    rows = {row['id']:row for row in inventory['items']}
    proof = Image.new('RGB',(1024,512),'#eee6d4')
    proof.paste('#123c36',(0,256,1024,512))
    for index in range(4):
        asset = f'empty-{first+index:02d}'
        row = rows[asset]
        assert row['artAcceptance']!='accepted'
        x,y = index%2*width,index//2*height
        cell = sheet.crop((x,y,x+width,y+height))
        cell.putalpha(cell.getchannel('A').point(lambda alpha: 0 if alpha <= 8 else alpha))
        box = cell.getchannel('A').getbbox()
        assert box and min(box[0],box[1],width-box[2],height-box[3])>=8, (asset,box)
        motif = cell.crop(box)
        motif.thumbnail((448,336),Image.Resampling.LANCZOS)
        canvas = Image.new('RGBA',(512,384))
        offset = [(512-motif.width)//2,(384-motif.height)//2]
        canvas.paste(motif,tuple(offset))
        path = ROOT/row['formalOutputPath']
        path.parent.mkdir(parents=True,exist_ok=True)
        canvas.save(path)
        processing = {
            'file':rel(path),'sha256':sha(path),'source':source,'generationRecord':rel(generation_path),
            'derivedFrom':[{'path':source,'sha256':generation['sha256'],'generationRecord':rel(generation_path)}],
            'sourceNativeSize':list(sheet.size),'canvas':[512,384],
            'sheetSlice':[x,y,width,height],'visibleCellBox':list(box),'sourceOffset':offset,
            'fittedSize':list(motif.size),'upscaled':False,'operation':'native_sheet_slice_fit_and_padding',
            'artAcceptance':'pending_light_dark_visual_review','unityValidation':'not_started'
        }
        side = Path(str(path)+'.processing.json')
        write(side,processing)
        contact_path = ROOT/f'qa/resumed-art/{asset}-light-dark.jpg'
        thumb = canvas.copy()
        thumb.thumbnail((242,216),Image.Resampling.LANCZOS)
        for top in (0,256):
            proof.paste(thumb,(index*256+(256-thumb.width)//2,top+13),thumb)
            ImageDraw.Draw(proof).text((index*256+10,top+230),asset,fill='#eee6d4' if top else '#123c36')
        proof.crop((index*256,0,(index+1)*256,512)).save(contact_path,quality=96)
        write(Path(str(contact_path)+'.processing.json'),{'operation':'light_dark_downsample_contact_sheet',
            'sha256':sha(contact_path),'derivedFrom':[{'path':rel(path),'sha256':sha(path)}]})
        write(ROOT/f'qa/resumed-art/{asset}.json',{'stagedAt':stamp(),'proof':rel(contact_path),
            'candidates':[{'id':asset,'processingRecord':rel(side),**processing}]})
    combined = ROOT/f'qa/resumed-art/empty-sheet-{first:02d}-light-dark.jpg'
    proof.save(combined,quality=96)
    write(Path(str(combined)+'.processing.json'),{'operation':'light_dark_downsample_contact_sheet',
        'sha256':sha(combined),'derivedFrom':[{'path':source,'sha256':sha(source_path)}]})
    print(rel(combined))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    subcommands = parser.add_subparsers(dest='command',required=True)
    stage_parser = subcommands.add_parser('stage')
    stage_parser.add_argument('asset')
    stage_parser.add_argument('source')
    stage_parser.add_argument('--crop',type=int,nargs=2)
    empty_parser = subcommands.add_parser('stage-empty-sheet')
    empty_parser.add_argument('source')
    empty_parser.add_argument('first',type=int,choices=[1,5])
    accept_parser = subcommands.add_parser('accept')
    accept_parser.add_argument('asset')
    accept_parser.add_argument('note')
    args = parser.parse_args()
    if args.command == 'stage':
        stage(args.asset,args.source,args.crop)
    elif args.command == 'stage-empty-sheet':
        stage_empty_sheet(args.source,args.first)
    else:
        accept(args.asset,args.note)
