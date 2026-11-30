"""Record actual manual source-coordinate boot-grid observations; no frame transforms."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
master=root/'delivery/characters/hero-02/master.png'
grid=root/'qa/continuation-20261127/hero-02-defeat-boot-grid.png'
# Read manually from the actual tools.view_image boot grid. Never alpha-bbox roots.
contacts=[([453,1212],[773,1211]),([454,1214],[775,1213]),([464,1211],[800,1212]),([510,1193],[734,1194]),([395,1210],[781,1209]),([560,1194],[715,1195])]
warnings=[
 {'id':'observed_stance_width_and_lateral_contact_variation','frames':[4,5,6],'detail':'Actual boot-grid: frame04 stance narrows; frame05 viewer-left contact is about60px left of frame01; frame06 contacts pull inward, especially viewer-left boot about105px right of frame01. These independently drawn changes remain visible for user review. No sole snapping or per-frame translation.'},
 {'id':'observed_contact_height_variation','frames':[4,6],'detail':'Actual boot-grid: boots in crouch04/final06 end about15–20 source pixels above initial boots. Preserve native source pixels and intended crouching, retain one shared root; no baseline locking.'},
 {'id':'independent_redraw_volume_and_ribbon_variation','frames':[2,3,4,5,6],'detail':'Full native outputs show changed head angle, apparent hair/head volume, robe folds and ribbon direction across independently drawn poses. In particular the crouching later poses retain a large head and vary in stance width. Whole-action cohesion and speed still require user review.'}]
data={'recordedAt':datetime.now(timezone.utc).isoformat(),'entityId':'hero-02','actionId':'defeat','master':'delivery/characters/hero-02/master.png','masterSha256':hashlib.sha256(master.read_bytes()).hexdigest(),'nativeMaster':'art/characters/hero-02-master-v1.png','observationMethod':'Actual tools.view_image inspection of native mother, all six source outputs and source-coordinate boot-grid. Contacts are approximate manual observations, never alpha-bbox registration. No GUI/CUA.','viewedBootGrid':str(grid),'bootGridSHA256':hashlib.sha256(grid.read_bytes()).hexdigest(),'sourceToOutputOffset':[45,45],'sourceScale':1,'sourceAnchorApproxTopLeft':[620,1205],'anchorTopLeft':[665,1250],'anchorChoice':'One fixed approximate balanced frame01 foot midpoint/floor; retain for every frame to preserve actual crouch displacements. No per-frame remeasurement or correction.','observations':[{'frame':i,'viewerLeftBootContactApproxSource':c[0],'viewerRightBootContactApproxSource':c[1],'contactObservationTolerancePixels':15,'perFrameCorrectionApplied':[0,0],'sourceCanvas':[1254,1254]} for i,c in enumerate(contacts,1)],'warnings':warnings,'artAcceptance':'candidate_pending_user_review','userReviewConfirmed':False}
p=root/'animations/hero-02/front3q/defeat/manual-root-observation-v2.json';assert not p.exists()
p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(p)
