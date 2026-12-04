"""Assemble two genuine native scene tiles at 1:1; no painted or enlarged pixels."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
REC = ROOT / 'records/continuation-20261204/scene01-native-tiles'
QA = ROOT / 'qa/continuation-20261204/scene01-native-tiles'
PREVIEW = ROOT / 'previews/continuation-20261204/scene01-native-tiles'
OUT = ROOT / 'delivery/scenes/login/candidates/background-native-tiles-20261204-v1.png'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    assert not path.exists()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    assert not OUT.exists()
    sources = [ROOT / f'art/scenes/scene-01-native-tiles/{side}-v1.png' for side in ('left', 'right')]
    images = []
    for path in sources:
        with Image.open(path) as im:
            assert im.size == (1254, 1254) and im.mode == 'RGB'
            im.load()
            images.append(im.crop((0, 87, 1254, 1167)))
    left = Image.new('RGB', (1920, 1080)); left.paste(images[0], (0, 0))
    right = Image.new('RGB', (1920, 1080)); right.paste(images[1], (666, 0))
    # A documented alpha transition only in genuine low-detail native overlap.
    # Both originals remain intact; no painting, resizing or geometry changes.
    row = [0 if x <= 666 else 255 if x >= 1253 else round((x - 666) * 255 / 587) for x in range(1920)]
    mask = Image.new('L', (1920, 1080)); mask.putdata(row * 1080)
    assembled = Image.composite(right, left, mask)
    OUT.parent.mkdir(parents=True, exist_ok=True); assembled.save(OUT)
    QA.mkdir(parents=True, exist_ok=True); PREVIEW.mkdir(parents=True, exist_ok=True)
    mask.save(QA / 'native-overlap-mask.png')
    assembled.resize((960, 540), Image.Resampling.LANCZOS).save(PREVIEW / 'background-960.png')
    assembled.crop((626, 0, 1294, 1080)).save(PREVIEW / 'overlap-native-1to1.png')
    rows = []
    md = ['# scene-01 逐图实际参考与原生拼装', '', '完整候选：' + str(OUT),
          '1920×1080，由两张1254×1254原生画作按1:1裁切拼装；非单张1920原生生图。',
          '两图均裁切[0,87,1254,1167]；左置[0,0]，右置[666,0]，仅原生重叠区用固定alpha过渡。未放大、重画或复制建筑。', '']
    for side, path in zip(('left', 'right'), sources):
        gen = json.loads(path.with_suffix('.png.generation.json').read_text(encoding='utf-8-sig'))
        assert sha(path) == gen['sha256']
        rows.append(dict(side=side, source=path.relative_to(ROOT).as_posix(),
            absolutePath=str(path), sha256=sha(path), crop=[0,87,1254,1167],
            offset=[0 if side == 'left' else 666, 0], scale=1,
            generationRecord=path.with_suffix('.png.generation.json').relative_to(ROOT).as_posix(),
            actualReferences=gen['references']))
        md += ['## ' + side + '-v1.png', '成图：' + str(path)]
        for ref in gen['references']:
            md += ['- ' + ref['absolutePath'] + '：' + ref['purpose'] + '；SHA256 ' + ref['sha256']]
    (REC / 'reference-list.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    record = dict(schema='lingfu-duiyi.scene01-native-assembly.v1',
        recordedAt=datetime.now(timezone.utc).isoformat(),assetId='scene-01',
        file=OUT.relative_to(ROOT).as_posix(),sha256=sha(OUT),canvas=[1920,1080],mode='RGB',
        sources=rows,single1920NativeImage=False,sourceScale=1,sourceFilesUnchanged=True,
        operation='native_1to1_crop_and_fixed_alpha_crossfade_of_two_genuine_painted_tiles',
        transitionCanvasX=[666,1253],transitionMask=str(QA / 'native-overlap-mask.png'),
        transitionMaskSHA256=sha(QA / 'native-overlap-mask.png'),
        userVisualReviewPending=True,artAcceptance='candidate_pending_user_review',
        sceneAssemblyMethodPresentedForVisualReview=True,unityValidation='not_started',releaseReady=False)
    write(REC / 'assembly-v1.json', record)
    write(OUT.with_suffix('.png.processing.json'), record)
    write(QA / 'assembly-v1.json', dict(canvas=[1920,1080],opaque=True,
        noSourceUpscale=True,noSourceGeometryTransform=True,sourceSHA256Verified=True,
        allSourcePixelsActuallyGenerated=True,errors=[],
        warnings=['1920候选由两原生图块1:1组成，含固定alpha衔接；画面与场景拼装方案一并待人审',
                  '尚未替换正式登录UI或验证Unity；中央标题/菜单可读性需实际客户端再验']))
    html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>登录仙山牌亭候选</title><style>body{font:17px system-ui;background:#eee6d4;color:#143d36;margin:24px;line-height:1.6}img{max-width:100%}.native{max-width:none}</style><h1>scene-01 登录仙山牌亭</h1><p>1920×1080候选，2张1254原生图按1:1裁切拼装，固定alpha过渡，不放大像素；道家Q版，青玉、象牙、金色和小红灯笼。整幅画面与场景拼装方案待审核，UI文字/菜单不烘焙进背景，Unity未验。</p><p><a href="../../../delivery/scenes/login/candidates/background-native-tiles-20261204-v1.png">完整1920 PNG</a> · <a href="../../../records/continuation-20261204/scene01-native-tiles/reference-list.md">逐图实际参考绝对路径与用途</a></p><img src="background-960.png"><h2>重叠区1:1原生检查</h2><img class="native" src="overlap-native-1to1.png"></html>'''
    (PREVIEW / 'index.html').write_text(html, encoding='utf-8')
    print(json.dumps({'candidate':record['file'],'canvas':[1920,1080],'sources':2,'sourceScale':1,'errors':0,'accepted':False}))


if __name__ == '__main__':
    main()
