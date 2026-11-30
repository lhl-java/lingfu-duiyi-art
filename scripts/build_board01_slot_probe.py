"""Technical fourteen-unit footprint probe, not a new gameplay/UI acceptance."""
import hashlib
import json
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]
DEST='previews/continuation-20261127/board01-native-tiles/slot-probe-v2'
QA='qa/continuation-20261127/board01-native-tiles/slot-probe-v2.json'
REFS='records/continuation-20261127/board01-native-tiles/slot-probe-reference-list-v2.md'
CLEAR=[325,248,1595,887]

def read(path):return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))
def sha(path):return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
def write(path,data):
    target=ROOT/path
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def main():
    assert not (ROOT/QA).exists()
    background='delivery/boards/board-01/candidates/background-native-tiles-v1.png'
    review=read('records/continuation-20261127/review-board01-layers-items.json')
    layers={entry['id']:entry for entry in review['boards']}
    order=[background]+[layers[f'board-01-{key}::default']['file'] for key in ['table','foreground','props']]
    canvas=Image.new('RGBA',(1920,1080))
    references=[]
    loaded={}
    for name in order:
        with Image.open(ROOT/name) as opened:
            assert opened.size==(1920,1080)
            picture=opened.convert('RGBA')
        canvas.alpha_composite(picture)
        loaded[name]=picture
        references.append(dict(path=name,sha256=sha(name),purpose='Existing candidate art pixels; props-front order is a proposed layout only.'))
    inventory=read('records/art-inventory.json')
    assert all(next(row for row in inventory['items'] if row['id']==f'card-collectible-f0{f}-minion-{n:02d}')['artAcceptance']=='accepted'
        for f in (1,2) for n in range(1,8))
    font_name='delivery/fonts/NotoSansSC-Variable.ttf'
    font=ImageFont.truetype(str(ROOT/font_name),18)
    references.append(dict(path=font_name,sha256=sha(font_name),purpose='Technical slot-label font only.'))
    slots=[]
    for side,faction,y in [('opponent',2,300),('player',1,570)]:
        for n in range(7):
            x=360+n*170
            rect=[x,y,160,182]
            assert CLEAR[0]<=x and CLEAR[1]<=y and x+160<=CLEAR[2] and y+182<=CLEAR[3]
            source=f'delivery/cards/field-portraits/collectible-f0{faction}-minion-{n+1:02d}.png'
            with Image.open(ROOT/source) as opened:
                portrait=opened.convert('RGBA')
                assert portrait.width>=160 and portrait.height>=160
                portrait.thumbnail((160,160),Image.Resampling.LANCZOS)
            canvas.alpha_composite(portrait,(x+(160-portrait.width)//2,y))
            draw=ImageDraw.Draw(canvas)
            draw.rectangle((x,y,x+159,y+181),outline='#18694f',width=1)
            label=f'{"敌" if side=="opponent" else "我"}{n+1} [160×182]'
            assert draw.textbbox((0,0),label,font=font)[2]<=144
            draw.text((x+8,y+158),label,font=font,fill='#163e35')
            counts={}
            for kind in ['foreground','props']:
                mask=loaded[layers[f'board-01-{kind}::default']['file']].getchannel('A').crop((x,y,x+160,y+182))
                counts[kind+'AlphaAbove0']=sum(mask.histogram()[1:])
                assert counts[kind+'AlphaAbove0']==0
            slots.append(dict(side=side,slot=n+1,rectangleXYWH=rect,file=source,sha256=sha(source),occlusionCounts=counts))
            references.append(dict(path=source,sha256=sha(source),purpose='Accepted static card portrait downsampled to a160px representative unit; no character motion is implied.'))
    path=f'{DEST}/fourteen-unit-1920.png'
    (ROOT/path).parent.mkdir(parents=True,exist_ok=True)
    canvas.convert('RGB').save(ROOT/path)
    small=f'{DEST}/fourteen-unit-960.png'
    canvas.convert('RGB').resize((960,540),Image.Resampling.LANCZOS).save(ROOT/small)
    for name,scale in [(path,1),(small,.5)]:
        write(name+'.processing.json',dict(file=name,sha256=sha(name),canvas=[int(1920*scale),int(1080*scale)],
            operation='technical_static_unit_footprint_probe_not_painted_art_or_runtime_UI',derivedFrom=references,
            originalSourceFilesModified=False,sceneLayerScaleBeforePreview=1,
            portraitDownsamplingForProbe=True,unitPortraitPreviewScaleAtMost1=True,technicalPreviewScale=scale,
            technicalRectanglesAndLabelsOnly=True,newAiCalls=0,userReviewConfirmed=False))
    warnings=['Slot coordinates are a reversible art-space proposal, not copied from or verified in a game client.',
        'This proves only fourteen static160x182 footprints fit the fixed clear rectangle without props/foreground alpha occlusion.',
        'Heroes, ten-card hand, relic/qi panels, readable statistics, drag/target hitboxes, combat motion bounds and all UI states are unvalidated.',
        'Original art/native-size and two-tile seam warnings remain; whole-board and visual acceptance are not granted.']
    write(QA,dict(recordedAt=datetime.now(timezone.utc).isoformat(),canvas=[1920,1080],fixedClearRect=CLEAR,
        unitRows=2,unitsPerRow=7,unitFootprintSize=[160,182],slots=slots,drawOrder=order,
        geometricFootprintFitVerified=True,foregroundAndPropsOcclusionPixels=0,
        file=path,sha256=sha(path),technicalPreview=small,technicalPreviewSha256=sha(small),
        userReviewConfirmed=False,visualApprovalGranted=False,clientSlotValidation='not_started',
        wholeBoardComplete=False,acceptedBoardCountIncrement=0,warnings=warnings))
    lines=['# 棋盘01十四静态槽位技术图：参考图', '',
        f'成图：`{ROOT/path}`；缩略技术图：`{ROOT/small}`。本次没有AI生成或编辑，只叠放已存在像素和技术框/标签。',
        '用于检查两行各7个160×182静态足迹；不代表正式UI、人物动作、用户通过或实际客户端验证。','',
        '两张技术图实际使用同一组直接像素/文字输入：','']
    lines += [f'- `{ROOT/entry["path"]}` — {entry["purpose"]}' for entry in references]
    lines += ['', '各原生绘画的实际AI参考与用途：',
        f'- `{ROOT/"records/continuation-20261127/board01-native-tiles/export-reference-list-v1.md"}`',
        f'- `{ROOT/"records/continuation-20261127/board01-layers-reference-list-resume.md"}`',
        '没有使用参考拼图，也没有把本技术图送入图像生成。']
    (ROOT/REFS).write_text('\n'.join(lines)+'\n',encoding='utf-8')
    html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>棋盘01·十四槽位技术探查</title><style>body{max-width:1440px;margin:auto;padding:24px;background:#eee6d4;color:#163e35;font:16px/1.7 system-ui}img{width:100%;height:auto}a{color:#17634e}</style><h1>棋盘01 · 十四静态槽位技术探查</h1><p>两行各7个160×182静态足迹均在固定净空矩形内，前景/摆件遮挡像素为0。绿色框和编号仅为技术标记，没有生成新绘画。卡内肖像已通过，整棋盘仍待审。</p><p>坐标为1920画布中的建议布局，未读取实际客户端；英雄、十张手牌、法器/灵气、数值文字、拖拽/选目标范围、动作包围盒及完整UI尚未验证。本图不能证明这些都已完成。</p><img src="fourteen-unit-1920.png" alt="十四个静态槽位技术图"><p><a href="../../../../'''+QA+'''">几何与遮挡检查</a> · <a href="../../../../'''+REFS+'''">参考图绝对路径和用途</a></p></html>'''
    (ROOT/f'{DEST}/index.html').write_text(html,encoding='utf-8')
    print(json.dumps(dict(page=f'{DEST}/index.html',slots=14,occlusionPixels=0,wholeBoardComplete=False)))

if __name__=='__main__':main()
