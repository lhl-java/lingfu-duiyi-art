# 灵符对弈：换机与新窗口接续

本次是保留制作状态的迁移检查点。新增批量制作已暂停；整款美术尚未完成，Unity 未验证。实际远端提交 SHA 和独立恢复结果见 `records/migration-20261203/` 中完成后写入的验证记录，不能把本说明本身当作上传成功证明。

## 仓库与工作位置

- 原工作目录：`E:\work\lingfu-duiyi-art`。建议新电脑恢复到相同目录；大多数脚本由自身位置求项目根，但部分旧运输脚本明确限定此路径。
- 本次获准私有备份：`https://github.com/luyuan-cpp/lingfu-duiyi-art-backup`。
- 本窗口独立分支：`migration/lingfu-art-20261203`。私有库中其他 `codex/` 迁移分支属于已有备份，不能覆盖；默认分支不一定是本窗口分支。
- 当前机器新增本地远端名 `migration-private`，SSH 地址为 `ssh://git@ssh.github.com:443/luyuan-cpp/lingfu-duiyi-art-backup.git`。不要运行无远端名称的旧公开上传脚本。
- 历史公开库 `https://github.com/lhl-java/lingfu-duiyi-art` 的最后核验提交为 `23a28e373d525870bc2a073d26b6caae26573eaa`；本轮后续素材和迁移稿未继续推向该公开库。旧公开发布证据保留在历史记录中。
- 用户提供的私有迁移授权：`records/continuation-20261127/PRIVATE-MIGRATION-20261203-authorization.json`。本次保留原正常 Git 历史，不强推、不重置历史，不发布到旧公开仓库。

## 当前实际制作与验收

权威机器清单为 `records/art-inventory.json`、`animations/action-contract.json`、`qa/current-delivery-audit.json` 和 `delivery/uncompleted-assets.json`。

- 动作合同共 456 套：92 套有完整包，69 套已明确通过，23 套未验收，364 套尚无完整包。未验收中猪八戒旧待机、受击两套有明确道具返修阻塞。
- 母图历史验收 90/90，保留原 81 位及独立新增的三国／水浒／西游 9 位；卡图 121/121、特效 30/30。
- 静态用途变体已验收 657/772。UI 基础静态美术 181/248，春节组合 8/248，春节控件语境 0/81；既有通用控件通过不自动代表春节组合通过。
- 完整棋盘画面仍 0/6 通过，另有场景、物件、经典头像及其余状态待审或缺项。完整游戏及 Unity 装配均未达到终版。
- 最新收到的人审为 v21 六套和 v22 六套，均“通过”，已登记至 69；实际 questionItemId、原话、不可变预览快照和序列 SHA 在 `records/user-reviews/20261203/`。较早 v19 三套也保留。旧 v18 三套及 v8/v9 未审动作不能擅自补为通过。
- 本次新整理的七套待审完整动作：`previews/continuation-20261127/action-overview-v23.html`，包括唐三藏攻击／退场、桃木剑灵出场／攻击、归雁剑士出场、霜眉剑师待机／受击。技术预检 `qa/continuation-20261127/action-v23-preflight.json` 无错误；这不授予目验通过，本次迁移优先，尚未将本页计为已通过。
- 当前动作库：`previews/continuation-20261127/character-action-library-v14/index.html`；独立验收入口：`previews/continuation-20261127/review-dashboard-v9/index.html`；完整待审队列：`records/continuation-20261127/user-review-batch-v30.json`。

## 换机后具体接续

