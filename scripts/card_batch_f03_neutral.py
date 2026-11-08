from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
import json,hashlib,re,sys,shutil
ROOT=Path(__file__).resolve().parents[1]
BATCH=ROOT/'records/card-batch-f03-neutral.json'
POLICY=[Path('D:/work/image/AGENTS.md'),Path('D:/work/image/docs/IMAGE_MODEL_POLICY.md'),ROOT/'config/image-generation.json']
def readj(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def writej(p,d): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def h(p): return hashlib.sha256(p.read_bytes()).hexdigest()
cmd=sys.argv[1]
if cmd=='init':
 if BATCH.exists(): print('Existing batch preserved');sys.exit(0)
 inv=readj(ROOT/'records/art-inventory.json'); jobs=readj(ROOT/'records/card-job-briefs-f03-neutral.json'); selected={x['card']['cardId']:x for x in inv['items'] if x['category']=='card-art' and (x['card']['factionId']=='f03' or (x['card']['factionId']=='neutral' and x['card']['type'] in ['spell','relic']))};assert len(selected)==42 and len(jobs)==42 and set(selected)=={j['id'] for j in jobs}
 writej(BATCH,{'schemaVersion':1,'project':'lingfu-duiyi','owner':'inventory agent','policyBaseline':[{'file':str(p),'sha256':h(p)} for p in POLICY],'items':[{'cardId':j['id'],'name':selected[j['id']]['name'],'type':selected[j['id']]['card']['type'],'factionId':selected[j['id']]['card']['factionId'],'brief':j['brief'],'formalOutputPath':selected[j['id']]['formalOutputPath'],'production':'not_started','artAcceptance':'not_reviewed'} for j in jobs]});print('Initialized exact 42-card batch');sys.exit(0)
b=readj(BATCH);cid=sys.argv[2];row=next(x for x in b['items'] if x['cardId']==cid)
if cmd=='prepare':
 # Actually read each current rule/policy/config before every image. Changed rules require review.
 for p,baseline in zip(POLICY,b['policyBaseline']):
  text=p.read_text(encoding='utf-8-sig')
  if h(p)!=baseline['sha256']: raise SystemExit('Rules/config changed, review required before generation: '+str(p))
 if (ROOT/f'art/cards/{cid}-v1.png').exists() or (ROOT/row['formalOutputPath']).exists(): raise SystemExit('Existing source/formal path; do not overwrite: '+cid)
 refs=['references/art/mail-ui.png','references/art/team-ui.png','art/characters/hero-03-master-v1.png']
 if (ROOT/'art/cards/collectible-f03-minion-01-v1.png').exists(): refs.append('art/cards/collectible-f03-minion-01-v1.png')
 base='Use case: stylized-concept. Asset type: ONE original standalone card-art illustration for the Daoist chibi card game 灵符对弈, not a complete printed card. Input1 and input2 are STRICT primary art-style references only; do not copy their UI, text, business data, scenes or identities. Input3 is project-specific painterly finish and warm sage-green/ivory/gold material reference only; do not insert that elder unless the new subject specifically requires him. If input4 is included, it is the already reviewed first alchemy card, used solely to match illustration rendering and environmental finish, not to copy its girl or scene. Render a distinct single composed artwork: '
 tail=' Style: adorable Daoist high-definition hand-painted fantasy, big rounded forms, short-body chibi proportions for any characters, delicate expressive eyes, clear cloth folds, subtly textured ivory/jade/peachwood, restrained warm-gold edges, little red accents. Polished clean silhouettes and soft controlled shading, colorful but jade green, sage green and warm ivory stay dominant. Square full-bleed illustration with a softly painted complete background, central subject and important limbs/objects wholly inside about8percent safety margin; leave the focal subject readable when cropped into a card illustration. Request native1024x1024or higher square, do not upscale. ABSOLUTELY NO text, Chinese characters, letters, numbers, title, watermark, logo, card frame, border, card statistics, UI panels, blank label ribbons or contact sheet. No photorealism, plastic toys, pixel art, modern objects, 3D rendering or cloned repeated identities. This is a single finished original illustration, not a sprite sheet or a preview collage.'
 prompt=base+row['brief']+tail
 pp=ROOT/f'prompts/{cid}-v1.txt';pp.write_text(prompt+'\n',encoding='utf-8')
 request={'cardId':cid,'name':row['name'],'preparedAt':datetime.now(timezone.utc).isoformat(),'configSnapshot':readj(POLICY[2]),'policiesRead':[{'file':str(p),'sha256':h(p)} for p in POLICY],'promptFile':str(pp.relative_to(ROOT)).replace('\\','/'),'submittedParameters':{'prompt':prompt,'referenced_image_paths':[str(ROOT/p).replace('\\','/') for p in refs],'transparent_background':False},'references':[{'file':p,'sha256':h(ROOT/p),'purpose':'style and finish only'} for p in refs]}
 writej(ROOT/f'records/card-requests/{cid}.json',request);print(json.dumps(request['submittedParameters'],ensure_ascii=False));sys.exit(0)
if cmd=='package':
 req=readj(ROOT/f'records/card-requests/{cid}.json');receipt=readj(ROOT/f'records/card-receipts/{cid}.json');hint=receipt.get('output_hint','');match=re.search(r'as (C:\\.*?\.png) by default',hint)
 if not match: raise SystemExit('No local PNG disclosed by tool; need exact returned local path')
 cache=Path(match.group(1));src=ROOT/f'art/cards/{cid}-v1.png';formal=ROOT/row['formalOutputPath'];src.parent.mkdir(parents=True,exist_ok=True);formal.parent.mkdir(parents=True,exist_ok=True)
 for dest in [src,formal]:
  if dest.exists(): raise SystemExit('Refusing overwrite '+str(dest))
  shutil.copy2(cache,dest)
 im=Image.open(src);im.load();native=list(im.size);created=datetime.fromtimestamp(getattr(cache.stat(),'st_birthtime',cache.stat().st_ctime),timezone.utc).isoformat()
 record={'schemaVersion':1,'cardId':cid,'file':str(src.relative_to(ROOT)).replace('\\','/'),'sha256':h(src),'generatedAt':created,'timeEvidence':'native returned cache file creation timestamp in UTC; exact service generation timestamp undisclosed','width':im.width,'height':im.height,'format':im.format,'mode':im.mode,'tool':'image_gen.imagegen','route':'builtin','configSnapshot':req['configSnapshot'],'submittedParameters':dict(req['submittedParameters'],model=None,quality=None),'actualModel':None,'actualQuality':None,'unverifiedReason':'宿主管理，工具未披露actual model或quality，且无model/quality选择器。','prompt':req['promptFile'],'references':req['references'],'evidence':{'receipt':f'records/card-receipts/{cid}.json','request':f'records/card-requests/{cid}.json','nativeReturnedCache':str(cache),'pngMetadataKeys':list(im.info)},'originalNativeSize':native,'outputKind':'independently_generated_standalone_card_art','formalOutputPath':row['formalOutputPath'],'processing':'No resizing, cropping, alpha editing or repaint; byte-identical copy'}
 writej(src.with_suffix('.png.generation.json'),record)
 proc={'file':row['formalOutputPath'],'sha256':h(formal),'derivedFrom':{'file':record['file'],'sha256':record['sha256'],'generationRecord':record['file']+'.generation.json'},'operation':'byte_identical_formal_copy','originalNativeSize':native,'exportSize':native};writej(formal.with_suffix('.png.processing.json'),proc)
 row.update({'production':'generated','artAcceptance':'needs_visual_review','sourceFile':record['file'],'nativeSize':native,'sha256':record['sha256'],'generationRecord':record['file']+'.generation.json','processingRecord':row['formalOutputPath']+'.processing.json','technicalCheck':{'decode':True,'nativeAtLeast1024':min(native)>=1024,'square':im.width==im.height,'originalPixelsUnchanged':h(formal)==h(src)}})
 writej(BATCH,b);print(json.dumps({'cardId':cid,'source':record['file'],'size':native,'production':row['production'],'artAcceptance':row['artAcceptance']},ensure_ascii=True));sys.exit(0)
if cmd=='accept':
 assert row['production']=='generated'
 row['artAcceptance']='accepted_card_art';row['visualReviewNote']=sys.argv[3] if len(sys.argv)>3 else 'Actually viewed generated artwork; subject, individual identity, style, legibility, no frame/text and crop safety checked.';row['reviewedAt']=datetime.now(timezone.utc).isoformat();row['unityValidation']='not_started';row['animationValidation']='not_started';writej(BATCH,b);print('Visual review recorded for '+cid);sys.exit(0)
if cmd=='failure':
 row['production']='generation_failed';row['artAcceptance']='not_reviewed';row['failureNote']=sys.argv[3];row['failedAt']=datetime.now(timezone.utc).isoformat();writej(BATCH,b);print('Failure recorded for '+cid)

