"""Migrate only planning fields, preserving existing motion output evidence and review."""
from pathlib import Path
from datetime import datetime, timezone
import ast, copy, hashlib, json

ROOT = Path(__file__).resolve().parents[1]
NOW = lambda: datetime.now(timezone.utc).isoformat()
contract_path = ROOT / "animations/action-contract.json"
contract = json.loads(contract_path.read_text(encoding="utf-8"))
if contract.get("motionSource") == "direct_ai_drawn_2d_keyframes" and len(contract.get("actions", [])) == 411:
    raise SystemExit("Direct-2D/411 migration already applied; preserve newer production evidence and update targeted fields only.")
old_count = len(contract["actions"])
tree = ast.parse((ROOT / "scripts/build_action_contract.py").read_text(encoding="utf-8"))
templates = next(ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "TEMPLATES" for t in node.targets))
contract["schema"] = "lingfu-duiyi.action-contract.v2"
contract["updatedAt"] = NOW()
contract["motionSource"] = "direct_ai_drawn_2d_keyframes"
contract["videoRequired"] = False
contract.pop("videoGenerationRoute", None)
contract.pop("routeEvidence", None)
contract["historicalVideoRoute"] = {"route": "none", "evidence": "logs/forge-doctor.json", "status": "superseded_not_a_current_blocker", "note": "此前视频方案没有可用路由是历史事实；用户现要求标准2D直接关键帧，不依赖视频。"}
contract["motionAuthorization"] = {"date": "2026-10-29", "basis": "用户最新明确要求标准2D直接制作几帧动作，替代此前视频流程；协调者据此指派普通攻击6帧示范，待机4、受击4、施法6、退场6为起始建议。", "scopeAddition": "本作法器作为武器型卡牌，三位英雄均可装备中立法器发动普通攻击；追加3项attack，原有动作保留，411总项。", "firstAction": "hero-01/front3q/attack", "firstActionStatus": "in_progress_not_accepted"}
contract["coordinateContract"]["timing"] = "durationMs数组为交付真值；4/6帧是起始关键姿势建议，按实际节奏调整，不机械同帧数或倒放。"
contract["coordinateContract"]["fullBodyDemonstration"] = {"sourceCanvas": [1254,1254], "sourceAnchorSuggested": [627,1206], "unityPivotSuggested": [0.5,1-1206/1254], "note": "仅hero01首个全身攻击示范的建议；实际变换以完成的整动作记录为准。卡内肖像胸点与全身脚面不可混用。", "review": "qa/hero-01-attack-frame01-anchor-review.json"}
contract["requiredPerAcceptedAction"] = ["approved master reference/hash", "direct-AI-keyframe prompt and image provenance", "RGBA PNG sequence", "atlas and source-frame rect mapping", "per-frame integer milliseconds", "loop/oneshot flag", "art event cues", "canvas/anchor/scale transform", "actual-speed GIF or HTML playback", "light/dark contact sheets", "visual acceptance and numeric QA", "Unity import suggestions, not engine approval"]
for entity in contract["entities"]:
    if entity["role"] == "hero" and "attack" not in entity["actions"]:
        entity["actions"].insert(entity["actions"].index("cast"), "attack")
        sibling = next(a for a in contract["actions"] if a["entityId"] == entity["id"] and a["actionId"] == "cast")
        action = copy.deepcopy(sibling)
        action.update({"id": f"anim-{entity['id']}-portrait-attack", "actionId": "attack", "status": "pending_direct_2d_keyframes", "acceptanceStatus": "not_reviewed", "designSpecification": templates["attack"], "actualFrames": None, "actualDurationMs": None, "rgbaSequence": None, "atlas": None, "sliceMap": None, "playbackPreview": None, "generationRecord": None, "outputDirectory": f"delivery/animations/{entity['id']}/portrait/attack"})
        contract["actions"].append(action)
