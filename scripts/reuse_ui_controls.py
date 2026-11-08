"""Copy explicitly used approved skins; derive tone states without new AI claims."""
import hashlib
import json
import shutil
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFont, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
if (ROOT/'records/ui-reuse.json').exists():
    raise SystemExit('Initial skin copy already completed; do not overwrite reconstructed controls or current state records. Use the current project compositor and existing processing records.')
SOURCE = ROOT.parent / 'designs/team-ui-v2/unity-slices'
OUT = ROOT / 'delivery/ui/controls'
OUT.mkdir(parents=True, exist_ok=True)
SOURCE_MANIFEST = json.loads((SOURCE/'manifest.json').read_text(encoding='utf-8-sig'))
SOURCE_DATA = {s['name']: s for s in SOURCE_MANIFEST['sprites']}
CONTRACT = json.loads((ROOT/'records/art-inventory.json').read_text(encoding='utf-8-sig'))
ITEMS = {i['id']: i for i in CONTRACT['items']}
MAPPING = {
    'ctrl-001': 'main_frame', 'ctrl-002': 'main_frame',
    'ctrl-003': 'application_card', 'ctrl-004': 'title_plate',
    'ctrl-005': 'button_primary', 'ctrl-006': 'button_secondary',
    'ctrl-009': 'section_plate', 'ctrl-011': 'member_row',
    'ctrl-023': 'portrait_frame', 'ctrl-024': 'badge_leader', 'ctrl-026': 'close',
}

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def record(path, source, detail, operation):
    im = Image.open(path)
    data = {
        'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path),
        'operation': operation, 'recordedAt': datetime.now().astimezone().isoformat(),
        'width': im.width, 'height': im.height, 'mode': im.mode,
        'derivedFrom': [{'path':str(source), 'sha256': sha(source),
                        'sourceManifest':'references/art/team-slices-source-manifest.json'}],
        'originalModel': None, 'originalQuality': None,
        'originalModelEvidence': '历史切片，只保留现存来源证据；不按当前配置回填。',
        'sourcePixelSize': list(Image.open(source).size), 'upscaled':False,
        'borderLeftBottomRightTop': detail['borderLeftBottomRightTop'],
        'containsDynamicText':False, 'unityValidatedInThisProject':False,
        'acceptance':'needs_visual_review',
    }
    if 'A' in im.getbands():
        data['alphaExtrema'] = list(im.getchannel('A').getextrema())
    Path(str(path)+'.processing.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    return data

shutil.copyfile(SOURCE/'manifest.json', ROOT/'references/art/team-slices-source-manifest.json')
outputs=[]
for asset_id, source_name in MAPPING.items():
    item=ITEMS[asset_id]
    detail=SOURCE_DATA[source_name]
    source=SOURCE/detail['file']
    if sha(source) != detail['sha256']:
        raise ValueError('Reference file differs from supplied manifest: '+str(source))
    original=Image.open(source).convert('RGBA')
    for variant in item['variants']:
        state=variant['state']
        if state == 'locked':
            continue  # needs independent lock symbol, no placeholder.
        target=ROOT/variant['outputPath']
        target.parent.mkdir(parents=True,exist_ok=True)
        op='copy_original_approved_pixels'
        if state in ('default','normal','off'):
            shutil.copyfile(source,target)
        else:
            rgb=original.convert('RGB')
            if state in ('pressed','offline','disabled'):
                rgb=ImageEnhance.Brightness(rgb).enhance(.80 if state=='pressed' else .76)
                if state != 'pressed':
                    rgb=ImageEnhance.Color(rgb).enhance(.15)
            elif state in ('selected','hover'):
                rgb=ImageEnhance.Brightness(rgb).enhance(1.14 if state=='selected' else 1.07)
                rgb=ImageEnhance.Color(rgb).enhance(1.06)
            else:
                continue
            result=rgb.convert('RGBA')
            result.putalpha(original.getchannel('A'))
            result.save(target)
            op='tone_state_derivative_'+state+'_same_canvas_alpha_and_border'
        r=record(target,source,detail,op)
        outputs.append({'assetId':asset_id,'variantId':variant['id'],**r})

report={'project':'灵符对弈','referenceReadOnly':True,'newImageGeneration':False,
        'count':len(outputs),'outputs':outputs,
        'note':'直接复用/明度饱和度派生，不是本次模型生成。图形锁定状态未代替。九宫格继承源实际边距，待本项目显示尺寸复核。'}
(ROOT/'records/ui-reuse.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
sheet=Image.new('RGB',(1200,((len(outputs)+3)//4)*150),'#e9e4d5')
draw=ImageDraw.Draw(sheet)
for n,row in enumerate(outputs):
    im=Image.open(ROOT/row['file']).convert('RGBA')
    im.thumbnail((275,105))
    x=(n%4)*300+(300-im.width)//2
    y=(n//4)*150+30
    sheet.paste(im,(x,y),im)
    draw.text(((n%4)*300+8,(n//4)*150+5),row['variantId'],font=font,fill='#294d43')
target=ROOT/'qa/ui-controls-reuse-contact.jpg'
sheet.save(target,quality=94)
Path(str(target)+'.processing.json').write_text(json.dumps({'operation':'contact_sheet_thumbnail_composition',
    'derivedFrom':[{'path':r['file'],'sha256':r['sha256']} for r in outputs],
    'formalAsset':False,'sha256':sha(target)},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'copied_or_derived_outputs':len(outputs),'review':str(target)},ensure_ascii=False))
