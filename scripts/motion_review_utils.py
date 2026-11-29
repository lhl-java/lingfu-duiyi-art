"""Stable rendered-motion identity, independent of later approval annotations."""
import hashlib,json
from pathlib import Path
from review_batch_utils import ROOT,within,rel

def media_path(manifest_name,value):
    choices=[within(value),within(Path(manifest_name).parent/value)]
    return next(p for p in choices if p.is_file())

def sequence_digest(manifest_name,manifest):
    data={k:manifest.get(k) for k in ('entityId','actionId','view','presentation','motionSource','sourceNativeCanvas',
        'exportCanvasSize','anchorTopLeft','pivotNormalizedBottomLeft','frameCount','durationsMs','totalDurationMs','loop','events','approvedMaster')}
    data['frames']=[]
    for frame in manifest['frames']:
        value={k:frame.get(k) for k in ('frameIndex','sha256','phase','durationMs','startMs','atlasRectTopLeft','atlasRectBottomLeft','registration')}
        value['file']=rel(media_path(manifest_name,frame['file']))
        value['sourcePixels']={k:frame['source'].get(k) for k in ('path','sha256')}
        data['frames'].append(value)
    return hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')).hexdigest()
