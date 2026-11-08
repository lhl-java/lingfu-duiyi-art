"""Fetch an unmodified OFL Chinese font from a pinned official Google Fonts commit."""
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import quote
import json,hashlib
from PIL import Image,ImageDraw,ImageFont
from continue_card_production import ROOT,read,write,rel,sha,stamp
def fetch(url):
    with urlopen(Request(url,headers={'User-Agent':'Lingfu-Duiyi-Art-Provenance/1.0'}),timeout=45) as r:return r.read()
commit=json.loads(fetch('https://api.github.com/repos/google/fonts/commits/main'))['sha']
listing=json.loads(fetch('https://api.github.com/repos/google/fonts/contents/ofl/notosanssc?ref='+commit))
by_name={x['name']:x for x in listing}
out=ROOT/'delivery/fonts';out.mkdir(parents=True,exist_ok=True);sources=[]
for name,local in [('NotoSansSC[wght].ttf','NotoSansSC-Variable.ttf'),('OFL.txt','OFL.txt'),('METADATA.pb','upstream-METADATA.pb')]:
    meta=by_name[name];url='https://raw.githubusercontent.com/google/fonts/'+commit+'/ofl/notosanssc/'+quote(name,safe='')
    p=out/local
    cached=p.read_bytes() if p.exists() else b''
    cached_blob=hashlib.sha1(b'blob '+str(len(cached)).encode()+b'\0'+cached).hexdigest()
    data=cached if cached_blob==meta['sha'] else fetch(url)
    blob=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    if blob!=meta['sha']:raise ValueError('Upstream Git blob mismatch '+name)
    if cached_blob!=meta['sha']:p.write_bytes(data)
    sources.append({'file':rel(p),'upstreamPath':'ofl/notosanssc/'+name,'url':url,
      'repositoryCommit':commit,'upstreamGitBlobSha1':blob,'sha256':sha(p),'bytes':len(data),'unmodifiedBytes':True})
fontpath=out/'NotoSansSC-Variable.ttf'
if fontpath.read_bytes()[:4]!=b'\x00\x01\x00\x00':raise ValueError('Not a real TTF')
font=ImageFont.truetype(str(fontpath),28);axes=font.get_variation_axes()
axes=[{k:(v.decode('utf-8') if isinstance(v,bytes) else v) for k,v in axis.items()} for axis in axes]
if axes:font.set_variation_by_axes([400])
preview=Image.new('RGB',(1400,740),'#eee6d4');draw=ImageDraw.Draw(preview)
lines=[('灵符对弈 · 中文正文与数字',44),('沈青岚  苏小铃  胡百草  剑修  符师  丹修',32),
 ('召唤时，获得1点护身。使一个友方灵侍获得+2攻击。',28),('卡组必须恰好包含30张卡，普通卡最多携带2张。',28),
 ('等待对手 · 匹配成功 · 灵气不足 · 已领取 · 连接恢复',24),('0123456789  0/30  10/10  +2  −1  9999  100%',32),
 ('《用户协议》【法术】（已拥有）！？：；，。',26),('24px：长卡名与说明的实际可读性检查，禁止把正文烘焙到底板。',24)]
y=32
for text,size in lines:
    f=ImageFont.truetype(str(fontpath),size)
    if f.get_variation_axes():f.set_variation_by_axes([600 if size>=40 else 400])
    draw.text((40,y),text,font=f,fill='#214d42');y+=75 if size>=40 else 68
dest=ROOT/'previews/ui/font-legibility.png';dest.parent.mkdir(parents=True,exist_ok=True);preview.save(dest)
record={'game':'灵符对弈','selectedFont':'Noto Sans SC','fontFile':rel(fontpath),'licenseFile':'delivery/fonts/OFL.txt',
  'upstreamRepository':'https://github.com/google/fonts','upstreamCommit':commit,'license':'SIL Open Font License 1.1',
  'sourceFiles':sources,'verifiedAt':stamp(),'variationAxes':axes,'sourceFileUnmodified':True,
  'preview':rel(dest),'fontUsedByPreviousPreviews':'Microsoft YaHei was OS preview renderer only and is not redistributed.',
  'layoutRecommendations':{'headingPx':[42,56],'bodyPx':[24,28],'auxiliaryPx':[20,22],'numberPx':[32,48]},
  'artAcceptance':'pending_actual_legibility_preview_review','unityValidation':'not_started',
  'unityNote':'Unmodified variable TTF supplied. Exact Unity/TMP variable-font import behavior and desired weight selection must be verified next stage; no Unity font asset has been created.'}
write(out/'font-license-and-selection.json',record)
write(Path(str(dest)+'.processing.json'),{'operation':'font_legibility_raster_preview','newImageGeneration':False,
  'derivedFrom':[{'path':rel(fontpath),'sha256':sha(fontpath)}],'sha256':sha(dest),'formalAsset':False})
write(ROOT/'records/font-source.json',record)
print(json.dumps({'commit':commit,'fontBytes':fontpath.stat().st_size,'fontSha256':sha(fontpath),'variationAxes':axes,'preview':rel(dest)},ensure_ascii=False))
