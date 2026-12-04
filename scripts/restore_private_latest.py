"""Restore the pinned frozen checkpoint, then the exact latest project commit."""
import argparse
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys

PRIVATE = 'https://github.com/luyuan-cpp/lingfu-duiyi-art-backup.git'
FROZEN = 'df4aa7a9ae4252edb01666f34acde6a3747ab431'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('restored_directory', type=Path)
    p.add_argument('--baseline-repository', type=Path)
    p.add_argument('--receipt', required=True, type=Path)
    a = p.parse_args()
    overlay = Path(__file__).resolve().parent
    output = a.restored_directory.resolve()
    receipt = a.receipt.resolve()
    assert not output.exists(), 'Choose a new output directory; existing projects are never reset.'
    assert not output.is_relative_to(overlay) and not receipt.is_relative_to(output)
    assert not receipt.exists(), 'Choose a new verification receipt path.'
    config = json.loads((overlay / 'latest/restore.json').read_text(encoding='utf-8-sig'))
    assert config['frozenCommit'] == FROZEN
    assert config['privateOverlayParent'] == '7a201dd1dd6bb4884f8ffdb358a4c8ed912809ee'
    original = json.loads((overlay / 'checkpoint/restore.json').read_text(encoding='utf-8-sig'))
    assert original['checkpointCommit'] == FROZEN
    assert original['checkpointTree'] == '768a14d8c343e19241b7fbf0479edda56eb53ad1'
    assert original['baselineExpectedCommit'] == '23a28e373d525870bc2a073d26b6caae26573eaa'
    assert original['metadataPackSha256'] == '710d1564eec440bd21d962fae9e2d7632d03aecb0e7bd4247526a0642c0a63fe'
    target = config['targetCommit']
    assert len(target) == 40 and all(c in '0123456789abcdef' for c in target)
    spec = importlib.util.spec_from_file_location('frozen_restore', overlay / 'restore.py')
    frozen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(frozen)
    frozen.normal_restore(overlay, output, a.baseline_repository.resolve() if a.baseline_repository else None)
    assert frozen.git(output, 'rev-parse', 'HEAD').decode().strip() == FROZEN
    for row in config['changes']:
        if row['status'] == 'D':
            continue
        rel = PurePosixPath(row['path'])
        assert not rel.is_absolute() and '..' not in rel.parts and '\\' not in str(rel)
        source = overlay / 'latest/payload' / str(rel)
        assert source.is_file() and not source.is_symlink()
        assert source.stat().st_size == row['bytes']
        assert frozen.digest(source) == row['sha256']
        assert frozen.git(output, 'hash-object', str(source)).decode().strip() == row['gitBlob']
    pack = overlay / 'latest/git-metadata.pack'
    assert frozen.digest(pack) == config['metadataPackSHA256']
    frozen.git(output, 'index-pack', '--stdin', data=pack.read_bytes())
    frozen.assert_complete(output, target)
    assert frozen.git(output, 'rev-parse', target + '^{tree}').decode().strip() == config['targetTree']
    frozen.git(output, 'fsck', '--full', '--no-dangling', target)
    # Only this freshly created restore directory is moved to the latest commit.
    frozen.git(output, 'update-ref', 'refs/heads/restored-checkpoint', target)
    frozen.git(output, 'reset', '--hard', target, capture=False)
    frozen.git(output, 'remote', 'add', 'origin', PRIVATE)
    manifest = output / 'PUBLICATION_MANIFEST.json'
    assert frozen.digest(manifest) == config['publicationManifestSHA256']
    receipt.parent.mkdir(parents=True, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if k not in {
        'GIT_DIR', 'GIT_WORK_TREE', 'GIT_COMMON_DIR', 'GIT_INDEX_FILE',
        'GIT_OBJECT_DIRECTORY', 'GIT_ALTERNATE_OBJECT_DIRECTORIES'}}
    subprocess.run([sys.executable, str(output / 'scripts/verify_migration_restore.py'),
        '--root', str(output), '--expected-commit', target, '--report', str(receipt)],
        env=env, check=True)
    verified = json.loads(receipt.read_text(encoding='utf-8'))
    assert not verified['errors'] and verified['allManifestFileSizesAndSHA256Match']
    verified['restorationTransport'] = dict(
        publicBaseline='23a28e373d525870bc2a073d26b6caae26573eaa',
        frozenCommit=FROZEN,
        privateFrozenOverlay='7a201dd1dd6bb4884f8ffdb358a4c8ed912809ee',
        latestOverlayCommit=frozen.git(overlay, 'rev-parse', 'HEAD').decode().strip(),
        privateRemote=PRIVATE,
        everyMaterialByteObtainedFromGitRepositories=True,
        independentRunner=os.environ.get('GITHUB_ACTIONS') == 'true' and a.baseline_repository is None,
        baselineRepositoryProvided=a.baseline_repository is not None,
        baselineRepository=str(a.baseline_repository.resolve()) if a.baseline_repository else None,
        sourceMachineOrCodexCacheUsed=False if a.baseline_repository is None else 'not_proven_for_optional_local_baseline')
    receipt.write_text(json.dumps(verified, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'restoredCommit': target, 'filesChecked': verified['filesChecked'],
        'bytesChecked': verified['bytesChecked'], 'errors': len(verified['errors']),
        'receipt': str(receipt)}))


if __name__ == '__main__':
    main()
