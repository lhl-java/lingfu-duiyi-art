"""Write three current handoff documents from project-local factual records.

No generation, image edits, GUI automation, acceptance mutation or Git writes.
The current continuation batch remains subject to the user's visual review.
Run after the parent has reconciled the inventory and refreshed its indexes.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from review_batch_utils import batch_date, discover_pending

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ("README.md", "docs/current-delivery-status.md", "docs/production-progress.md")


def within(value):
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError(f"Path escapes this project: {value}")
    return path


def read(value):
    return json.loads(within(value).read_text(encoding="utf-8-sig"))


def link(document, title, target):
    path = within(target)
    relative = Path(os.path.relpath(path, within(document).parent)).as_posix()
    return f"[{title}]({relative})"


def git_read(*args):
    result = subprocess.run(["git", *args], cwd=ROOT, text=True, capture_output=True, check=False)
    return result.stdout.strip() if result.returncode == 0 else None


def eastern_timestamp(value):
    # Record timestamps are converted to the user's timezone; the host's local
    # calendar is never used as the user-facing date.
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    try:
        return parsed.astimezone(ZoneInfo("America/New_York")).isoformat(timespec="seconds")
    except ZoneInfoNotFoundError:
        # Windows Python may have no IANA tzdata wheel. The system timezone
        # database still provides the same rules through .NET, without adding
        # dependencies or using the execution host's local timezone.
        validated_iso = parsed.isoformat()
        command = ("[TimeZoneInfo]::ConvertTimeBySystemTimeZoneId("
            f"[DateTimeOffset]::Parse('{validated_iso}'), 'Eastern Standard Time').ToString('o')")
        result = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", command],
            cwd=ROOT, text=True, capture_output=True, check=True)
        return datetime.fromisoformat(result.stdout.strip()).isoformat(timespec="seconds")


def write_preserving_endings(name, text):
    path = within(name)
    original = path.read_bytes() if path.exists() else b""
    crlf = original.count(b"\r\n")
    ending = "\r\n" if crlf > original.count(b"\n") - crlf else "\n"
    path.write_bytes(text.replace("\r\n", "\n").replace("\n", ending).encode("utf-8"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch-date", default="20261111", type=batch_date)
    parser.add_argument("--batch-dir", help="Optional exact QA directory; otherwise aggregate all pending batches")
    args = parser.parse_args()
    batch_dir = within(args.batch_dir or f"qa/continuation-{args.batch_date}")
    inventory = read("records/art-inventory.json")
    coverage = read("records/character-master-coverage.json")
    publication = read("docs/PUBLICATION_STATUS.json")
    contract = read("animations/action-contract.json")
    summary = inventory["summary"]
    rows = {row["id"]: row for row in inventory["items"]}
    entity_names = {entity["entityId"]: entity["name"] for entity in coverage["entities"]}
    cutoff = eastern_timestamp(inventory["updatedAt"])
    origin = git_read("config", "--get", "remote.origin.url")
    branch = git_read("branch", "--show-current") or publication.get("branch", "main")
    if origin:
        parts = urlsplit(origin)
        origin = urlunsplit((parts.scheme, parts.hostname or "", parts.path, "", ""))
    repository = publication["repository"]
    candidate_reports = []
    warnings = defaultdict(list)
    pending = discover_pending()
    pending_qa = {entry['qaRecord'] for entry in pending['masters']}
    candidate_paths = sorted(batch_dir.glob("*-master.json")) if args.batch_dir else [within(value) for value in sorted(pending_qa)]
    for path in candidate_paths:
        report = read(path.relative_to(ROOT).as_posix())
        candidate = report.get("candidate", {})
        entity_id = report.get("entityId") or candidate.get("entityId")
        row = rows.get("master-" + str(entity_id))
        if not row:
            raise ValueError(f"Batch report has no inventory master: {path.name}")
        if row.get('artAcceptance') == 'accepted':
            continue
        report_name = path.relative_to(ROOT).as_posix()
        generation_name = candidate.get("generationRecord") or row.get("generationRecord")
        generation = read(generation_name) if generation_name else {}
        candidate_reports.append(dict(entityId=entity_id, name=entity_names.get(entity_id, row["name"]),
            row=row, report=report, candidate=candidate, qa=report_name, generation=generation,
            generationRecord=generation_name))
        for warning in dict.fromkeys(report.get("warnings", []) + candidate.get("warnings", [])):
            warnings[warning].append(entity_id)
    ui_review_path = within(pending['uiStates'][0]['qaRecord']) if pending['uiStates'] else batch_dir / "ui-028-review.json"
    ui_review = read(ui_review_path.relative_to(ROOT).as_posix()) if ui_review_path.is_file() else None
    next_master = next((entity for entity in coverage["entities"]
        if entity.get("artAcceptance") != "accepted"), None)
    # The first unaccepted item can be a generated candidate awaiting the user.
    # Also expose the next missing source so a review queue does not hide work.
    next_missing = next((entity for entity in coverage["entities"]
        if entity.get("artAcceptance") != "accepted" and not rows[entity["masterAssetId"]].get("sourceDesignPath")), None)
    unaccepted_actions = sum(not a.get("acceptanceStatus", "").startswith("passed_") for a in contract["actions"])
    portrait_rows = [r for r in inventory["items"] if r["category"] == "portrait"]
    portrait_gap = sum(v.get("artAcceptance") != "accepted" for r in portrait_rows for v in r["variants"])
    ui_gap = summary["uiRequiredStates"] - summary["uiFinalArtReadyStates"]
    fx_gap = summary["requiredFXSequences"] - summary["acceptedFXSequences"]
    board_ready = summary.get("completeBoardPackagesAccepted", 0)

    def count_text():
        return (f"资源总表 {summary['resourceRows']} 行、{summary['requiredVariantOutputs']} 个用途变体；"
            f"已验收 {summary['acceptedRows']} 行、{summary['acceptedVariants']} 个用途变体。"
            f"卡图 {summary['cardArtAccepted']}/{summary['cardArtRequired']}，"
            f"母图 {summary['characterMastersAccepted']}/{summary['characterMastersRequired']}，"
            f"动作 {summary['completeActionsAccepted']}/{summary['requiredActions']}，"
            f"特效 {summary['acceptedFXSequences']}/{summary['requiredFXSequences']}，完整棋盘 {board_ready}/6。"
            f"UI 布局通过 {summary['uiLayoutAcceptedStates']} 状态，既有静态美术通过 "
            f"{summary['uiFinalArtReadyStates']}/{summary['uiRequiredStates']} 状态；春节组合已通过 "
            f"{summary.get('uiSpringThemeAcceptedStates', 0)}/{summary['uiRequiredStates']} 状态，其他状态另行验收。")

    def authorization(document):
        if publication.get('migrationBackup'):
            return (f"唯一制作仓库：`{ROOT.as_posix()}`。当前本地分支 `{branch}`；本次获准的私有换机备份为 "
                f"[luyuan-cpp/lingfu-duiyi-art-backup]({repository})，远端分支 `{publication['branch']}`。"
                "本地专用远端为 `migration-private`，旧 `origin` 仍是历史公开库，后续迁移成果只推指定私有目标。"
                f"完整接续与恢复步骤见 {link(document, '换机交接', 'docs/PRIVATE-MIGRATION-20261203.md')}；"
                "制作已暂停，上传及独立取回验证以具体迁移回执为准，不代表整款终版。")
        return (f"唯一制作仓库：`{ROOT.as_posix()}`。当前分支 `{branch}`；成果远端 "
            f"[lhl-java/lingfu-duiyi-art]({repository})（{publication['visibility']}），"
            f"`origin` 已配置为 `{origin or repository}`。用户已授权在本仓库正常 commit、push 及补全 pull；"
            "保存在制稿、部分验收成果和必要来源证据，与整款美术验收分别记录。"
            f"发布范围见 {link(document, '发布约定', 'docs/PUBLICATION_STATUS.json')}，"
            f"文件清单见 {link(document, 'PUBLICATION_MANIFEST.json', 'PUBLICATION_MANIFEST.json')}。"
            "实际提交与 push 结果以具体保存回执为准。")

    def batch_text(document):
        current_masters = sum(f"continuation-{args.batch_date}/" in entry['qa'] for entry in candidate_reports)
        lines = [f"待审队列包含 {len(candidate_reports)} 张角色母图候选，其中 {current_masters} 张来自 {args.batch_date} 批。保留源图、提示词、来源链、"
            "实际输出画布及明暗底/256 像素预览；大于1344的原生画布按实际尺寸保留。视觉审核交用户；自动技术检查不能记作用户 PASS。",
            "", "| 角色候选 | 源图与提示词证据 | 预览与 QA |", "|---|---|---|"]
        for entry in candidate_reports:
            candidate = entry["candidate"]
            preview = (candidate.get("previews") or entry["report"].get("previews") or [None])[0]
            preview_link = link(document, "明暗预览", preview) if preview else "预览待补"
            qa_link = link(document, "QA", entry["qa"])
            source = candidate.get("source") or entry["row"].get("sourceDesignPath")
            source_link = link(document, "源图", source) if source else "源图待登记"
            generation_link = link(document, "生成记录", entry["generationRecord"]) if entry["generationRecord"] else "来源待登记"
            lines.append(f"| {entry['name']} `{entry['entityId']}` | {source_link} · {generation_link} | {preview_link} · {qa_link} |")
        if ui_review:
            lines += ["", f"`ui-028` 的 unlocked、locked、completed、replay 四态已修正真实依赖为 enemy-01/02，"
                f"保留完整画面及技术复查证据：{link(document, '四态复查记录', ui_review_path.relative_to(ROOT).as_posix())}。"
                "四态复用现有静态构图，completed/replay 为同图的两个用途；这一批也等待用户视觉审核。"]
        lines += ["", "本批使用宿主内置 `image_gen.imagegen`，实际 model/quality 未披露，逐图记录为未知/null。"
            "原生像素、透明补边和任何加工分别记录；角色母图不计为动作完成。"]
        if warnings:
            lines += ["", "原始技术警告（保留原文）："]
            for warning, ids in warnings.items():
                lines += ["", f"> {warning}", "", "涉及：" + "、".join(f"`{value}`" for value in ids) + "。"]
        for category, title in (('actions', '角色动作'), ('fx', '特效'), ('boards', '棋盘'), ('props', '独立物件状态')):
            lines += ['', f"{title}待审记录：{len(pending[category])} 项；仅在实际文件和JSON引用存在时列入审核页，部分帧或静图不算整项完成。"]
        ref_report = f'docs/actual-reference-inputs-{args.batch_date}.md'
        if within(ref_report).is_file():
            lines += ['', link(document, '每张成图实际参考的绝对路径与用途', ref_report)]
        classic_ref_report = 'docs/classic-character-references-20261129.md'
        if within(classic_ref_report).is_file():
            lines += ['', link(document, '新增经典人物逐图实际参考（含真实编辑链）', classic_ref_report)]
        registry_path = within('records/pending-review-index.json')
        review_page = f'previews/continuation-{args.batch_date}/index.html'
        if registry_path.is_file():
            registry = read('records/pending-review-index.json')
            matching = next((entry for entry in registry.get('batches', []) if entry.get('batchDate') == args.batch_date), None)
            if matching:
                review_page = matching['reviewPage']
            lines += ['', link(document, '全部批次审核索引', 'records/pending-review-index.json')]
        if within(review_page).is_file():
            lines += ["", link(document, "打开本批统一审核页", review_page)]
        lines += ["",
                  "请审核这一批。通过后再按用户确认更新视觉验收，具体返修点继续留在未完成清单。"]
        return "\n".join(lines)

    def remaining_text(document):
        lines = [f"- 角色母图仍有 {summary['characterMastersUnaccepted']} 张未验收；透明半身肖像还有 {portrait_gap} 个用途变体未验收。",
            f"- 角色动作仍有 {unaccepted_actions} 段未验收，按独立绘制关键姿势、固定画布、时序与实际速度播放合同推进。",
            f"- 透明序列特效仍有 {fx_gap} 项未验收，其中 {len(pending['fx'])} 项已有待审记录；完整棋盘仍为 {board_ready}/6，背景、桌面、前景及交互物件按层验收。",
            f"- UI 仍有 {ui_gap} 个静态状态未验收，含专用场景、教学节点物件、牌包等依赖；候选不计完成。",
            "- Unity 工程装配、导入/压缩、Animator/Prefab、输入和业务联调、设备显示与运行验收均未完成。",
            ""]
        if next_master:
            lines.append(f"下一未验收母图：`{next_master['entityId']}` {next_master['name']}，总表状态 `{next_master['artAcceptance']}`。")
        if next_missing and (not next_master or next_missing["entityId"] != next_master["entityId"]):
            lines += ["", f"下一缺源母图：`{next_missing['entityId']}` {next_missing['name']}。"]
        lines += ["", f"完整逐项缺口见 {link(document, '未完成清单', 'delivery/uncompleted-assets.json')}、"
            f"{link(document, '角色母图覆盖', 'records/character-master-coverage.json')} 和 "
            f"{link(document, str(len(contract['actions'])) + ' 动作清单', 'records/character-actions.csv')}。批次保存是继续制作的断点。"]
        return "\n".join(lines)

    readme = f"""# 灵符对弈 · 独立美术制作

