"""Repair own unapproved captions and historical metadata names; never pixels."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[1]
BASE='records/continuation-20261127/checkpoint-metadata-fixes-20261203-v1'

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
 archive=ROOT/BASE
 assert not archive.exists()
 (archive/'before').mkdir(parents=True)
 changes=[];renames=[]
 media=[p for folder in ['animations/collectible-f01-minion-05',
    'delivery/animations/collectible-f01-minion-05',
    'qa/continuation-20261127'] for p in (ROOT/folder).rglob('*')
    if p.is_file() and p.suffix.lower() in {'.png','.gif'}
    and ('collectible-f01-minion-05' in p.as_posix() or 'taomujianling-idle' in p.name or 'tangsanzang-idle' in p.name)]
 pinned={p:sha(p) for p in media}
 def preserve(name):
  path=ROOT/name;raw=path.read_bytes();digest=hashlib.sha256(raw).hexdigest()
  suffix='.json' if name.endswith('.json') else '.txt'
  saved=archive/'before'/(hashlib.sha256(name.encode()).hexdigest()+suffix)
  saved.write_bytes(raw)
  item=dict(path=name,before=saved.relative_to(ROOT).as_posix(),beforeSha256=digest)
  changes.append(item)
  return path,item
 oldfoot='Fixed native shoe-only regions; actual brown gold boots define feet; Ruyi staff lower gold endcap and golden tail are excluded and robe hem is never ground. Bottom7px contour proxies alone do not establish whole-foot/root motion. No artwork was aligned or transformed.'
 newfoot='Fixed native log-foot-only regions. The two round peachwood log feet define support; the pointed wooden sword body, blossoms, branch tips, ribbons and tassels are excluded from ground. Bottom7px contour proxies are observations, not permission to align or transform artwork. Frozen metadata root uses this character bottom6px support measurement.'
 oldcheck='请检查金猴脸和圆耳、金箍无羽冠、红巾金玉甲白裤青带、画面左解剖右手持一根完整红金如意棒、画面右空左手和完整卷金尾、两只棕金靴、体积与回合节奏。'
 newcheck='请检查桃木剑身、卷云护手下的圆脸与玉色眼、柄顶桃花、两条桃枝手臂、玉饰红穗与青色丝带、两只圆木足，以及枝花体积与回环节奏。'
 oldroot='独立鞋底根[637.0,1196]→[682.0,1241]'
 newroot='独立木足根[574.25,1208]→[619.25,1253]'
 for name in ['scripts/package_taomujianling_candidate.py',
    'delivery/animations/collectible-f01-minion-05/front3q/idle/previews/index.html']:
  path,item=preserve(name);raw=path.read_bytes();text=raw.decode('utf-8')
  assert oldcheck in text and oldroot in text
  text=text.replace(oldcheck,newcheck).replace(oldroot,newroot)
  if name.endswith('.py'):assert oldfoot in text;text=text.replace(oldfoot,newfoot);compile(text,name,'exec')
  path.write_bytes(text.encode('utf-8'));item['afterSha256']=sha(path)
 name='qa/continuation-20261127/taomujianling-idle-native-measurements.json'
 path,item=preserve(name);data=json.loads(path.read_text(encoding='utf-8-sig'))
 assert data['footProxyCaveat']==oldfoot;data['footProxyCaveat']=newfoot
 path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');item['afterSha256']=sha(path)
 for kind in ['native-boot-grid','native-contact']:
  old=f'qa/continuation-20261127/tangsanzang-idle-before-frame04-edit-{kind}.png.processing.json'
  new=f'qa/continuation-20261127/tangsanzang-idle-before-frame04-edit-{kind}-processing-before.json'
  source,target=ROOT/old,ROOT/new;assert source.is_file() and not target.exists()
  value=sha(source);source.rename(target);assert sha(target)==value
  renames.append(dict(originalPath=old,archivePath=new,sha256=value,rawBytesUnchanged=True,
    reason='Historical processing record keeps old current-image binding; plain snapshot filename prevents treating it as current metadata.'))
 for name in ['records/continuation-20261127/tangsanzang-idle-owned-files.json',
              'records/continuation-20261127/taomujianling-idle-owned-files.json']:
  path,item=preserve(name)
  if 'tangsanzang' in name:
   data=json.loads(path.read_text(encoding='utf-8-sig'))
   for entry in data['files']:
    for relocation in renames:
     if entry.get('path')==relocation['originalPath']:
      entry['path']=relocation['archivePath']
      if 'absolutePath' in entry:entry['absolutePath']=str(ROOT/entry['path'])
      assert entry['sha256']==relocation['sha256']
   data['historicalMetadataFilenameRelocations']=renames
   path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
  else:
   subprocess.run(['python','scripts/package_taomujianling_candidate.py','idle','owned'],cwd=ROOT,check=True)
  item['afterSha256']=sha(path)
 assert all(sha(path)==digest for path,digest in pinned.items())
 report=dict(recordedAtUTC=datetime.now(timezone.utc).isoformat(),
  scope='Own not-yet-user-approved preview descriptions and historical metadata filenames only. All raw before texts preserved; no new art, approval, frame, event, timing or source-generation change.',
  changes=changes,metadataFilenameRelocations=renames,
  protectedMedia=[dict(path=p.relative_to(ROOT).as_posix(),sha256=d) for p,d in sorted(pinned.items())],
  gameArtPixelsChanged=False,timingChanged=False,newImageCalls=0,newAcceptances=0,
  humanApprovedAssetsChanged=False,oldPreparedOverviewV20PreservedAsHistorical=True,
  nextActualReviewMustUseFreshOverview=True)
 (archive/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(dict(audit=BASE+'/report.json',changedTexts=len(changes),historicalRenames=len(renames),protectedMedia=len(pinned),newAcceptances=0)))

if __name__=='__main__':main()
