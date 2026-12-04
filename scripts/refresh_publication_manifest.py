"""Write PUBLICATION_MANIFEST.json from one stable, conflict-free Git index.

No staging, commits, refs, remote operations, GUI, or worktree media reads.
Unchanged blob/mode metadata is reused from the indexed prior manifest; added
and changed bytes are read by object ID from Git. Run after staging the intended
project files, then inspect and stage the generated manifest separately.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "PUBLICATION_MANIFEST.json"
OBJECT_ID = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?\Z")
MASTER_IMAGE = re.compile(r"(?:art/characters/[^/]+-master-v\d+\.png|delivery/characters/[^/]+/master(?:-v\d+)?\.png)\Z")
PENDING_STATES = {"candidate_pending_user_review", "pending_user_static_UI_review", "pending_user_review", "in_review"}
GIT_ENV = {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_NO_LAZY_FETCH": "1"}


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, env=GIT_ENV, capture_output=True, check=True).stdout


def index_snapshot():
    raw = git("ls-files", "--stage", "-z")
    entries = {}
    canonical = []
    for record in raw.split(b"\0"):
        if not record:
            continue
        metadata, raw_path = record.split(b"\t", 1)
        mode, oid, stage = metadata.decode("ascii").split(" ")
        path = raw_path.decode("utf-8")
        parsed = PurePosixPath(path)
        if parsed.is_absolute() or ".." in parsed.parts or "\\" in path:
            raise ValueError(f"Non-project index path: {path!r}")
        if stage != "0":
            raise ValueError(f"Unmerged index stage {stage}: {path}")
        if mode not in {"100644", "100755", "120000"}:
            raise ValueError(f"Unsupported non-file index mode {mode}: {path}")
        if not OBJECT_ID.fullmatch(oid) or path in entries:
            raise ValueError(f"Invalid or duplicate index entry: {path}")
        entries[path] = {"gitBlob": oid, "mode": mode}
        if path != MANIFEST:
            canonical.append(record + b"\0")
    return raw, entries, hashlib.sha256(b"".join(canonical)).hexdigest()


class IndexBlobs:
    def __init__(self):
        self.process = subprocess.Popen(["git", "cat-file", "--batch"], cwd=ROOT,
            env=GIT_ENV,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.cache = {}

    def get(self, oid):
        if oid in self.cache:
            return self.cache[oid]
        self.process.stdin.write(oid.encode("ascii") + b"\n")
        self.process.stdin.flush()
        header = self.process.stdout.readline().rstrip(b"\n").split(b" ")
        if len(header) != 3 or header[0].decode("ascii") != oid or header[1] != b"blob":
            raise ValueError(f"Index object is missing or is not a blob: {oid}")
        size = int(header[2])
        content = self.process.stdout.read(size)
        if len(content) != size or self.process.stdout.read(1) != b"\n":
            raise ValueError(f"Truncated index blob: {oid}")
        self.cache[oid] = content
        return content

    def close(self):
        self.process.stdin.close()
        self.process.stdout.close()
        code = self.process.wait()
        error = self.process.stderr.read().decode("utf-8", errors="replace")
        self.process.stderr.close()
        if code:
            raise RuntimeError(f"git cat-file failed ({code}): {error}")


def linked_paths(value, indexed):
    """Find exact staged path strings, never filesystem-looking prose."""
    if isinstance(value, str):
        return {value} if value in indexed else set()
    if isinstance(value, list):
        return set().union(*(linked_paths(item, indexed) for item in value)) if value else set()
    if isinstance(value, dict):
        return set().union(*(linked_paths(item, indexed) for item in value.values())) if value else set()
    return set()


def pending_user_review(record):
    if not isinstance(record, dict):
        return False
    return (any(isinstance(record.get(key), str) and record[key] in PENDING_STATES for key in
            ("acceptance", "artAcceptance", "masterStatus", "status", "acceptanceStatus"))
        or record.get("acceptanceScope") == "candidate_only"
        or record.get("userVisualReviewPending") is True
        or record.get("userReviewConfirmed") is False
        or (isinstance(record.get("userVisualReview"), dict)
            and record["userVisualReview"].get("status") in {"pending", "not_confirmed"})
        or (isinstance(record.get("userReview"), dict)
            and record["userReview"].get("status") in {"pending", "not_confirmed"}))


def pending_nodes(value):
    """Find explicitly pending subrecords without treating every reference as art."""
    if isinstance(value, dict):
        if pending_user_review(value):
            yield value
        for key, child in value.items():
            if key not in {"references", "configSnapshot", "historicalEntries", "internalVisualReview"}:
                yield from pending_nodes(child)
    elif isinstance(value, list):
        for child in value:
            yield from pending_nodes(child)


def candidate_paths(record_name, node, indexed):
    """Resolve exact indexed candidate/package paths, including relative frames."""
    result = set()
    parent = PurePosixPath(record_name).parent

    def add(value):
        if isinstance(value, str):
            for option in (value, (parent / value).as_posix()):
                if option in indexed:
                    result.add(option)
        elif isinstance(value, list):
            for item in value:
                add(item)
        elif isinstance(value, dict):
            for key in ("file", "path", "source", "generationRecord", "processingRecord"):
                if key in value:
                    add(value[key])

    for key in ("file", "source", "generationRecord", "processingRecord", "qaRecord",
            "previews", "animation", "animationManifest", "manifest", "atlas", "sliceMap",
            "contactSheet", "playbackPreview", "frames"):
        if key in node:
            add(node[key])
    package_manifests = {path for path in result | {record_name}
        if path.endswith('/animation.json') and path.startswith(('delivery/animations/', 'delivery/fx/', 'delivery/boards/'))}
    for manifest in package_manifests:
        prefix = str(PurePosixPath(manifest).parent) + '/'
        result.update(path for path in indexed if path.startswith(prefix))
    return result


def main():
    initial_raw, indexed, snapshot_sha = index_snapshot()
    if MANIFEST not in indexed:
        raise ValueError("The prior publication manifest must already be present in the Git index")
    blobs = IndexBlobs()
    try:
        prior_bytes = blobs.get(indexed[MANIFEST]["gitBlob"])
        manifest = json.loads(prior_bytes.decode("utf-8-sig"))
        old_files = {entry["path"]: entry for entry in manifest["files"]}
        if len(old_files) != len(manifest["files"]):
            raise ValueError("Prior publication manifest has duplicate file paths")
        files = {name: entry for name, entry in indexed.items() if name != MANIFEST}
        historical_reference_docs = sorted(name for name in files
            if any(name.startswith(prefix) for prefix in manifest.get('excludedPrefixes', [])))
        manifest['historicallyTrackedReferenceDocuments'] = historical_reference_docs
        manifest['historicalReferenceDocumentPolicy'] = (
            'Listed pre-existing text/metadata/license mirrors are retained with original history. '
            'Excluded prefixes prevent importing upstream clones; no upstream .git directory or new clone is included. '
            'The explicit files array remains the authoritative exact snapshot.')
        added = sorted(set(files) - set(old_files))
        removed = sorted(set(old_files) - set(files))
        modified = sorted(name for name in set(files) & set(old_files)
            if any(files[name][key] != old_files[name].get(key) for key in ("gitBlob", "mode")))
        changed = set(added + modified)
        json_records = {}
        reverse_evidence = {}
        candidates = set()
        accepted_outputs = set()
        accepted_support = set()

        def read_json(name):
            if name not in json_records:
                json_records[name] = json.loads(blobs.get(indexed[name]["gitBlob"]).decode("utf-8-sig"))
            return json_records[name]

        visibility_name = 'records/repository-visibility-20261130.json'
        if visibility_name in indexed:
            visibility = read_json(visibility_name)
            repository = visibility['repository']
            if (repository['id'] != 1448143844
                or repository['fullName'] != 'lhl-java/lingfu-duiyi-art'
                or repository['url'] != 'https://github.com/lhl-java/lingfu-duiyi-art'
                or repository['visibility'] != 'public'
                or repository['private'] is not False
                or visibility['source']['url'] != 'https://api.github.com/repos/lhl-java/lingfu-duiyi-art'
                or visibility['userInstruction']['reply'] != '改为公开仓库，所有人可查看'):
                raise ValueError('Staged repository visibility evidence does not match this project')
            manifest.update(historicalPublicVisibilityEvidence=visibility_name)
        publication_name = 'docs/PUBLICATION_STATUS.json'
        if publication_name in indexed:
            publication = read_json(publication_name)
            if publication.get('migrationBackup'):
                if (publication['repository'] != 'https://github.com/luyuan-cpp/lingfu-duiyi-art-backup'
                    or publication['visibility'] != 'private'
                    or not re.fullmatch(r'migration/lingfu-art-\d{8}', publication['branch'])):
                    raise ValueError('Migration publication target differs from explicit authorization')
                authorization = read_json(publication['visibilityEvidence'])
                if (authorization['target'] != publication['repository']
                    or authorization['visibility'] != 'private'
                    or authorization.get('subsequentPublicPushAttempted') is not False):
                    raise ValueError('Migration authorization does not match the indexed private target')
                manifest.update(repository=publication['repository'], visibility='private',
                    branch=publication['branch'], visibilityEvidence=publication['visibilityEvidence'],
                    historicalPublicRepository='https://github.com/lhl-java/lingfu-duiyi-art')
            else:
                manifest.update(visibility='public', visibilityEvidence=visibility_name)

        inventory_name = "records/art-inventory.json"
        if inventory_name in indexed:
            inventory = read_json(inventory_name)
            for row in inventory["items"]:
                row_pending = pending_user_review(row)
                if row.get('artAcceptance') == 'accepted':
                    support = [row.get('sourceDesignPath'),row.get('generationRecord'),row.get('processingRecord'),
                        row.get('previewPath'),*row.get('qaEvidence',[])]
                    accepted_support.update(path for path in support if isinstance(path,str) and path in files)
                for variant in row.get("variants", []):
                    if variant.get('artAcceptance') == 'accepted':
                        accepted_outputs.update(path for path in (variant.get('actualOutputPath') or variant.get('outputPath'),) if path in files)
                    if row_pending or pending_user_review(variant):
                        relevant = [row.get("sourceDesignPath"), row.get("formalOutputPath"),
                            row.get("previewPath"), row.get("generationRecord"), row.get("processingRecord"),
                            variant.get("actualOutputPath"), variant.get("outputPath"),
                            variant.get("generationRecord"), variant.get("processingRecord")]
                        candidates.update(value for value in relevant if value in files)
        theme_name='records/ui-spring-theme-acceptance.json'
        if theme_name in indexed:
            theme=read_json(theme_name)
            for state_id,state in theme.get('states',{}).items():
                path,evidence=state['file'],state['evidence']
                if path not in files or evidence not in files:
                    raise ValueError('Accepted festive UI output/evidence is not staged')
                if hashlib.sha256(blobs.get(indexed[path]['gitBlob'])).hexdigest()!=state['sha256']:
                    raise ValueError('Accepted festive UI output changed')
                if hashlib.sha256(blobs.get(indexed[evidence]['gitBlob'])).hexdigest()!=state['evidenceSha256']:
                    raise ValueError('Accepted festive UI evidence changed')
                proof=read_json(evidence)
                if proof.get('source')!='user_message_in_current_chat' or proof.get('explicitUserConfirmation') is not True:
                    raise ValueError('Festive UI requires exact human evidence')
                if not any(s['id']==state_id and s['file']==path and s['sha256']==state['sha256'] for s in proof['screens']):
                    raise ValueError('Festive UI state is outside the human-approved snapshot')
                accepted_outputs.add(path)
                accepted_support.update(n for n in (evidence,state.get('reviewedRecord'),path+'.processing.json') if n in files)
        contract_name='animations/action-contract.json'
        if contract_name in indexed:
            contract=read_json(contract_name)
            for action in contract['actions']:
                if not str(action.get('acceptanceStatus','')).startswith('passed_'):
                    continue
                package=action.get('acceptedPackage',{})
                outputs=[*action.get('rgbaSequence',[]),action.get('atlas'),action.get('sliceMap'),action.get('playbackPreview'),
                    package.get('animation'),*package.get('previews',[])]
                accepted_outputs.update(path for path in outputs if isinstance(path,str) and path in files)
                records=action.get('generationRecord',[])
                records=[records] if isinstance(records,str) else records
                for source_record in records:
                    if source_record in files:
                        accepted_support.add(source_record)
                        source=read_json(source_record)
                        if source.get('file') in files: accepted_support.add(source['file'])
                accepted_support.update(path+'.processing.json' for path in outputs if isinstance(path,str) and path+'.processing.json' in files)

        # Read only changed JSON records plus their staged sidecars. Existing
        # unchanged media and evidence records need no blob-byte reinspection.
        record_names = {name for name in changed if name.endswith(".json")}
        for name in changed:
            for suffix in (".generation.json", ".processing.json"):
                if name + suffix in files:
                    record_names.add(name + suffix)
        for name in sorted(record_names):
            data = read_json(name)
            for target in linked_paths(data, indexed):
                if target != name:
                    reverse_evidence.setdefault(target, set()).add(name)
            nodes = list(pending_nodes(data))
            if pending_user_review(data):
                candidates.add(name)
            for node in nodes:
                paths = candidate_paths(name, node, files)
                candidates.update(paths)
                for path in paths:
                    if path != name:
                        reverse_evidence.setdefault(path, set()).add(name)

        # An image arriving from a concurrent render must be saved with its
        # complete matching sidecar before it can enter this checkpoint.
        source_bindings_checked = 0
        def check_binding(path, digest, context):
            nonlocal source_bindings_checked
            if isinstance(path, str):
                # Some inspection sidecars retain an absolute project path.
                # Canonicalize only inside this repository and still require
                # the exact same staged blob; external paths remain forbidden.
                local_path = Path(path)
                if local_path.is_absolute():
                    resolved = local_path.resolve()
                    if not resolved.is_relative_to(ROOT):
                        raise ValueError(f'External staged binding in {context}: {path}')
                    path = resolved.relative_to(ROOT).as_posix()
                elif context.startswith('classic-expansion-20261129/') and path not in files:
                    # Only independent classic packages may use package-local
                    # relative paths. Ordinary records remain root-relative.
                    parsed = PurePosixPath(path)
                    if '..' in parsed.parts or '\\' in path:
                        raise ValueError(f'Unsafe package-relative binding in {context}: {path}')
                    path = (PurePosixPath(context).parent / parsed).as_posix()
            if not isinstance(path,str) or path not in files:
                raise ValueError(f'Missing staged source binding in {context}: {path}')
            if hashlib.sha256(blobs.get(indexed[path]['gitBlob'])).hexdigest() != digest:
                raise ValueError(f'Staged source binding mismatch in {context}: {path}')
            source_bindings_checked += 1
        for name in added:
            raw_source = name.startswith(('art/characters/','art/fx/','art/props/','art/scenes/')) or (name.startswith('animations/') and '/source/' in name)
            raw_source = raw_source or (name.startswith('classic-expansion-20261129/')
                and re.fullmatch(r'source(?:-v\d+)?\.png', PurePosixPath(name).name))
            if raw_source and name.endswith('.png') and name+'.generation.json' not in files:
                processing_name = name + '.processing.json'
                if processing_name not in files:
                    raise ValueError(f'Raw image is still being saved; stage again after its sidecar exists: {name}')
                # A padded board-layer export may live beside original scene
                # art. It is a derivative, and must identify its real native input.
                processing = read_json(processing_name)
                if not all(processing.get(key) for key in ('source', 'sourceSha256', 'generationRecord')):
                    raise ValueError(f'Art derivative has no complete native source chain: {name}')
        for name in sorted(changed):
            if not name.endswith(('.generation.json','.processing.json')) or '/rejected/' in name:
                continue
            data = read_json(name)
            if isinstance(data.get('file'),str) and isinstance(data.get('sha256'),str):
                check_binding(data['file'],data['sha256'],name)
            if isinstance(data.get('source'), str) and isinstance(data.get('sourceSha256'), str):
                check_binding(data['source'], data['sourceSha256'], name)
                if data.get('generationRecord'):
                    source_record = read_json(data['generationRecord'])
                    if source_record.get('sha256') != data['sourceSha256']:
                        raise ValueError(f'Native source generation chain differs in {name}')
            if name.endswith('.generation.json'):
                if data.get('promptSha256'):
                    check_binding(data['prompt'],data['promptSha256'],name)
                for reference in data.get('references',[]):
                    if reference.get('path') and reference.get('sha256'):
                        check_binding(reference['path'],reference['sha256'],name)
                if name.startswith('classic-expansion-20261129/'):
                    for dependency, digest in data.get('inputRecordHashes', {}).items():
                        check_binding(dependency, digest, name)
            for dependency in data.get('derivedFrom',[]):
                if dependency.get('path') and dependency.get('sha256'):
                    check_binding(dependency['path'],dependency['sha256'],name)
                if dependency.get('generationRecordSha256'):
                    check_binding(dependency['generationRecord'],dependency['generationRecordSha256'],name)

        # Newly introduced master pixels are pending by default. A directory
        # named delivery or a file's existence never supplies user approval.
        candidates.update(name for name in added if MASTER_IMAGE.fullmatch(name))
        candidates.update(name for name in added if name.startswith('classic-expansion-20261129/'))
        # A newly added action/FX/board package is pending until explicit user
        # acceptance is recorded. This covers PNG frames, atlases and previews,
        # rather than classifying them as accepted because they are in delivery.
        candidates.update(name for name in added if name.startswith(('delivery/animations/', 'delivery/fx/', 'delivery/boards/')))
        entries, metadata_only, reused = [], [], 0
        for name in sorted(files):
            info = files[name]
            old = old_files.get(name)
            same_blob = old and all(old.get(key) == info[key] for key in ("gitBlob", "mode"))
            if same_blob:
                if not isinstance(old.get("bytes"), int) or not re.fullmatch(r"[0-9a-f]{64}", old.get("sha256", "")):
                    raise ValueError(f"Cannot reuse malformed prior blob metadata: {name}")
                entry = dict(old)
                reused += 1
            else:
                content = blobs.get(info["gitBlob"])
                entry = dict(path=name, bytes=len(content), sha256=hashlib.sha256(content).hexdigest(),
                    gitBlob=info["gitBlob"], mode=info["mode"])
            evidence = {path for path in (old or {}).get("sourceEvidence", [])
                if path in files and path.endswith(".json") and path != name}
            evidence.update(name + suffix for suffix in (".generation.json", ".processing.json")
                if name + suffix in files)
            if name in changed or name in candidates:
                evidence.update(reverse_evidence.get(name, set()))
            entry["sourceEvidence"] = sorted(evidence)
            if name in accepted_outputs:
                entry['role'] = 'accepted_delivery_within_recorded_scope'
            elif name in accepted_support:
                entry['role'] = 'source_or_review_support_for_accepted_asset'
            elif name in candidates:
                entry["role"] = "candidate_pending_user_review"
            elif not same_blob:
                entry["role"] = ("accepted_or_candidate_delivery" if name.startswith("delivery/")
                    else "current_production_or_design" if name.startswith(("art/", "animations/", "branding/"))
                    else "support_source_or_review")
            if same_blob and entry != old:
                metadata_only.append(name)
            entries.append(entry)
        if index_snapshot()[0] != initial_raw:
            raise ValueError("Git index changed during manifest calculation; no manifest was written")
        prior_cutoff = manifest.get("currentSaveAt", manifest.get("frozenAt"))
        manifest.update(fileCountExcludingManifest=len(entries), bytesExcludingManifest=sum(entry["bytes"] for entry in entries),
            files=entries, manifestSelfExcluded=True, currentSaveAt=datetime.now(timezone.utc).isoformat(),
            changedPaths=dict(comparedWithPriorManifestAt=prior_cutoff, added=added, modified=modified,
                removed=removed, metadataOnlyUpdated=metadata_only,
                explanation="Blob/mode comparisons use the prior indexed manifest; metadata-only changes update staged evidence links or review roles."),
            currentSaveEvidence=dict(contentBasis="git_index_stage_0_blobs", indexSnapshotSha256ExcludingManifest=snapshot_sha,
                stagedSourceBindingsChecked=source_bindings_checked,
                reusedUnchangedBlobMetadata=reused, recomputedBlobMetadata=len(entries) - reused,
                candidateRoleFiles=sum(entry["role"] == "candidate_pending_user_review" for entry in entries),
                manifestSelfHashExcluded=True, worktreeMediaRead=False,
                sourceEvidencePolicy="Only JSON record paths present in the same index snapshot are referenced; unstaged-only files are not evidence.",
                saveIsWholeGameAcceptance=False, gitWritesPerformed=False, networkUsed=False))
        crlf = prior_bytes.count(b"\r\n")
        ending = "\r\n" if crlf > prior_bytes.count(b"\n") - crlf else "\n"
        text = json.dumps(manifest, ensure_ascii=False, indent=2)
        if prior_bytes.endswith(b"\n"):
            text += "\n"
        content = text.replace("\n", ending).encode("utf-8")
        if len(content) > 16 * 1024 * 1024:
            # Preserve every entry and evidence link while keeping the metadata
            # file within the existing single-blob transport ceiling.
            text = json.dumps(manifest, ensure_ascii=False, separators=(',', ':')) + '\n'
            assert json.loads(text) == manifest
            content = text.replace('\n', ending).encode('utf-8')
    finally:
        blobs.close()
    destination = ROOT / MANIFEST
    if not destination.resolve().is_relative_to(ROOT):
        raise ValueError("Manifest destination escapes this repository")
    destination.write_bytes(content)
    print(json.dumps(dict(file=MANIFEST, indexedFilesExcludingManifest=len(entries),
        indexedBytesExcludingManifest=manifest["bytesExcludingManifest"], reusedBlobMetadata=reused,
        recomputedBlobMetadata=len(entries) - reused, added=len(added), modified=len(modified),
        removed=len(removed), metadataOnlyUpdated=len(metadata_only),
        candidateRoleFiles=manifest["currentSaveEvidence"]["candidateRoleFiles"],
        manifestStaged=False, noGitWrites=True), ensure_ascii=False))


if __name__ == "__main__":
    main()
