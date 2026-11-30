"""Persist explicitly observed hero03 sole measurements, with no per-frame fitting."""
import argparse
from hero03_motion_plan import ROOT, MASTER, STATUS, read, write, sha, stamp, selected_sources

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--action', choices=['idle','hurt','cast'], required=True)
parser.add_argument('--points', required=True, help='JSON of master then frame pairs: [[[lx,ly],[rx,ry]],...]')
args = parser.parse_args()
import json
points = json.loads(args.points)
sources = selected_sources()['actions'][args.action]
files = [sources[str(i)] for i in range(1, len(sources)+1)]
assert len(points) == len(files)+1
measurement = f'qa/continuation-20261127/hero-03-{args.action}-foot-observation.png'
assert (ROOT/measurement).is_file()
out = f'qa/continuation-20261127/hero-03-{args.action}-registration.json'
assert not (ROOT/out).exists()
write(out, dict(schemaVersion=1, entityId='hero-03', actionId=args.action, recordedAt=stamp(),
    masterFile=MASTER, masterSha256=sha(MASTER),
    method='Manual view_image observation of this accepted hero03 master and this action native1:1 foot crops with50px source-coordinate grid. Sole centers were observed visually, never inferred from alpha bbox or another entity.',
    measurementImage=measurement, measurementImageSha256=sha(measurement),
    measurementCropRect=[200,1000,800,254], measurementPixelScale=1,
    coordinateOrigin='top-left', units='pixels', sourceCanvas=[1254,1254],
    sourceAnchorTopLeft=[600,1205], anchorTopLeft=[645,1250],
    anchorMeaning='Candidate stance center from the hero03 accepted master support midpoint around x600 y1205. Identical root for all current hero03 drawings; native articulated displacement is retained.',
    sourceToOutputOffset=[45,45], sourceScale=1, perFrameRegistrationShift=[0,0],
    perFrameBboxFit=False, perFrameRescaling=False,
    approximateManualSolePoints=[dict(image=('master' if i==0 else f'frame-{i:02d}'), viewerLeftSole=p[0], viewerRightSole=p[1], measurementUncertaintyPixels=12) for i,p in enumerate(points)],
    sourceFiles=[dict(file=f,sha256=sha(f)) for f in files],
    internalOpinion='Both props retain hand ownership. Native boot positions and anatomy differences remain visible; no pixel translation, scaling or snapping was applied. This is an observation record, not an art pass.',
    warnings=[dict(id='manual_root_pending_user_review',detail='Root[645,1250] is a manual hero03 support suggestion; native sole locations vary between independently drawn frames. User actual-speed review and Unity validation remain pending.'),
              dict(id='independent_drawing_detail_and_loop_pending',detail='Face, hair, prop ornament and cloth can vary between independently drawn poses. Inspect loop seam and the recorded unaligned foot differences at actual speed before adopting.')],
    artAcceptance=STATUS,userReviewConfirmed=False,unityValidation='not_started'))
print(out)
