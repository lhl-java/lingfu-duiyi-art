"""Write the independent hero03 attack native-keyframe plan before generation."""
import hashlib, json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MASTER = "delivery/characters/hero-03/master.png"
PLAN = "records/continuation-20261127/hero03-attack-native-plan.json"
PHASES = ["ready", "windup", "strike", "follow", "recover", "guard"]
DURATIONS = [100, 140, 70, 90, 100, 140]
POSES = [
    "READY / ANTICIPATION. Both boots remain planted. Bend both knees a little, bring his right-hand jade gourd DOWN from the master's high salute to beside the viewer-left waist; right elbow bends back. His torso leans only slightly toward viewer-right as preparation for a short gourd strike toward viewer-left. Keep his left-hand bronze censer upright at viewer-right lower chest. A small determined closed-mouth smile, eyes open and focused. This is a genuinely redrawn preparation posture, not the master pose.",
    "WINDUP / LOAD. His same right hand draws the complete jade gourd farther BACK and UP beside his viewer-left shoulder, with the elbow bending outward and rearward. Twist the shoulders slightly toward viewer-right, soften the knees, and compress the body for the strike. His left hand cradles the upright bronze censer closer to the viewer-right side of his abdomen. Keep both boots planted, no step or slide. His brows show concentration. The gourd, right forearm, bent sleeve, shoulder twist and knee folds are newly drawn for a visibly loaded attack pose.",
    "STRIKE / HIT KEYFRAME at 240ms. The same right hand sharply THRUSTS the jade gourd outward toward VIEWER-LEFT at roughly lower-chest height. The right elbow nearly straightens, with a clear gap between gourd and face. His shoulders untwist toward viewer-left, torso inclines into the short punch, knees still bent. The left arm keeps the complete upright bronze censer close at viewer-right waist. Both boots stay planted; no lunge step. Gourd remains firmly held, never thrown. Focused open eyes and small exertion mouth. Clearly draw the forward right-arm extension, sleeve compression and torso turn; this is the main physical hit, no magic projectile.",
    "FOLLOW-THROUGH. After the short punch toward viewer-left, the right-hand gourd has swept a little LOWER and farther OUT on viewer-left, the elbow now softens slightly. His upper body follows the strike and beard/robe hems trail subtly toward viewer-right. His left hand continues to support the same upright bronze censer beside viewer-right abdomen. Both boots planted in their original ground positions, front knee deeper than the recovering rear knee. This is an independently drawn follow-through silhouette, distinguishable from strike by the lowered gourd, softer elbow, shoulder angle and cloth settling. No trails or duplicate limbs.",
    "RECOVERY. Retract the same jade gourd toward the viewer-left lower chest with a clearly bent right elbow; shoulders turn back toward the neutral front-three-quarter view and the knees begin to straighten. The left hand raises the same upright bronze censer slightly back to viewer-right lower-chest height. Both boots remain in their planted positions, no foot slide. Beard and robe hems settle. Calm focused expression becomes a small friendly smile. This pose is between follow-through and rest, not a duplicate or reversed earlier drawing.",
    "GUARD / RETURN TO READY. Return to an upright balanced front-three-quarter stance very close to the accepted master's body framing and boot positions. The right hand lifts its same jade gourd beside the viewer-left cheek, slightly below the master's salute; right elbow comfortably bent. The left hand supports the same upright bronze censer at viewer-right chest. Knees relaxed, robe and beard settle, warm closed-mouth smile. This final independently redrawn rest pose completes the one-shot physical attack and holds cleanly; do not reuse master pixels or any earlier frame."
]

