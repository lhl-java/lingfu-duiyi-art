"""Record already observed native boot points; no pixel alignment or acceptance."""
import argparse, math
from review_batch_utils import ROOT, read, write, sha, stamp

OBSERVATIONS={
 'idle': [([525,1202],[885,1192]),([525,1203],[895,1194]),([525,1193],[885,1184]),([525,1204],[895,1195])],
 'enter':[([485,1210],[760,1090]),([470,1185],[875,1163]),([440,1204],[880,1200]),([525,1205],[885,1198]),([590,1205],[840,1200]),([525,1193],[895,1186])],
 'cast':[([495,1205],[875,1200]),([440,1215],[835,1200]),([330,1206],[870,1184]),([345,1233],[855,1198]),([495,1198],[870,1196]),([525,1194],[870,1193])],
 'victory':[([490,1205],[870,1195]),([455,1204],[850,1200]),([475,1194],[865,1186]),([480,1204],[855,1195]),([525,1205],[895,1195]),([525,1193],[890,1186])],
 'defeat':[([515,1205],[855,1196]),([505,1205],[885,1195]),([535,1158],None),([540,1180],None),([525,1175],None),([515,1180],None)]
}
NOTES={
 'idle':'Boot soles stay within roughly15px vertically and10px horizontally of the master support observations. Sleeve/hem, sword angle, face and ribbon details differ between independent drawings; loop seam and natural breathing/blink pacing await user review.',
 'enter':'An intentional lifted trailing boot appears in approach. Subsequent drawn landing/weight absorption also shifts source boot positions: viewer-left support spans approximately440..590px and viewer-right support approximately760..895px (including lifted foot), with a vertical lift to about1090px. These actual changes were preserved, not bbox-fitted or hidden by alignment. Foot skating/volume and560ms arrival pacing remain pending user review.',
 'cast':'The intensify/release drawings broaden the stance: viewer-left support spans approximately330..525px, about195px laterally; release support also lowers to about1233px. Raised sword size/angle, cloth, face and torso differ across redraws. All original movement remains unaligned; user must review foot skating, body volume, weapon perspective and the720ms release/recovery sequence.',
 'victory':'Celebratory drawings shift viewer-left boot support about70px laterally (455..525px), with about15px vertical variation. The raised sword tip in phase2 retains about15px visible source margin, less than the requested24px but no visible clipping. Right-hand sword, left fist/thumbs-up, complete silhouette and underlying pixels are retained. User review of gesture continuity, weapon/body scale, feet and960ms pacing remains pending.',
 'defeat':'The final four drawings lower to one knee. Rear folded boot is visible/occluded at changing orientations, so its edge is not recorded as a ground-support sole point (null). Front planted boot support varies roughly35..50px vertically from the standing reference. Actual kneeling/body movement remains unaligned and unscaled; user must review rear-leg anatomy, ground contact, sword/body scale and720ms defeat pacing.'
}
p=argparse.ArgumentParser();p.add_argument('--action',required=True);a=p.parse_args().action
plan=read('records/continuation-20261127/hero01-action-generation-plan.json')['actions'][a]
assert len(OBSERVATIONS[a])==len(plan['frames'])
tag='wide-' if a=='cast' else ''
grids=[f'qa/continuation-20261127/hero-01-{a}-feet-{tag}grid-{i+1}.png' for i in range(math.ceil((len(plan['frames'])+1)/3))]
assert all((ROOT/g).is_file() for g in grids)
points=[dict(image='master',viewerLeftSole=[525,1192],viewerRightSole=[895,1186],measurementUncertaintyPixels=15)]
for f,(left,right) in zip(plan['frames'],OBSERVATIONS[a]):
 points.append(dict(image=f"frame-{f['frame']:02d}",source=f['source'],sourceSha256=sha(f['source']),
    viewerLeftSole=left,viewerRightSole=right,measurementUncertaintyPixels=15,
    rightSoleMeaning='rear folded boot is not a ground support measurement' if right is None else 'approximate visible boot sole support'))
target=f'qa/continuation-20261127/hero-01-{a}-registration.json'
assert not (ROOT/target).exists()
write(target,dict(schemaVersion=1,entityId='hero-01',actionId=a,recordedAt=stamp(),
 masterFile='delivery/characters/hero-01/master.png',masterSha256=sha('delivery/characters/hero-01/master.png'),
 method='Manual static-file observation of accepted hero01 master and every actual source in native1:1 boot crops with50px X and25px Y grid. No alpha-envelope baseline or another entity root.',
 measurementImage=grids[0],measurementImageSha256=sha(grids[0]),measurementImages=[dict(file=g,sha256=sha(g)) for g in grids],
 measurementCropRect=[150,900,1000,354] if a=='cast' else [300,900,850,354],measurementPixelScale=1,coordinateOrigin='top-left',units='pixels',sourceCanvas=[1254,1254],
 sourceAnchorTopLeft=[710,1190],anchorTopLeft=[755,1235],
 anchorMeaning='Current hero01 candidate reference support midpoint from this accepted master; common suggested root is not an automatic per-frame foot alignment or a replacement for historical accepted attack/hurt roots.',
 sourceToOutputOffset=[45,45],sourceScale=1,perFrameRegistrationShift=[0,0],perFrameBboxFit=False,perFrameRescaling=False,
 approximateManualSolePoints=points,internalOpinion=NOTES[a],
 warnings=[dict(id='manual_root_pending_user_review',detail='Root[755,1235] is suggested from this hero01 master/current sources only; user visual and cross-action/Unity alignment review remain required.'),
   dict(id=a+'_native_pose_registration_pending_user_review',detail=NOTES[a])],
 artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started'))
print({'registration':target,'manualSourcePoints':len(points),'alignmentApplied':False,'newAcceptances':0})
