"""Record recoverable actual hero02 work; never infer completed actions."""
import datetime as dt
import hashlib
import html
import json
import os
from pathlib import Path
import re
from urllib.parse import quote, unquote

ROOT = Path(__file__).resolve().parents[1]
BASE = "records/continuation-20261127"
PAGE = ROOT / "previews/continuation-20261127/hero02-extra-progress.html"


def read(p):
    return json.loads((ROOT / p).read_text(encoding="utf-8-sig"))


def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def url(p):
    assert (ROOT / p).is_file(), p
    return quote(os.path.relpath(ROOT / p, PAGE.parent).replace("\\", "/"), safe="/:")


def main():
    plan = read(BASE + "/hero02-extra-generation-plan.json")
    actual, remaining, actions = [], [], []
    for action, body in plan["actions"].items():
        count = 0
        for frame in body["frames"]:
            p = frame["source"]
            generation = p + ".generation.json"
            if (ROOT / p).is_file() and (ROOT / generation).is_file():
                g = read(generation)
                assert sha(p) == g["sha256"] and sha(g["prompt"]) == g["promptSha256"]
                assert g["actualModel"] is None and g["actualQuality"] is None
                for ref in g["references"]:
                    assert (ROOT / ref["path"]).is_file() and sha(ref["path"]) == ref["sha256"]
                count += 1
                actual.append({"action": action, "frame": frame["frame"], "phase": frame["phase"],
                               "source": p, "absoluteSourcePath": str(ROOT / p), "sha256": g["sha256"],
                               "generationRecord": generation, "prompt": frame["prompt"], "references": g["references"]})
            else:
                remaining.append({"action": action, "frame": frame["frame"], "phase": frame["phase"],
                                  "sourceTarget": p, "prompt": frame["prompt"],
                                  "suggestedReferenceInputsNotActuallySubmittedSuccessfully": frame["references"]})
        manifest = f"delivery/animations/hero-02/front3q/{action}/animation.json"
        actions.append({"action": action, "sourceFramesSaved": count, "requiredFrames": 6,
                        "completeCandidatePackageExists": (ROOT / manifest).is_file(),
                        "manifest": manifest if (ROOT / manifest).is_file() else None,
                        "artAcceptance": "candidate_pending_user_review" if count == 6 and (ROOT / manifest).is_file() else "incomplete_not_an_animation_delivery"})
    failures = read(BASE + "/hero02-extra-generation-failures.json")
    record = {"recordedAt": dt.datetime.now(dt.timezone.utc).isoformat(), "entityId": "hero-02",
              "scope": "Four assigned missing actions; actual saved images only; no shared acceptance changed",
              "plannedSourceFrames": 24, "savedSourceFrames": len(actual), "remainingSourceFrames": len(remaining),
              "completePendingActionPackages": sum(a["completeCandidatePackageExists"] for a in actions),
              "failedBuiltinRequests": len(failures["failures"]), "networkStatus": "connection_failures_recurred_after_one_retry_per_affected_frame",
              "nextAction": "Resume attack03/04 only after network state changes; both exhausted the current single retry. Then finish attack05/06, victory01..06 and defeat01..06.",
              "actions": actions, "actualSavedImages": actual, "remaining": remaining,
              "failureRecord": BASE + "/hero02-extra-generation-failures.json", "apiFallbackUsed": False,
              "reviewItems": BASE + "/review-hero02-extra-items.json", "sharedInventoryModified": False,
              "userVisualReviewStatus": "pending", "unityValidation": "not_started"}
    (ROOT / (BASE + "/hero02-extra-progress.json")).write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = ["# 苏小铃四套补充动作：实际保存与接续", "", f"已保存{len(actual)}/24张真实原生源图；完整候选动作{record['completePendingActionPackages']}套，全部待用户审核。剩余{len(remaining)}张尚未生成。", "",
          "入场6帧整包已齐；攻击只保存01/02两帧，不能计作完整动作。攻击03/04各首尝和一次重试均连接失败；胜利、退场尚未开始出图。没有API备用调用。", "",
          "接续：网络恢复后重新实际打开每帧全部参考，再由内置image_gen重绘缺帧；每返回立刻用hero02_extra_sources.py adopt保存。源齐6帧后实看脚点并写registration，再运行package_hero02_extra_candidate.py。不要重画已保存帧或覆盖已验收idle/hurt/cast。", "",
          "## 参考图：按已保存成图逐张记录", "", "以下均为该帧实际输入，且本轮在生成前使用view_image实际打开；没有使用参考拼图。没有把尚未生成帧的建议参考列作实际成功出图输入。", ""]
    blocks = []
    for item in actual:
        md += [f"### {item['action']} {item['frame']:02d} · {item['phase']}", "", f"成图：`{item['absoluteSourcePath']}`", ""]
        lines = []
        for ref in item["references"]:
            md.append(f"- `{ref['absolutePath']}`：{ref['role']}。SHA256 `{ref['sha256']}`。")
            lines.append(f"<li><code>{html.escape(ref['absolutePath'])}</code><br>{html.escape(ref['role'])}</li>")
        md.append("")
        blocks.append(f'<article><h2>{item["action"]} {item["frame"]:02d} · {item["phase"]}</h2><img loading="lazy" src="{url(item["source"])}"><p><a href="{url(item["source"])}">原生1254 PNG</a> · <a href="{url(item["generationRecord"])}">生成记录</a> · <a href="{url(item["prompt"])}">实际提示词</a></p><details><summary>实际参考图</summary><ol>{"".join(lines)}</ol></details></article>')
    (ROOT / (BASE + "/hero02-extra-progress.md")).write_text("\n".join(md), encoding="utf-8")
    page = '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>苏小铃补充动作 · 可恢复进度</title><style>body{background:#eee6d4;color:#173c35;font:16px/1.6 system-ui;margin:24px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:18px}article{padding:16px;background:#fffcf4;border-radius:12px}img{width:100%;background:#173c35}code{font-size:11px;overflow-wrap:anywhere}a{color:#16725b}h2{font-size:20px}</style><h1>苏小铃补充动作：8张已保存源图</h1><p>完整入场候选1套；攻击只有2张源帧。其他16张源帧尚未生成。连接错误重试仍失败后保留当前状态，没有把残帧拼作完整动作。全部待用户审核，Unity未验证。</p><p><a href="' + url("delivery/animations/hero-02/front3q/enter/previews/index.html") + '">打开入场560ms明暗GIF和单次播放器</a> · <a href="' + url(BASE + "/hero02-extra-progress.json") + '">接续JSON</a></p><div class="grid">' + "".join(blocks) + '</div></html>'
    PAGE.parent.mkdir(parents=True, exist_ok=True)
    PAGE.write_text(page, encoding="utf-8")
    for target in re.findall(r'(?:href|src)="([^"]+)"', page):
        assert (PAGE.parent / unquote(target)).is_file()
    print(json.dumps({"savedSources": len(actual), "remaining": len(remaining), "pendingCompleteActions": record["completePendingActionPackages"], "failedRequests": record["failedBuiltinRequests"], "page": str(PAGE)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