1. 先按下文恢复并验证完整文件及 SHA，再打开本说明和当前清单；不要从旧聊天摘要重新猜验收状态。
2. 桃木剑灵退场仅有 01 lower、02 prepare 两张原生图；03–06 没有真实调用。接 `records/continuation-20261127/taomujianling-exit-wip-handoff.md` 和对应 owned 清单。受击／出场／攻击完整包保留，idle/hurt 已通过，不回写 pending。
3. 霜眉剑师待机、受击完整候选待审；出场 01/02/03-v1 三张原画，03-v1 有背景 wash，被隔离待真实透明返修；03-v2 只 prepared，尚未实际调用，04–06 未出图。接 `records/continuation-20261127/shuangmeijianshi-enter-wip-handoff-20261203.md` 和制作总清单。不要把 prepared 算作生成成功，也不要为丢失会话虚构失败。
4. 归雁剑士待机／受击已通过，出场完整候选已有两次真实定向修正，仍保留约 34px 脚位恢复差和快速起身提示。攻击、退场尚无成品，沿用其已冻结角色计划；不要程序平移脚底来冒充返修。
5. 唐三藏 idle/hurt/enter 已通过，attack/exit 完整待审；孙悟空五套均有明确人审，保留其披露 WARN。生产 owned 中旧 SHA 是当时快照；人审采用会合法更新 generation／processing／manifest／QA 元数据，不可用旧 owned 把已通过记录还原为 pending。
6. 猪八戒新九齿母图仍需静态复审：`classic-expansion-20261129/zhubajie-master-v2-nine-tines/preview.html`。旧已通过母图历史实际画十齿，旧动作两套暂阻塞。不得把十齿改口为九齿或程序删一齿。新母图通过后再做版本化正式采用和真实逐帧返修；旧版与新参考证据保留。
7. 棋盘新制作规格已经用户明确确认：原生图层／图块按 1:1 拼装至 1920×1080，允许透明留边，禁止放大像素，不再强求每层单张原生 1920。证据为 `records/user-reviews/20261203/board-native-assembly-method-confirmed.json`；它不是画面通过。board01 实际清单是 background／table／foreground／props 四层。现有 `board01-native-tiles/assembled-v1` 为历史拼装预览；继续核查接缝、重复环境、透明边、层序和玩法净空后另出完整候选，不抹旧 QA 历史。其余五棋盘按真实清单补。
8. 继续独立缺失动作、UI 春节全状态、控件状态、场景与物件等，按清单逐项补齐，再请用户目验。不得以静态母图、计划、裁切数、WIP 帧或自动技术检查抵完整动作和终版。

## 道家 Q 版与逐图参考硬规则

- 所有 UI、控件、状态沿用道家 Q 版**春节**风格，人物统一道家 Q 版。春节不是春季。三国志 11 项目除外；经典人物为原创造型，保留身份、外形及标志性道具。
- 每次生成或编辑前，实际打开匹配的参考图，并将同一绝对路径真实传入 `referenced_image_paths`；优先已通过的同角色、同用途资源。不得仅把参考写在提示词里却不传图。
- 本阶段只使用宿主内置 `image_gen.imagegen`，不转 API／CLI／密钥服务，不使用 CUA。实际 model／quality 未披露时保持 null，不自行宣称型号。
- 每张成图交付实际参考绝对路径、用途、SHA、提示词、回执和加工记录。拼图需列拼图及所有原图、裁切与偏移；无参考必须明说。
- 原生角色通常为 1254×1254 RGBA，交付仅统一 alpha≤8 清理并固定 45px 透明补边到 1344；各角色独立冻结根和 ROI。禁止逐帧平移、缩放、旋转、镜像、变形、拷贝姿势或吸附脚底来伪造动作。
- 人工验收与技术检查分开。用户审核后保留原序列／时序和 WARN，只按真实证据更新验收元数据。所有生成或改图都保留原版和实际修改链。

用户原始公共参考路径保留作来源说明，换机时用项目中的实际已保存副本，不要求访问原电脑 F 盘：

| 用途 | 原始指定参考 |
|---|---|
| UI 层级、颜色、材质 | `F:\work\image\designs\mail-ui-v1\01-mail-event.png` |
| 面板与控件 | `F:\work\image\designs\team-ui-v2\team-ui-v2.png` |
| 提示框纸材质 | `F:\work\image\designs\equipment-ui-20261009\tooltip-paper-source.png` |
| 地图画法、环境色 | `F:\work\image\designs\world-map-original-20260925\world-map-original.png` |
| Q 版比例、服饰 | `E:\work\image\Forge_道家卡牌美术_20261029_021828\references\art\character-calligrapher-style.png` |

每次真正使用的项目副本及用途在 `docs/actual-reference-inputs-20261127.md`、`records/continuation-20261127/actual-reference-inputs.json` 及各角色 reference-list 中；上述原始绝对路径不等于该次实际输入。必要实际输入已随项目保存，原始上游参考克隆不进入备份。

