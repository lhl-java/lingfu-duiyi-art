"""Slice native 2×2 FX sheets and publish visually reviewed clips."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

from continue_card_production import ROOT, read, rel, sha, stamp, write


TIMINGS = {'fx-006':[60,60,90,110], 'fx-008':[100,110,130,140]}


def stage(asset):
    inventory = read(ROOT/'records/art-inventory.json')
    row = next(row for row in inventory['items'] if row['id']==asset)
    assert row['artAcceptance'] != 'accepted'
    source_path = ROOT/f'art/fx/{asset}-sheet-v1.png'
    generation_path = Path(str(source_path)+'.generation.json')
    generation = read(generation_path)
    assert sha(source_path) == generation['sha256']
    with Image.open(source_path) as source:
        assert source.mode == 'RGBA' and source.format == 'PNG'
        assert min(source.size) >= 1024 and source.width % 2 == source.height % 2 == 0
        image = source.copy()
    native_cell = (image.width//2,image.height//2)
    provenance = {'path':rel(source_path),'sha256':sha(source_path),'generationRecord':rel(generation_path)}
    durations = TIMINGS[asset]
    atlas_path = ROOT/row['formalOutputPath']
    frames_dir = ROOT/row['animation']['framesDirectory']
    frames_dir.mkdir(parents=True,exist_ok=True)
    atlas = Image.new('RGBA',(1024,1024))
    proof = Image.new('RGB',(1024,512),'#eee6d4')
    proof.paste('#123c36',(0,256,1024,512))
    frames = []
    light_frames = []
    dark_frames = []
    for index, duration in enumerate(durations):
        x,y = (index%2)*native_cell[0],(index//2)*native_cell[1]
        source_box = (x,y,x+native_cell[0],y+native_cell[1])
        cell = image.crop(source_box)
        alpha = cell.getchannel('A')
        visible = alpha.point(lambda value: 255 if value > 8 else 0).getbbox()
        assert visible is not None and max(alpha.getextrema()) >= 128, (asset,index)
        clear = min(visible[0],visible[1],cell.width-visible[2],cell.height-visible[3])
        assert clear >= 6, (asset,index,visible)
        cell.putalpha(alpha.point(lambda value: 0 if value <= 8 else value))
        frame = ImageOps.contain(cell,(500,500),Image.Resampling.LANCZOS)
        canvas = Image.new('RGBA',(500,500))
        offset = ((500-frame.width)//2,(500-frame.height)//2)
        canvas.paste(frame,offset)
        ax,ay = 8+(index%2)*508,8+(index//2)*508
        atlas.paste(canvas,(ax,ay))
        path = frames_dir/f'frame-{index+1:02d}.png'
        canvas.save(path)
        meta = {'file':rel(path),'sha256':sha(path),'canvas':[500,500],'sourceBox':list(source_box),
                'minimumNativeClearancePx':clear,'visibleSourceBounds':list(visible),
                'atlasRectTopLeft':[ax,ay,500,500],'durationMs':duration,'frameIndex':index}
        write(Path(str(path)+'.processing.json'),{
            **meta,'derivedFrom':[provenance],'upscaled':False,
            'operation':'fixed_quadrant_alpha_le8_cleanup_and_uniform_downsample'
        })
        frames.append(meta)
        thumb = canvas.resize((232,232),Image.Resampling.LANCZOS)
        for bg,top,preview_frames in [('#eee6d4',0,light_frames),('#123c36',256,dark_frames)]:
            preview = Image.new('RGB',(232,232),bg)
            preview.paste(thumb,(0,0),thumb)
            preview_frames.append(preview)
            proof.paste(preview,(index*256+12,top+8))
            ImageDraw.Draw(proof).text((index*256+12,top+241),f'{index+1}  {duration} ms',fill='#123c36' if top==0 else '#eee6d4')
    assert len({frame['sha256'] for frame in frames}) == len(frames)
    atlas.save(atlas_path)
    stage_dir = ROOT/'qa/resumed-art'
    contact_path = stage_dir/f'{asset}-light-dark.jpg'
    proof.save(contact_path,quality=96)
    write(Path(str(contact_path)+'.processing.json'),{'operation':'contact_sheet_downsample','sha256':sha(contact_path),
        'derivedFrom':[{'path':frame['file'],'sha256':frame['sha256']} for frame in frames]})
    previews = {}
    for theme, sequence in [('light',light_frames),('dark',dark_frames)]:
        path = ROOT/'previews/fx'/f'{atlas_path.parent.name}-{theme}.gif'
        path.parent.mkdir(parents=True,exist_ok=True)
        sequence[0].save(path,save_all=True,append_images=sequence[1:],duration=durations,loop=0,disposal=2)
        with Image.open(path) as gif:
            assert gif.n_frames==len(frames)
            for index, duration in enumerate(durations):
                gif.seek(index)
                assert gif.info['duration']==duration
        previews[theme] = rel(path)
        write(Path(str(path)+'.processing.json'),{'operation':'review_gif_repeated_one_shot','sha256':sha(path),
            'durationMs':durations,'clipLoop':False,'previewRepeat':True,
            'derivedFrom':[{'path':frame['file'],'sha256':frame['sha256']} for frame in frames]})
    manifest = {'assetId':asset,'name':row['name'],'artSource':'host_image',
        'source':provenance,'sourceNativeCanvas':list(image.size),'nativeCellCanvas':list(native_cell),
        'atlas':rel(atlas_path),'atlasSha256':sha(atlas_path),'atlasCanvas':[1024,1024],
        'frameCanvas':[500,500],'pivotNormalized':[.5,.5],'coordinateOrigin':'top-left',
        'frameCount':len(frames),'durationsMs':durations,'totalDurationMs':sum(durations),'loop':False,
        'blend':'alpha','frames':frames,'preview':previews,'contactSheet':rel(contact_path),
        'artAcceptance':'pending_light_dark_and_playback_review','unityValidation':'not_started'}
    write(ROOT/row['animation']['manifestPath'],manifest)
    write(Path(str(atlas_path)+'.processing.json'),{'file':rel(atlas_path),'sha256':sha(atlas_path),
        'operation':'fixed_canvas_frame_atlas','upscaled':False,'derivedFrom':[provenance],
        'animation':row['animation']['manifestPath'],'artAcceptance':manifest['artAcceptance']})
    print(asset,rel(contact_path),previews)


def accept(asset,note):
    inventory_path = ROOT/'records/art-inventory.json'
    inventory = read(inventory_path)
    row = next(row for row in inventory['items'] if row['id']==asset)
    manifest_path = ROOT/row['animation']['manifestPath']
    manifest = read(manifest_path)
    playback_path = ROOT/'qa/resumed-art/fx-browser-playback.json'
    playback = read(playback_path)
    assert playback['status']=='passed_actual_browser_gif_playback'
    observed = {item['file']:item['gifSha256'] for item in playback['observations']}
    assert all(sha(ROOT/file)==observed[file] for file in manifest['preview'].values())
    assert sha(ROOT/manifest['atlas']) == manifest['atlasSha256']
    with Image.open(ROOT/manifest['atlas']) as atlas:
        for frame in manifest['frames']:
            assert sha(ROOT/frame['file']) == frame['sha256']
            x,y,w,h = frame['atlasRectTopLeft']
            with Image.open(ROOT/frame['file']) as image:
                assert atlas.crop((x,y,x+w,y+h)).tobytes() == image.tobytes()
    verdict = 'passed_fx_sequence_visual_and_playback_review'
    manifest.update({'artAcceptance':verdict,'review':{'at':stamp(),'note':note,'playbackEvidence':rel(playback_path)}})
    write(manifest_path,manifest)
    atlas_side = Path(str(ROOT/manifest['atlas'])+'.processing.json')
    processing = read(atlas_side)
    processing['artAcceptance'] = verdict
    write(atlas_side,processing)
    gen_path = ROOT/manifest['source']['generationRecord']
    gen = read(gen_path)
    gen.update({'acceptance':verdict,'visualReview':manifest['review']})
    write(gen_path,gen)
    row.update({'production':'processed','artAcceptance':'accepted','sourceDesignPath':manifest['source']['path'],
        'previewPath':manifest['contactSheet'],'generationRecord':rel(gen_path),'processingRecord':rel(atlas_side),
        'sha256':manifest['atlasSha256'],'actualOutputCanvas':manifest['atlasCanvas'],
        'qaEvidence':[rel(manifest_path),manifest['contactSheet']],'gaps':['待Unity混合模式、尺寸与触发时序验证']})
    row['specification'].update({'actualNativeCanvas':manifest['sourceNativeCanvas'],'actualOutputCanvas':manifest['atlasCanvas']})
    row['animation'].update({'loop':False,'frameCount':manifest['frameCount'],'durationsMs':manifest['durationsMs'],
        'previewPath':manifest['preview']['light'],'production':'processed','acceptance':verdict})
    variant, = row['variants']
    variant.update({'production':'processed','artAcceptance':'accepted','actualOutputPath':manifest['atlas'],
        'actualCanvas':manifest['atlasCanvas'],'mode':'RGBA','sha256':manifest['atlasSha256'],
        'generationRecord':rel(gen_path),'processingRecord':rel(atlas_side),'qaEvidence':row['qaEvidence'],
        'formalFileExists':True})
    inventory['updatedAt'] = stamp()
    write(inventory_path,inventory)
    print(asset, manifest['frameCount'], manifest['totalDurationMs'], verdict)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode',choices=['stage','accept'])
    parser.add_argument('asset',choices=TIMINGS)
    parser.add_argument('--note')
    args = parser.parse_args()
    if args.mode == 'stage':
        stage(args.asset)
    elif args.note:
        accept(args.asset,args.note)
    else:
        parser.error('--note is required after visual review')