BASE = """Use case: identity-preserve
Asset type: one complete native 2D hand-painted Daoist chibi character animation keyframe, Hu Baicao / hero-03 / ordinary attack.
Input image 1 is the project's accepted full-body Hu Baicao master, native 1254 square. It is the exact identity, costume, equipment ownership, body proportion, palette, painting finish, camera and framing authority. Use it as the actual visual input. Do not create a portrait crop or a new character.
Output: exactly ONE character in ONE 1254 by 1254 square RGBA PNG, genuinely transparent background, complete full body including bun, gourd, tassel, censer, both hands, robe hems and both boots. No sheet, no grid, no labels, no text, no ground shadow, no scenery, no particles or attack FX.
Identity locks: cheerful elderly male Daoist alchemist with the same very large round head and short rounded body; white topknot, jade-and-gold circular hair ornament and horizontal hairpin, white brows, warm peach cheeks, curled white moustache and divided white beard tied with gold/jade, jade-green outer robe with gold cloud motifs, ivory robe/trousers, gold cloud cuffs and trim, jade belt medallion, jade-and-ivory boots. Preserve these exact original designs and softly painted shaded material, never 3D, modern game style, pixel art, anime cel shading or armor.
Equipment ownership MUST stay unchanged: anatomical RIGHT hand, on VIEWER-LEFT, holds ONE complete jade double-lobed gourd with a round jade stopper, red waist cord, bead chain and red tassel. Anatomical LEFT hand, on VIEWER-RIGHT, supports ONE complete lidded round bronze tripod censer with gold cloud decoration and two handles. Never swap hands, mirror the sprite, add weapons, drop the censer, throw the gourd, or change the equipment.
Camera and fixed scale: same front three-quarter view and focal length as master, same head size, same short body volume. No camera zoom. Keep the character at the master's native scale: top of hair about y=28, both boot soles about y=1208, centre line about x=627. Preserve approximate planted boot contact regions around viewer-left x=420 and viewer-right x=775. Use real pose changes in arms, shoulders, torso, knees, beard and robe folds, not a shifted or scaled copy. Keep every visible extremity at least 20 pixels from all canvas edges, including the gourd in an extended attack. If the extended arm needs room, articulate the elbow, never shrink the whole character.
Frame intent: a short, grounded physical gourd jab toward viewer-left; his left-hand censer stays safely upright. Projectile/FX are separate assets and must not appear here.
POSE_REQUEST
Keep the master identity, equipment, costume, front-three-quarter camera and 2D Daoist Q-version painting style completely stable. Draw the requested absolute pose from that master.
"""

def sha(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
def write(p, data):
    q=ROOT/p; q.parent.mkdir(parents=True,exist_ok=True)
    q.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def main():
    frames=[]
    for i,(phase,pose,duration) in enumerate(zip(PHASES,POSES,DURATIONS),1):
        prompt=f"prompts/continuation-20261127/hero-03-attack/native-frame-{i:02d}-{phase}-v1.txt"
        target=ROOT/prompt
        if target.exists(): raise RuntimeError(f"Refuse to replace {prompt}")
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(BASE.replace("POSE_REQUEST",f"Frame {i}/6: {pose}"),encoding="utf-8")
        frames.append(dict(frame=i,phase=phase,durationMs=duration,startMs=sum(DURATIONS[:i-1]),prompt=prompt,promptSha256=sha(prompt),source=f"animations/hero-03/front3q/attack/source/frame-{i:02d}-native-v1.png",referenceInputRecord=f"records/continuation-20261127/hero-03-attack-native-frame-{i:02d}-reference-inputs.json"))
    write(PLAN,dict(entityId="hero-03",entityName="胡百草",actionId="attack",contractActionId="anim-hero-03-portrait-attack",recordedAt=datetime.now(timezone.utc).isoformat(),artSource="host_image",route="builtin_image_gen",tool="image_gen.imagegen",actualModel=None,actualQuality=None,approvedMaster=dict(path=MASTER,absolutePath=str(ROOT/MASTER),sha256=sha(MASTER),originalNativeSource="art/characters/hero-03-master-v1.png",originalNativeSha256=sha("art/characters/hero-03-master-v1.png")),sourceNativeCanvas=[1254,1254],deliveryCanvas=[1344,1344],sourceOffset=[45,45],sourceScale=1,perFrameTransformsForbidden=True,alphaCleanupForbidden=True,frames=frames,durationsMs=DURATIONS,totalDurationMs=sum(DURATIONS),loop=False,events=[dict(name="hit",atMs=240)],status="candidate_pending_user_review",unityValidation="not_started",notes=["Six separate native AI-drawn poses; no duplication, reverse, crop, fit, shift or source editing.","Master actually inspected through view_image; it is full body, not portrait.","Only accepted hero03 master is needed as the actual generation reference; no modern game reference or unapproved action reference."] ))
    print(json.dumps(dict(plan=PLAN,frameCount=len(frames),totalDurationMs=sum(DURATIONS)),ensure_ascii=False))

if __name__=="__main__": main()
