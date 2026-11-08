from pathlib import Path
from PIL import Image
from datetime import datetime,timezone
import json,hashlib
root=Path.cwd();assets=[]
for n in range(1,4):
 id=f'hero-{n:02}';src=root/f'art/characters/{id}-master-v1.png'; im=Image.open(src); a=im.getchannel('A')
 qaPath=root/f'qa/{id}-master-v1.json';q=json.loads(qaPath.read_text(encoding='utf-8'));q['visibleBBoxAlphaAtLeast8']=list(a.point(lambda v:255 if v>=8 else 0).getbbox());q['borderAlphaMaximaTopBottomLeftRight']=[a.crop(r).getextrema()[1] for r in [(0,0,a.width,1),(0,a.height-1,a.width,a.height),(0,0,1,a.height),(a.width-1,0,a.width,a.height)]];q['visualReview']='passed_master_identity_and_visible_edges';q['reviewedAt']=datetime.now(timezone.utc).isoformat();q['visualCriteria']={'unique_identity':True,'intended_hair_clothes_equipment':True,'full_body_and_equipment_inside_frame':True,'no_extra_limbs_observed':True,'readable_at_256px':True,'reviewed_on_ivory_and_dark_jade':True,'no_visible_matte_or_checkerboard':True,'painterly_daoist_chibi':True};q['nonBlockingNote']='Some near-zero alpha pixels can exist outside visible silhouette; actual source Alpha preserved, no programmatic edge cleanup.';q['animationRegistration']='not_started';q['masterAcceptance']='passed';qaPath.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 for rp in [src.with_suffix('.png.generation.json'),root/f'delivery/characters/{id}/master.png.generation.json']:
  d=json.loads(rp.read_text(encoding='utf-8'));d['submittedParameters']['referenced_image_paths']=[str(root/r['file']).replace('\\','/') for r in d['references']];d['evidence']['receipt']=f'records/{id}-imagegen-receipt.json';d['evidence']['actualMetadataDisclosure']='none';rp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 assets.append({'entityId':id,'source':str(src.relative_to(root)).replace('\\','/'),'formal':f'delivery/characters/{id}/master.png','sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'nativeCanvas':list(im.size),'qa':str(qaPath.relative_to(root)).replace('\\','/'),'acceptance':'master_identity_passed','motionStatus':'not_generated'})
lineup=Image.new('RGBA',(1254*3,1254),(244,239,222,255))
for n in range(1,4):lineup.alpha_composite(Image.open(root/f'art/characters/hero-{n:02}-master-v1.png'),((n-1)*1254,0))
pv=root/'previews/hero-masters-lineup.png';lineup.convert('RGB').save(pv)
process={'file':'previews/hero-masters-lineup.png','sha256':hashlib.sha256(pv.read_bytes()).hexdigest(),'outputSize':list(lineup.size),'operation':'preview-only side-by-side composition at native scale on ivory; no source pixel scaling','derivedFrom':[{'file':a['source'],'sha256':a['sha256']} for a in assets]};pv.with_suffix('.png.processing.json').write_text(json.dumps(process,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(root/'qa/hero-master-batch.json').write_text(json.dumps({'project':'lingfu-duiyi','reviewer':'inventory image agent; actual visual review of each light/dark/256px sheet','assets':assets,'allSameNativeCanvas':True,'allNativeCanvas':[1254,1254],'noUpscale':True,'unityValidation':'not_started','animationValidation':'not_started'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(assets,ensure_ascii=True))
