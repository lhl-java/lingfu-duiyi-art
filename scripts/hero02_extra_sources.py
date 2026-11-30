"""Prepare and immediately adopt real host-rendered hero02 keyframes only."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import shutil

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BASE = "records/continuation-20261127"
PLAN = f"{BASE}/hero02-extra-generation-plan.json"
MASTER = "delivery/characters/hero-02/master.png"
POSE = "animations/hero-02/front3q/idle/source/frame-01-v1.png"
STYLE = ["references/art/mail-ui.png", "references/art/team-ui.png"]
WEAPON = "delivery/cards/art/collectible-neutral-relic-02.png"


def read(p):
    return json.loads((ROOT / p).read_text(encoding="utf-8-sig"))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def stamp():
    return datetime.now(timezone.utc).isoformat()


def write(p, data):
    p = ROOT / p
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def prepare():
    assert not (ROOT / PLAN).exists(), "Keep existing preparation history"
    spec = {
        "enter": ([80, 80, 90, 100, 100, 110], [{"name": "custom:reveal", "atMs": 240}], [
            ("approach", "Entering anticipation: lean the chest slightly forward, tuck BOTH elbows closer to the torso, keep the two yellow talismans in her RIGHT hand on viewer LEFT down near her lower chest, left index/middle fingers loosely together at chest height. Her left boot on viewer right is taking a SMALL step, toe just above the ground; the other boot supports her. Curious focused closed-mouth expression. Hair ties and sleeves trail a little backward. Not the master pose."),
            ("land", "Landing phase: both complete boots now plant flat, knees bend visibly and hips settle a little lower from the approach. Both elbows remain in close, the RIGHT hand on viewer LEFT holds the SAME TWO yellow talismans near waist; the LEFT hand on viewer RIGHT draws its two-finger greeting toward chest. Chin dips and eyes look ahead with a small determined smile. This is a newly drawn soft landing, not a shifted standing still."),
            ("rise", "Recover upward from the soft landing: both boots stay planted at their stable ground positions, knees begin straightening, torso lifts; right elbow opens halfway and the SAME TWO talismans fan outward on viewer LEFT near shoulder height. Left hand two fingers rise to near chin. Her mouth begins a welcoming open smile; sleeve folds and the long jade ribbons lag gently behind."),
            ("reveal", "Full welcoming reveal: planted boots, upright torso, RIGHT arm on viewer LEFT extends the SAME TWO paper talismans forward-left at shoulder height; LEFT hand on viewer RIGHT forms her characteristic TWO upright fingers beside her cheek. Bright happy open smile, eyebrows raised, head slightly tilted. Softly opened sleeves, long jade ribbons spread with a small natural settling flutter. No summoning cloud, beam, halo or particles."),
            ("ready", "Ease out of the large greeting: RIGHT elbow begins bending back from the fully extended reveal, still holding exactly TWO paper talismans on viewer LEFT at upper chest. LEFT two-finger gesture relaxes away from her cheek to chest height. Head returns more level, smile softens but remains open, knees soft rather than locked. Ribbons fall closer to her viewer-right shoulder, not frozen in the previous shape."),
            ("settle", "Final ready stance after entering: both boots flat and comfortably apart, knees softly straight, upright chest. RIGHT hand on viewer LEFT holds exactly TWO talismans fanned at chest/shoulder height with elbow softly extended; LEFT two fingers raised beside cheek. Small calm closed-mouth smile, eyes open, shoulders settled, jade ribbons resting mostly down to viewer right. A newly drawn end pose compatible with her accepted idle scale, not a copied idle bitmap."),
        ]),
        "attack": ([100, 140, 70, 90, 100, 140], [{"name": "hit", "atMs": 240}], [
            ("ready", "Ordinary equipped-weapon attack READY: her LEFT hand on viewer RIGHT physically grips the narrow lower handle of the peach-wood ruyi from input5. The red-gold wooden ruyi has the SAME rounded carved cloud head, jade medallion, gold collar and red tassel, kept at a reasonable small one-hand club scale. Hold it diagonally upright beside her viewer-right shoulder. Her RIGHT hand on viewer LEFT still holds exactly TWO yellow talismans, now safely tucked close to the chest. Both boots planted, alert determined closed mouth. This is an equipped melee strike, not casting."),
            ("windup", "Equipped melee WINDUP: LEFT hand on viewer RIGHT grips the SAME peach-wood ruyi handle, left elbow bends high and back, ruyi cloud head drawn backward above her viewer-right shoulder. Her chest twists a little toward viewer RIGHT and knees flex to load force. RIGHT hand on viewer LEFT keeps exactly TWO talismans tucked against chest; no spellcasting gesture. Eyes concentrate toward viewer RIGHT. Rear cloth and ribbons lag opposite the twist. Weapon, fingers, wrists and both boots complete."),
            ("impact", "Equipped melee IMPACT: push through both boots and rotate shoulders toward viewer RIGHT, LEFT arm on viewer RIGHT extends outward in a forceful physical side strike. The SAME peach-wood cloud-headed ruyi is held in a closed left-hand grip, its cloud head reaching toward viewer RIGHT at about chest height, kept inside canvas. Her weight moves onto the viewer-right boot, knees flex naturally; RIGHT hand viewer LEFT protects exactly TWO talismans at sternum. Focused small open effort mouth. Do not make a magic beam or two-finger spell pose. No impact FX; just anatomically redrawn body and weapon."),
            ("followthrough", "Melee FOLLOW-THROUGH after contact: LEFT hand remains on viewer RIGHT gripping the SAME ruyi. The physical club sweeps a little down and forward toward viewer-right hip height, left elbow slightly bent after extension, torso still turned to the target. RIGHT hand protects exactly TWO talismans close to sternum. Both boots grounded with modest side weight transfer. Head tracks the weapon target; sleeves and ribbons follow the real shoulder swing. No projectile, glow or casting sign."),
            ("recover", "Recover the melee weapon: draw the LEFT elbow on viewer RIGHT back toward waist, returning the SAME peach-wood ruyi from low followthrough to a diagonal guard across her viewer-right side. Body unwinds toward original front-three-quarter view; knees begin straightening, both boots grounded. RIGHT hand on viewer LEFT still holds exactly TWO talismans tucked to chest. Determined mouth closes, ribbons swing back gently. Newly draw the return pose, never reverse a previous image."),
            ("guard", "Final melee GUARD pose: feet planted at the same comfortable baseline, shoulders squared to original front-three-quarter view. LEFT hand on viewer RIGHT holds the SAME peach-wood ruyi upright at a relaxed outward diagonal near shoulder, closed natural grip. RIGHT hand on viewer LEFT still holds exactly TWO yellow talismans slightly outward at chest height. Calm confident small smile, no two-finger sign because this hand grips a physical weapon; no cast effect or beam. Every identity and costume feature unchanged."),
        ]),
        "victory": ([120, 140, 160, 180, 180, 180], [{"name": "custom:victory_pose", "atMs": 640}], [
            ("realize", "Victory reaction begins: boots grounded, shoulders lift a little, wide delighted eyes and a small surprised open mouth. RIGHT hand on viewer LEFT keeps exactly TWO talismans near chest, LEFT hand on viewer RIGHT relaxes the two-finger pose and opens softly near chest. A gentle fresh anticipation pose with both elbows in; not casting."),
            ("smile", "Realize she has won: happy broad open smile, cheeks slightly lifted, eyes smiling but open. RIGHT hand viewer LEFT lifts its exactly TWO talismans to shoulder height; LEFT hand viewer RIGHT forms a small cheerful closed fist near her chest with thumb outside. Torso rises proudly while both boots remain grounded; knee angles and sleeve folds newly redrawn."),
            ("lift", "Begin the victory cheer: RIGHT elbow viewer LEFT lifts higher, exactly TWO talismans rise beside and slightly above her viewer-left hair bun; LEFT small fist viewer RIGHT rises toward cheek height. Head tilts a little to viewer right, bright open smile and cheerful eyes. Knees straighten, both full boots stay planted without jumping; jade ribbons lift gently behind."),
            ("cheer", "Peak happy victory cheer: RIGHT hand on viewer LEFT raises exactly TWO talismans proudly above shoulder beside her hair bun, well inside the top margin. LEFT small fist on viewer RIGHT lifted beside cheek in a celebratory gesture. Joyful closed smiling eyes and wide friendly smile. Upright proud torso, planted boots, no hop, no magic cast or glow. This must be a distinct redrawn raised-arm celebration, not an attack reversal."),
            ("salute", "Ease from the cheer into a friendly victory salute: lower RIGHT hand with exactly TWO talismans from above shoulder to upper chest on viewer LEFT; LEFT hand on viewer RIGHT opens from fist into her familiar TWO-finger salute near cheek. Eyes reopen with a pleased warm smile, chin slightly raised; shoulders relax. Both boots stay grounded, sleeve and ribbon movement settles."),
            ("happy_hold", "Final victory hold: relaxed planted stance and softly bent knees; RIGHT hand viewer LEFT holds exactly TWO fanned talismans proudly at upper chest, elbow angled outward. LEFT hand viewer RIGHT gives her TWO-finger greeting beside the cheek. Bright gentle open smile, open eyes, slight contented head tilt, no casting force. Ribbons and sleeves come nearly to rest. Newly redrawn terminal pose, preserve all identity details."),
        ]),
        "defeat": ([100, 100, 110, 130, 140, 140], [{"name": "custom:defeated", "atMs": 480}], [
            ("startle", "Nonviolent defeat reaction begins: shoulders draw inward, eyebrows lift at inner corners, small surprised mouth, eyes open looking forward. Both boots grounded, knees soften. RIGHT hand viewer LEFT draws exactly TWO talismans close to sternum; LEFT hand viewer RIGHT lowers its two-finger sign toward chest, fingers starting to relax. Not injured, no blood, no effects."),
            ("droop", "Lose heart: chin dips, eyebrows sad, mouth closes into a small unhappy curve. Torso bends slightly forward at hips with shoulders drooping. RIGHT hand viewer LEFT lowers exactly TWO talismans to waist; LEFT hand viewer RIGHT relaxes open with fingers naturally curved beside waist. Both knees bend visibly but both full boots remain planted. Same anatomy, outfit, ribbons and props."),
            ("sink", "Begin sinking into a tired crouch: knees bend more and hips lower, torso inclines forward but both feet remain beneath her. RIGHT hand viewer LEFT holds exactly TWO paper talismans down beside right thigh; LEFT open hand viewer RIGHT hovers near left knee for balance. Sad downward gaze, closed mouth, shoulders rounded. Preserve head and limb physical size while posing downward; do not shrink the whole character."),
            ("crouch", "Low exhausted crouch after losing: hips lowered near heels, knees deeply bent, boots still visible and grounded at their original scale. RIGHT hand viewer LEFT keeps exactly TWO talismans hanging near the right knee, LEFT palm viewer RIGHT rests lightly on left knee. Torso slumps forward, head bowed some, eyes half lowered, no collapse or violence. Robe and trouser folds compress naturally; jade ribbons fall downward."),
            ("bow", "Settle the defeat: retain a stable low crouch with both whole boots visible; RIGHT hand viewer LEFT lets exactly TWO talismans hang toward lower shin, LEFT hand viewer RIGHT supports on her knee. Head bows deeper, eyelids nearly closed with a disappointed expression, shoulders drop further. Same full physical head size and outfit; no dissolve, alpha fade, smoke or effects."),
            ("sad_hold", "Final nonviolent defeated hold: a quiet low crouch sitting near heels, both complete boots grounded, LEFT hand viewer RIGHT resting on left knee. RIGHT hand viewer LEFT holds exactly TWO drooping talismans beside her shin, never dropping or swapping them. Bowed head, eyes softly closed, small sad mouth, shoulders at rest. Jade ribbons hang with gravity, entire character still fully visible; no disappearance, no skeleton deformation or shrinking."),
        ]),
    }
    base = ("Use case: stylized-concept. Asset type: ONE independently redrawn full-body 2D animation key pose for hero-02 苏小铃 in 灵符对弈. "
            "Input1 is her accepted master identity. Input2 is her accepted idle full-body pose for exact camera, body scale and boot baseline, not a pose to copy. Inputs3/4 are binding project Daoist chibi painted palette/material references only; do not copy their interfaces or text. "
            "Identity invariants: same cute young girl, big amber eyes, dark brown twin round hair buns, straight bangs, jade rings and little gold flower hair ornaments, red hair tassels, two long jade-and-gold ribbons flowing to viewer RIGHT, ivory wide sleeves and trousers with gold cloud patterns, teal gold-trim sleeveless robe, round jade belt, red tassels, same two jade/gold boots. "
            "Her anatomical RIGHT hand remains on viewer LEFT holding exactly TWO yellow paper talismans with the existing abstract red decorative markings; never swap hands or mirror. Anatomical LEFT hand stays on viewer RIGHT. "
            "Directly redraw the actual articulated pose, changed hands/elbows/knees/face/cloth folds; no static-image translation, warping, duplicated body parts or mirrored frames. Keep front-three-quarter camera and illumination from upper left. "
            "Canvas: one1254x1254 native RGBA transparent PNG, all hair/boots/ribbons/fingers/talismans/weapon complete. Match input2 physical head/body size and foot baseline around source y1205; no per-frame recentering, no zooming or shrinking to fit. Keep at least24px visible clearance on every edge, use the same central body and floor plane. Real transparent alpha, no ground, cast shadow, backdrop, checkerboard, card frame, UI, labels, text, watermark, panel sheet, extra people, particles or separate FX. Detailed soft hand-painted Daoist Q-version, jade/ivory/warm gold/red accents, no photorealism or plastic3D. ")
    actions = {}
    for action, (durations, events, poses) in spec.items():
        refs = [{"path": MASTER, "role": "accepted hero02 identity, exact asymmetric talisman hand and costume"},
                {"path": POSE, "role": "accepted hero02 full-body idle camera, physical scale and feet baseline"},
                {"path": STYLE[0], "role": "binding project Daoist chibi jade/ivory/gold painted palette and material finish"},
                {"path": STYLE[1], "role": "binding rounded Daoist chibi cloth, jade and ornament finish"}]
        if action == "attack":
            refs.append({"path": WEAPON, "role": "accepted neutral weapon 桃木如意 equipment design; physical melee weapon, not cast FX"})
        frames = []
        for n, (phase, description) in enumerate(poses, 1):
            prompt = base + ("Input5 is the already accepted neutral 桃木如意 equipment design. This action EQUIPS that physical club in her anatomical LEFT hand on viewer RIGHT while preserving the RIGHT-hand two talismans. Ordinary attack must read as an actual club swing, not her existing cast action. " if action == "attack" else "") + f"Action: {action}. Keyframe {n}/6, phase {phase}. Required new pose: " + description
            pp = f"prompts/continuation-20261127/hero-02-{action}/frame-{n:02d}-{phase}-v1.txt"
            sp = f"animations/hero-02/front3q/{action}/source/frame-{n:02d}-v1.png"
            path = ROOT / pp
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(prompt + "\n", encoding="utf-8")
            frames.append({"frame": n, "phase": phase, "source": sp, "prompt": pp, "references": refs})
        actions[action] = {"durationsMs": durations, "events": events, "frames": frames}
    write(PLAN, {"entityId": "hero-02", "master": MASTER, "preparedAt": stamp(), "actions": actions,
                 "scope": "Four missing actions only; all outputs pending user review; no existing acceptance changed"})
    print(json.dumps({"plan": PLAN, "actions": {k: len(v["frames"]) for k, v in actions.items()}}, ensure_ascii=False))


def adopt(args):
    action, index = args.job.rsplit("-", 1)
    frame = read(PLAN)["actions"][action]["frames"][int(index)-1]
    returned = Path(args.returned)
    target = ROOT / frame["source"]
    assert returned.is_file() and not target.exists()
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(returned, target)
    refs = []
    for i, ref in enumerate(frame["references"], 1):
        path = ROOT / ref["path"]
        refs.append({**ref, "absolutePath": str(path), "sha256": sha(path), "inputImageIndex": i,
                     "actuallyViewedBeforeCall": True, "actuallyAttached": True})
    with Image.open(target) as im:
        im.load()
        assert im.mode == "RGBA" and im.format == "PNG"
        alpha = im.getchannel("A")
        bbox = alpha.point(lambda x: 255 if x > 8 else 0).getbbox()
        canvas = list(im.size)
        data = {"file": frame["source"], "sha256": sha(target), "width": im.width, "height": im.height,
                "mode": im.mode, "format": im.format, "alphaExtrema": list(alpha.getextrema()),
                "visibleAlphaAbove8BBox": list(bbox),
                "visibleMarginsLTRBPixels": [bbox[0], bbox[1], im.width-bbox[2], im.height-bbox[3]],
                "sourceColorProfilePresent": bool(im.info.get("icc_profile") or "srgb" in im.info)}
    prompt = (ROOT / frame["prompt"]).read_text(encoding="utf-8").strip()
    data.update(entityId="hero-02", actionId=action, frame=int(index), phase=frame["phase"],
                prompt=frame["prompt"], promptSha256=sha(ROOT / frame["prompt"]), references=refs,
                tool="image_gen.imagegen", route="builtin", art_source="host_image", motionSource="direct_ai_drawn_2d_keyframes",
                nativePixelsUnscaled=True, returnedNativePath=str(returned), actualModel=None, actualQuality=None,
                callId=args.call_id, requestObservedAt=args.started, responseObservedAt=stamp(), recordedAt=stamp(),
                generatedAtEvidence="Local request/response observation only; host disclosed no service generation timestamp/model/quality",
                submittedParameters={"prompt": prompt, "referenced_image_paths": [r["absolutePath"] for r in refs], "transparent_background": True},
                configSnapshot=read("config/image-generation.json"), artAcceptance="candidate_pending_user_review", userReviewConfirmed=False)
    write(frame["source"] + ".generation.json", data)
    write(f"{BASE}/hero-02-{action}-frame-{int(index):02d}-reference-inputs.json", {"file": frame["source"], "absolutePath": str(target), "references": refs, "referenceCollagesUsed": False, "newAcceptances": 0})
    print(json.dumps({"adopted": frame["source"], "nativeCanvas": canvas, "sha256": data["sha256"], "visibleMargins": data["visibleMarginsLTRBPixels"]}, ensure_ascii=False))


def failure(args):
    path = f"{BASE}/hero02-extra-generation-failures.json"
    record = read(path) if (ROOT / path).exists() else {"scope": "Built-in calls returning no image; never counted as generated", "failures": [], "fallbackApiUsed": False}
    record["failures"].append({"job": args.job, "attempt": args.attempt, "requestObservedAt": args.started,
                               "responseObservedAt": stamp(), "error": args.error, "returnedImage": False,
                               "serviceCallId": None, "serviceCallIdEvidence": "No service call ID returned with connection error"})
    write(path, record)
    print(json.dumps({"recordedFailure": args.job, "attempt": args.attempt}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    subs.add_parser("prepare")
    adopter = subs.add_parser("adopt")
    adopter.add_argument("--job", required=True)
    adopter.add_argument("--returned", required=True)
    adopter.add_argument("--started", required=True)
    adopter.add_argument("--call-id", default=None)
    failed = subs.add_parser("failure")
    failed.add_argument("--job", required=True)
    failed.add_argument("--attempt", type=int, required=True)
    failed.add_argument("--started", required=True)
    failed.add_argument("--error", required=True)
    args = parser.parse_args()
    prepare() if args.command == "prepare" else adopt(args) if args.command == "adopt" else failure(args)
