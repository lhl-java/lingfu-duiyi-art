"""Verify a fresh, independent private-remote checkout without changing assets."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True)
    parser.add_argument('--expected-commit', required=True)
    parser.add_argument('--report', required=True)
    args = parser.parse_args()
    root = Path(args.root).resolve()
    report = Path(args.report).resolve()
    assert root.is_dir() and not report.exists()
    assert not report.is_relative_to(root), 'Verification report belongs outside the checkout.'
    env = {k: v for k, v in os.environ.items() if k not in {
        'GIT_DIR', 'GIT_WORK_TREE', 'GIT_COMMON_DIR', 'GIT_INDEX_FILE',
        'GIT_OBJECT_DIRECTORY', 'GIT_ALTERNATE_OBJECT_DIRECTORIES'}}
    env.update(GIT_OPTIONAL_LOCKS='0', GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0')

    def git(*command):
        return subprocess.run(['git', *command], cwd=root, env=env,
                              capture_output=True, check=True).stdout

    actual = git('rev-parse', 'HEAD').decode().strip()
    assert actual == args.expected_commit
    assert git('rev-parse', '--show-toplevel').decode().strip().replace('\\', '/').lower() == root.as_posix().lower()
    origin = git('remote', 'get-url', 'origin').decode().strip()
    assert origin in {
        'https://github.com/luyuan-cpp/lingfu-duiyi-art-backup.git',
        'ssh://git@ssh.github.com:443/luyuan-cpp/lingfu-duiyi-art-backup.git'}
    gitdir = Path(git('rev-parse', '--absolute-git-dir').decode().strip())
    assert not (gitdir / 'objects/info/alternates').exists(), 'Independent clone must not borrow objects.'
    assert not (gitdir / 'shallow').exists(), 'Recovery must include complete branch ancestry.'
    partial = subprocess.run(['git', 'config', '--get-regexp', r'^(extensions\.partialclone|remote\..*\.promisor)$'],
                             cwd=root, env=env, capture_output=True)
    assert partial.returncode == 1, 'Recovery validation requires a full non-promisor clone.'
    missing = [line for line in git('rev-list', '--objects', 'HEAD', '--missing=print').splitlines() if line.startswith(b'?')]
    assert not missing
    fsck = git('fsck', '--full').decode(errors='replace')
    gitlinks = [line.decode() for line in git('ls-tree', '-r', 'HEAD').splitlines() if line.startswith(b'160000 ')]
    assert not gitlinks and not (root / '.gitmodules').exists()
    lfs = git('lfs', 'ls-files', '--all').decode().strip()
    assert not lfs, 'Unexpected LFS objects: fetch and validate actual objects before proceeding.'
    manifest_path = root / 'PUBLICATION_MANIFEST.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8-sig'))
    assert manifest['repository'] == 'https://github.com/luyuan-cpp/lingfu-duiyi-art-backup'
    assert manifest['visibility'] == 'private'
    files = manifest['files']
    assert len(files) == manifest['fileCountExcludingManifest']
    listed = [entry['path'] for entry in files]
    tracked = {name.decode('utf-8') for name in git('ls-files', '-z').split(b'\0') if name}
    assert len(set(listed)) == len(listed), 'Publication manifest contains duplicate paths.'
    assert tracked == set(listed) | {'PUBLICATION_MANIFEST.json'}, 'Manifest must cover every tracked file.'
    errors = []
    byte_count = 0
    for entry in files:
        rel = PurePosixPath(entry['path'])
        assert not rel.is_absolute() and '..' not in rel.parts and '\\' not in str(rel)
        path = root / str(rel)
        if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(root):
            errors.append(dict(path=str(rel), error='missing_or_nonlocal_file'))
            continue
        size = path.stat().st_size
        digest = hashlib.sha256()
        with path.open('rb') as stream:
            prefix = stream.read(200)
            if prefix.startswith(b'version https://git-lfs.github.com/spec/v1'):
                errors.append(dict(path=str(rel), error='unresolved_lfs_pointer'))
            digest.update(prefix)
            for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                digest.update(chunk)
        if size != entry['bytes'] or digest.hexdigest() != entry['sha256']:
            errors.append(dict(path=str(rel), error='size_or_sha256_differs'))
        byte_count += size
    assert byte_count == manifest['bytesExcludingManifest']
    contract = json.loads((root / 'animations/action-contract.json').read_text(encoding='utf-8-sig'))
    passed = [action for action in contract['actions'] if action.get('acceptanceStatus', '').startswith('passed_')]
    delivery_audit = json.loads((root / 'qa/current-delivery-audit.json').read_text(encoding='utf-8-sig'))
    assert len(contract['actions']) == 456
    assert len(passed) == delivery_audit['summary']['completeActionsAccepted']
    required = ['docs/PRIVATE-MIGRATION-20261203.md',
                'records/user-reviews/20261203/received-six-new-actions-v21-reply.json',
                'records/user-reviews/20261203/received-six-new-actions-v22-reply.json',
                'migration-recovery-20261203/codex-cache-audit/project-codex-cache-audit.json',
                'migration-recovery-20261203/corrupt-codex-cache-evidence/4d91c0c6fba2f8fb-exec-28c78c17-f533-49c8-b6af-e3368d262ccf.bin']
    assert all((root / name).is_file() for name in required)
    clean = not git('status', '--porcelain=v1', '--untracked-files=all').strip()
    assert clean
    data = dict(schema='lingfu-duiyi.independent-private-migration-restore.v1',
        checkedAt=datetime.now(timezone.utc).isoformat(), checkout=str(root),
        origin=origin, commit=actual, tree=git('rev-parse', 'HEAD^{tree}').decode().strip(),
        completeBranchHistory=True, localObjectBorrowing=False, partialClone=False,
        allRequiredGitObjectsPresent=True, fsckFullPassed=True, fsckOutput=fsck,
        publicationManifestSHA256=hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        filesChecked=len(files), bytesChecked=byte_count, errors=errors,
        allManifestFileSizesAndSHA256Match=not errors, requiredHandoffAndCacheAuditEvidencePresent=True,
        lfs=dict(trackedPointers=0, unresolvedWorktreePointers=0, remoteObjectFetchRequired=False,
                 reason='Repository uses ordinary Git blobs; every actual file was fetched and hashed.'),
        submodules=0, requiredActions=456, acceptedActions=len(passed),
        cleanWorkingTree=clean, gameArtComplete=False, unityValidated=False)
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(commit=actual, filesChecked=len(files), bytesChecked=byte_count,
                         errors=len(errors), report=str(report))))
    assert not errors


if __name__ == '__main__':
    main()
