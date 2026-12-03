"""Derive actor-specific technical helpers from a pinned saved code snapshot."""
import ast
import hashlib
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = '23a28e373d525870bc2a073d26b6caae26573eaa'
REPLACEMENTS = {
    'collectible-f01-minion-05': 'collectible-f01-minion-06',
    'taomujianling': 'guiyanjianshi',
    'TaoMuJianLing': 'GuiYanJianShi',
    '桃木剑灵': '归雁剑士',
    'peachwood': 'travelling-swordsman',
    'viewer-left-log-foot': 'viewer-left-boot',
    'viewer-right-log-foot': 'viewer-right-boot',
    '请检查桃木剑身、卷云护手下的圆脸与玉色眼、柄顶桃花、两条桃枝手臂、玉饰红穗与青色丝带、两只圆木足，以及枝花体积与回环节奏。':
        '请检查年轻男性剑士的棕色高马尾、玉饰与浅青发带、云纹围巾、绿色短袍、象牙色云纹挎包、背部蓝灰铺盖卷，以及左髋唯一入鞘佩剑。右手始终抓挎包带，待机和受击时不拔剑。',
    '独立木足根[574.25,1208]→[619.25,1253]': '独立靴底根[630.5,1221]→[675.5,1266]',
    '木剑体尖端不是脚底。': '剑鞘、流苏和衣袍尖端不是脚底。',
    '1:1木足grid': '1:1靴底grid',
    'Fixed native log-foot-only regions. The two round peachwood log feet define support; the pointed wooden sword body, blossoms, branch tips, ribbons and tassels are excluded from ground. Bottom7px contour proxies are observations, not permission to align or transform artwork. Frozen metadata root uses this character bottom6px support measurement.':
        'Fixed native boot-only regions. The travelling swordsman stands on two jade-gold boots; sword sheath, bag tassels, scarf and robe are excluded from ground. Bottom7px contour proxies are observations, never permission to align or transform artwork. The frozen root uses this actor bottom6px support measurement.',
}


class Adapt(ast.NodeTransformer):
    def visit_Constant(self, node):
        if isinstance(node.value, str):
            for before, after in sorted(REPLACEMENTS.items(), key=lambda pair: -len(pair[0])):
                node.value = node.value.replace(before, after)
        return node

    def visit_List(self, node):
        node = self.generic_visit(node)
        if all(isinstance(v, ast.Constant) for v in node.elts):
            vals = tuple(v.value for v in node.elts)
            new = {(619.25, 1253): (675.5, 1266), (574.25, 1208): (630.5, 1221)}.get(vals)
            if new:
                node.elts = [ast.Constant(value=v) for v in new]
        return node

    def visit_Tuple(self, node):
        node = self.generic_visit(node)
        if all(isinstance(v, ast.Constant) for v in node.elts):
            vals = tuple(v.value for v in node.elts)
            new = {
                (360, 1060, 540, 1250): (390, 1060, 550, 1250),
                (610, 1060, 800, 1250): (640, 1060, 870, 1250),
                (1208, '#c24938'): (1221, '#c24938'),
                (1208, '#7964ad'): (1202, '#7964ad'),
            }.get(vals)
            if new:
                node.elts = [ast.Constant(value=v) for v in new]
        return node


def main():
    output = ROOT / 'records/continuation-20261127/guiyanjianshi-helper-derivation.json'
    assert not output.exists(), 'Derive once; do not overwrite provenance.'
    records = []
    for template in ['capture_{actor}_native.py', 'package_{actor}_candidate.py',
                     'record_{actor}_observation.py', 'write_{actor}_handoff.py',
                     'verify_{actor}_candidate.py']:
        src = 'scripts/' + template.format(actor='taomujianling')
        dest = ROOT / 'scripts' / template.format(actor='guiyanjianshi')
        raw = subprocess.check_output(['git', 'show', BASE + ':' + src], cwd=ROOT,
                                      env={**os.environ, 'GIT_OPTIONAL_LOCKS': '0'})
        tree = Adapt().visit(ast.parse(raw.decode('utf-8')))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                node.module = node.module.replace('taomujianling', 'guiyanjianshi')
        code = ast.unparse(ast.fix_missing_locations(tree)) + '\n'
        ast.parse(code)
        for forbidden in ['taomujianling', '桃木', '574.25', '619.25', '1208', '1253', 'peachwood', 'log feet', 'log-foot']:
            assert forbidden not in code, (dest, forbidden)
        if dest.exists():
            assert dest.read_text(encoding='utf-8') == code, 'Never overwrite a differing helper.'
        else:
            dest.write_text(code, encoding='utf-8')
        records.append(dict(input=src, inputCommit=BASE, inputSha256=hashlib.sha256(raw).hexdigest(),
                            output=dest.relative_to(ROOT).as_posix(), outputSha256=hashlib.sha256(dest.read_bytes()).hexdigest()))
    output.write_text(json.dumps(dict(scope='Technical actor-specific capture/QA/packing code only; no image creation, pose transforms or acceptance.',
                                      sources=records, newImageCalls=0, newAcceptances=0), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(derivedHelpers=len(records), newImageCalls=0)))


if __name__ == '__main__':
    main()
