"""Export four independently drawn poses on Shen Qinglan's fixed action canvas."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from continue_card_production import ROOT, read, rel, sha, stamp, write
from package_hero01_attack import CANVAS, DARK, LIGHT, NATIVE, ROOT_POINT, alpha_clean, canonical_pose_hash, preview_frames, registered_frame


SOURCE = ROOT/'animations/hero-01/front3q/hurt/source'
OUTPUT = ROOT/'delivery/animations/hero-01/front3q/hurt'
DURATIONS = [70,90,100,140]
PHASES = ['contact','recoil','brace','regain_guard']
ACCEPTANCE = ROOT/'qa/resumed-art/hero01-hurt-acceptance.json'
BROWSER = ROOT/'qa/resumed-art/hero01-hurt-browser-playback.json'


def stage():
    frames, entries, pose_hashes = [], [], set()
    atlas = Image.new('RGBA',(2720,2720))
    for i, (phase, duration) in enumerate(zip(PHASES,DURATIONS)):
        path = SOURCE/f'frame-{i+1:02d}-v1.png'
        generation_path = Path(str(path)+'.generation.json')
        generation = read(generation_path)
        assert sha(path)==generation['sha256']
        with Image.open(path) as image:
            assert image.size==NATIVE and image.mode=='RGBA' and image.format=='PNG'
            clean = alpha_clean(image)
            bounds = clean.getchannel('A').getbbox()
            assert min(bounds[0],bounds[1],NATIVE[0]-bounds[2],NATIVE[1]-bounds[3])>=4, bounds
            # These poses stay grounded. The lowest opaque silhouette is the front boot,
            # as confirmed in the native contact sheet, so measure the sole at alpha 128.
            boot = clean.getchannel('A').point(lambda a: 255 if a>=128 else 0).getbbox()
            dy = ROOT_POINT[1] - (boot[3]+45)
            assert abs(dy)<=60, (i,boot,dy)
            frame, transform = registered_frame(image,0,dy)
        pose_hashes.add(canonical_pose_hash(frame))
        relative_frame = f'frames/frame-{i:02d}.png'
        destination = OUTPUT/relative_frame
        destination.parent.mkdir(parents=True,exist_ok=True)
        frame.save(destination)
        ax,ay = 8+(i%2)*1360,8+(i//2)*1360
        atlas.paste(frame,(ax,ay))
        source = {'path':rel(path),'sha256':generation['sha256'],'generationRecord':rel(generation_path)}
        entry = {'frameIndex':i,'file':relative_frame,'sha256':sha(destination),
                 'phase':phase,'durationMs':duration,'startMs':sum(DURATIONS[:i]),
                 'atlasRectTopLeft':[ax,ay,*CANVAS],'source':source,'registration':transform,
                 'nativeSolidFootBottomExclusive':boot[3]}
        entries.append(entry)
        frames.append(frame)
        write(Path(str(destination)+'.processing.json'),{**entry,'derivedFrom':[source],
            'operation':'pad_and_register_ground_line_without_scaling','upscaled':False})
    assert len(pose_hashes)==len(DURATIONS)
    atlas_path = OUTPUT/'atlas.png'
    atlas.save(atlas_path)
    write(Path(str(atlas_path)+'.processing.json'),{'file':rel(atlas_path),'sha256':sha(atlas_path),
        'operation':'fixed_canvas_no_trim_atlas','derivedFrom':[{'path':rel(OUTPUT/f['file']),'sha256':f['sha256']} for f in entries]})
    write(OUTPUT/'atlas.json',{'file':'atlas.png','sha256':sha(atlas_path),'canvas':list(atlas.size),
        'coordinateOrigin':'top-left','frames':[{'frameIndex':f['frameIndex'],'rect':f['atlasRectTopLeft']} for f in entries]})
    previews = OUTPUT/'previews'
    previews.mkdir(exist_ok=True)
    contact = Image.new('RGB',(1200,640),'#f4efde')
    contact.paste('#122f2b',(0,320,1200,640))
    for theme, bg, top in [('light',LIGHT,0),('dark',DARK,320)]:
        visible = preview_frames(frames,bg)
        gif = previews/f'hurt-{theme}-512.gif'
        visible[0].save(gif,save_all=True,append_images=visible[1:],duration=DURATIONS,loop=0,disposal=2)
        with Image.open(gif) as check:
            assert check.n_frames==len(DURATIONS)
            for index, duration in enumerate(DURATIONS):
                check.seek(index)
                assert check.info['duration']==duration
        write(Path(str(gif)+'.processing.json'),{'sha256':sha(gif),'operation':'preview_downsample_gif',
            'durationsMs':DURATIONS,'previewRepeat':True,'clipLoop':False,
            'derivedFrom':[{'path':rel(OUTPUT/f['file']),'sha256':f['sha256']} for f in entries]})
        for i, image in enumerate(visible):
            contact.paste(image.resize((290,290),Image.Resampling.LANCZOS),(i*300+5,top))
            ImageDraw.Draw(contact).text((i*300+8,top+300),f'{i+1}  {PHASES[i]}  {DURATIONS[i]} ms',fill='#f4efde' if top else '#122f2b')
    contact_path = previews/'contact-light-dark.jpg'
    contact.save(contact_path,quality=96)
    write(Path(str(contact_path)+'.processing.json'),{'sha256':sha(contact_path),'operation':'light_dark_contact_sheet',
        'derivedFrom':[{'path':rel(OUTPUT/f['file']),'sha256':f['sha256']} for f in entries]})
    (previews/'index.html').write_text('''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>沈青岚 · 受击</title>
<style>body{font:18px system-ui;background:#eee6d4;color:#123c36;margin:24px}img{width:390px;max-width:46%;height:auto}</style>
<h1>沈青岚 · 受击</h1><p>四个独立关键姿势，400毫秒。此处重复播放，交付动作为单次触发。</p>
<main><img src="hurt-light-512.gif" alt="浅底受击预览"><img src="hurt-dark-512.gif" alt="深底受击预览"></main></html>
''',encoding='utf-8')
    master = ROOT/'art/characters/hero-01-master-v1.png'
    manifest = {'entityId':'hero-01','actionId':'hurt','view':'front3q',
        'sourceNativeCanvas':list(NATIVE),'exportCanvasSize':list(CANVAS),'anchorTopLeft':list(ROOT_POINT),
        'pivotNormalizedBottomLeft':[ROOT_POINT[0]/CANVAS[0],1-ROOT_POINT[1]/CANVAS[1]],
        'frameCount':len(entries),'durationsMs':DURATIONS,'totalDurationMs':sum(DURATIONS),'loop':False,
        'events':[{'name':'hurt_start','atMs':0}],'frames':entries,'atlas':'atlas.png','sliceMap':'atlas.json',
        'approvedMaster':{'file':rel(master),'sha256':sha(master)},'artAcceptance':'pending_review',
        'unityValidation':'not_started'}
    write(OUTPUT/'animation.json',manifest)
    print(rel(contact_path),[f['registration']['registrationShiftTopLeft'] for f in entries])


def accept(note):
    manifest_path = OUTPUT/'animation.json'
    manifest = read(manifest_path)
    browser = read(BROWSER)
    assert browser['status']=='passed_actual_browser_gif_playback'
    assert all(sha(ROOT/s['file'])==s['gifSha256'] for s in browser['observations'])
    with Image.open(OUTPUT/'atlas.png') as atlas:
        for frame in manifest['frames']:
            path = OUTPUT/frame['file']
            assert sha(path)==frame['sha256']
            x,y,w,h = frame['atlasRectTopLeft']
            with Image.open(path) as image:
                assert atlas.crop((x,y,x+w,y+h)).tobytes()==image.tobytes()
    verdict = 'passed_stage_2d_keyframe_art_review_pending_unity'
    report = {'reviewedAt':stamp(),'status':verdict,'note':note,
        'animation':rel(manifest_path),'contactSheet':rel(OUTPUT/'previews/contact-light-dark.jpg'),
        'browserReview':rel(BROWSER),'unityValidation':'not_started'}
    write(ACCEPTANCE,report)
    manifest.update({'artAcceptance':verdict,'acceptanceRecord':rel(ACCEPTANCE)})
    write(manifest_path,manifest)
    contract_path = ROOT/'animations/action-contract.json'
    contract = read(contract_path)
    action = next(a for a in contract['actions'] if a['entityId']=='hero-01' and a['actionId']=='hurt')
    action.update({'status':'completed_2d_keyframe_art','acceptanceStatus':verdict,'actualFrames':len(DURATIONS),
        'actualDurationMs':sum(DURATIONS),'frameDurationsMs':DURATIONS,'actualFps':None,
        'actualSourceCanvas':list(NATIVE),'actualOutputCanvas':list(CANVAS),'actualAnchor':list(ROOT_POINT),
        'actualPresentation':'full_body_2d_keyframe_master','timingMode':'variable_integer_frame_durations',
        'approvedMaster':manifest['approvedMaster'],'generatedClip':None,'outputDirectory':rel(OUTPUT),
        'rgbaSequence':[rel(OUTPUT/f['file']) for f in manifest['frames']],
        'atlas':rel(OUTPUT/'atlas.png'),'sliceMap':rel(OUTPUT/'atlas.json'),
        'playbackPreview':rel(OUTPUT/'previews/hurt-light-512.gif'),
        'generationRecord':[f['source']['generationRecord'] for f in manifest['frames']],
        'acceptanceRecord':rel(ACCEPTANCE),'portraitDerivativeStatus':'not_generated','blockers':[],
        'unityValidation':'not_started'})
    for frame in manifest['frames']:
        gen_path = ROOT/frame['source']['generationRecord']
        gen = read(gen_path)
        gen.update({'acceptance':verdict,'actionReviewRecord':rel(ACCEPTANCE)})
        write(gen_path,gen)
    contract['summary']['completed'] = sum(a['status']=='completed_2d_keyframe_art' for a in contract['actions'])
    contract['summary']['accepted'] = sum(a['acceptanceStatus'].startswith('passed_') for a in contract['actions'])
    contract['updatedAt'] = stamp()
    write(contract_path,contract)
    print(verdict,rel(manifest_path))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode',choices=['stage','accept'])
    parser.add_argument('--note')
    args = parser.parse_args()
    if args.mode=='stage':
        stage()
    elif args.note:
        accept(args.note)
    else:
        parser.error('--note is required after the contact sheet and playback review')
