"""Prepare/capture actual built-in image calls for Tingfeng's four idle poses."""
import argparse
import hashlib
import json
import shutil
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
EID='collectible-f01-minion-01'
MASTER='art/characters/collectible-f01-minion-01-master-v1.png'
ART=f'animations/{EID}/front3q/idle/source'
RECORDS='records/continuation-20261127/tingfeng-idle'
PROMPTS='prompts/continuation-20261127/tingfeng-idle'
PHASES=['neutral','inhale','blink','settle']

def now():return datetime.now(timezone.utc).isoformat()
def sha(name):return hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
def read(name):return json.loads((ROOT/name).read_text(encoding='utf-8-sig'))
def write_new(name,data):
    path=ROOT/name
    assert not path.exists(),f'Preserve existing {name}'
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def reference_list(frame,record):
    name=f'{RECORDS}/frame-{frame:02d}-v1-references.md'
    path=ROOT/name
    assert not path.exists()
    lines=[f'# 听风剑童待机第{frame}帧：实际参考图','',f'成图：`{ROOT/record["file"]}`。真实builtin图像生成，尚待动作视觉审核。','']
    lines += [f'- `{ref["absolutePath"]}` — {ref["role"]}' for ref in record['references']]
    lines += ['', '每张均在这次生成前实际打开，并以 referenced_image_paths 实际输入。没有参考拼图。']
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return name

def prepare(frame):
    rows=read('records/art-inventory.json')['items']
    row=next(r for r in rows if r['id']=='master-'+EID)
    assert row['artAcceptance']=='accepted' and row['sourceDesignPath']==MASTER
    refs=[dict(path=MASTER,absolutePath=str(ROOT/MASTER),sha256=sha(MASTER),
        role='Accepted same-character native full-body master: identity, Daoist Q proportions, costume and single wooden sword/handedness; primary authority.',
        inputImageIndex=1,actuallyViewedBeforeCall=True,actuallyAttached=True,approval='user_accepted_master')]
    if frame>1:
        first=f'{ART}/frame-01-v1.png'
        refs.append(dict(path=first,absolutePath=str(ROOT/first),sha256=sha(first),
            role='Actual unapproved idle frame1 candidate, secondary pose/camera/native registration continuity only. Not a passed master.',
            inputImageIndex=2,actuallyViewedBeforeCall=True,actuallyAttached=True,approval='candidate_not_user_approved'))
    motion=[
        'Frame1 NEUTRAL: redraw the accepted stance as a relaxed attentive idle keypose. Both eyes open, friendly small open-mouth smile. Knees remain bent, both hands clasp the single wooden sword grip at lower-right, blade points down-right. Keep breathing at its low/rest phase; full head/sword/boots visible.',
        'Frame2 INHALE: genuinely redraw a small breathing intake, gently lifting the chest/shoulders and slightly opening elbows/robe sleeves by a few native pixels. Keep the same planted boot positions, native character scale, head angle and double-hand wooden-sword grip. Both eyes stay open; do not turn or swing the sword.',
        'Frame3 BLINK: genuinely redraw eyelids naturally CLOSED in a friendly blink at the breathing high phase. Same cheerful face identity, same camera, planted feet, sword/hand position, head size and costume. Do not duplicate or transform frame1; draw the eyelids, cheeks and subtle breathing cloth state independently.',
        'Frame4 SETTLE: genuinely redraw eyes reopening and a gentle exhale/shoulder settling toward the neutral stance of frame1, with a tiny distinct cloth/ribbon relaxation. It will loop forward4->1. Keep feet, body scale, camera, two-hand sword grip and blade direction stable; not a copied frame1.'
    ][frame-1]
    prompt=f'''Use case: stylized-concept
Purpose: original Daoist Q-version card game 灵符对弈, 听风剑童 full-body IDLE animation, independent keypose {frame}/4 ({PHASES[frame-1]}). One1254x1254 RGBA illustration only, truly transparent background.
Reference roles: Image1 is the USER-ACCEPTED native full-body identity master. {'Image2 is the actual first idle candidate, NOT user-approved, for exact same camera/stance/native registration.' if frame>1 else 'There are no other input images.'}
IDENTITY LOCK: youthful happy Daoist Q sword-child, large rounded head with brown hair high messy bun, golden cloud headband and two long golden trailing ribbons to image-right, jade-green and ivory robe with warm gold cloud embroidery, ivory puffed trousers, jade/gold boots. Exactly one short PEACHWOOD SWORD, warm honey-brown carved wood with gold cloud guard and a red tassel at the hilt, both hands on the same grip. No silver/metal blade, no bamboo hat or basket from other characters, no new equipment. Preserve all original left/right orientation, anatomy, head/body ratio, viewpoint, colors and painted materials.
POSE: {motion}
REGISTRATION: preserve the1254 square native composition. Do not enlarge or center-fit the character; keep the complete full-body silhouette at the same coordinates and scale as Image1. Keep the wider bent-knee stance and the differing perspective of its two boots, rather than flattening them onto a fake equal baseline. Only local breathing/eyelid/cloth drawing changes, not whole-image movement. Maintain generous clear space around the sword tip, ribbons, hair and boots; no clipping.
STYLE: cohesive polished hand-painted Daoist chibi fantasy, warm ivory/jade/gold, soft expressive face, readable clean folds. Match the accepted original, not any modern game or Three Kingdoms11 costume. Original full-body drawing, not portrait/card art.
EXCLUDE: any background, floor, ground shadow, fog, haze, glow cloud, particles, skill effect, checkerboard, panel, frame, contact sheet, duplicate character, second weapon, text, numbers, logo, watermark. Keep native transparency. Do not animate by transforming/reversing/repeating a still; draw this keypose independently.
TECHNICAL: request1254x1254 native transparent RGBA PNG. Actual host size/model/quality will be recorded honestly; no upscaling or per-frame fitting after generation.'''
    name=f'{PROMPTS}/frame-{frame:02d}-{PHASES[frame-1]}-v1.txt'
    p=ROOT/name;assert not p.exists();p.parent.mkdir(parents=True,exist_ok=True);p.write_text(prompt+'\n',encoding='utf-8')
    params=dict(prompt=prompt,referenced_image_paths=[r['absolutePath'] for r in refs],transparent_background=True)
    record=dict(schema='lingfu-duiyi.tingfeng-idle-invocation.v1',preparedAt=now(),entityId=EID,actionId='idle',frame=frame,phase=PHASES[frame-1],
        prompt=name,promptSha256=sha(name),submittedParameters=params,references=refs,tool='image_gen.imagegen',route='builtin',art_source='host_image',
        requestedNativeSize=[1254,1254],actualModel=None,actualQuality=None,sourceScale=1,status='prepared_not_generated',userReviewConfirmed=False)
    write_new(f'{RECORDS}/frame-{frame:02d}-v1-invocation.json',record)
    print(json.dumps(params,ensure_ascii=False))

