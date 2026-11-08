"""Resume the fixed 120-card contract using host image_gen only.

This script prepares/records/reviews files. It never contacts a generation service.
"""
from pathlib import Path
from datetime import datetime,timezone
import argparse,ast,hashlib,json,shutil
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def rel(p):return p.relative_to(ROOT).as_posix()
def stamp():return datetime.now(timezone.utc).isoformat()
POLICIES=[ROOT.parent/'AGENTS.md',ROOT.parent/'docs/IMAGE_MODEL_POLICY.md',ROOT/'config/image-generation.json']

def jobs():
    # Parse old briefs as data without executing the old production scripts.
    tree=ast.parse((ROOT/'scripts/f01_card_production.py').read_text(encoding='utf-8-sig'))
    designs=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
                 and any(isinstance(t,ast.Name) and t.id=='DESIGNS' for t in n.targets))
    inventory=read(ROOT/'records/art-inventory.json')['items']
    cards={x['card']['cardId']:x for x in inventory if x['category']=='card-art'}
    out=[{'cardId':'collectible-f01-'+key,'brief':brief} for key,brief in designs]
    out+=read(ROOT/'records/cards-motion-worker-assignment.json')
    out+=read(ROOT/'records/card-batch-f03-neutral.json')['items']
    distinct={}
    for row in out:
        cid=row['cardId']; item=cards[cid]
        distinct[cid]={'cardId':cid,'name':item['name'],'brief':row['brief'],
            'formalOutputPath':item['formalOutputPath'],'resourceId':item['id'],
            'type':item['card']['type'],'factionId':item['card']['factionId']}
    if len(distinct)!=120:raise ValueError('Scope must have exactly 120 independent card briefs')
    return list(distinct.values())

STYLE=('Create ONE original finished square full-bleed card ILLUSTRATION for 灵符对弈. '
       'Reference images 1 and 2 are actual primary hand-painted Daoist chibi style guides: '
       'jade green, teal, ivory silk, fine warm-gold craft, rounded ruyi clouds, soft detailed painting. '
       'Do not reproduce their UI, text, old title, business data or existing identities. '
       'Reference image 3 is only this project\'s already accepted rendering finish, not a subject to copy. '
       'Characters have expressive big heads and short bodies with distinct age/face/body/clothing; '
       'creatures remain their intended species and anatomically coherent. '
       'Use a single clear focal subject seen from a little farther away, occupying no more than '
       '65 percent of the image width and 75 percent of its height including every attachment. '
       'Keep complete hands, feet, tails, wings, tassels and weapon tips inside a generous '
       '12 percent empty margin on every side; only environment and magical mist may bleed. '
       'Softly receding appropriate environment with clean value separation and gentle daylight. '
       'Spells depict the actual magical scene; relics depict one detailed magical object. '
       'For spell and relic illustrations, do not invent a full human figure unless the subject '
       'brief explicitly requests a child or person. Cropped hands are allowed only when requested. '
       'No UI/card border/title/ribbon/caption/text/letters/numbers/written runes/logo/watermark, '
       'no multi-panel or sheet, photorealism, pixel art, plastic 3D rendering or blur. '
       'Opaque square PNG, desired native1536 square, minimum1024 square, never upscale. New subject: ')

def prepare(row):
    checks=[]
    for p in POLICIES:
        s=p.read_text(encoding='utf-8-sig');checks.append({'file':str(p),'sha256':sha(p),'charactersRead':len(s)})
    cid=row['cardId']
    if (ROOT/row['formalOutputPath']).exists():raise ValueError('Existing formal card: '+cid)
    refs=['references/art/mail-ui.png','references/art/team-ui.png','art/cards/collectible-f01-minion-01-v1.png']
    if row['factionId']=='f02':refs[-1]='art/cards/collectible-f02-minion-01-v1.png'
    if row['factionId']=='f03':refs[-1]='art/cards/collectible-f03-minion-01-v1.png'
    prompt=STYLE+row['brief']
    pp=ROOT/f'prompts/continuation/{cid}-v1.txt';pp.parent.mkdir(parents=True,exist_ok=True);pp.write_text(prompt,encoding='utf-8')
    request={**row,'version':1,'target':f'art/cards/{cid}-v1.png','promptFile':rel(pp),
             'prompt':prompt,'references':refs,'transparent':False,'policyRead':checks,
             'preparedAt':stamp(),'configSnapshot':read(ROOT/'config/image-generation.json')}
    write(ROOT/f'records/continuation/requests/{cid}-v1.json',request)
    return request

