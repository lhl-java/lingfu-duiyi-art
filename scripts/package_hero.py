from pathlib import Path
from PIL import Image,ImageDraw
import hashlib,json,sys
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
id=sys.argv[1]
source=ROOT/'art/characters'/f'{id}-master-v1.png'
formal=ROOT/'delivery/characters'/id/'master.png'
im=Image.open(source);im.load();rgba=im.convert('RGBA');alpha=rgba.getchannel('A');hist=alpha.histogram();bbox=alpha.getbbox()
config=json.loads((ROOT/'config/image-generation.json').read_text(encoding='utf-8-sig'))
refs=[]
for name,purpose in [('mail-ui.png','primary specified hand-painted style'),('team-ui.png','primary specified hand-painted style'),('character-style.png','body proportion and finish only, not identity')]:
 p=ROOT/'references/art'/name; refs.append({'file':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'purpose':purpose})
if id!='hero-01':
 p=ROOT/'art/characters/hero-01-master-v1.png'; refs.append({'file':str(p.relative_to(ROOT)).replace(chr(92),'/'),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'purpose':'existing project hero body scale and painterly finish only; new identity'})
qa={'file':str(source.relative_to(ROOT)).replace('\\','/'),'nativeCanvas':list(im.size),'mode':im.mode,'alphaExtrema':list(alpha.getextrema()),'fullyTransparentPixels':hist[0],'partiallyTransparentPixels':sum(hist[1:255]),'fullyOpaquePixels':hist[255],'alphaNonzeroBBox':list(bbox) if bbox else None,'allCornersTransparent':all(alpha.getpixel(p)==0 for p in [(0,0),(im.width-1,0),(0,im.height-1),(im.width-1,im.height-1)]),'alphaTechnicalPass':im.mode=='RGBA' and hist[0]>0 and hist[255]>0,'visualReview':'pending','unityValidation':'not_started'}
cachepaths={'hero-01':r'C:\Users\luyua\.codex\generated_images\01a186a1-6d4c-71d0-b99e-dc42d7b98d73\exec-8866f706-4b7e-4d1b-8867-670af946eee9.png'}
cachepaths['hero-02']=r'C:\Users\luyua\.codex\generated_images\01a186a1-6d4c-71d0-b99e-dc42d7b98d73\exec-88133ba7-2479-485c-bb4d-a0b3eec03fb4.png'
cachepaths['hero-03']=r'C:\Users\luyua\.codex\generated_images\01a186a1-6d4c-71d0-b99e-dc42d7b98d73\exec-e0c4f6d6-b6cc-4f6f-bc1d-f33342d0a7bb.png'
generatedAt=datetime.now(timezone.utc).isoformat()
record={'schemaVersion':1,'entityId':id,'file':qa['file'],'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'generatedAt':generatedAt,'timeEvidence':'recorded immediately after returned image; exact service generation timestamp undisclosed','width':im.width,'height':im.height,'format':im.format,'tool':'image_gen.imagegen','route':'builtin','configSnapshot':config,'submittedParameters':{'model':None,'quality':None,'transparent_background':True,'referenced_image_paths':[str(ROOT/r['file']) for r in refs]},'actualModel':None,'actualQuality':None,'unverifiedReason':'宿主管理，工具未披露实际型号或质量；没有model/quality参数。','prompt':f'prompts/{id}-master-v1.txt','references':refs,'evidence':{'toolReturnKeys':['image_url','output_hint'],'nativeCacheFile':cachepaths.get(id),'pngMetadataKeys':list(im.info)},'outputKind':'generated_original_master_still','originalNativeSize':list(im.size),'formalCopy':str(formal.relative_to(ROOT)).replace('\\','/'),'qa':f'qa/{id}-master-v1.json'}
(source.with_suffix('.png.generation.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
formalRecord=dict(record);formalRecord['file']=str(formal.relative_to(ROOT)).replace('\\','/');formalRecord['operation']='byte_identical_formal_copy';formalRecord['derivedFrom']={'file':qa['file'],'sha256':record['sha256'],'generationRecord':qa['file']+'.generation.json'}
formal.with_suffix('.png.generation.json').write_text(json.dumps(formalRecord,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(ROOT/f'qa/{id}-master-v1.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Preview-only background compositing and downsampling; source and formal pixels unchanged.
preview=Image.new('RGB',(im.width*2,im.height+300),(234,229,213))
for n,color in enumerate([(244,239,222,255),(18,47,43,255)]):
 bg=Image.new('RGBA',im.size,color);bg.alpha_composite(rgba);preview.paste(bg.convert('RGB'),(n*im.width,0))
 thumb=rgba.copy();thumb.thumbnail((256,256),Image.Resampling.LANCZOS);bgthumb=Image.new('RGBA',(256,256),color);bgthumb.alpha_composite(thumb,((256-thumb.width)//2,(256-thumb.height)//2));preview.paste(bgthumb.convert('RGB'),(n*im.width+30,im.height+20))
pv=ROOT/f'previews/{id}-master-light-dark.png';preview.save(pv)
process={'file':str(pv.relative_to(ROOT)).replace('\\','/'),'sha256':hashlib.sha256(pv.read_bytes()).hexdigest(),'derivedFrom':[{'file':qa['file'],'sha256':record['sha256']}],'operation':'preview composite on ivory/dark jade backgrounds and downsampled 256px inspection thumbnails; not generated art','outputSize':list(preview.size)}
pv.with_suffix('.png.processing.json').write_text(json.dumps(process,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(qa,ensure_ascii=False))