def adopt(frame,host_path,receipt):
    source=Path(host_path).resolve()
    assert source.is_file() and source.is_relative_to(Path(r'C:\Users\luyua\.codex\generated_images').resolve())
    name=f'{ART}/frame-{frame:02d}-v1.png'
    assert not (ROOT/name).exists()
    (ROOT/name).parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(source,ROOT/name)
    rec=f'{RECORDS}/frame-{frame:02d}-v1-tool-receipt.json'
    write_new(rec,read(receipt))
    with Image.open(ROOT/name) as im:
        im.load();native=list(im.size);mode=im.mode
        alpha=list(im.getchannel('A').getextrema()) if 'A' in im.getbands() else None
        metadata=list(im.info)
    record=read(f'{RECORDS}/frame-{frame:02d}-v1-invocation.json')
    record.update(schema='lingfu-duiyi.tingfeng-idle-generation.v1',file=name,sha256=sha(name),nativeSize=native,width=native[0],height=native[1],mode=mode,
        alphaExtrema=alpha,imageMetadataKeys=metadata,receipt=rec,returnedNativePath=str(source),recordedAt=now(),sourceByteCopy=True,
        nativeSourceManipulation='none; original returned bytes copied unchanged',hostOriginalPreserved=True,resultId=source.stem,
        actualModel=None,actualQuality=None,status='candidate_pending_user_review',userReviewConfirmed=False)
    write_new(name+'.generation.json',record)
    refs_name=reference_list(frame,record)
    print(json.dumps(dict(file=name,sha256=record['sha256'],nativeSize=native,mode=mode,alphaExtrema=alpha)))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['prepare','adopt','refs']);p.add_argument('frame',type=int,choices=[1,2,3,4]);p.add_argument('--host-path');p.add_argument('--receipt');a=p.parse_args()
    if a.mode=='prepare':prepare(a.frame)
    elif a.mode=='adopt':adopt(a.frame,a.host_path,a.receipt)
    else:print(reference_list(a.frame,read(f'{ART}/frame-{a.frame:02d}-v1.png.generation.json')))