def adopt(cid,source,version=1):
    req=read(ROOT/f'records/continuation/requests/{cid}-v{version}.json')
    src=Path(source)
    target=ROOT/req['target']; formal=ROOT/req['formalOutputPath']
    if target.exists() and sha(target)!=sha(src):raise ValueError('Source version already exists')
    target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,target)
    with Image.open(target) as im:
        im.verify()
    im=Image.open(target)
    creation=getattr(src.stat(),'st_birthtime',src.stat().st_ctime)
    gen={'file':rel(target),'sha256':sha(target),'generatedAt':datetime.fromtimestamp(creation,timezone.utc).isoformat(),
         'generatedAtEvidence':'host_output_file_creation_time_not_service_timestamp','recordedAt':stamp(),
         'width':im.width,'height':im.height,'mode':im.mode,'format':im.format,
         'tool':'image_gen.imagegen','route':'builtin','configSnapshot':req['configSnapshot'],
         'submittedParameters':{'model':None,'quality':None,'transparent_background':req['transparent'],
             'referenced_image_paths':[str(ROOT/r) for r in req['references']]},
         'actualModel':None,'actualQuality':None,
         'unverifiedReason':'宿主管理，工具无型号/质量选择器且返回未披露实际值。',
         'evidence':{'returnedNativePath':str(src),'resultId':src.stem,'returnedFields':['image_url','output_hint']},
         'prompt':req['promptFile'],'promptSha256':sha(ROOT/req['promptFile']),
         'references':[{'path':r,'sha256':sha(ROOT/r),'purpose':'style; exact role in prompt'} for r in req['references']],
         'nativePixelsUnscaled':True,'acceptance':'needs_actual_visual_review','policyRead':req['policyRead']}
    write(Path(str(target)+'.generation.json'),gen)
    formal.parent.mkdir(parents=True,exist_ok=True)
    if formal.exists() and sha(formal)!=sha(target):raise ValueError('Formal already exists; preserve until revised image approved')
    shutil.copyfile(target,formal)
    write(Path(str(formal)+'.processing.json'),{'file':rel(formal),'sha256':sha(formal),
        'operation':'byte_identical_copy_of_generated_native_card','derivedFrom':[{'path':rel(target),'sha256':sha(target),'generationRecord':rel(target)+'.generation.json'}],
        'size':list(im.size),'upscaled':False,'acceptance':'needs_actual_visual_review','unityValidation':'not_started'})
    state={'cardId':cid,'file':rel(formal),'source':rel(target),'size':list(im.size),'sha256':sha(formal),
           'generated':True,'acceptance':'needs_actual_visual_review','generatedAt':gen['generatedAt']}
    write(ROOT/f'records/continuation/results/{cid}.json',state)
    return state

def review(cid,status,note):
    p=ROOT/f'records/continuation/results/{cid}.json';row=read(p)
    row['acceptance']=status;row['visualReview']={'at':stamp(),'method':'actual returned image visually inspected',
        'note':note,'battlefieldPortraitComplete':False,'animationComplete':False};write(p,row)
    for f in [ROOT/row['file'],ROOT/row['source']]:
        side=Path(str(f)+('.generation.json' if f==ROOT/row['source'] else '.processing.json'))
        d=read(side);d['acceptance']=status;d['visualReview']=row['visualReview'];write(side,d)
    return row

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['next','adopt','review','summary'])
    p.add_argument('--limit',type=int,default=2);p.add_argument('--card-id');p.add_argument('--source');p.add_argument('--status');p.add_argument('--note');args=p.parse_args()
    if args.mode=='next':
        pending=[j for j in jobs() if not (ROOT/j['formalOutputPath']).exists()]
        print(json.dumps([prepare(j) for j in pending[:args.limit]],ensure_ascii=False))
    elif args.mode=='adopt':print(json.dumps(adopt(args.card_id,args.source),ensure_ascii=False))
    elif args.mode=='review':print(json.dumps(review(args.card_id,args.status,args.note),ensure_ascii=False))
    else:
        alljobs=jobs();print(json.dumps({'required':len(alljobs),'existing':sum((ROOT/j['formalOutputPath']).exists() for j in alljobs),'notGenerated':sum(not (ROOT/j['formalOutputPath']).exists() for j in alljobs)},ensure_ascii=False))
