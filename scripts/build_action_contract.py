"""Write the planned card-portrait action inventory; never synthesizes animation."""
from pathlib import Path
from datetime import datetime, timezone
import json

ROOT = Path(__file__).resolve().parents[1]
if (ROOT / "animations/action-contract.json").exists():
    raise SystemExit("Existing contract contains production history; update it in place instead of rebuilding.")
TEMPLATES = {
    "idle": {"kind": "cycle", "targetDurationMs": 1600, "targetFrames": 4, "events": [], "motion": "直接绘制4个有区别的呼吸/眨眼关键姿势，形成前向闭合循环；头脸、法器及比例稳定，禁止整体静图平移代替动作"},
    "enter": {"kind": "oneshot", "targetDurationMs": 560, "targetFrames": 6, "events": [{"name": "custom:reveal", "atMs": 240}], "motion": "直接绘制蓄势、亮相、展法器和收势等关键姿势；召唤光效另交付"},
    "cast": {"kind": "oneshot", "targetDurationMs": 720, "targetFrames": 6, "events": [{"name": "custom:cast", "atMs": 320}], "motion": "直接绘制6帧准备、聚气、释放、收势；粒子另交付"},
    "attack": {"kind": "oneshot", "targetDurationMs": 640, "targetFrames": 6, "events": [{"name": "hit", "atMs": 240}], "motion": "直接绘制6帧准备、蓄力、攻击发力、跟随、回收、归位，保持镜头和持械侧；飞行弹道另交付"},
    "hurt": {"kind": "oneshot", "targetDurationMs": 400, "targetFrames": 4, "events": [{"name": "custom:recoil", "atMs": 160}], "motion": "直接绘制4帧受击、后挫、缓和、恢复，不只闪烁整张卡图"},
    "victory": {"kind": "oneshot", "targetDurationMs": 960, "targetFrames": 6, "events": [{"name": "custom:victory_pose", "atMs": 640}], "motion": "直接绘制符合身份的笑容、手势与终止姿态；禁止倒放攻击帧"},
    "defeat": {"kind": "oneshot", "targetDurationMs": 720, "targetFrames": 6, "events": [{"name": "custom:defeated", "atMs": 480}], "motion": "直接绘制失落、法器下垂和终止姿态，亲切无血腥；消散特效另交付"},
    "exit": {"kind": "oneshot", "targetDurationMs": 560, "targetFrames": 6, "events": [{"name": "custom:leave", "atMs": 400}], "motion": "直接绘制6帧角色收势退场，与独立烟云配合；非整张静图缩小淡出"},
}

heroes = [("hero-01", "沈青岚", "剑修，年轻男性"), ("hero-02", "苏小铃", "符师，年轻女性"), ("hero-03", "胡百草", "丹修，白眉老者")]
entities = [{"id": i, "name": n, "role": "hero", "identity": identity, "actions": ["idle", "enter", "attack", "cast", "hurt", "victory", "defeat"]} for i, n, identity in heroes]
entities += [{"id": f"enemy-{i:02d}", "name": f"教学敌手{i:02d}（待独立设定）", "role": "tutorial_enemy", "identity": None, "actions": ["idle", "enter", "attack", "hurt", "defeat"]} for i in range(1, 7)]
for faction in range(1, 4):
    for i in range(1, 15):
        entities.append({"id": f"collectible-f{faction:02d}-minion-{i:02d}", "name": None, "role": "minion", "identity": None, "actions": ["idle", "enter", "attack", "hurt", "exit"]})
for i in range(1, 19):
    entities.append({"id": f"collectible-neutral-minion-{i:02d}", "name": None, "role": "minion", "identity": None, "actions": ["idle", "enter", "attack", "hurt", "exit"]})
for i in range(1, 13):
    entities.append({"id": f"token-{i:02d}", "name": None, "role": "token_minion", "identity": None, "actions": ["idle", "enter", "attack", "hurt", "exit"]})