**整款游戏美术尚未完成，Unity 尚未验证。** 当前记录截点：{cutoff}（America/New_York）。

{authorization('README.md')}

正式名“灵符对弈”，英文 Talisman Duel，稳定标识 `lingfu-duiyi`。功能源码与参照客户端尚未核验，首发范围按已记录的原创双人构筑卡牌设计假设推进；见 [内容合同](config/content-scope.json)、[玩法研究](docs/gameplay-research.md) 与 [命名依据](docs/naming.md)。

{count_text()}

## 当前批次候选

{batch_text('README.md')}

## 接续与边界

{remaining_text('README.md')}

最新用户约束：禁止 Computer Use/CUA/sky 等 GUI 操作；视觉审核交用户。制作与技术检查通过已授权的项目内脚本和宿主生图推进，不以程序变形、静图、切片数或空映射抵动作完成。

[当前详细状态](docs/current-delivery-status.md) · [总预览](previews/index.html) · [UI预览](previews/ui/index.html) · [卡图预览](previews/cards/index.html) · [局部正式资源入口](delivery/README.md) · [正式Logo](delivery/branding/README.md) · [特效播放](previews/fx/index.html)

[总清单JSON](records/art-inventory.json) · [总清单CSV](records/art-inventory.csv) · [UI清单](docs/ui-inventory.md) · [动作生产合同](docs/action-production.md) · [资源规格](docs/resource-specifications.md) · [Unity交接](docs/unity-handoff.md)

