"""Native source pose/boot grids for manual observations, preview-only."""
import argparse, math
from PIL import Image, ImageDraw
from review_batch_utils import ROOT, read, write, sha, stamp, rel

p=argparse.ArgumentParser();p.add_argument('--action',required=True);p.add_argument('--wide-foot-crop',action='store_true');args=p.parse_args()
plan=read('records/continuation-20261127/hero01-action-generation-plan.json')['actions'][args.action]
names=['delivery/characters/hero-01/master.png']+[f['source'] for f in plan['frames']]
assert all((ROOT/n).is_file() for n in names)
cols=2 if len(names)==5 else 3;rows=math.ceil(len(names)/cols)
contact=Image.new('RGB',(384*cols,410*rows),'#eee6d4')
for i,name in enumerate(names):
 with Image.open(ROOT/name) as source:
  s=source.convert('RGBA');c=Image.new('RGBA',s.size,'#eee6d4');c.alpha_composite(s)
  contact.paste(c.convert('RGB').resize((384,384),Image.Resampling.LANCZOS),(384*(i%cols),410*(i//cols)))
  ImageDraw.Draw(contact).text((384*(i%cols)+6,410*(i//cols)+386),'master' if i==0 else 'frame-'+str(i),fill='#123c36')
target=f'qa/continuation-20261127/hero-01-{args.action}-native-pose-contact.png'
contact.save(ROOT/target)
write(target+'.processing.json',dict(file=target,sha256=sha(target),formalAsset=False,operation='native_source_light_contact_downsample_preview_only',derivedFrom=[dict(path=n,sha256=sha(n)) for n in names]))
left=150 if args.wide_foot_crop else 300
width=1150-left
for group in range(0,len(names),3):
 selected=names[group:group+3];output=Image.new('RGB',(width,374*len(selected)),'#eee6d4')
 for i,name in enumerate(selected):
  with Image.open(ROOT/name) as image:
   cropped=image.convert('RGBA').crop((left,900,1150,1254));bg=Image.new('RGBA',cropped.size,'#eee6d4');bg.alpha_composite(cropped);c=bg.convert('RGB')
  d=ImageDraw.Draw(c)
  for x in range(left,1150,50):
   d.line((x-left,0,x-left,354),fill='#b7ab90');d.text((x-left+2,2),str(x),fill='#123c36')
  for y in range(900,1254,25):
   d.line((0,y-900,width,y-900),fill='#b7ab90');d.text((2,y-900+1),str(y),fill='#123c36')
  output.paste(c,(0,i*374+20));ImageDraw.Draw(output).text((5,i*374+2),'master' if name==names[0] else name,fill='#123c36')
 tag='wide-' if args.wide_foot_crop else ''
 grid=f'qa/continuation-20261127/hero-01-{args.action}-feet-{tag}grid-{group//3+1}.png';output.save(ROOT/grid)
 write(grid+'.processing.json',dict(file=grid,sha256=sha(grid),formalAsset=False,operation='native1to1_boot_crop_with50px_x25px_y_grid_preview_only',cropRect=[left,900,width,354],pixelScale=1,derivedFrom=[dict(path=n,sha256=sha(n)) for n in selected]))
print({'action':args.action,'poseContact':target,'nativeBootGridGroups':math.ceil(len(names)/3),'userVisualAcceptance':False})
