"""Export inspected logo-placement previews; never complete missing screen scenes."""
from pathlib import Path
from PIL import Image
from continue_card_production import ROOT,read,write,rel,sha,stamp
d=read(ROOT/'records/art-inventory.json');rows={x['id']:x for x in d['items']};outputs=[]
for rid,sid,state in [('brand-010','ui-001','default'),('brand-011','ui-004','default'),('brand-012','ui-002','progress')]:
    v=next(x for x in rows[sid]['variants'] if x['state']==state);source=ROOT/v['outputPath'];dest=ROOT/rows[rid]['formalOutputPath'];dest.write_bytes(source.read_bytes())
    process={'file':rel(dest),'sha256':sha(dest),'operation':'exact_copy_of_inspected_logo_placement_design','newImageGeneration':False,
      'derivedFrom':[{'path':rel(source),'sha256':sha(source)}],'canvas':[1920,1080],'recordedAt':stamp(),
      'artAcceptance':'accepted_logo_placement_only','doesNotCompleteMissingSceneOrUIArt':True,'unityValidation':'not_started'}
    write(Path(str(dest)+'.processing.json'),process);row=rows[rid];row.update({'production':'processed','artAcceptance':'accepted','sourceDesignPath':rel(source),
      'sha256':sha(dest),'actualOutputCanvas':[1920,1080],'qaEvidence':['qa/logo/placement-acceptance.json'],'gaps':['仅Logo摆放通过；背景与整屏完整度见UI清单','待Unity验证']})
    for x in row['variants']:x.update({'production':'processed','artAcceptance':'accepted','actualCanvas':[1920,1080],'actualOutputPath':rel(dest),'sha256':sha(dest),'formalFileExists':True,'processingRecord':rel(dest)+'.processing.json','unityValidation':'not_started'})
    outputs.append(process)
write(ROOT/'records/art-inventory.json',d)
usage=read(ROOT/'delivery/branding/logo-usage.json');usage.update({'appIcon':'delivery/branding/app-icon.png','appIconVariants':'delivery/branding/app-icon-variants.json',
  'currentPlacementPreviews':[x['file'] for x in outputs],'placementPreviewsCompleteScreenArt':False,'currentLogoPlacementAcceptance':'qa/logo/placement-acceptance.json'});write(ROOT/'delivery/branding/logo-usage.json',usage)
write(ROOT/'qa/logo/placement-acceptance.json',{'reviewedAt':stamp(),'outputs':outputs,'visualReview':'Actually viewed startup/login/update state contacts and full-screen designs. Formal game name reads灵符对弈, logo stays inside the canvas with uniform scale; original lettering strokes and outline remain intact. These are logo placement previews only, not completion of the six missing dedicated scene backgrounds.','allGameArtComplete':False,'unityValidated':False})
print({'logoPlacements':3,'completesMissingScenes':False})
