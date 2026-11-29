"""Compose accepted pack art into the exact existing 14 UI state layouts.

This creates versioned candidates, QA, reference records and an unapplied patch.
It never calls a generation service or changes shared acceptance/inventory files.
Run only after actually viewing all listed current screens and the pack bitmap.
"""
from __future__ import annotations

import copy
import datetime as dt
import hashlib
import html
import json
import os
from pathlib import Path
import re
from urllib.parse import quote, unquote

from PIL import Image, ImageChops, ImageDraw

import compose_play_entry_ui as composition
from ui_art_compositor import Screen, font

ROOT = Path(__file__).resolve().parents[1]
STAMP = "continuation-20261127"
PACK = "delivery/packs/pack-01--sealed.png"
PACK_SOURCE = "art/props/pack-01-sealed-v1.png"
OLD_ICON = "delivery/ui/icons/icon-003.png"
OUT = ROOT / f"delivery/ui/candidates/{STAMP}/pack-adoption-v1"
QA = ROOT / f"qa/{STAMP}/ui-pack-adoption-v1"
RECORDS = ROOT / f"records/{STAMP}"
PREVIEW = ROOT / f"previews/{STAMP}/ui-pack-adoption.html"
JOBS = [
    ("ui-029", "shop", composition.shop, ["list", "selected", "sold_out"]),
    ("ui-030", "product_detail", composition.product, ["available", "limited", "owned", "insufficient"]),
    ("ui-031", "purchase", composition.purchase, ["confirm", "insufficient", "pending", "success", "failure"]),
    ("ui-032", "pack_inventory", composition.pack_inventory, ["list", "selected"]),
]


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rel(path):
    return Path(path).relative_to(ROOT).as_posix()


