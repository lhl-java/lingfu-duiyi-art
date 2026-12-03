"""Record observations only after actual image inspection; never grants user acceptance."""
import argparse, json
from datetime import datetime, timezone
from package_shuangmeijianshi_candidate import ROOT, paths, read, write, sha
p = argparse.ArgumentParser()
p.add_argument('action')
p.add_argument('--json')
p.add_argument('--post-package', action='store_true')
a = p.parse_args()
ps = paths(a.action)
if a.post_package:
    d = read(ps['obs'])
    d.update(postPackageContactsActuallyViewed=True, postPackageViewTool='tools.view_image', postPackageInspectedFiles=[ps['output'] + '/previews/contact-light-dark.png', ps['output'] + '/previews/contact-128-light-dark.png'])
    write(ps['obs'], d)
else:
    assert not (ROOT / ps['obs']).exists()
    m = read(ps['measure'])
    d = json.loads(a.json)
    d.update(entityId='collectible-f01-minion-07', actionId=a.action, recordedAt=datetime.now(timezone.utc).isoformat(), actuallyInspectedNativeContactAndBootGrid=True, viewTool='tools.view_image', inspectedFiles=[m['contact'], m['bootGrid']], sourceAnchorTopLeft=[677.5, 1225], anchorTopLeft=[722.5, 1270], sharedRootRegistration='records/continuation-20261127/shuangmeijianshi-registration-plan.json', sharedRootRegistrationSha256=sha('records/continuation-20261127/shuangmeijianshi-registration-plan.json'), originalSpeedPlaybackActuallyViewed=False, status='candidate_pending_user_review', userReviewConfirmed=False, unityValidation='not_started', releaseReady=False)
    write(ps['obs'], d)
print(ps['obs'])
