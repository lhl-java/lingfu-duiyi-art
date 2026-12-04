"""Prepare a pinned private recovery overlay without changing HEAD or its index.

The default mode only writes a new E-drive output directory.  --create-commit
additionally creates one unreferenced normal child of the frozen overlay using
an isolated index.  Neither mode contacts a remote or updates any Git ref.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import struct
import subprocess


ROOT = Path(__file__).resolve().parents[1]
PRIVATE_URL = 'ssh://git@ssh.github.com:443/luyuan-cpp/lingfu-duiyi-art-backup.git'
PRIVATE_HTTPS = 'https://github.com/luyuan-cpp/lingfu-duiyi-art-backup.git'
BRANCH = 'migration/lingfu-art-20261203'
OVERLAY_PARENT = '7a201dd1dd6bb4884f8ffdb358a4c8ed912809ee'
FROZEN = 'df4aa7a9ae4252edb01666f34acde6a3747ab431'
FROZEN_TREE = '768a14d8c343e19241b7fbf0479edda56eb53ad1'
PUBLIC_BASE = '23a28e373d525870bc2a073d26b6caae26573eaa'
PUBLIC_URL = 'https://github.com/lhl-java/lingfu-duiyi-art.git'
MANIFEST = 'PUBLICATION_MANIFEST.json'
HEX = re.compile(r'[0-9a-f]{40}\Z')
EXCLUDED_ENV = {
    'GIT_DIR', 'GIT_COMMON_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE',
    'GIT_OBJECT_DIRECTORY', 'GIT_ALTERNATE_OBJECT_DIRECTORIES',
}


def environment():
    result = {k: v for k, v in os.environ.items() if k not in EXCLUDED_ENV}
    result.update(GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0',
                  GIT_OPTIONAL_LOCKS='0', GIT_NO_REPLACE_OBJECTS='1')
    return result


def git(*args, data=None, env=None):
    result = subprocess.run(['git', '-c', 'core.autocrlf=false',
                             '-c', 'core.longpaths=true', *args],
                            cwd=ROOT, env=environment() if env is None else env,
                            input=data, capture_output=True)
    if result.returncode:
        detail = result.stderr.decode('utf-8', errors='replace')[-3000:]
        raise RuntimeError(f'Local Git operation failed ({args[0]}): {detail}')
    return result.stdout


def safe_path(value):
    path = PurePosixPath(value)
    if (not value or path.is_absolute() or '..' in path.parts
            or '\\' in value or '\0' in value or str(path) != value):
        raise ValueError(f'Unsafe project-relative path: {value!r}')
    return path


def tree_files(commit):
    entries = {}
    for item in git('ls-tree', '-r', '-z', '--full-tree', commit).split(b'\0'):
        if not item:
            continue
        metadata, path_bytes = item.split(b'\t', 1)
        mode, kind, oid = metadata.decode('ascii').split(' ')
        path = path_bytes.decode('utf-8')
        safe_path(path)
        if mode not in {'100644', '100755'} or kind != 'blob' or not HEX.fullmatch(oid):
            raise ValueError(f'Only regular project files are supported: {path}')
        if path in entries:
            raise ValueError(f'Duplicate Git tree path: {path}')
        entries[path] = {'mode': mode, 'gitBlob': oid}
    return entries


def blob(oid):
    if not HEX.fullmatch(oid):
        raise ValueError('Invalid blob object ID.')
    content = git('cat-file', 'blob', oid)
    header = b'blob ' + str(len(content)).encode('ascii') + b'\0'
    if hashlib.sha1(header + content).hexdigest() != oid:
        raise ValueError('The local blob bytes do not match their Git object ID.')
    return content


def source_index_fingerprint():
    path = Path(git('rev-parse', '--git-path', 'index').decode('utf-8').strip())
    if not path.is_absolute():
        path = ROOT / path
    return sha256(path.read_bytes()) if path.is_file() else None


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def sha256(content):
    return hashlib.sha256(content).hexdigest()


def replaceable_overlay_path(path):
    return path in {'README.md', 'restore-latest.py',
                    '.github/workflows/verify-latest-restore.yml'} or path.startswith('latest/')


def reachable_objects(commit, excluded=None, allow_missing_blobs=False):
    command = ['rev-list', '--objects', '--no-object-names']
    if allow_missing_blobs:
        # This source checkout fetched only remote overlay metadata. Its full
        # blobs are independently restored from that already verified private
        # branch, rather than needlessly downloaded and uploaded once again.
        command.append('--missing=print')
    command.append(commit)
    if excluded is not None:
        command.append('^' + excluded)
    lines = git(*command).decode('ascii').splitlines()
    result = {line.removeprefix('?') if allow_missing_blobs else line for line in lines}
    if not result or any(not HEX.fullmatch(oid) for oid in result):
        raise ValueError('Invalid or empty reachable Git object set.')
    return result


def recovery_pack(target, payload_oids, overlay_parent):
    # An overwritten blob can still be required by an earlier target parent.
    # Include every such historical object absent from the restoration layers.
    baseline = reachable_objects(PUBLIC_BASE)
    older_overlay = reachable_objects(overlay_parent, allow_missing_blobs=True)
    target_objects = reachable_objects(target)
    target_range = reachable_objects(target, PUBLIC_BASE)
    if target_range != target_objects - baseline:
        raise ValueError('The target range does not match its pinned public ancestry.')
    objects = sorted(target_range - older_overlay - payload_oids)
    if not objects or any(not HEX.fullmatch(oid) for oid in objects):
        raise ValueError('Invalid or empty latest recovery object list.')
    coverage = dict(
        targetReachableObjects=len(target_objects),
        publicBaselineReachableObjects=len(baseline),
        frozenPrivateOverlayReachableObjects=len(older_overlay),
        latestPayloadBlobObjects=len(payload_oids),
        additionalPackedObjects=len(objects),
        missingObjects=sorted(target_objects - (baseline | older_overlay | payload_oids | set(objects))),
        graphCoverageBasis='public_baseline_plus_private_frozen_overlay_plus_latest_payload_plus_recovery_pack',
        priorTargetHistoryBlobsIncludedWhenRequired=True)
    if coverage['missingObjects']:
        raise ValueError('The proposed layers do not cover the complete target object graph.')
    object_input = ('\n'.join(objects) + '\n').encode('ascii')
    checked = git('cat-file', '--batch-check=%(objectname) %(objecttype)', data=object_input)
    wanted = set(objects)
    seen = set()
    counts = dict(commit=0, tree=0, blob=0)
    for line in checked.decode('ascii').splitlines():
        oid, kind = line.split(' ')
        if oid not in wanted or kind not in counts or oid in seen:
            raise ValueError('Recovery selection contains a missing, duplicate or unsupported object.')
        seen.add(oid)
        counts[kind] += 1
    if seen != wanted:
        raise ValueError('Recovery object inspection is incomplete.')
    packed = git('pack-objects', '--stdout', data=object_input)
    if len(packed) < 32 or packed[:4] != b'PACK':
        raise ValueError('Git did not produce a pack.')
    version, count = struct.unpack('!II', packed[4:12])
    if version not in {2, 3} or count != len(objects):
        raise ValueError('Recovery pack header does not match the selected object count.')
    if hashlib.sha1(packed[:-20]).digest() != packed[-20:]:
        raise ValueError('Recovery pack trailer checksum is invalid.')
    coverage['packedObjectTypes'] = counts
    coverage['missingObjectCount'] = len(coverage['missingObjects'])
    return packed, len(objects), coverage


def check_publication(content, target_files):
    publication = json.loads(content.decode('utf-8-sig'))
    if (publication['repository'] != PRIVATE_HTTPS.removesuffix('.git')
            or publication['visibility'] != 'private'):
        raise ValueError('The target publication manifest must name the authorized private repository.')
    rows = publication['files']
    expected = set(target_files) - {MANIFEST}
    if len(rows) != publication['fileCountExcludingManifest'] or len(rows) != len(expected):
        raise ValueError('The target publication manifest file count does not match its Git tree.')
    seen = set()
    total = 0
    for row in rows:
        path = row['path']
        safe_path(path)
        if path not in expected or path in seen or row['gitBlob'] != target_files[path]['gitBlob']:
            raise ValueError(f'The target publication manifest is stale for {path}.')
        if 'mode' in row and row['mode'] != target_files[path]['mode']:
            raise ValueError(f'The target publication manifest has a stale file mode for {path}.')
        seen.add(path)
        total += row['bytes']
    if seen != expected or total != publication['bytesExcludingManifest']:
        raise ValueError('The target publication manifest path set or byte total is inconsistent.')
    return publication


def readme(target, target_tree, counts, branch, overlay_parent):
    return f'''# 灵符对弈最新私有迁移增量

此分支保留既有冻结增量，并追加冻结之后的精确文件差分、Git 元数据及恢复完整历史所必需且未在前置层出现的旧版文件对象。它不是整款游戏美术验收结论；本构建脚本也不会声称最新恢复已经验证成功。

- 私有仓库：{PRIVATE_HTTPS.removesuffix('.git')}
- 本窗口分支：`{branch}`。
- 公开历史固定基线：`{PUBLIC_BASE}`，来源 {PUBLIC_URL}。
- 已有私有冻结增量父提交：`{OVERLAY_PARENT}`，其 `checkpoint/`、`restore.py` 原样保留。
- 本次正常提交的直接父提交：`{overlay_parent}`，保留此前的验证回执和备份历史。
- 前置冻结恢复项目提交：`{FROZEN}`，树 `{FROZEN_TREE}`。
- 本次恢复目标项目提交：`{target}`，树 `{target_tree}`。
- 精确差分：新增 {counts['added']}、修改 {counts['modified']}、删除 {counts['deleted']}；删除只描述新目标树，不修改既有冻结分支。

## 在新机器恢复

需要 Git、Git LFS 命令及 Python 3，并具有私有仓库读取权限。选用两个不存在的新目录，在 E 盘执行：

```powershell
git clone --config core.autocrlf=false --single-branch --branch {branch} {PRIVATE_HTTPS} E:\\work\\lingfu-latest-overlay
python E:\\work\\lingfu-latest-overlay\\restore-latest.py E:\\work\\lingfu-latest-restored --receipt E:\\work\\lingfu-latest-verification.json
```

`restore-latest.py` 先调用保留的 `restore.py`，从上述固定公开历史及本私有分支恢复前置冻结项目，再导入 `latest/git-metadata.pack` 和逐 SHA 核对的新增改文件对象，在刚创建的恢复目录中检出本次精确项目提交。这个 pack 除 commit/tree 元数据外，也包含早期检查点仍需要、但没有被前置私有增量或最新 payload 覆盖的必要历史 blob；不能以只恢复当前文件代替完整历史。现有项目目录不会被重置，也不会借用源电脑的 `.git/objects`、C 盘缓存或凭据。

正常网络使用 HTTPS 即可；需要 SSH 时可用 `{PRIVATE_URL}`。本私有分支仍依赖明确固定的公开历史基线，不能只复制 `latest/payload/` 就声称恢复完整。已有独立 GitHub 基线仓库可以通过 `--baseline-repository <绝对路径>` 使用；正式独立远端验证不要指向源电脑工作树。

恢复脚本会逐文件校验 `PUBLICATION_MANIFEST.json` 的真实字节数及 SHA-256，核对完整 Git 对象图、`fsck`、无对象借用、非浅或 partial 检出、LFS、子模块和验收记录。输出回执必须位于恢复目录之外。恢复后从项目内 `docs/PRIVATE-MIGRATION-20261203.md` 接续。

`latest/restore.json` 与 `latest/difference.json` 保存本次实际目标和差分。随分支提供的 GitHub Actions 工作流在独立运行器恢复，只有成功后才向一个全新 `{branch}-verified-<run>-<attempt>` 分支正常提交验证报告；不会覆盖冻结分支或默认分支。C 盘已执行的精确重复文件清理记录见恢复项目 `records/disk-cleanup-20261204/`；其余唯一素材继续保留。
'''.encode('utf-8')


def create_commit(output, written, target, overlay_parent):
    index = output / '.isolated-git-index'
    env = environment()
    env['GIT_INDEX_FILE'] = str(index)
    try:
        git('read-tree', overlay_parent, env=env)
        update = []
        for rel in sorted(written):
            path = output / rel
            oid = git('hash-object', '-w', '--no-filters', '--', str(path), env=env).decode('ascii').strip()
            if not HEX.fullmatch(oid):
                raise ValueError('Git did not create a valid overlay blob.')
            update.append(b'100644 ' + oid.encode('ascii') + b'\t' + rel.encode('utf-8') + b'\0')
        git('update-index', '-z', '--index-info', data=b''.join(update), env=env)
        # Frozen payload blobs already exist in the private parent. A metadata-
        # only source need not download them to keep those exact tree entries.
        tree = git('write-tree', '--missing-ok', env=env).decode('ascii').strip()
        message = ('Preserve latest Lingfu artwork migration delta\n\n'
                   f'Exact recoverable project: {target}\n'
                   f'Frozen overlay parent retained: {OVERLAY_PARENT}\n'
                   'No existing branch, source working tree or source index is changed.\n')
        commit = git('commit-tree', tree, '-p', overlay_parent, '-m', message, env=env).decode('ascii').strip()
        if not HEX.fullmatch(commit):
            raise ValueError('Git did not create a valid normal overlay commit.')
        if git('rev-parse', commit + '^', env=env).decode('ascii').strip() != overlay_parent:
            raise ValueError('The overlay commit parent was not preserved.')
        original = tree_files(overlay_parent)
        created = tree_files(commit)
        for path, entry in original.items():
            if not replaceable_overlay_path(path) and created.get(path) != entry:
                raise ValueError(f'Frozen overlay content changed unexpectedly: {path}')
        return commit, tree
    finally:
        # These are exact, exclusively owned temporary files, never a project index.
        index.unlink(missing_ok=True)
        Path(str(index) + '.lock').unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', required=True, help='Full, immutable project commit SHA.')
    parser.add_argument('--output', required=True, type=Path, help='A new directory on the E drive.')
    parser.add_argument('--parent-overlay', default=OVERLAY_PARENT,
                        help='An existing private overlay descendant retained as the normal commit parent.')
    parser.add_argument('--branch', default=BRANCH,
                        help='Exact dated migration branch; never the public origin.')
    parser.add_argument('--create-commit', action='store_true',
                        help='Create an unreferenced normal child commit with an isolated index; never push.')
    args = parser.parse_args()
    if not HEX.fullmatch(args.target):
        raise ValueError('--target must be a full SHA-1 commit ID.')
    if not HEX.fullmatch(args.parent_overlay):
        raise ValueError('--parent-overlay must be a full SHA-1 commit ID.')
    if not re.fullmatch(r'migration/lingfu-art-\d{8}', args.branch):
        raise ValueError('Only dated project-private migration branches are permitted.')
    git('merge-base', '--is-ancestor', OVERLAY_PARENT, args.parent_overlay)
    output = args.output.resolve()
    if output.exists():
        raise ValueError('Choose a new output directory; existing output is never overwritten.')
    if os.name == 'nt' and output.drive.upper() != 'E:':
        raise ValueError('Migration preparation must be stored on E:, never on C:.')
    if output.is_relative_to(ROOT / '.git'):
        raise ValueError('Output cannot be inside the source Git metadata directory.')
    if git('cat-file', '-t', args.target).strip() != b'commit':
        raise ValueError('--target must identify a commit.')
    if git('rev-parse', FROZEN + '^{tree}').decode().strip() != FROZEN_TREE:
        raise ValueError('The pinned frozen Git tree is not available or differs.')
    git('merge-base', '--is-ancestor', PUBLIC_BASE, args.target)
    head_before = git('rev-parse', 'HEAD').decode('ascii').strip()
    source_index_before = source_index_fingerprint()
    frozen_files = tree_files(FROZEN)
    target_files = tree_files(args.target)
    parent_files = tree_files(args.parent_overlay)
    target_tree = git('rev-parse', args.target + '^{tree}').decode('ascii').strip()
    required_templates = {
        'restore-latest.py': 'scripts/restore_private_latest.py',
        '.github/workflows/verify-latest-restore.yml': 'scripts/templates/private-latest-restore.workflow.yml',
    }
    for source in required_templates.values():
        if source not in target_files:
            raise ValueError(f'Required template must first be committed in the target: {source}')
    publication_content = blob(target_files[MANIFEST]['gitBlob'])
    publication = check_publication(publication_content, target_files)
    changes = []
    payload = {}
    for path in sorted(set(frozen_files) | set(target_files)):
        old = frozen_files.get(path)
        new = target_files.get(path)
        if old == new:
            continue
        if new is None:
            changes.append(dict(status='D', path=path, frozenGitBlob=old['gitBlob'],
                                frozenMode=old['mode']))
            continue
        content = blob(new['gitBlob'])
        row = dict(status='M' if old is not None else 'A', path=path,
                   gitBlob=new['gitBlob'], mode=new['mode'], bytes=len(content),
                   sha256=sha256(content))
        if old is not None:
            row.update(frozenGitBlob=old['gitBlob'], frozenMode=old['mode'])
        changes.append(row)
        payload['latest/payload/' + path] = content
    packed, metadata_count, coverage = recovery_pack(
        args.target, {row['gitBlob'] for row in changes if row['status'] != 'D'}, args.parent_overlay)
    counts = dict(added=sum(row['status'] == 'A' for row in changes),
                  modified=sum(row['status'] == 'M' for row in changes),
                  deleted=sum(row['status'] == 'D' for row in changes))
    config = dict(schema='lingfu-duiyi.latest-private-recovery-overlay.v1',
        preparedAt=datetime.now(timezone.utc).isoformat(),
        privateRemote=PRIVATE_URL, privateRepository=PRIVATE_HTTPS.removesuffix('.git'),
        privateBranch=args.branch, privateOverlayParent=OVERLAY_PARENT,
        overlayCommitParent=args.parent_overlay,
        frozenCommit=FROZEN, frozenTree=FROZEN_TREE,
        frozenRestoreConfigPath='checkpoint/restore.json',
        publicBaselineCommit=PUBLIC_BASE, publicBaselineUrl=PUBLIC_URL,
        targetCommit=args.target, targetTree=target_tree,
        metadataPackPath='latest/git-metadata.pack', metadataPackSHA256=sha256(packed),
        metadataObjectCount=metadata_count, recoveryObjectCoverage=coverage,
        payloadFileCount=len(payload), payloadBytes=sum(len(data) for data in payload.values()),
        differenceCounts=counts, changes=changes,
        publicationManifestPath=MANIFEST,
        publicationManifestSHA256=sha256(publication_content),
        publicationFileCountExcludingManifest=publication['fileCountExcludingManifest'],
        publicationBytesExcludingManifest=publication['bytesExcludingManifest'],
        handoff='docs/PRIVATE-MIGRATION-20261203.md', independentRecoveryVerified=False,
        wholeGameArtAccepted=False, networkUsed=False)
    difference = dict(schema='lingfu-duiyi.frozen-to-latest-file-difference.v1',
        frozenCommit=FROZEN, frozenTree=FROZEN_TREE, targetCommit=args.target,
        targetTree=target_tree, counts=counts, comparedBy='exact_git_tree_mode_and_blob',
        materialPayloadBytes=config['payloadBytes'], changes=changes,
        recoveryObjectCoverage=coverage,
        deletedPathsAreTargetTreeFactsOnly=True, existingFrozenBranchChanged=False)
    written = dict(payload)
    written['latest/git-metadata.pack'] = packed
    written['latest/restore.json'] = json_bytes(config)
    written['latest/difference.json'] = json_bytes(difference)
    for destination, source in required_templates.items():
        written[destination] = blob(target_files[source]['gitBlob'])
    workflow = '.github/workflows/verify-latest-restore.yml'
    written[workflow] = written[workflow].replace(BRANCH.encode(), args.branch.encode())
    written['README.md'] = readme(args.target, target_tree, counts, args.branch, args.parent_overlay)
    for rel in written:
        safe_path(rel)
        if rel in parent_files and not replaceable_overlay_path(rel):
            raise ValueError(f'New preparation would overwrite existing frozen overlay content: {rel}')
    output.mkdir(parents=True)
    for rel, content in written.items():
        path = output / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    overlay_commit = overlay_tree = None
    if args.create_commit:
        overlay_commit, overlay_tree = create_commit(output, written, args.target, args.parent_overlay)
    if git('rev-parse', 'HEAD').decode('ascii').strip() != head_before:
        raise RuntimeError('Source HEAD changed concurrently; inspect before publishing the prepared result.')
    if source_index_fingerprint() != source_index_before:
        raise RuntimeError('Source index changed concurrently; inspect before publishing the prepared result.')
    print(json.dumps(dict(output=str(output), projectCommit=args.target,
        projectTree=target_tree, overlayParent=args.parent_overlay,
        overlayCommit=overlay_commit, overlayTree=overlay_tree,
        suggestedPrivateBranch=args.branch, fixedPrivateRemote=PRIVATE_URL,
        filesPrepared=len(written), payloadFiles=len(payload), payloadBytes=config['payloadBytes'],
        differenceCounts=counts, metadataPackBytes=len(packed), metadataObjectCount=metadata_count,
        recoveryMissingObjectCount=coverage['missingObjectCount'],
        sourceHeadChanged=False, sourceIndexChanged=False, refsUpdated=False,
        networkUsed=False, pushed=False, independentRecoveryVerified=False), ensure_ascii=False))


if __name__ == '__main__':
    main()