for action in contract["actions"]:
    action["motionSource"] = "direct_ai_drawn_2d_keyframes"
    if action.get("actualFrames") is None:
        action["designSpecification"] = templates[action["actionId"]]
    if action.get("status") == "pending_master_and_video_route":
        action["status"] = "pending_direct_2d_keyframes"
    action["blockers"] = [b for b in action.get("blockers",[]) if b != "authorized_image_to_video_route_missing"]
    if action.get("actualFrames") is None and "direct_2d_keyframes_not_yet_generated" not in action["blockers"]:
        action["blockers"].append("direct_2d_keyframes_not_yet_generated")
first = next(a for a in contract["actions"] if a["entityId"] == "hero-01" and a["actionId"] == "attack")
first_path = ROOT / "animations/hero-01/front3q/attack/source/frame-01-v1.png"
if first_path.exists():
    first["status"] = "in_progress_direct_2d_keyframes"
    first["workingSourceDirectory"] = "animations/hero-01/front3q/attack/source"
    first["inProgressSourceFrames"] = [{"file": first_path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(first_path.read_bytes()).hexdigest(), "generationRecord": first_path.with_suffix(".png.generation.json").relative_to(ROOT).as_posix(), "purpose": "准备帧，未证明整段动作通过"}]
    first["blockers"] = [b for b in first["blockers"] if b != "approved_character_master_missing"]
    first["blockers"].append("remaining_attack_keyframes_and_full_action_review_pending")
