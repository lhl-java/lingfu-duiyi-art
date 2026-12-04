"""Delete only exact, remotely backed-up C output files after rechecking bytes."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / 'migration-recovery-20261203/codex-cache-audit/project-codex-cache-audit.json'
AUDIT_SHA = '1a6a862150ca1333f0d4eedd91641a257a2533ed97160cfc7c14b0d9155722d1'
PROOF = Path('E:/work/lingfu-duiyi-migration-restore-20261203/overlay/verification/latest-independent-restore.json')
VERIFIED_PROJECT = 'b88d6ad4c4b0135a474d6e21364e00f6048abd48'
C_ROOT = Path('C:/Users/luyua/.codex/generated_images').resolve()


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--execute', action='store_true')
    a = p.parse_args()
    new_scope = ROOT / 'records/user-reviews/20261204/art-only-delivery-scope.json'
    if a.execute and new_scope.exists() and json.loads(new_scope.read_text(encoding='utf-8-sig')).get('cDriveCleanupHold'):
        raise SystemExit('Later user instruction holds further C-drive cleanup for group coordination; historical cleanup receipts remain valid.')
    assert sha(AUDIT) == AUDIT_SHA
    assert sha(PROOF) == '91a3ca534710103bdb8e330fefae08d8b35b0b4e70efd868816c18b4105ae75b'
    proof = json.loads(PROOF.read_text(encoding='utf-8-sig'))
    assert proof['commit'] == VERIFIED_PROJECT and not proof['errors']
    assert proof['allManifestFileSizesAndSHA256Match'] and proof['fsckFullPassed']
    assert proof['restorationTransport']['independentRunner']
    assert not proof['restorationTransport']['sourceMachineOrCodexCacheUsed']
    manifest_path = ROOT / 'PUBLICATION_MANIFEST.json'
    assert sha(manifest_path) == proof['publicationManifestSHA256']
    manifest = json.loads(manifest_path.read_text(encoding='utf-8-sig'))
    published = {r['path']: r for r in manifest['files']}
    audit = json.loads(AUDIT.read_text(encoding='utf-8-sig'))
    selected = [r for r in audit['files'] if r.get('exists')]
    assert len(selected) == 448
    records = []
    seen = set()
    for row in selected:
        path = Path(row['cPath'])
        resolved = path.resolve()
        assert resolved.is_relative_to(C_ROOT) and resolved != C_ROOT
        assert str(resolved).lower() not in seen
        seen.add(str(resolved).lower())
        record = dict(cPath=str(path), purposes=row['purposes'], expectedBytes=row['bytes'],
            expectedSHA256=row['sha256'], result='not_attempted')
        records.append(record)
        if not path.exists():
            record['result'] = 'already_absent'
            continue
        if path.is_symlink() or not path.is_file() or path.stat().st_size != row['bytes'] or sha(path) != row['sha256']:
            record['result'] = 'retained_changed_or_nonregular_file'
            continue
        candidates = []
        for copy in row['eCopies']:
            relative = copy['projectPath']
            local = ROOT / relative
            entry = published.get(relative)
            if (local.resolve().is_relative_to(ROOT.resolve()) and local.is_file()
                    and not local.is_symlink() and entry
                    and entry['bytes'] == row['bytes'] and entry['sha256'] == row['sha256']
                    and local.stat().st_size == row['bytes'] and sha(local) == row['sha256']):
                candidates.append(str(local.resolve()))
        if not candidates:
            record['result'] = 'retained_no_matching_published_project_copy'
            continue
        record.update(result='eligible_exact_duplicate', verifiedECopies=candidates)
    folder = ROOT / 'records/disk-cleanup-20261204'
    data = dict(schema='lingfu-duiyi.exact-project-output-cleanup.v1',
        preparedAt=datetime.now(timezone.utc).isoformat(),
        authorization='2026-12-04 user: 清理磁盘并，全部美术做完了达到上线完整度没，没做完帮我做完，做完提交并push',
        priorNoDeleteHoldSupersededByExplicitCurrentCleanupRequest=True,
        sourceAudit= str(AUDIT), sourceAuditSHA256=AUDIT_SHA,
        independentlyVerifiedProjectCommit=VERIFIED_PROJECT,
        independentRecoveryRun=proof['githubActionsRun'],
        cleanupRoot=str(C_ROOT), recursiveDeletion=False,
        sharedDirectoriesChatsCredentialsOrUniqueProjectFilesDeleted=False,
        freeCBytesBefore=shutil.disk_usage('C:/').free, files=records,
        executeRequested=a.execute)
    plan = folder / 'cleanup-plan.json'
    if plan.exists():
        raise SystemExit('Existing cleanup plan retained; do not overwrite audit history.')
    dump(plan, data)
    if a.execute:
        for row in records:
            if row['result'] != 'eligible_exact_duplicate':
                continue
            path = Path(row['cPath'])
            try:
                # Recheck the exact file immediately before a nonrecursive unlink.
                assert path.resolve().is_relative_to(C_ROOT) and not path.is_symlink()
                assert path.stat().st_size == row['expectedBytes'] and sha(path) == row['expectedSHA256']
                path.unlink()
                row['result'] = 'deleted_verified_duplicate'
            except Exception as ex:
                row['result'] = 'retained_delete_failed'
                row['errorType'] = type(ex).__name__
            dump(folder / 'cleanup-result.json', data)
    deleted = [r for r in records if r['result'] == 'deleted_verified_duplicate']
    data.update(completedAt=datetime.now(timezone.utc).isoformat(),
        deletedFiles=len(deleted), deletedBytes=sum(r['expectedBytes'] for r in deleted),
        alreadyAbsentFiles=sum(r['result'] == 'already_absent' for r in records),
        retainedFiles=sum(r['result'].startswith('retained_') for r in records),
        freeCBytesAfter=shutil.disk_usage('C:/').free)
    dump(folder / ('cleanup-result.json' if a.execute else 'cleanup-dry-run.json'), data)
    print(json.dumps({k: data[k] for k in ['deletedFiles','deletedBytes','alreadyAbsentFiles',
        'retainedFiles','freeCBytesBefore','freeCBytesAfter','executeRequested']}))


if __name__ == '__main__':
    main()
