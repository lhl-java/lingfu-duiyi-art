"""Prepare, record and explicitly accept native AI card revisions; no API calls."""
from pathlib import Path
import argparse,json,shutil
from PIL import Image
from continue_card_production import ROOT,sha,read,write,rel,stamp,POLICIES,jobs,review

def prepare(cid,version,source,note):
    src=ROOT/source
    if not src.is_file():raise FileNotFoundError(src)
    for p in POLICIES:p.read_text(encoding='utf-8-sig')
    row=next(x for x in jobs() if x['cardId']==cid)
    refs=[source,'references/art/mail-ui.png','references/art/team-ui.png']
    prompt=('Use case: precise-object-edit. Revise this ONE finished square card illustration for 灵符对弈. '
      'Image 1 is the actual current illustration to repair. Images 2 and 3 are primary Daoist chibi hand-painted style references only. '
      'Preserve the exact subject identity, face, colors, clothes, props, species and fine hand-painted finish of image 1 except the targeted changes below. '
      'Repaint a wider view with the entire focal subject and every physical attachment inside generous 12 percent margins on all four sides. '
      'Native square opaque PNG. All wing tips, beak, feet, sword tips and tassels must be fully visible and separated from the image edges. '
      'Do not merely enlarge the existing pixels; paint the newly visible detail and environment coherently. '
      'No text, no UI frame, no letters or numbers, no sheet, no watermark. Targeted change: '+note)
    pp=ROOT/f'prompts/continuation/{cid}-v{version}.txt';pp.write_text(prompt,encoding='utf-8')
    req={**row,'version':version,'target':f'art/cards/{cid}-v{version}.png','promptFile':rel(pp),'prompt':prompt,
      'references':refs,'transparent':False,'preparedAt':stamp(),'configSnapshot':read(ROOT/'config/image-generation.json'),
      'policyRead':[{'path':str(p),'sha256':sha(p)} for p in POLICIES],'revisionOf':{'path':source,'sha256':sha(src)}}
    write(ROOT/f'records/continuation/revisions/{cid}-v{version}.json',req)
    return req

def record(cid,version,source):
    req=read(ROOT/f'records/continuation/revisions/{cid}-v{version}.json')
    src=Path(source);target=ROOT/req['target']
    if target.exists() and sha(target)!=sha(src):raise ValueError('Never replace a different native version')
    shutil.copyfile(src,target)
    with Image.open(target) as im:size=list(im.size);mode=im.mode;im.verify()
    from datetime import datetime,timezone
    generated_at=datetime.fromtimestamp(getattr(src.stat(),'st_birthtime',src.stat().st_ctime),timezone.utc).isoformat()
    gen={'file':rel(target),'sha256':sha(target),'generatedAt':generated_at,
      'generatedAtEvidence':'host_output_file_creation_time_not_service_timestamp','recordedAt':stamp(),
      'width':size[0],'height':size[1],'mode':mode,'format':'PNG','tool':'image_gen.imagegen','route':'builtin',
      'configSnapshot':req['configSnapshot'],'submittedParameters':{'model':None,'quality':None,
      'transparent_background':False,'referenced_image_paths':[str(ROOT/r) for r in req['references']]},
      'actualModel':None,'actualQuality':None,'unverifiedReason':'宿主管理；无选择器或实际型号与质量返回值。',
      'evidence':{'returnedNativePath':str(src),'resultId':src.stem,'returnedFields':['image_url','output_hint']},
      'prompt':req['promptFile'],'promptSha256':sha(ROOT/req['promptFile']),
      'references':[{'path':r,'sha256':sha(ROOT/r),'purpose':'edit input / style; exact roles in prompt'} for r in req['references']],
      'nativePixelsUnscaled':True,'operation':'AI_image_edit','revisionOf':req['revisionOf'],
      'policyRead':req['policyRead'],'acceptance':'needs_actual_visual_review'}
    write(Path(str(target)+'.generation.json'),gen)
    return {'candidate':rel(target),'size':size,'sha256':sha(target),'formalUnchanged':True}

def accept(cid,version,note):
    req=read(ROOT/f'records/continuation/revisions/{cid}-v{version}.json');source=ROOT/req['target']
    gen=read(Path(str(source)+'.generation.json'));formal=ROOT/req['formalOutputPath']
    if sha(source)!=gen['sha256']:raise ValueError('Candidate changed since recorded')
    old={'path':rel(formal),'sha256':sha(formal)} if formal.exists() else None
    previous_result=ROOT/f'records/continuation/results/{cid}.json'
    if previous_result.exists():write(ROOT/f'records/continuation/revisions/{cid}-previous-result-before-v{version}.json',read(previous_result))
    shutil.copyfile(source,formal)
    write(Path(str(formal)+'.processing.json'),{'file':rel(formal),'sha256':sha(formal),
      'operation':'byte_identical_copy_of_visually_accepted_AI_revision','derivedFrom':[{'path':rel(source),'sha256':sha(source),
      'generationRecord':rel(source)+'.generation.json'}],'replaces':old,'size':[gen['width'],gen['height']],
      'upscaled':False,'unityValidation':'not_started','acceptedAt':stamp()})
    write(previous_result,{'cardId':cid,'file':rel(formal),'source':rel(source),'size':[gen['width'],gen['height']],
      'sha256':sha(formal),'generated':True,'acceptance':'needs_actual_visual_review','generatedAt':gen['generatedAt']})
    return review(cid,'passed_static_card_art_review_pending_unity',note)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','record','accept']);p.add_argument('--card-id',required=True)
    p.add_argument('--version',required=True,type=int);p.add_argument('--source');p.add_argument('--note');a=p.parse_args()
    if a.mode=='prepare':out=prepare(a.card_id,a.version,a.source,a.note)
    elif a.mode=='record':out=record(a.card_id,a.version,a.source)
    else:out=accept(a.card_id,a.version,a.note)
    print(json.dumps(out,ensure_ascii=False))
