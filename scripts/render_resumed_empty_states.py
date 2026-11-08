"""Adopt accepted empty-state sprites into their exact existing UI states."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from compose_account_ui import notice
from compose_collection_ui import collection, deck_list
from compose_play_entry_ui import modes, shop
from compose_support_ui import achievements, friends, help_ui, mail_list, quest_list, ranking
from ui_batch_tools import EMPTY_ART_BY_STATE, ITEMS, ROOT, export_batch, font, read, rel, sha, stamp, write


BATCHES = {
    'account': [('ui-003',notice)],
    'collection': [('ui-010',collection),('ui-014',deck_list)],
    'play-entry': [('ui-017',modes),('ui-029',shop)],
    'support': [('ui-035',quest_list),('ui-037',achievements),('ui-038',ranking),
                ('ui-040',friends),('ui-044',mail_list),('ui-047',help_ui)]
}
RECEIPT = ROOT/'qa/resumed-art/ui-empty-state-adoption.json'


def unchanged_navigation(renderer, previous):
    def render(state):
        screen = renderer(state)
        screen.actions = previous[screen.sid+'::'+state]['actions']
        return screen
    return render


def prepare():
    targets = {}
    previous = {}
    for (sid,state), asset in EMPTY_ART_BY_STATE.items():
        if ITEMS[asset]['artAcceptance'] != 'accepted':
            continue
        variant = next(v for v in ITEMS[sid]['variants'] if v['state']==state)
        target_id = variant['id']
        png = ROOT/variant['outputPath']
        layout = png.with_suffix('.layout.json')
        previous[target_id] = read(layout)
        targets[target_id] = (asset,png,layout)
    for batch, functions in BATCHES.items():
        selected = [(sid,unchanged_navigation(renderer,previous)) for sid,renderer in functions
                    if any(key.startswith(sid+'::') for key in targets)]
        if selected:
            export_batch(batch,selected,only=set(targets))
    adopted = {}
    for target_id,(asset,png,layout) in targets.items():
        process_path = Path(str(png)+'.processing.json')
        processing = read(process_path)
        dep = ITEMS[asset]['formalOutputPath']
        assert any(item['path']==dep and item['sha256']==sha(ROOT/dep) for item in processing['derivedFrom'])
        current_layout = read(layout)
        assert current_layout['actions']==previous[target_id]['actions']
        assert current_layout['textLayers']==previous[target_id]['textLayers']
        if 'dataBindingScope' in previous[target_id]:
            current_layout['dataBindingScope'] = previous[target_id]['dataBindingScope']
            write(layout,current_layout)
        processing['layoutSha256'] = sha(layout)
        write(process_path,processing)
        write(Path(str(ROOT/processing['sourceComposition'])+'.processing.json'),processing)
        adopted[target_id] = {'file':rel(png),'screenSha256':sha(png),'dependencyHashes':{asset:sha(ROOT/dep)}}
    contacts = []
    records = list(adopted.items())
    for first in range(0,len(records),4):
        subset = records[first:first+4]
        sheet = Image.new('RGB',(1280,395*((len(subset)+1)//2)),'#eee6d4')
        for index,(name,item) in enumerate(subset):
            x,y = (index%2)*640,(index//2)*395
            with Image.open(ROOT/item['file']) as picture:
                sheet.paste(picture.resize((630,354),Image.Resampling.LANCZOS),(x+5,y+33))
            ImageDraw.Draw(sheet).text((x+8,y+3),name,font=font(22),fill='#214d42')
        contact = ROOT/f'qa/resumed-art/ui-empty-states-{first//4+1:02d}.jpg'
        sheet.save(contact,quality=97)
        write(Path(str(contact)+'.processing.json'),{'operation':'downsample_UI_review_contact','sha256':sha(contact),
            'derivedFrom':[{'path':item['file'],'sha256':item['screenSha256']} for _,item in subset]})
        contacts.append(rel(contact))
    write(RECEIPT,{'stagedAt':stamp(),'states':adopted,'contactSheets':contacts,'artAcceptance':'pending_review'})
    print({'states':len(adopted),'contacts':contacts})


def accept(note):
    evidence = read(RECEIPT)
    path = ROOT/'records/ui-native-replacements-accepted.json'
    existing = read(path)
    for state,item in evidence['states'].items():
        assert sha(ROOT/item['file'])==item['screenSha256']
        existing['reviews'][state] = {
            'screenSha256':item['screenSha256'],'dependencyHashes':item['dependencyHashes'],
            'reviewedAt':stamp(),'reviewNote':note,'reviewEvidence':rel(RECEIPT)
        }
    evidence.update({'artAcceptance':'passed_actual_composed_state_review','reviewedAt':stamp(),'note':note})
    write(path,existing)
    write(RECEIPT,evidence)
    print({'reviewedUIStates':len(evidence['states'])})


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode',choices=['prepare','accept'])
    parser.add_argument('--note')
    args = parser.parse_args()
    if args.mode=='prepare':
        prepare()
    elif args.note:
        accept(args.note)
    else:
        parser.error('--note is required after visually inspecting every changed state')