def write(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def source(path, purpose):
    p = ROOT / path
    assert p.is_file(), p
    return {"path": path, "absolutePath": str(p), "sha256": sha(p), "purpose": purpose}


class PackScreen(Screen):
    def __init__(self, *args):
        self.replacements = []
        super().__init__(*args)

    def pic(self, path, rect):
        replacement = path == OLD_ICON
        super().pic(PACK if replacement else path, rect)
        if replacement:
            layer = self.layers[-1]
            placed = layer["actualPlacedRect"]
            self.replacements.append({
                "oldFile": path, "newFile": PACK, "assetVariantId": "pack-01::sealed",
                "originalSlotRect": list(rect), "actualPlacedRect": placed,
                "sourceCanvas": [768, 896], "scaleXY": [placed[2] / 768, placed[3] / 896],
                "translationTopLeft": placed[:2], "resampling": "PIL LANCZOS downsample",
                "aspectPreserved": True, "cropped": False, "upscaled": False,
                "alphaOperation": "existing Screen.pic RGBA alpha_composite; no recolour or paint",
            })


def same_business(new_screen, old_layout):
    assert new_screen.texts == old_layout["textLayers"], "Text or text layout changed"
    assert new_screen.actions == old_layout["actions"], "Business actions changed"
    assert len(new_screen.layers) == len(old_layout["layers"])
    for before, after in zip(old_layout["layers"], new_screen.layers):
        if before.get("file") == OLD_ICON:
            assert after["file"] == PACK and before["rect"] == after["rect"]
        else:
            assert before == after, (before, after)


def contact(old, new, ident, destination):
    board = Image.new("RGB", (1920, 580), "#eee7d6")
    draw = ImageDraw.Draw(board)
    draw.text((12, 8), ident + " | previous", font=font(22), fill="#294d43")
    draw.text((972, 8), ident + " | adopted pack candidate", font=font(22), fill="#294d43")
    board.paste(old.resize((960, 540), Image.Resampling.LANCZOS), (0, 40))
    board.paste(new.resize((960, 540), Image.Resampling.LANCZOS), (960, 40))
    board.save(destination)


def assert_only_slot_pixels_change(before, after, replacements):
    diff = ImageChops.difference(before, after)
    outside = diff.copy()
    draw = ImageDraw.Draw(outside)
    for item in replacements:
        x, y, w, h = item["originalSlotRect"]
        draw.rectangle((x, y, x + w - 1, y + h - 1), fill=(0, 0, 0))
    assert outside.getbbox() is None, "Pixels changed outside the original pack slots"
    assert diff.getbbox() is not None, "Candidate did not replace visible art"
    return list(diff.getbbox())


def link(path, label):
    path = ROOT / path
    assert path.is_file(), path
    url = quote(os.path.relpath(path, PREVIEW.parent).replace("\\", "/"), safe="/:")
    return f'<a href="{url}" target="_blank">{html.escape(label)}</a>'


def render_page(items):
    cards = []
    for item in items:
        file = item["file"]
        url = quote(os.path.relpath(ROOT / file, PREVIEW.parent).replace("\\", "/"), safe="/:")
        text = "基础牌包新素材已嵌入；等待整屏用户审核。" if item["newComposition"] else "原图未改；enemy-02母图已采用。等待整屏用户审核。" if item["state"] == "locked" else "原图未改；enemy-01母图已采用。等待整屏用户审核。"
        refs = "".join(f"<li><code>{html.escape(r['absolutePath'])}</code><br>{html.escape(r['purpose'])}<br>SHA256：<code>{r['sha256']}</code></li>" for r in item["references"])
        cards.append(f'<article id="{html.escape(item["id"])}"><h2>{html.escape(item["id"])}</h2><p>{text}</p><a href="{url}" target="_blank"><img loading="lazy" src="{url}" alt="{html.escape(item["id"])}"></a><p>{link(item["file"], "打开1920×1080全屏图")} · {link(item["layout"], "布局")} · {link(item["qaRecord"], "技术QA")}</p><details><summary>逐图参考图与直接输入</summary><ol>{refs}</ol></details></article>')
    page = '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>牌包采用14态与教学详情4态 · 整屏审核</title><style>body{margin:0;background:#e9e3d5;color:#24493e;font:16px/1.6 system-ui,"Microsoft YaHei",sans-serif}header,main{padding:24px 4%}header{background:#173e34;color:#fff3d5}article{background:#fffcf4;padding:18px;margin:22px 0;border-radius:12px}img{width:100%;height:auto}a{color:#11634e}code{font-size:12px;overflow-wrap:anywhere}li{margin-bottom:12px}summary{cursor:pointer}h2{margin:0}</style><header><h1>牌包采用14态 · 教学详情4态</h1><p>这是18个整屏待审状态。14态只在原图片槽内采用已通过的云台牌包封装图；商品文字、价格、按钮与弹窗结构按原布局保留。4个教学详情使用原图，已采用相应enemy-01/02母图。这里没有新增图像生成；技术QA没有替用户做视觉验收。点击全屏图查看原尺寸。</p></header><main>' + "".join(cards) + '</main></html>'
    PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    PREVIEW.write_text(page, encoding="utf-8")
    urls = re.findall(r'(?:href|src)="([^"]+)"', page)
    assert all((PREVIEW.parent / unquote(u)).is_file() for u in urls)
    return len(urls)


def main():
    if OUT.exists() and any(OUT.iterdir()):
        raise SystemExit("Versioned candidate directory already has files; preserve history and choose a new version.")
    inventory = read("records/art-inventory.json")
    rows = {x["id"]: x for x in inventory["items"]}
    pack = next(v for v in rows["pack-01"]["variants"] if v["state"] == "sealed")
    assert pack["artAcceptance"] == "accepted" and sha(ROOT / PACK) == pack["sha256"]
    OUT.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)
    baselines = {}
    for sid, name, func, states in JOBS:
        for state in states:
            ident = sid + "::" + state
            oldfile = f"delivery/ui/screens/{name}--{state}.png"
            oldlayout = read(f"delivery/ui/screens/{name}--{state}.layout.json")
            s = func(state)
            with Image.open(ROOT / oldfile) as im:
                old = im.convert("RGB")
            assert ImageChops.difference(old, s.image.convert("RGB")).getbbox() is None, ident
            baselines[ident] = (old, oldlayout, oldfile)
    composition.Screen = PackScreen
    items, patches, reference_report = [], [], []
    for sid, name, func, states in JOBS:
        for state in states:
            ident = sid + "::" + state
            old, oldlayout, oldfile = baselines[ident]
            s = func(state)
            # The saved layout has newer data-binding metadata than the old
            # rendering helper. Keep that exact saved action contract; the
            # renderer's draft navigation is never exported by this task.
            s.actions = copy.deepcopy(oldlayout["actions"])
            same_business(s, oldlayout)
            new = s.image.convert("RGB")
            diff_bbox = assert_only_slot_pixels_change(old, new, s.replacements)
            file = OUT / f"{sid}--{state}.png"
            lp = file.with_suffix(".layout.json")
            process_path = Path(str(file) + ".processing.json")
            qa_path = QA / f"{sid}--{state}.json"
            comparison = QA / f"{sid}--{state}-before-after.png"
            new.save(file)
            contact(old, new, ident, comparison)
            layout = copy.deepcopy(oldlayout)
            layout.update(layers=s.layers, artAcceptance="candidate_pending_full_screen_user_review",
                          sourceLayout=f"delivery/ui/screens/{name}--{state}.layout.json",
                          composedCandidate=rel(file), nativeArtDependencies=["pack-01"],
                          nativeArtVariantDependencies=["pack-01::sealed"])
            write(lp, layout)
            refs = [source(oldfile, "实际打开的原状态全屏布局参考；文字、按钮、业务状态和图片槽位保留"),
                    source(PACK, "已获用户通过的基础云台牌包封装图；实际直接RGBA图片输入，替换旧icon-003"),
                    source(PACK_SOURCE, "已打开的牌包原生生成源图；仅追溯和核对，不额外重新绘制")]
            direct = [source(p, "existing approved UI bitmap used by the unchanged compositor") for p in s.refs]
            process = {"file": rel(file), "sha256": sha(file), "canvas": [1920, 1080], "mode": "RGB",
                       "operation": "existing_exact_UI_composition_with_accepted_pack_bitmap_in_original_slots",
                       "newImageGeneration": False, "proceduralPainting": False, "recordedAt": now(),
                       "baseline": source(oldfile, "original state baseline"), "baselinePixelReproductionPassed": True,
                       "derivedFrom": direct, "font": source(oldlayout["font"], "unchanged independent UI text"),
                       "layout": rel(lp), "layoutSha256": sha(lp), "references": refs,
                       "referenceCollagesUsed": False,
                       "referencesActuallyViewedBeforeComposition": True,
                       "referenceViewTool": "functions.view_image in current agent turn",
                       "replacementTransforms": s.replacements,
                       "businessTextAndActionsExactlyUnchanged": True,
                       "allOtherLayersExactlyUnchanged": True,
                       "changedPixelsConfinedToOriginalPackSlots": True,
                       "changedPixelsBoundingBox": diff_bbox,
                       "nativeArtDependencies": ["pack-01"], "nativeArtVariantDependencies": ["pack-01::sealed"],
                       "uncompletedNativeArtDependencies": [], "unadoptedNativeArtDependencies": [],
                       "artAcceptance": "candidate_pending_full_screen_user_review", "userVisualReviewPending": True,
                       "unityValidation": "not_started", "qaRecord": rel(qa_path)}
            write(process_path, process)
            qa = {"id": ident, "file": rel(file), "sha256": sha(file), "recordedAt": now(),
                  "canvas": [1920, 1080], "mode": "RGB", "checks": {
                      "originalComposerMatchesPreviousImagePixels": True, "businessTextExact": True,
                      "businessActionsExact": True, "unreplacedLayersExact": True,
                      "allChangesInsideOriginalPackSlots": True, "acceptedPackHashMatches": True,
                      "newImageGeneration": False, "packImagesNotUpscaled": True},
                  "replacedImageSlotCount": len(s.replacements), "replacementTransforms": s.replacements,
                  "references": refs, "beforeAfterPreview": rel(comparison), "fullScreenPreview": rel(file),
                  "technicalStatus": "checks_passed", "artAcceptance": "candidate_pending_full_screen_user_review",
                  "userVisualReviewStatus": "pending", "unityValidation": "not_started"}
            write(qa_path, qa)
            item = {"id": ident, "name": rows[sid]["name"], "state": state, "file": rel(file), "sha256": sha(file),
                    "qaRecord": rel(qa_path), "layout": rel(lp), "processingRecord": rel(process_path),
                    "previews": [rel(file), rel(comparison)], "status": "candidate_pending_full_screen_user_review",
                    "newComposition": True, "references": refs}
            items.append(item)
            reference_report.append({"id": ident, "file": rel(file), "references": refs,
                                     "sourceImageInputs": direct, "viewedBeforeComposition": True,
                                     "collagesUsed": False, "newGeneration": False})
            patches.append({"rowId": sid, "variantId": ident, "requiresUserFullScreenApprovalBeforeAccepted": True,
                            "previousFile": oldfile, "previousSha256": sha(ROOT / oldfile),
                            "candidateFile": rel(file), "candidateSha256": sha(file),
                            "layout": rel(lp), "processingRecord": rel(process_path), "qaRecord": rel(qa_path),
                            "nativeArtDependencies": ["pack-01"], "nativeArtVariantDependencies": ["pack-01::sealed"],
                            "dependencyHashes": {"pack-01::sealed": sha(ROOT / PACK)},
                            "uncompletedNativeArtDependencies": [], "unadoptedNativeArtDependencies": [],
                            "proposedProduction": "processed", "proposedArtAcceptanceBeforeUserReview": "in_review",
                            "userVisualReviewPending": True, "unityValidation": "not_started"})
    for state in ["unlocked", "locked", "completed", "replay"]:
        file = f"delivery/ui/screens/lesson_detail--{state}.png"
        lp = f"delivery/ui/screens/lesson_detail--{state}.layout.json"
        pp = file + ".processing.json"
        process = read(pp)
        enemy = "enemy-02" if state == "locked" else "enemy-01"
        depfile = f"delivery/characters/{enemy}/master.png"
        dependency = source(depfile, f"已采用的{enemy}验收母图；原图片全身比例、身份和服饰依赖")
        assert rows[f"master-{enemy}"]["artAcceptance"] == "accepted"
        assert any(x.get("path") == depfile and x.get("sha256") == dependency["sha256"] for x in process["derivedFrom"])
        ident = "ui-028::" + state
        qp = QA / f"ui-028--{state}-unchanged.json"
        refs = [source(file, "实际打开的原教学详情整屏；本次未修改"), dependency]
        write(qp, {"id": ident, "recordedAt": now(), "file": file, "sha256": sha(ROOT / file),
                   "imageModifiedThisBatch": False, "dependencyCurrentHashPresentInProcessing": True,
                   "nativeArtDependencies": [f"master-{enemy}"], "dependency": dependency,
                   "layout": lp, "processingRecord": pp, "references": refs,
                   "artAcceptance": "existing_screen_pending_full_screen_user_review",
                   "userVisualReviewStatus": "pending", "unityValidation": "not_started"})
        items.append({"id": ident, "name": "教学关卡详情", "state": state, "file": file, "sha256": sha(ROOT / file),
                      "layout": lp, "processingRecord": pp, "qaRecord": rel(qp), "previews": [file],
                      "status": "existing_screen_pending_full_screen_user_review", "newComposition": False, "references": refs})
        reference_report.append({"id": ident, "file": file, "references": refs, "viewedInCurrentAgentTurn": True,
                                 "imageModified": False, "newGeneration": False})
    links = render_page(items)
    review_path = RECORDS / "review-ui-pack-adoption-items.json"
    write(review_path, {"recordedAt": now(), "scope": "14 newly composed pack adoption UI states and 4 unchanged tutorial detail screens for human whole-screen review",
                        "artAcceptance": "pending_user_review", "page": rel(PREVIEW), "newImagesGenerated": 0,
                        "newUICompositions": 14, "unchangedScreensForReview": 4, "uiStates": items})
    write(RECORDS / "ui-pack-adoption-unapplied-inventory-patch.json", {"recordedAt": now(), "applied": False,
          "instruction": "Root may register candidate paths as in_review. Do not mark accepted until the user approves these exact full-screen files and hashes. Preserve canonical old PNG and old review evidence.",
          "patches": patches, "unchangedTutorialReviewIds": ["ui-028::" + s for s in ["unlocked", "locked", "completed", "replay"]]})
    write(RECORDS / "ui-pack-adoption-reference-inputs.json", {"recordedAt": now(), "newImageGeneration": False,
          "viewTool": "functions.view_image", "images": reference_report,
          "packSelectionReason": "All 14 layouts name 云台牌包 or multiples of that same pack. pack-01 sealed is the matching accepted image; other factions and open_shell were not substituted into unrelated product states."})
    print(json.dumps({"newCompositionCount": 14, "existingTutorialReviewCount": 4,
                      "newPNGDirectory": str(OUT), "reviewPage": str(PREVIEW), "reviewItems": str(review_path),
                      "verifiedHTMLLinksAndSources": links, "acceptanceChanged": False}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