## 恢复与验证

在 E 盘新目录从私有远端完整克隆，不借用旧工作树的 objects／alternates，不用 `--shared`：

```powershell
git clone --config core.autocrlf=false --single-branch --branch migration/lingfu-art-20261203 https://github.com/luyuan-cpp/lingfu-duiyi-art-backup.git E:\work\lingfu-duiyi-art
Set-Location E:\work\lingfu-duiyi-art
git rev-parse HEAD
git fsck --full
git lfs ls-files
```

需要 SSH 时用 `ssh://git@ssh.github.com:443/luyuan-cpp/lingfu-duiyi-art-backup.git`。本次旧机器 DNS/代理存在故障，曾用单次命令指定实时查得 IP，并以 `HostKeyAlias=github.com`、`StrictHostKeyChecking=yes` 校验已有主机指纹。IP 会变化，不应当作永久配置；不关闭 TLS／SSH 主机校验，不把私钥、token 或用户 `.ssh` 配置放进项目。

本项目没有 `.gitmodules`，无子模块。当前无 `.gitattributes`、`git lfs ls-files` 为零，素材为实际普通 Git blob；保留既有设置，未把指针检查冒充大文件取回验证。恢复检查必须逐文件比对 `PUBLICATION_MANIFEST.json` 的路径、字节数和 SHA-256，并核对全部引用、原图、待审稿、交接文件，不只看文件名或指针。

提供的 `scripts/verify_migration_restore.py --root <新检出绝对路径> --expected-commit <远端完整SHA> --report <检出目录之外的E盘JSON路径>` 会核对完整 Git 对象、`fsck`、无借用 objects、非浅克隆、非 partial clone、全部清单文件字节和 SHA、69 套人审、关键交接和缓存审计证据、LFS／子模块实际状态。报告应写在检出目录之外，保持恢复检出干净。

本次核对 Python 3.14.3、Pillow 12.2.0；当前动作打包与核验主要依赖标准库和 Pillow。历史脚本还使用 numpy 2.4.4、scipy 1.18.1，逐脚本列表见 `records/migration-20261203/runtime-dependency-inventory.json`。新环境可按支持的 Python 版本安装兼容包后运行已有技术核验；原生生图能力由 Codex 宿主提供，不迁移用户密钥或共享运行时缓存。HTML 预览可直接从本地文件打开，不要求 Unity 工程；本库目前没有已验证的完整 Unity 项目。

## C 盘与忽略文件

精确归属的 C 盘 Codex 输出清单与 E 盘逐字节副本核对结果见 `migration-recovery-20261203/codex-cache-audit/project-codex-cache-audit.json` 及同名 `.md`；仅清单中的精确文件可列作“待清理”。现存 448 份共 672,542,719 字节，其中 447 份是已解码确认的有效 PNG，1 份是全零损坏缓存；均有 E 盘逐字节一致副本或明确的损坏缓存证据副本。391 条已消失的旧 C 路径中，389 份有 E 副本匹配制作记录；两份历史未采用／已替换 UI 草稿原图两处均缺失，审计明确说明，当前采用替代稿存在，不能声称这两份原稿已恢复。共享 generated_images 目录整体、聊天、浏览器、凭据及 `.codex` 根目录均不能按本项目删除。

首次字节比较曾把仅存 C 的听风剑童旧缓存误称为“找回原图”；进一步 PNG 解码证实它已全零损坏，初版审计保留作修正前历史，当前报告明确有效原图恢复数为 0。损坏原字节保存在 `migration-recovery-20261203/corrupt-codex-cache-evidence/4d91c0c6fba2f8fb-exec-28c78c17-f533-49c8-b6af-e3368d262ccf.bin` 及来源记录中，不作为可用图片、生成成功或验收。项目当前采用的听风剑童源图和交付帧仍有效，并与已保存基线字节一致。

本项目 `.work` 的运输索引、旧状态、临时路径表和日志以及 `__pycache__` 为可重建或已有正式回执替代的工作缓存，不进入 GitHub；目录、大小及排除理由另列迁移审计。尚无远端验证前，保留旧工作树、原聊天和 C 盘唯一素材，不自行归档、重建聊天或清理文件。