[来源与历史关联](docs/image-reference-associations.md) · [逐图来源索引](records/image-provenance-index.json) · [规则快照](records/reference-rule-snapshot.json) · [历史边界事件](logs/boundary-incident.json) · [图像配置](config/image-generation.json) · [型号证据边界](docs/model-evidence-audit.md)。历史记录按当时事实保留，当前路径和保存授权以本页为准。
"""
    status = f"""# 灵符对弈 · 当前真实交付状态

核实记录截点：{cutoff}（America/New_York）。**整款游戏美术尚未完成。**

{authorization('docs/current-delivery-status.md')}

## 当前统计与采用范围

{count_text()}

历史验收继续按各自范围保留：Logo及适配、独立卡图、通用控件、卡框/卡背/图标、静态派生肖像、既有母图和半身肖像、沈青岚攻击与受击、普通攻击命中与回春治疗序列。裁切派生、用途复用、静态母图、动作与 Unity 接入分别计数，不能互相替代。实际取用以 [已验收用途索引](../delivery/accepted-assets.json) 为准。

## 本批生成与待用户审核

{batch_text('docs/current-delivery-status.md')}

最新用户约束：禁止 Computer Use/CUA/sky 等 GUI 操作；视觉审核交用户。自动核对 PNG 解码、实际尺寸、真 Alpha、SHA、源链和映射，仅能形成技术检查记录，不能作为用户视觉 PASS。

