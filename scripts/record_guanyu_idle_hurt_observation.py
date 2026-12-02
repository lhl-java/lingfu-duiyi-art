"""Persist observed GuanYu native contacts and boot grids; never accept art."""
import json
from datetime import datetime, timezone
from package_guanyu_idle_hurt_candidate import ROOT, EID, MASTER, ANCHOR, SOURCE_ANCHOR, paths, read, write


def record(action):
    x = paths(action)
    m = read(x['measure'])
    files = [r['file'] for r in m['frames'][1:]]
    warnings, support = [], []
    for j, side in enumerate(['viewer_left_boot', 'viewer_right_boot']):
        rows = [r['feet'][j] for r in m['frames'][1:]]
        xs = [r['bottom7pxSupportXProxy'] for r in rows]
        ys = [r['soleBottomYExclusive'] for r in rows]
        master = m['frames'][0]['feet'][j]
        value = dict(xProxyRangeNativePx=[min(xs), max(xs)], xSpanNativePx=max(xs)-min(xs),
                     soleBottomYExclusiveRangeNativePx=[min(ys), max(ys)], ySpanNativePx=max(ys)-min(ys),
                     masterXProxy=master['bottom7pxSupportXProxy'], masterSoleBottomYExclusive=master['soleBottomYExclusive'],
                     perFrameXProxy=xs, perFrameSoleBottomYExclusive=ys)
        support.append(value)
        warnings.append(dict(id=side+'_support_variation', value=value,
            threshold='Grounded support should remain visually stable. Fixed-ROI bottom7px contour proxy is not whole-foot tracking; no per-frame alignment was applied. Original-speed user review remains pending.', files=files))

    common = [
        'Actually opened the accepted native GuanYu master, both light/dark native-contact rows and the fixed 1:1 boot grid with tools.view_image. No composite was used as a generation reference.',
        'Same stocky Daoist Q-version GuanYu: warm red face, broad brown almond eyes and slanted brows, long black moustache/beard, green cloth cap with jade/gold forehead and two right-flowing tails, green/ivory/gold cloud robe, jade belt/red tassel, green boots with white toe panels.',
        'Exactly one upright green-shaft guandao remains in anatomical right hand at viewer-left. Broad green/silver crescent blade, gold dragon socket, jade beads/red weapon tassel and bottom gold ferrule remain visible. Empty anatomical left hand stays at viewer-right hip/belt. No mirror, second weapon or hand swap observed.',
        'Fixed boot ROIs exclude the long guandao ferrule near x310/y1200. Metadata root stays native[612,1225], output[657,1270] after uniform45px padding; source paintings are never fitted, shifted, rotated, mirrored or scaled.'
    ]
    if action == 'idle':
        notes = common + [
            'Four independent poses show rest, subtle chest/shoulder inhale, both eyelids closed, then open-eye exhale. No visible cropped blade, feet or cap tails. Beard strands, cloud motifs, cape folds, tassels and fine metallic highlights vary slightly between paintings.',
            'Native left boot soles1225/1225/1227/1226 and right1220/1219/1220/1220. Left bottom7px proxy430.5..431, right793.5..794; grid shows close support footprints with small sole-contour differences.',
            'Forward frame4->1 loop seam,500/420/180/500ms rhythm and small changes in head/body/prop painting require complete-action original-speed user approval. Static inspection does not approve the loop.'
        ]
        warnings += [dict(id='idle_painted_identity_prop_continuity_pending', value='Subtle head/shoulder volume, beard/cap-tail curves, gold cloud motifs, belt/weapon tassels and guandao socket highlights change between native poses.', threshold='User must judge complete-action identity, rigid weapon and painted-detail stability at original speed.', files=files),
                     dict(id='idle_blink_forward_loop_pending', value='Frame3 closes both eyes and frame4 reopens. Forward4->1 seam and500/420/180/500ms rhythm remain unapproved.', threshold='Whole-action original-speed approval required; no automatic anatomy/seam acceptance.', files=files)]
    else:
        notes = common + [
            'Impact winces with shoulders raised and head lowered. Recoil squeezes both eyes and curls the beard upward while changing shoulders/knees and pushing cap tails farther right. Soften reopens eyes and restores near-ready posture; recover settles to the accepted confident open-eyed stance.',
            'Recoil reads as a hunch/crouch and beard/cloth recoil; a clear backward upper-torso lean is not confirmed by the static contact. Fine hat folds, head volume, shoulder/socket highlights, robe cloud motifs and tassel geometry vary.',
            'Left bottom7px proxies430/425/432/431.5 with sole1225 each; right793/789.5/795/792 with soles1220/1217/1220/1222. Recoil boots change outline slightly toward viewer-left and right sole rises3px versus master; no source alignment hides it.',
            'Soften already has near-ready smiling eyes/mouth. The70/90/100/140ms original-speed transition andcustom:recoil160ms event require user review and Unity validation.'
        ]
        warnings += [dict(id='hurt_recoil_pose_direction_pending', value='Frame2 has compressed shoulders/knees, squeezed eyes and upward-curled beard. It reads primarily as hunch/crouch; backward upper-torso articulation is not confirmed.', threshold='User whole-action pose-direction and volume approval required. Any needed correction must redraw source anatomy rather than move the sprite.', files=files),
                     dict(id='hurt_identity_weapon_cloth_continuity_pending', value='Cap folds/tail envelope, face/head/shoulder volume, beard curls, empty-hand fingers, guandao dragon socket highlights and embroidered details vary across the four drawings. Ownership remains unchanged.', threshold='Complete-action identity, hands, rigid guandao and costume review required.', files=files),
                     dict(id='hurt_soften_recovery_rhythm_pending', value='Frame3 already has near-ready open-eyed slight smile.70/90/100/140ms recovery andcustom:recoil160ms cue are not user-approved or Unity-tested.', threshold='Original-speed user approval and Unity event/runtime validation remain required.', files=files)]
    write(x['obs'], dict(entityId=EID, actionId=action, recordedAt=datetime.now(timezone.utc).isoformat(),
        actuallyInspectedNativeContactAndBootGrid=True, viewTool='tools.view_image',
        actualViewedFiles=[MASTER, m['contact'], m['bootGrid']],
        inspectionKind='Actual static light/dark native contacts and1:1boot grids. No GUI/browser, original-speed play or Unity run claimed.',
        sourceAnchorTopLeft=SOURCE_ANCHOR, anchorTopLeft=ANCHOR, notes=notes, supportObservations=support,
        warnings=warnings, status='candidate_pending_user_review', artAcceptance='candidate_pending_user_review',
        userReviewConfirmed=False, unityValidation='not_started', newAcceptedActions=0))
    print(json.dumps(dict(action=action, observation=x['obs'], warningCount=len(warnings)), ensure_ascii=False))


if __name__ == '__main__':
    for action in ['idle', 'hurt']:
        record(action)
