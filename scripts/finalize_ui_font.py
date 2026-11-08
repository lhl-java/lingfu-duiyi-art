"""Check actual TTF cmap12 coverage without installing additional dependencies."""
from pathlib import Path
from bisect import bisect_right
import struct,json
from continue_card_production import ROOT,read,write,rel,sha,stamp
record=read(ROOT/'delivery/fonts/font-license-and-selection.json');p=ROOT/record['fontFile'];data=p.read_bytes()
u16=lambda at:struct.unpack_from('>H',data,at)[0]
u32=lambda at:struct.unpack_from('>I',data,at)[0]
tables={}
for n in range(u16(4)):
    at=12+16*n;tables[data[at:at+4].decode('ascii')]=(u32(at+8),u32(at+12))
cmap=tables['cmap'][0];groups=[]
for n in range(u16(cmap+2)):
    offset=u32(cmap+4+n*8+4);at=cmap+offset
    if u16(at)==12:
        groups=[struct.unpack_from('>III',data,at+16+i*12) for i in range(u32(at+12))];break
if not groups:raise ValueError('No cmap12; inspect font before using another coverage method')
starts=[g[0] for g in groups]
def supported(c):
    cp=ord(c);at=bisect_right(starts,cp)-1
    return at>=0 and cp<=groups[at][1] and groups[at][2]+cp-groups[at][0]>0
inv=read(ROOT/'records/art-inventory.json');text=''.join(p.read_text(encoding='utf-8-sig') for p in (ROOT/'docs').glob('*.md'))
text+=''.join(i['name'] for i in inv['items'])+'0123456789+−%/《》【】（），。！？：；'
chars=sorted(set(c for c in text if '\u3400'<=c<='\u9fff' or c in '0123456789+−%/《》【】（），。！？：；'))
layout_chars=set()
for lp in (ROOT/'delivery/ui/screens').glob('*.layout.json'):
    for layer in read(lp).get('textLayers',[]):layout_chars.update(c for c in layer.get('text','') if not c.isspace())
chars=sorted(set(chars)|layout_chars)
missing=[c for c in chars if not supported(c)]
qa={'checkedAt':stamp(),'fontFile':record['fontFile'],'fontSha256':sha(p),'requiredDistinctCharacters':len(chars),
  'scope':'Current project docs, inventory names, selected punctuation and all actual exported UI layout text characters; not every possible player-entered Unicode name.',
  'missingCharacters':missing,'cmapFormat':12,'visualReview':'Actually viewed the generated 24–44px Chinese/digits/punctuation specimen; words and counters readable.',
  'preview':record['preview'],'licenseEvidence':'delivery/fonts/OFL.txt','upstreamCommit':record['upstreamCommit'],
  'unityValidation':'not_started','variableFontCompatibility':'Needs exact Unity/TMP import check next stage; not validated in engine.'}
write(ROOT/'qa/font-acceptance.json',qa)
if missing:raise ValueError('Missing glyphs: '+''.join(missing))
record['artAcceptance']='passed_font_provenance_cmap_and_readability_review_pending_unity';record['qaRecord']='qa/font-acceptance.json'
write(ROOT/'delivery/fonts/font-license-and-selection.json',record);write(ROOT/'records/font-source.json',record)
row=next(i for i in inv['items'] if i['id']=='font-001');formal=ROOT/row['formalOutputPath']
row.update({'production':'acquired_and_verified','artAcceptance':'accepted','sha256':sha(formal),
  'sourceDesignPath':record['fontFile'],'sourceRecord':'records/font-source.json','qaEvidence':['qa/font-acceptance.json',record['preview']],
  'unityValidation':'not_started','gaps':['待Unity/TMP变量字体导入与最终字重检查']})
for v in row['variants']:v.update({'production':'acquired_and_verified','artAcceptance':'accepted','sha256':sha(formal),
  'actualOutputPath':row['formalOutputPath'],'formalFileExists':True,'qaEvidence':['qa/font-acceptance.json'],'unityValidation':'not_started'})
inv['updatedAt']=stamp();write(ROOT/'records/art-inventory.json',inv)
(ROOT/'docs/ui-font.md').write_text('# 中文正文与数字字体\n\n'
 f'采用Noto Sans SC，来自Google Fonts官方仓库固定提交 `{record["upstreamCommit"]}`。原始TTF字节未修改，SHA256 `{sha(p)}`；下载文件与该提交Git blob SHA1逐一核对。正文建议字重400，标题600。\n\n'
 '正式TTF与完整OFL1.1版权许可位于 `delivery/fonts/`，不得删除随附许可。来源与文件哈希见 `font-license-and-selection.json`。此前Microsoft YaHei仅是系统预览渲染器，没有复制或分发系统字体。\n\n'
 f'实际查看24–44px中文与数字预览；cmap检查当前项目文档、资源名、数字标点及已导出UI布局实际文案共{len(chars)}种字符，无缺字。本范围不代表任意用户输入字符都覆盖。\n\n'
 '该文件是未修改的变量TTF。Unity/TMP实际导入、字体资产生成、所需字重及用户输入回退方案留待下一阶段验证。本阶段没有创建Unity字体资产。\n\n'
 f'[官方固定来源](https://github.com/google/fonts/tree/{record["upstreamCommit"]}/ofl/notosanssc) · [许可原文](https://github.com/google/fonts/blob/{record["upstreamCommit"]}/ofl/notosanssc/OFL.txt)\n',encoding='utf-8')
print(json.dumps({'charactersChecked':len(chars),'missing':missing,'fontAccepted':True,'unityValidated':False},ensure_ascii=False))