contract["summary"].update({"actions": len(contract["actions"]), "heroActions": 21, "tutorialEnemyActions": 30, "minionAndTokenActions": 360})
assert len(contract["entities"]) == 81 and len(contract["actions"]) == 411
assert len({a["id"] for a in contract["actions"]}) == 411
assert all("authorized_image_to_video_route_missing" not in a.get("blockers",[]) for a in contract["actions"])
contract_path.write_text(json.dumps(contract, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")

DOCUMENT = '''# 《灵符对弈》标准2D动作生产合同

2026-10-29 当前方案：用户最新明确要求按标准2D直接制作几帧动作，替代此前图生视频流程。本项目使用内置 `image_gen` 直接绘制真正不同的动作关键姿势；`motionSource=direct_ai_drawn_2d_keyframes`。视频不再是前置，也不作为当前动作生产的阻塞。

机器清单为 `animations/action-contract.json`。三位英雄都可装备武器型中立法器并发动普通攻击，因此在原动作基础上追加三项 `attack`，保留原有 `cast` 等动作，当前为81实体、411动作。普通攻击不能算作施法，也不删除旧动作来维持旧数量。

## 当前范围与状态

| 实体 | 数量 | 动作 | 项数 |
|---|---:|---|---:|
| hero-01..03 | 3 | idle、enter、attack、cast、hurt、victory、defeat | 21 |
| enemy-01..06 | 6 | idle、enter、attack、hurt、defeat | 30 |
| 可收集灵侍 | 60 | idle、enter、attack、hurt、exit | 300 |
| token-01..12 | 12 | idle、enter、attack、hurt、exit | 60 |
| 合计 | 81 |  | 411 |

剑修沈青岚、符师苏小铃、丹修胡百草及其余灵侍均按各自母版保留身份。统一为卡牌所需的正面略3/4单方向，不制作MMORPG导航、八方向行走或3D骨骼。法术/法器卡无独立人物时，不强加人物动作；技能和命中特效另列资源。

首个示范是沈青岚普通攻击6帧。`animations/hero-01/front3q/attack/source/frame-01-v1.png` 已有准备姿势源图，尚不能据一张图将整段动作标为通过。合同中所有整动作仍未完成/未验收；根协调者维护后续帧、图集和验收结果。

## 起始帧数与节奏

| 动作 | 起始帧数 | 关键姿势 | 初始时长建议 |
|---|---:|---|---:|
| 普通攻击 | 6 | 准备、蓄力、发力、跟随、回收、归位 | 640ms |
| 待机 | 4 | 中性、吸气/眨眼、呼气、自然回环 | 1600ms |
| 受击 | 4 | 触击、后挫、缓和、恢复 | 400ms |
| 施法 | 6 | 预备、聚气、聚气加强、释放、余势、收势 | 720ms |
| 退场 | 6 | 反应、失力/收势、转换、退出、消散配合、结束 | 560ms |
| 出场 | 6（项目建议） | 蓄势、亮相、展开、稳定 | 560ms |
| 胜利 | 6（项目建议） | 反应、身份手势、终止姿态 | 960ms |
| 失败 | 6（项目建议） | 受挫、法器下垂、终止姿态 | 720ms |

帧数和时长均为起始设计，按实际动作调整。交付的每帧整数毫秒时长数组为真值，允许不同动作、不同帧有不同停留时间。不能倒放攻击代替收势，不能复制同一静图、平移静图、仅缩放/闪烁或简单骨骼变形冒充新关键姿势。

## 逐动作制作

1. 实际查看并核实该实体母图和当前风格参考；记录身份、视角、服饰、法器持侧、比例、配色与母图哈希。非对称装备不直接镜像。
2. 给一个动作明确分解关键姿势。每帧均以同一母图和已核实姿势作为真实参考输入；也可生成同一动作的逐帧母表，但必须逐格检查身份、原生细节、动作阶段、边距和尺度。母表不能声称每格拥有整图的原生分辨率。
3. 使用内置 `image_gen` 直接绘制各姿势。每个生成/编辑输出保存实际提示词、参考顺序、配置快照、提交参数、返回证据与时间依据。无型号/质量披露时保留 `null`，不把配置目标当返回证明。
4. 原始帧/母表与切片、抠图、配准、裁切和缩放分别记录来源链。真实Alpha优先；若加工取得Alpha，检查色边、漏抠、光晕及半透明。新增付费API/CLI仍须用户明确授权，本轮不切换路线。
5. 固定整动作画布、身体尺度和定位基准。统一源到交付变换；禁止逐帧按透明包围盒裁切、缩放或把手脚强制吸附。攻击伸展、蹲身、迈步、浮空和后坐等有意位移必须保留。
6. 实看逐帧图、明暗背景联系表和实际速度播放。核对身份、朝向、脸部、四肢、法器、衣袖、比例、脚底、循环接缝和发力/恢复过程；自动像素检查只能辅助，不能代替视觉验收。
7. 只有该动作全帧、透明序列、图集、切片映射、时序、定位、播放预览和来源齐全并通过后，才更新整动作完成与验收状态。

## 画布与定位

卡内肖像的初始目标为源1024方、输出512方，胸点源(512,640)、输出(256,320)，左上为原点，X右Y下、像素为单位。原始生成尺寸按实测记录，不能放大冒充原生细节。

首个沈青岚示范为完整全身姿态，实际源图1254方。建议与母图使用固定脚面基准，不将卡内胸点误当全身脚点。对准备帧的独立检查见 `qa/hero-01-attack-frame01-anchor-review.json`；建议源Anchor=(627,1206)，Unity normalized Pivot约(0.5,0.03828)。这是接入/配准建议，实际整动作变换和动作包络完成后再定稿。

武器、发带和衣袖要有运动余量。生成源已经截断的肢体不能用透明补边冒称修复。实际输出低于目标尺寸时保留限制，不能通过上采样宣称原生高清。

## 交付与Unity边界

每动作提供真实RGBA PNG序列、图集与Rect映射、实体/动作/方向ID、帧序与逐帧时长、loop/oneshot、关键姿势事件、画布/Pivot/Anchor/尺度/原点/单位、GIF或本地实际速度预览、逐图来源与加工链及视觉验收。

图集建议最大4096、间距4px、外延2px、不旋转、不逐帧trim；按实际包调整。Unity建议Sprite Multiple、Bilinear、PPU100、UI动作关闭mipmap；须读取真实Rect和Pivot，压缩与设备内存待下一阶段验证。

本阶段没有Unity Animator、Prefab、C#、场景装配或引擎运行验收。原静态卡图、透明肖像、2D关键帧源图、正式动作包与Unity接入分别记录，不能互相替代。

## 历史视频方案

早先参考agent-sprite-forge采用母图→逐动作视频→抽帧的方案；`logs/forge-doctor.json` 当时确实显示没有视频路由。该事实保留在 `motion-reference-audit.md`，但用户现已改为直接2D关键帧，因此它不是当前阻塞，也不得据此把可制作的直接2D动作停在“缺视频能力”。参考仓库的身份、配准、循环、透明边缘、时序与验收方法继续适用，示例像素风和默认角色/尺寸不采用。
'''
(ROOT / "docs/action-production.md").write_text(DOCUMENT, encoding="utf-8")
audit_path = ROOT / "docs/motion-reference-audit.md"
audit = audit_path.read_text(encoding="utf-8")
notice = "> 当前授权更新（2026-10-29）：用户已改为标准2D直接绘制关键帧，`motionSource=direct_ai_drawn_2d_keyframes`。以下视频路由检查为历史旧方案，不是当前动作生产前置或阻塞。当前81实体、411动作；三英雄新增普通attack，整动作均未完成/未验收。详见 action-production.md。\n\n"
if "当前授权更新" not in audit:
    audit = audit.replace("# 动作参考核实记录\n\n", "# 动作参考核实记录\n\n" + notice)
audit = audit.replace("本阶段真实人物动作缺少生成能力", "历史视频方案缺少生成路由；当前直接2D关键帧不依赖此能力")
audit = audit.replace("当前动作合同列出 81 个实体、408 个动作，已生成 0、已验收 0。卡图和英雄静态图后续即使完成，也不自动改变这些状态。解决视频入口后仍需逐项真实生成和视觉验收。", "当前动作合同列出81个实体、411个动作；整动作已完成0、已验收0。首个普通攻击已有单张准备姿势，不等于整动作完成。静态卡图、英雄母图和直接2D关键帧必须分别计数；后续按直接2D路线逐项绘制、整理和验收，无需先解决视频入口。")
audit_path.write_text(audit, encoding="utf-8")
checks = {"schema": "lingfu-duiyi.action-contract-check.v2", "checkedAt": NOW(), "status": "contract_valid_direct2d_actions_not_accepted", "checks": [{"id": "entity-count", "passed": len(contract["entities"]) == 81, "actual": len(contract["entities"]), "expected": 81}, {"id": "action-count", "passed": len(contract["actions"]) == 411, "actual": len(contract["actions"]), "expected": 411}, {"id": "unique-action-ids", "passed": len({a["id"] for a in contract["actions"]}) == 411}, {"id": "hero-normal-attacks-required", "passed": all(any(a["entityId"] == f"hero-{i:02d}" and a["actionId"] == "attack" for a in contract["actions"]) for i in range(1,4))}, {"id": "video-not-a-hard-prerequisite", "passed": contract["videoRequired"] is False and all("authorized_image_to_video_route_missing" not in a.get("blockers",[]) for a in contract["actions"])}], "actualCompletedActions": 0, "actualAcceptedActions": 0, "inProgressAction": "hero-01/front3q/attack", "notProven": ["full action identity consistency", "complete timing and loop playback", "alpha edges in every frame", "Unity import"], "contractSha256": hashlib.sha256(contract_path.read_bytes()).hexdigest()}
(ROOT / "qa/action-contract-check.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print(json.dumps({"oldActionCount": old_count, "currentActionCount": len(contract["actions"]), "videoRequired": False, "currentMotionSource": contract["motionSource"]}, ensure_ascii=False))
