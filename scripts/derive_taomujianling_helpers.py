"""Adapt technical packing helpers to peachwood anatomy; no image manipulation."""
import ast
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OLD='sunwukong';NEW='taomujianling'
REPLACE={
 'classic-xiyou-sunwukong':'collectible-f01-minion-05',
 'classic-expansion-20261129/sunwukong-master-v1/source.png':'art/characters/collectible-f01-minion-05-master-v1.png',
 'classic-expansion-20261129/sunwukong-master-v1/master.png':'delivery/characters/collectible-f01-minion-05/master.png',
 'SunWuKong':'TaoMuJianLing','孙悟空':'桃木剑灵','sunwukong':NEW,
 'viewer-left-boot':'viewer-left-log-foot','viewer-right-shoe':'viewer-right-log-foot',
 '-native-boot-grid':'-native-foot-grid'}
ROOTS={(682.0,1241):(619.25,1253),(637.0,1196):(574.25,1208)}
ROIS={(400,1060,570,1245):(360,1060,540,1250),(690,1060,910,1245):(610,1060,800,1250)}

class Adapt(ast.NodeTransformer):
 def visit_Constant(self,node):
  if isinstance(node.value,str):
   for before,after in REPLACE.items():node.value=node.value.replace(before,after)
  return node
 def visit_List(self,node):
  node=self.generic_visit(node)
  if all(isinstance(v,ast.Constant) for v in node.elts):
   values=tuple(v.value for v in node.elts)
   if values in ROOTS:node.elts=[ast.Constant(value=v) for v in ROOTS[values]]
   elif values==('gather','prepare','present','reveal','recover','ready'):node.elts[4]=ast.Constant(value='collect')
  return node
 def visit_Tuple(self,node):
  node=self.generic_visit(node)
  if all(isinstance(v,ast.Constant) for v in node.elts):
   values=tuple(v.value for v in node.elts)
   if values in ROIS:node.elts=[ast.Constant(value=v) for v in ROIS[values]]
   elif values in [(1196,'#c24938'),(1187,'#7964ad')]:node.elts[0]=ast.Constant(value=1208)
  return node

def main():
 records=[]
 for template in ['package_{actor}_candidate.py','record_{actor}_observation.py','write_{actor}_handoff.py','verify_{actor}_candidate.py']:
  src=ROOT/'scripts'/template.format(actor=OLD);dest=ROOT/'scripts'/template.format(actor=NEW)
  assert not dest.exists()
  tree=Adapt().visit(ast.parse(src.read_text(encoding='utf-8')))
  # Imports are identifiers rather than string constants.
  for node in ast.walk(tree):
   if isinstance(node,ast.ImportFrom) and node.module:node.module=node.module.replace(OLD,NEW)
  code=ast.unparse(ast.fix_missing_locations(tree))+'\n';ast.parse(code)
  dest.write_text(code,encoding='utf-8')
  records.append(dict(input=src.relative_to(ROOT).as_posix(),inputSha256=hashlib.sha256(src.read_bytes()).hexdigest(),output=dest.relative_to(ROOT).as_posix(),outputSha256=hashlib.sha256(dest.read_bytes()).hexdigest()))
 name=ROOT/'records/continuation-20261127/taomujianling-helper-derivation.json';assert not name.exists()
 name.write_text(json.dumps(dict(scope='Technical packing/verification code adaptation only; no image generation or artwork edit.',sources=records,newImageCalls=0,newAcceptances=0),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(dict(derivedHelpers=len(records),newImageCalls=0)))

if __name__=='__main__':main()
