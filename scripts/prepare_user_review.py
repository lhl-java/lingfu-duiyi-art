"""Build a versioned static review page across pending batches; no GUI or acceptance."""
import argparse
from html import escape
from pathlib import Path

from review_batch_utils import (ROOT, DEFAULT_BATCH_DATE, batch_date, discover_pending, fresh_path,
    read, rel, sha, stamp, write, refresh_pending_index)


def link(value):
    return "../../" + rel(value)


def image_tag(value, title):
    suffix = Path(value).suffix.lower()
    if suffix not in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}:
        return f'<p><a href="{escape(link(value))}">{escape(title)}</a></p>'
    return f'<a href="{escape(link(value))}"><img src="{escape(link(value))}" alt="{escape(title)}" loading="lazy"></a>'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch-date", default=DEFAULT_BATCH_DATE, type=batch_date)
    parser.add_argument('--exclude-master', action='append', default=[], help='Do not present a known repair in progress as ready for review')
    args = parser.parse_args()
    date = args.batch_date
    pending = discover_pending()
    pending['masters'] = [e for e in pending['masters'] if e['entityId'] not in args.exclude_master]
    page = fresh_path(f"previews/continuation-{date}/index.html")
    record = fresh_path(f"records/continuation-{date}/user-review-batch.json")
    sections = []
    if args.exclude_master:
        sections.append('<p>仍在返修、未包含在本页：' + escape('、'.join(args.exclude_master)) + '。完成修正后另行交审。</p>')
    reference_report = f'docs/actual-reference-inputs-{date}.md'
    if (ROOT / reference_report).is_file():
        sections.append(f'<p><a href="{link(reference_report)}">按成图逐张列出的实际参考图绝对路径与用途</a></p>')
    titles = {"masters": "角色母图", "uiStates": "UI静态状态", "actions": "角色动作", "fx": "透明序列特效", "boards": "棋盘及分层", "props": "独立物件状态"}
    for category, title in titles.items():
        entries = pending[category]
        sections.append(f'<section id="{category}"><h2>{title}（{len(entries)}项待审）</h2>')
        if not entries:
            sections.append('<p>当前没有可链接的本分类待审包；缺项仍见总清单，未计完成。</p>')
        for entry in entries:
            name = entry.get("name") or entry.get("id") or str(entry.get("entityId")) + " · " + str(entry.get("actionId"))
            origin = "本批新候选" if entry.get("batchDate") == date else f"旧批 {entry.get('batchDate') or '未知'} 待审"
            sections.append(f'<article><h3>{escape(name)}</h3><p>{escape(origin)} · candidate_pending_user_review</p>')
            if category == "masters":
                native, output = entry["sourceNativeSize"], entry["outputCanvas"]
                sections.append(f'<p>原生 {native[0]}×{native[1]} → 输出 {output[0]}×{output[1]}；实际变换以加工记录为准。</p>')
                for preview in entry.get("previews", []):
                    sections.append(image_tag(preview["file"], name + " 明暗/缩小预览"))
                sections.append(f'<p><a href="{link(entry["source"])}">原生源图</a> · <a href="{link(entry["file"])}">输出候选</a> · <a href="{link(entry["qaRecord"])}">QA/源链</a></p>')
                if entry.get("referenceCardArt"):
                    sections.append(f'<p><a href="{link(entry["referenceCardArt"])}">身份参考卡图</a></p>')
                sections.append('<p>核对身份、肢体/武器数量、完整轮廓、明暗透明边缘、256像素可读性。母图通过不包含动作验收。</p>')
            elif category == "uiStates":
                sections.append(image_tag(entry["file"], name))
                sections.append('<p>核对角色与名称、文字、目标/奖励、按钮状态及遮挡；现存静态图不证明业务实现。</p>')
            else:
                for preview in entry.get("previews", []):
                    sections.append(image_tag(preview["file"], name + " 预览"))
                if entry.get("animation"):
                    sections.append(f'<p><a href="{link(entry["animation"])}">实际动画/分层清单</a>；帧数 {escape(str(entry.get("frameCount", "未记录")))}，时长 {escape(str(entry.get("totalDurationMs", "未记录")))} ms。</p>')
                sections.append('<p>按实际包核对帧序、发力/恢复、锚点、尺度、实速与循环、透明边缘或棋盘层对齐。只有裸图/部分帧时仍是部分候选。</p>')
            if entry.get("qaRecord"):
                sections.append(f'<p><a href="{link(entry["qaRecord"])}">检查记录</a></p>')
            for warning in entry.get("warnings", []):
                sections.append(f'<p class="warning">{escape(str(warning))}</p>')
            sections.append('</article>')
        sections.append('</section>')
    html = '''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>灵符对弈 · 待用户审核</title><style>body{margin:0;background:#eee6d4;color:#163e35;font:16px/1.7 system-ui,sans-serif}main{max-width:1180px;margin:auto;padding:28px}h1{font-size:30px}h2{font-size:24px;margin-top:42px}h3{font-size:21px}article{background:#fffdf7;border:1px solid #c9b37a;border-radius:12px;margin:24px 0;padding:22px}img{display:block;width:100%;height:auto;margin:14px 0}a{color:#116451}.notice{background:#173e35;color:#fff8e7;padding:20px;border-radius:12px}.warning{color:#854b22}</style>
<main><h1>灵符对弈 · 请审核这一批</h1><div class="notice">本页合并旧待审与本批实际存在的候选，均未记作用户通过。没有使用 Computer Use/CUA/sky 等GUI自动化。自动技术检查不能替代你的视觉审核。请按名称指出通过项及具体返修部位。</div>
<p>实际型号、质量以逐图返回证据为准；未披露字段保持未知。色彩编码、动作完整性及Unity限制见各QA。此页为本地静态文件；早期审核页和日志保留。</p>
''' + "\n".join(sections) + "</main></html>\n"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(html, encoding="utf-8", newline="")
    data = dict(schemaVersion=2, preparedAt=stamp(), batchDate=date, game="灵符对弈", page=rel(page),
        pageSha256=sha(page), **pending, userReviewStatus="pending", computerUseUsed=False, allGameArtComplete=False,
        categoryCounts={key: len(value) for key, value in pending.items()},
        currentBatchCounts={key: sum(entry.get("batchDate") == date for entry in value) for key, value in pending.items()},
        sourceRoute="See per-image generation records; actual model and quality remain unknown when undisclosed.")
    write(record, data)
    log_path = fresh_path(f"logs/continuation-{date}-review-preparation.json")
    write(log_path, dict(recordedAt=stamp(), batchDate=date, batchRecord=rel(record), page=rel(page),
        categoryCounts=data["categoryCounts"], currentBatchCounts=data["currentBatchCounts"], acceptedByThisScript=0, computerUseUsed=False))
    latest_log = read('logs/builtin-generation-latest.json')
    latest_log['currentContinuation'] = dict(batchDate=date, preparationLog=rel(log_path),
        reviewBatch=rel(record), reviewPage=rel(page), categoryCounts=data['categoryCounts'],
        currentBatchCounts=data['currentBatchCounts'], userVisualReviewStatus='pending',
        actualReferenceInputs=f'records/continuation-{date}/actual-reference-inputs.json',
        note='Earlier entries in this historical log remain unchanged; this pointer describes the current continuation.')
    write('logs/builtin-generation-latest.json', latest_log)
    refresh_pending_index(date, record)
    print({"reviewPage": rel(page), "batchRecord": rel(record), "counts": data["categoryCounts"],
        "currentBatchCounts": data["currentBatchCounts"], "pendingIndex": "records/pending-review-index.json"})


if __name__ == "__main__":
    main()
