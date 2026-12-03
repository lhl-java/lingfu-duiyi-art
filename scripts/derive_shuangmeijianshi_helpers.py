"""Derive only the elderly female sword teacher technical helpers from local pinned inputs."""
import ast,hashlib,json
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
REPLACEMENTS={
 'collectible-f01-minion-06':'collectible-f01-minion-07',
 'guiyanjianshi':'shuangmeijianshi','GuiYanJianShi':'ShuangMeiJianShi','归雁剑士':'霜眉剑师',
 'travelling-swordsman':'elderly-female-swordteacher',
 '独立靴底根[630.5,1221]→[675.5,1266]':'独立靴底根[677.5,1225]→[722.5,1270]',
 '请检查年轻男性剑士的棕色高马尾、玉饰与浅青发带、云纹围巾、绿色短袍、象牙色云纹挎包、背部蓝灰铺盖卷，以及左髋唯一入鞘佩剑。右手始终抓挎包带，待机和受击时不拔剑。':'请检查白发白眉、圆润皱纹脸的老太太身份，保持无胡子；玉色与象牙金纹衣袍及厚毛领、白发髻玉金发饰、两只低靴，以及双手叠握画面左前唯一黑金入鞘剑。攻击仅带鞘教习轻点，不拔刀、不变男性或年轻女孩。',
 'Fixed native boot-only regions. The travelling swordsman stands on two jade-gold boots; sword sheath, bag tassels, scarf and robe are excluded from ground. Bottom7px contour proxies are observations, never permission to align or transform artwork. The frozen root uses this actor bottom6px support measurement.':'Fixed native boot-only regions of the elderly female grandmother sword teacher. Her two low dark-jade boots define support; sheathed sword point, taiji charm, jade tassels, fur and robe are excluded from ground. Bottom7px contour proxies are observations, never permission to align or transform artwork. Frozen root uses this actor bottom6px support measurement.',
 'Inspect/package GuiYanJianShi attack and exit native candidates; never grants acceptance.':'Inspect/package ShuangMeiJianShi five native action candidates; never grants acceptance.'
}
class Adapt(ast.NodeTransformer):
 def visit_Constant(self,node):
  if isinstance(node.value,str):
   for a,b in sorted(REPLACEMENTS.items(),key=lambda x:-len(x[0])):node.value=node.value.replace(a,b)
  return node
 def visit_List(self,node):
  node=self.generic_visit(node)
  if all(isinstance(x,ast.Constant) for x in node.elts):
   vals=tuple(x.value for x in node.elts);new={(630.5,1221):(677.5,1225),(675.5,1266):(722.5,1270)}.get(vals)
   if new:node.elts=[ast.Constant(value=v) for v in new]
  return node
 def visit_Tuple(self,node):
  node=self.generic_visit(node)
  if all(isinstance(x,ast.Constant) for x in node.elts):
   vals=tuple(x.value for x in node.elts);new={(390,1060,550,1250):(515,1100,650,1250),(640,1060,870,1250):(725,1100,890,1250),(1221,'#c24938'):(1225,'#c24938'),(1202,'#7964ad'):(1211,'#7964ad')}.get(vals)
   if new:node.elts=[ast.Constant(value=v) for v in new]
  return node
rows=[]
for template in ['capture_{actor}_native.py','package_{actor}_candidate.py','record_{actor}_observation.py','write_{actor}_handoff.py','verify_{actor}_candidate.py']:
 src=ROOT/'scripts'/template.format(actor='guiyanjianshi');dest=ROOT/'scripts'/template.format(actor='shuangmeijianshi');raw=src.read_bytes();assert not dest.exists()
 tree=Adapt().visit(ast.parse(raw.decode('utf-8')))
 for n in ast.walk(tree):
  if isinstance(n,ast.ImportFrom) and n.module:n.module=n.module.replace('guiyanjianshi','shuangmeijianshi')
 out=ast.unparse(ast.fix_missing_locations(tree))+'\n';ast.parse(out)
 for bad in ['guiyanjianshi','GuiYanJianShi','归雁','collectible-f01-minion-06','630.5','675.5','1221','1266','1202','travelling','年轻男性','棕色高马尾','挎包','铺盖卷','桃木','taomujianling','sunwukong','孙悟空']:
  assert bad not in out,(str(dest),bad)
 dest.write_text(out,encoding='utf-8');rows.append(dict(input=src.relative_to(ROOT).as_posix(),inputSHA256=hashlib.sha256(raw).hexdigest(),output=dest.relative_to(ROOT).as_posix(),outputSHA256=hashlib.sha256(dest.read_bytes()).hexdigest()))
r=ROOT/'records/continuation-20261127/shuangmeijianshi-helper-derivation.json';assert not r.exists();r.write_text(json.dumps(dict(entityId='collectible-f01-minion-07',recordedAt=datetime.now(timezone.utc).isoformat(),scope='Only five dedicated technical helpers; local inputs read without Git and not modified. All actor identity/caption/caveat/roots/ROIs/imports adapted and scanned.',sources=rows,newImageCalls=0,newAcceptances=0),ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(helpers=len(rows),record=str(r),oldActorResidualScanPassed=True)))