## 明确剩余工作

{remaining_text('docs/current-delivery-status.md')}

参照客户端到位后还需核对功能与动画；当前功能按 [首发合同](../config/content-scope.json) 的设计假设记录，[功能研究](gameplay-research.md) 不等于实现审计。直接2D动作仍按 [动作生产合同](action-production.md)，不依赖新增付费 API、订阅或密钥。

## 核验与交接

[文件一致性审计](../qa/delivery-file-audit.json) · [总审计](../qa/current-delivery-audit.json) · [来源索引](../records/image-provenance-index.json) · [UI状态记录](../qa/ui/state-layout-acceptance.json)。文件审计的零警告仅说明其检查范围，逐图的色彩编码、视觉审核及引擎限制继续保留。

[总预览入口](../previews/index.html) · [UI状态预览](../previews/ui/index.html) · [正式资源入口](../delivery/README.md) · [资源规格](resource-specifications.md) · [Unity下一阶段](unity-handoff.md)。

[来源和历史关联](image-reference-associations.md)、[规则快照](../records/reference-rule-snapshot.json)、[历史边界事件](../logs/boundary-incident.json) 保留当时证据；[发布约定](PUBLICATION_STATUS.json) 记录当前仓库可见性与发布授权。成果保存和整款验收分别管理。
"""
    progress = f"""# 制作进度与接续

