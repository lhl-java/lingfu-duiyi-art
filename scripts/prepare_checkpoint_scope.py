"""Freeze exact current project files for a normal checkpoint; never stage or push."""
import argparse
import ast
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {'animations', 'art', 'branding', 'delivery', 'docs', 'logs', 'previews',
           'prompts', 'qa', 'records', 'scripts', 'classic-expansion-20261129',
           'migration-recovery-20261203'}
ENV = {**os.environ, 'GIT_OPTIONAL_LOCKS': '0'}


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, env=ENV, check=True,
                          capture_output=True).stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', required=True)
    parser.add_argument('--scope', required=True)
    parser.add_argument('--pathspec', required=True)
    parser.add_argument('--integrity-audit', default='qa/continuation-20261127/checkpoint-integrity-20261202.json')
    parser.add_argument('--scope-audit', default='qa/continuation-20261127/checkpoint-scope-audit-20261202.json')
    parser.add_argument('--batch-check', default='qa/continuation-20261127/batch-file-check-v27.json')
    parser.add_argument('--refresh-staged-scope', action='store_true',
                        help='Refresh this still-uncommitted scope after correcting a preflight failure.')
    args = parser.parse_args()
    assert git('rev-parse', 'HEAD').decode().strip() == args.base
    if not args.refresh_staged_scope:
        assert not git('diff', '--cached', '--name-only'), 'Reconcile an existing staged change first'
    scope = (ROOT / args.scope).resolve()
    pathspec = (ROOT / args.pathspec).resolve()
    assert scope.is_relative_to(ROOT / 'records')
    assert pathspec.is_relative_to(ROOT / '.work')
    if args.refresh_staged_scope:
        assert scope.is_file() and pathspec.is_file()
        assert json.loads(scope.read_text(encoding='utf-8-sig'))['baseCommit'] == args.base
        prior = subprocess.run(['git', 'cat-file', '-e', args.base + ':' + args.scope],
                               cwd=ROOT, env=ENV, capture_output=True)
        assert prior.returncode != 0, 'Never rewrite a committed historical scope'
    else:
        assert not scope.exists() and not pathspec.exists()
    records = git('status', '--porcelain=v1', '-z', '--untracked-files=all').split(b'\0')
    names = []
    for raw in records:
        if not raw:
            continue
        status, name = raw[:2].decode(), raw[3:].decode('utf-8')
        assert status in ({' M', '??', 'M ', 'A ', 'AM', 'MM'} if args.refresh_staged_scope else {' M', '??'}), (status, name)
        if name == args.scope or (args.refresh_staged_scope and name == 'PUBLICATION_MANIFEST.json'):
            continue
        assert name == 'README.md' or Path(name).parts[0] in ALLOWED, name
        assert name not in {'PUBLICATION_MANIFEST.json', args.scope}
        assert (ROOT / name).is_file() and not (ROOT / name).is_symlink(), name
        names.append(name)
    assert len(names) == len(set(names)) and names
    changed_media = [name for name in git('diff', '--name-only', '--diff-filter=MD', args.base).decode().splitlines()
                     if Path(name).suffix.lower() in {'.png', '.gif', '.jpg', '.jpeg', '.webp'}]
    assert not changed_media, 'Previously saved media bytes changed: ' + repr(changed_media)
    files = []
    for name in sorted(names):
        data = (ROOT / name).read_bytes()
        if name.endswith('.json'):
            json.loads(data.decode('utf-8-sig'))
        if name.endswith('.py'):
            ast.parse(data.decode('utf-8-sig'), filename=name)
        files.append(dict(path=name, sha256=hashlib.sha256(data).hexdigest(), bytes=len(data)))
    summary = json.loads((ROOT / 'qa/current-delivery-audit.json').read_text(encoding='utf-8-sig'))['summary']
    payload = dict(observedAtUTC=datetime.now(timezone.utc).isoformat(), baseCommit=args.base,
        scope='All saved nonignored changes in this artwork project, including real human reviews, '
              'new artwork, native sources, actual references, recoverable plans, metadata repair '
              'history and delivery checks. No other project, credential, cache or upstream clone.',
        completeActionPackages=summary['fullActionPackagesOnDisk'],
        humanAcceptedActions=summary['completeActionsAccepted'],
        pendingCompleteActions=summary['completeActionCandidatesProduced'],
        staticAcceptedVariants=summary['acceptedVariants'],
        staticRequiredVariants=summary['requiredVariantOutputs'],
        characterMastersAccepted=summary['characterMastersAccepted'],
        oldTrackedImagesUnchanged=True, allGenerationStoppedForSave=True,
        metadataRepairAudit='records/continuation-20261127/acceptance-metadata-alias-normalization-20261202-v1/report.json',
        acceptedMetadataMayChangeWithVerifiedHumanProof=True,
        priorAcceptedActionDictionariesClaimedUnchanged=False,
        technicalIntegrityAudit=args.integrity_audit,
        scopeAudit=args.scope_audit,
        latestTechnicalBatchCheck=args.batch_check,
        wholeGameArtComplete=False, unityValidation='not_started', files=files,
        listedFiles=len(files), listedBytes=sum(item['bytes'] for item in files),
        excludedFromRecursiveFileList=[args.scope, 'PUBLICATION_MANIFEST.json'])
    for key in ('technicalIntegrityAudit', 'scopeAudit', 'latestTechnicalBatchCheck', 'metadataRepairAudit'):
        assert (ROOT / payload[key]).is_file(), payload[key]
    scope.write_text(json.dumps(payload, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    pathspec.parent.mkdir(parents=True, exist_ok=True)
    pathspec.write_bytes(b'\0'.join(name.encode() for name in sorted(names + [args.scope])) + b'\0')
    print(json.dumps(dict(scope=args.scope, pathspec=args.pathspec, files=len(files),
        bytes=payload['listedBytes'], byDirectory=dict(Counter(Path(name).parts[0] for name in names)),
        newNativeImages=sum(name.startswith('animations/') and '/source/' in name and name.endswith('.png') for name in names)), ensure_ascii=False))


if __name__ == '__main__':
    main()