entries = []
for entity in entities:
    entity["viewIds"] = ["portrait-front-three-quarter"]
    entity["masterStatus"] = "pending_master_review"
    entity["approvedMaster"] = None
    entity["mirrorAllowed"] = False
    for action in entity["actions"]:
        entries.append({
            "id": f"anim-{entity['id']}-portrait-{action}",
            "entityId": entity["id"], "viewId": "portrait-front-three-quarter", "actionId": action,
            "status": "pending_direct_2d_keyframes", "acceptanceStatus": "not_reviewed",
            "motionSource": "direct_ai_drawn_2d_keyframes",
            "designSpecification": TEMPLATES[action], "actualFrames": None, "actualDurationMs": None,
            "actualSourceCanvas": None, "actualOutputCanvas": None, "actualAnchor": None,
            "actualFps": None, "approvedMaster": None, "generatedClip": None,
            "outputDirectory": f"delivery/animations/{entity['id']}/portrait/{action}",
            "rgbaSequence": None, "atlas": None, "sliceMap": None, "playbackPreview": None,
            "generationRecord": None, "model": None, "quality": None,
            "blockers": ["approved_character_master_missing", "direct_2d_keyframes_not_yet_generated"],
            "unityValidation": "not_started",
        })

payload = {
    "schema": "lingfu-duiyi.action-contract.v2", "gameName": "灵符对弈", "gameId": "lingfu-duiyi",
    "createdAt": datetime.now(timezone.utc).isoformat(),
    "scopeBasis": "用户授权无源码情况下按常规双人回合制集换式卡牌推进；这是本项目建议首发规格，不是原作已实现功能证明。",
    "technicalRoute": "2D hand-painted card portraits and minion tokens; no world navigation sprites or 3D models",
    "motionSource": "direct_ai_drawn_2d_keyframes",
    "motionAuthorization": {"date": "2026-10-29", "basis": "用户最新明确要求标准2D直接制作几帧动作，覆盖此前图生视频流程要求；先制作沈青岚普通攻击6帧"},
    "videoRequired": False,
    "historicalVideoRoute": {"route": "none", "evidence": "logs/forge-doctor.json", "status": "superseded_not_a_current_blocker"},
    "coordinateContract": {
        "specificationOnly": True, "sourceTargetCanvas": [1024, 1024], "exportTargetCanvas": [512, 512],
        "sourceTargetAnchor": [512, 640], "exportTargetAnchor": [256, 320],
        "sourceOrigin": "top-left, +x right, +y down, pixels", "anchorKind": "chest-center; not world foot contact",
        "unityPivotSuggested": [0.5, 0.375], "pixelsPerUnitSuggested": 100,
        "resampling": "premultiplied-alpha area downscale only; never upscale",
        "filterSuggested": "Bilinear", "mipmapsSuggested": False,
        "atlasMaxSideSuggested": 4096, "atlasPaddingPxSuggested": 4, "atlasExtrudePxSuggested": 2,
        "allowRotation": False, "allowPerFrameTrim": False, "alpha": "true RGBA, straight alpha PNG",
        "timing": "durationMs array authoritative; 4/6 keyframe counts are initial art briefs, reviewed motion may change count and timing",
    },
    "notApplicable": ["MMORPG角色创建/装备纸娃娃", "世界地图行走、奔跑、跳跃", "机械八方向", "骑乘导航动作", "3D骨骼与模型动画"],
    "requiredPerAcceptedAction": ["approved master reference/hash", "direct-AI-keyframe prompt and image provenance", "RGBA PNG sequence", "atlas and source-frame rect mapping", "per-frame integer milliseconds", "loop/oneshot flag", "art event cues", "canvas/anchor/scale transform", "actual-speed GIF or HTML playback", "light/dark contact sheets", "visual acceptance and numeric QA", "Unity import suggestions, not engine approval"],
    "summary": {"entities": len(entities), "heroes": 3, "tutorialEnemies": 6, "collectibleMinions": 60, "tokenMinions": 12, "viewsPerEntity": 1, "actions": len(entries), "completed": 0, "accepted": 0},
    "entities": entities, "actions": entries,
}
(ROOT / "animations" / "action-contract.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(payload["summary"], ensure_ascii=False))
