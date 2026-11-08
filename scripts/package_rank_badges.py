"""Package six generated rank emblems and their awarded variants."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from continue_card_production import ROOT, read, rel, sha, stamp, write

PROOF = ROOT / 'qa/resumed-art/rank-badges.json'
INVENTORY = ROOT / 'records/art-inventory.json'
SHEET = 'art/ui/rank/rank-sheet-v1.png'
FLOURISH = 'art/ui/rank/rank-award-flourish-v1.png'


def source(path):
    png = ROOT / path
    record = path + '.generation.json'
    digest = sha(png)
    assert read(ROOT / record)['sha256'] == digest
    with Image.open(png) as image:
        assert image.mode == 'RGBA' and image.format == 'PNG'
        rgba = image.copy()
    rgba.putalpha(rgba.getchannel('A').point(lambda value: 0 if value <= 8 else value))
    return rgba, {'path': path, 'sha256': digest, 'generationRecord': record}


def isolated(cell):
    box = cell.getchannel('A').getbbox()
    assert box and min(box[0], box[1], cell.width-box[2], cell.height-box[3]) >= 6, box
    assert cell.getchannel('A').getextrema()[1] >= 250
    return cell.crop(box), list(box)


def stage():
    ranks = [row for row in read(INVENTORY)['items'] if row['category'] == 'badge']
    sheet, badge_source = source(SHEET)
    ornament, ornament_source = source(FLOURISH)
    garnish, garnish_box = isolated(ornament)
    garnish.thumbnail((335, 72), Image.Resampling.LANCZOS)
    assert sheet.size == (1024, 1536)
    x_splits, y_splits = (0, 490, 1024), (0, 500, 1000, 1536)
    candidates = []
    contacts = []
    for index, row in enumerate(ranks):
        column, band = index % 2, index // 2
        left, top, right, bottom = x_splits[column], y_splits[band], x_splits[column+1], y_splits[band+1]
        badge, badge_box = isolated(sheet.crop((left, top, right, bottom)))
        assert min(badge.size) >= 140, (row['id'], badge_box)
        badge.thumbnail((408, 373), Image.Resampling.LANCZOS)
        offset = ((512-badge.width)//2, 224-badge.height//2)
        normal = Image.new('RGBA', (512, 512))
        normal.alpha_composite(badge, offset)
        achieved = normal.copy()
        garnish_offset = ((512-garnish.width)//2, offset[1]+badge.height+12)
        achieved.alpha_composite(garnish, garnish_offset)
        assets = [(row['variants'][0],normal,[badge_source]), (row['variants'][1],achieved,[badge_source,ornament_source])]
        contact = Image.new('RGB', (720, 732), '#eee6d4')
        contact.paste('#123c36', (0, 366, 720, 732))
        row_candidates = []
        for column, (variant, canvas, references) in enumerate(assets):
            assert variant['artAcceptance'] != 'accepted', variant['id']
            path = ROOT / variant['outputPath']
            path.parent.mkdir(parents=True, exist_ok=True)
            canvas.save(path)
            processing = {
                'file':rel(path),'sha256':sha(path),'canvas':list(canvas.size),'derivedFrom':references,
                'operation':'slice_native_art_and_pad' if column==0 else 'composite_independently_generated_award_flourish',
                'upscaled':False,'sheetSlice':[left,top,right-left,bottom-top],'visibleCellBox':badge_box,
                'sourceNativeSize':list(sheet.size),'badgePlacement':[*offset,*badge.size],
                'artAcceptance':'pending_light_dark_visual_review','unityValidation':'not_started'
            }
            if column:
                processing['flourishSourceBox'] = garnish_box
                processing['flourishPlacement'] = [*garnish_offset,*garnish.size]
            side = Path(str(path)+'.processing.json')
            write(side,processing)
            row_candidates.append({'id':variant['id'],'processingRecord':rel(side),**processing})
            preview = canvas.resize((330,330),Image.Resampling.LANCZOS)
            for y in (0,366):
                contact.paste(preview,(column*360+15,y+7),preview)
                ImageDraw.Draw(contact).text((column*360+12,y+341),variant['id'],fill='#eee6d4' if y else '#123c36')
        proof = ROOT / f"qa/resumed-art/{row['id']}-light-dark.jpg"
        contact.save(proof,quality=96)
        write(Path(str(proof)+'.processing.json'),{'sha256':sha(proof),'operation':'light_dark_contact','derivedFrom':[
            {'path':entry['file'],'sha256':entry['sha256']} for entry in row_candidates]})
        candidates += row_candidates
        contacts.append(rel(proof))
    write(PROOF,{'stagedAt':stamp(),'candidates':candidates,'contacts':contacts,'artAcceptance':'pending_review'})
    print({'stagedVariants':len(candidates),'contacts':contacts})


def accept(note):
    evidence = read(PROOF)
    inventory = read(INVENTORY)
    candidates = {item['id']:item for item in evidence['candidates']}
    review = {'at':stamp(),'note':note}
    for row, contact in zip((x for x in inventory['items'] if x['category']=='badge'),evidence['contacts'],strict=True):
        variants = row['variants']
        row['formalOutputPath'] = variants[0]['outputPath']
        qa = [rel(PROOF),contact]
        for variant in variants:
            item = candidates[variant['id']]
            assert sha(ROOT/item['file'])==item['sha256']
            processing_path = ROOT/item['processingRecord']
            processing = read(processing_path)
            processing.update({'artAcceptance':'accepted','visualReview':review})
            write(processing_path,processing)
            variant.update({'production':'processed','artAcceptance':'accepted','actualOutputPath':item['file'],
                'actualCanvas':item['canvas'],'mode':'RGBA','formalFileExists':True,'sha256':item['sha256'],
                'generationRecord':item['derivedFrom'][0]['generationRecord'],'processingRecord':item['processingRecord'],
                'qaEvidence':qa})
        row.update({'production':'processed','artAcceptance':'accepted','sourceDesignPath':SHEET,
            'previewPath':contact,'actualNativeCanvas':candidates[variants[0]['id']]['sourceNativeSize'],
            'actualOutputCanvas':[512,512],'sha256':variants[0]['sha256'],'qaEvidence':qa,'gaps':['待Unity接入验证']})
        row['specification'].update({'actualNativeCanvas':row['actualNativeCanvas'],'actualOutputCanvas':[512,512]})
    inventory['updatedAt'] = stamp()
    write(INVENTORY,inventory)
    for path in (SHEET,FLOURISH):
        record_path = ROOT / (path + '.generation.json')
        generation = read(record_path)
        generation.update({'acceptance':'reviewed_per_slice','visualReview':review})
        write(record_path,generation)
    evidence.update({'artAcceptance':'accepted','visualReview':review})
    write(PROOF,evidence)
    print({'acceptedVariants':len(candidates)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode',choices=['stage','accept'])
    parser.add_argument('--note')
    args = parser.parse_args()
    if args.mode == 'stage':
        stage()
    elif args.note:
        accept(args.note)
    else:
        parser.error('Record the visual review before acceptance')

