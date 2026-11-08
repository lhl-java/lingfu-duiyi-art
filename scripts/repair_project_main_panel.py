"""Replace patched reference copies with a clean painted-paper and jade-corner composition."""
from pathlib import Path
from PIL import Image,ImageDraw
import json
from continue_card_production import ROOT,read,write,rel,sha,stamp
# The reference original stays read-only. All reconstruction is inside this project.
paper=ROOT/'delivery/ui/controls/panel_tooltip.png';gem=ROOT/'delivery/cards/components/rarity-02.png'
source=Image.open(paper).convert('RGBA');size=(1664,705);l,b,r,t=27,24,27,24
xs=[0,l,source.width-r,source.width];ys=[0,t,source.height-b,source.height]
xd=[0,l,size[0]-r,size[0]];yd=[0,t,size[1]-b,size[1]];canvas=Image.new('RGBA',size)
for yy in range(3):
    for xx in range(3):
        part=source.crop((xs[xx],ys[yy],xs[xx+1],ys[yy+1]));target=(xd[xx+1]-xd[xx],yd[yy+1]-yd[yy]);canvas.paste(part.resize(target,Image.Resampling.LANCZOS),(xd[xx],yd[yy]))
stone=Image.open(gem).convert('RGBA');stone.thumbnail((72,72),Image.Resampling.LANCZOS)
for x,y in [(24,16),(size[0]-96,16),(24,size[1]-88),(size[0]-96,size[1]-88)]:canvas.alpha_composite(stone,(x,y))
records=[];inv=read(ROOT/'records/art-inventory.json')
for rid,name in [('ctrl-001','panel_main.png'),('ctrl-002','panel_modal.png')]:
    dest=ROOT/'delivery/ui/controls'/name;old_sha=sha(dest);canvas.save(dest)
    record={'id':rid,'file':rel(dest),'sha256':sha(dest),'replacesProjectCopySha256':old_sha,
      'operation':'nine_slice_clean_painted_paper_with_four_downsampled_jade_gem_corner_inlays','newImageGeneration':False,
      'derivedFrom':[{'path':rel(paper),'sha256':sha(paper)},{'path':rel(gem),'sha256':sha(gem)}],
      'canvas':list(size),'borderLBRTPixels':[96,96,96,96],'alphaExtrema':list(canvas.getchannel('A').getextrema()),
      'noNativeHDGenerationClaim':True,'reason':'Reference source copy had visible rectangular paper patches; redesign using clean approved painted components.',
      'artAcceptance':'needs_revised_panel_visual_review','unityValidation':'not_started','recordedAt':stamp()}
    write(Path(str(dest)+'.processing.json'),record);records.append(record)
    item=next(i for i in inv['items'] if i['id']==rid);item['artAcceptance']='not_reviewed';item['gaps']=['重构补纸痕迹后待整屏复核']
    for v in item['variants']:v['artAcceptance']='not_reviewed'
manifest=read(ROOT/'delivery/ui/controls/manifest.json')
for group in manifest['controls']:
    if group['id'] in ['ctrl-001','ctrl-002']:
        for variant in group['variants']:variant.update({'sha256':sha(ROOT/variant['file']),'borderLBRTPixels':[96,96,96,96],'nineSlice':True})
write(ROOT/'delivery/ui/controls/manifest.json',manifest);write(ROOT/'records/art-inventory.json',inv)
write(ROOT/'records/main-panel-reconstruction.json',{'recordedAt':stamp(),'outputs':records,'referenceFilesModified':False})
print(json.dumps({'projectCopiesReconstructed':2,'border':[96,96,96,96],'referenceFilesModified':False},ensure_ascii=False))