当前记录截点：{cutoff}（America/New_York）。唯一制作仓库：`{ROOT.as_posix()}`。

{count_text()}

待审队列含 {len(candidate_reports)} 张母图、{len(pending['uiStates'])} 个静态UI状态、{len(pending['actions'])} 个动作记录、{len(pending['fx'])} 个FX记录、{len(pending['boards'])} 个棋盘记录及 {len(pending['props'])} 个物件/肖像用途状态，保留候选和技术记录，等待用户视觉审核。实际 model/quality 未披露；sRGB/ICC 警告见 [当前详细状态](current-delivery-status.md)。禁止 Computer Use/CUA/sky 等 GUI 操作；自动技术检查不能记作用户 PASS。请审核这一批。

{remaining_text('docs/production-progress.md')}

用户已授权在 [{publication['visibility']} 成果仓库]({repository}) 正常 commit/push 及补全 pull，保存当前在制和部分成果；整款美术、动作和 Unity 验收继续分别记录。实际 Git 结果见具体回执。

[当前状态](current-delivery-status.md) · [总机器表](../records/art-inventory.json) · [文件审计](../qa/delivery-file-audit.json) · [总审计](../qa/current-delivery-audit.json) · [动作合同](action-production.md) · [来源及历史关联](image-reference-associations.md)。
"""
    for name, content in zip(OUTPUTS, (readme, status, progress)):
        # The coordinator synchronizes marked project requirements independently.
        # Preserve every complete block, including later platform/workflow rules.
        original = within(name).read_text(encoding='utf-8-sig') if within(name).is_file() else ''
        markers = list(re.finditer(r'<!-- ([a-z0-9-]+):(start|end) -->', original))
        active, seen = None, set()
        for marker in markers:
            label, edge = marker.groups()
            if edge == 'start':
                assert active is None and label not in seen, 'Duplicate or nested preserved project block'
                active = (label, marker.start())
            else:
                assert active is not None and active[0] == label, 'Unmatched preserved project block'
                content += '\n\n' + original[active[1]:marker.end()] + '\n'
                seen.add(label)
                active = None
        assert active is None, 'Unclosed preserved project block'
        spring_plan='records/continuation-20261127/spring-ui-theme-plan-v1.json'
        if within(spring_plan).is_file():
            content+='\n\n## 春节主题全状态核对\n\n'
            content+=('用户已要求全部界面、控件和状态继续采用道家Q版春节风格；人物保留身份与标志性道具并统一道家Q版。'
                '既有美术验收保留，新增春节统一层需要实际参考、整屏适配和全状态视觉验收，不能从旧版通过自动推定。'
                +link(name,'春节UI制作与验收计划','docs/spring-ui-theme-production.md')+' · '
                +link(name,'逐状态基图和制作门槛',spring_plan)+'。\n')
        all_spring='records/continuation-20261127/spring-ui-all-states-v1/index-v1.json'
        if within(all_spring).is_file():
            theme_counts=read(all_spring)['counts']
            content+=('\n已出'+str(theme_counts['layeredManifests'])+'份1920图层清单与'
                +str(theme_counts['stored960Previews'])+'张实际960预览；8张原样例仅在1920RGBA像素完全一致后复用原通过证据，其他状态仍以当前人工验收索引为准。'
                +link(name,'全部53系统／248状态春节预览','previews/continuation-20261127/spring-ui-all-states-v1/index.html')+' · '
                +link(name,'逐状态实际参考','records/continuation-20261127/spring-ui-all-states-v1/references-v1.md')+'。\n')
        control_review='records/continuation-20261127/spring-control-states-v1/review-v1.json'
        if within(control_review).is_file():
            content+=('\n33族／81控件状态的既有图像保留，已准备春节语境下的明暗同族对照；当前已通过'
                +str(summary.get('uiSpringControlAcceptedStates',0))+'/81状态，其余等待适配审核。这不是81次新绘画。'
                +link(name,'控件81状态对照','previews/continuation-20261127/spring-control-states-v1/index.html')+'。\n')
        review_hubs = [path for path in within('previews/continuation-20261127').glob('review-dashboard-v*/index.html')
            if re.fullmatch(r'review-dashboard-v\d+', path.parent.name)]
        if review_hubs:
            latest = max(review_hubs, key=lambda path: int(path.parent.name.rsplit('v', 1)[1]))
            content += '\n' + link(name, '各批待审预览入口', latest.relative_to(ROOT).as_posix()) + '。\n'
        blocked = [action for action in contract['actions']
            if not action.get('acceptanceStatus','').startswith('passed_')
            and action.get('candidatePackage',{}).get('animation')
            and read(action['candidatePackage']['animation']).get('releaseBlockerCount',0)>0]
        content += ('\n完整动作包'+str(summary['fullActionPackagesOnDisk'])+'套，已验收'
            +str(summary['completeActionsAccepted'])+'套，未验收'
            +str(summary['completeActionCandidatesProduced'])+'套（其中'+str(len(blocked))
            +'套存在明确返修阻塞）；另有'
            +str(summary['requiredActions']-summary['fullActionPackagesOnDisk'])+'套尚无完整包。\n')
        board_method='records/user-reviews/20261203/board-native-assembly-method-confirmed.json'
        if within(board_method).is_file():
            content += ('\n用户已确认棋盘允许原生图层／图块按1:1拼装至1920×1080，允许透明留边且禁止放大像素。'
                '此前每层必须单张原生1920的制作门槛按此次新决定调整；旧检查历史保留。'
                '这项决定不授予棋盘画面通过，接缝、透明边、层序和玩法净空仍须实际检查并目验。'
                +link(name,'棋盘制作规格实际确认记录',board_method)+'。\n')
        nine_qa='classic-expansion-20261129/zhubajie-master-v2-nine-tines/qa.json'
        if within(nine_qa).is_file() and read(nine_qa).get('userReviewConfirmed') is not True:
            content += ('\n猪八戒旧母图验收历史保留；实查旧耙头十齿与九齿设定冲突，旧待机/受击暂需返修。'
                '实际九齿重绘候选另待静态复审，不是新增角色，也不自动通过动作。'
                +link(name,'九齿修正版及逐图参考','classic-expansion-20261129/zhubajie-master-v2-nine-tines/preview.html')+'。\n')
        write_preserving_endings(name, content)
    print(json.dumps(dict(updated=list(OUTPUTS), batchCandidates=len(candidate_reports),
        nextUnacceptedMaster=next_master, nextMissingSourceMaster=next_missing,
        visualApprovalGrantedByThisScript=False, guiUsed=False), ensure_ascii=False))


if __name__ == "__main__":
    main()
