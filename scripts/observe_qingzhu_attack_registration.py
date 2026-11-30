"""Persist actual Qingzhu attack boot-grid and sword observations; no frame transforms."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,math
ROOT=Path(__file__).resolve().parents[1]
ENTITY='collectible-f01-minion-02'
master=f'delivery/characters/{ENTITY}/master.png'
grid='qa/continuation-20261127/qingzhu-attack-boot-grid.png'
idle='qa/continuation-20261127/collectible-f01-minion-02-idle-registration.json'
# Actual tools.view_image of current six-frame boot grid + original full source outputs.
boots=[([310,1228],[937,1170]),([330,1235],[850,1149]),([330,1235],[1090,1140]),([286,1228],[1090,1173]),([355,1236],[950,1180]),([334,1236],[950,1180])]
weapons=[([87,750],[733,650]),([128,120],[881,344]),([130,947],[851,565]),([104,1138],[814,817]),([195,498],[839,642]),([112,738],[837,574])]
warnings=[
 {'id':'attack_stance_and_perspective_contact_displacement','frames':[1,2,3,4,5,6],'detail':'Actual boot-grid: rear viewer-right boot shifts inward to aboutx850 during windup02 and outward to aboutx1090 during strike03/followthrough04; front boot moves aboutx286..355 across poses. Rear sole height varies about1140..1180. These generated stance changes are retained with one shared root; no foot snapping, per-frame translation or fitting.'},
 {'id':'apparent_projected_sword_length_variation','frames':[1,2,3,4,5,6],'detail':'Manual native tip-to-guard spans differ about650..820px across perspective/pose redraws; guard-to-tip reference is about744px. Variation is recorded, not corrected by stretching sword or scaling frames; weapon cohesion requires user review.'},
 {'id':'sword_grip_occlusion_in_recovery','frames':[5,6],'detail':'Full returned sources retain both arms entering the same hilt region, but near-guard hand is partly occluded by the guard/sword in recovery/return. Exact finger/grip continuity remains a visual-review item; no claimed hand-count approval.'},
 {'id':'independent_redraw_head_and_material_variation','frames':[1,2,3,4,5,6],'detail':'Independently drawn head angles/pony-tail volume, ivory sleeve patterns and highlight warmth vary. The attack phases are distinct but complete-motion identity/volume cohesion and real-speed playback remain pending user review.'}
]
old=json.loads((ROOT/idle).read_text(encoding='utf-8-sig'));assert old['sourceAnchorTopLeft']==[642,1211]
data={'recordedAt':datetime.now(timezone.utc).isoformat(),'entityId':ENTITY,'actionId':'attack','master':master,'masterSha256':hashlib.sha256((ROOT/master).read_bytes()).hexdigest(),'nativeMaster':'art/characters/collectible-f01-minion-02-master-v1.png','observationMethod':'Actual tools.view_image of accepted native master/idle01/hurt04, six native generated outputs and source-coordinate boot grid. Approximate sole and sword endpoints manually observed; not alpha-bbox registration. No GUI/CUA.','viewedBootGrid':str(ROOT/grid),'bootGridSHA256':hashlib.sha256((ROOT/grid).read_bytes()).hexdigest(),'sameEntityAcceptedIdleRootReference':idle,'sameEntityIdleRootSHA256':hashlib.sha256((ROOT/idle).read_bytes()).hexdigest(),'sourceToOutputOffset':[45,45],'sourceScale':1,'sourceAnchorApproxTopLeft':[642,1211],'anchorTopLeft':[687,1256],'anchorChoice':'Inspected same-entity accepted idle stance-center root. Reused only after comparing original accepted images and actual attack boot-grid; preserve different perspective sole heights and intended weapon-attack stance changes, never remeasure each frame.','observations':[{'frame':i,'viewerLeftBootContactApproxSource':b[0],'viewerRightBootContactApproxSource':b[1],'contactObservationTolerancePixels':15,'swordTipApproxSource':w[0],'swordGuardApproxSource':w[1],'projectedSwordTipToGuardApproxPixels':round(math.dist(w[0],w[1])),'weaponObservationTolerancePixels':20,'perFrameCorrectionApplied':[0,0],'sourceCanvas':[1254,1254]} for i,(b,w) in enumerate(zip(boots,weapons),1)],'warnings':warnings,'artAcceptance':'candidate_pending_user_review','userReviewConfirmed':False}
p=ROOT/f'animations/{ENTITY}/front3q/attack/manual-root-observation-v1.json';assert not p.exists();p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(p)
