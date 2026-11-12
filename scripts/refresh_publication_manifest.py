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
MASTER_IMAGE = re.compile(r"(?:art/characters/[^/]+-master-v\d+\.png|delivery/characters/[^/]+/master\.png)\Z")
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
    return (record.get("acceptance") == "candidate_pending_user_review"
        or record.get("masterStatus") == "candidate_pending_user_review"
        or record.get("userVisualReviewPending") is True
        or (isinstance(record.get("userVisualReview"), dict)
            and record["userVisualReview"].get("status") == "pending"))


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
        added = sorted(set(files) - set(old_files))
        removed = sorted(set(old_files) - set(files))
        modified = sorted(name for name in set(files) & set(old_files)
            if any(files[name][key] != old_files[name].get(key) for key in ("gitBlob", "mode")))
        changed = set(added + modified)
        json_records = {}
        reverse_evidence = {}
        candidates = set()

        def read_json(name):
            if name not in json_records:
                json_records[name] = json.loads(blobs.get(indexed[name]["gitBlob"]).decode("utf-8-sig"))
            return json_records[name]

        inventory_name = "records/art-inventory.json"
        if inventory_name in indexed:
            inventory = read_json(inventory_name)
            for row in inventory["items"]:
                row_pending = pending_user_review(row)
                for variant in row.get("variants", []):
                    if row_pending or pending_user_review(variant):
                        relevant = [row.get("sourceDesignPath"), row.get("formalOutputPath"),
                            row.get("previewPath"), row.get("generationRecord"), row.get("processingRecord"),
                            variant.get("actualOutputPath"), variant.get("outputPath"),
                            variant.get("generationRecord"), variant.get("processingRecord")]
                        candidates.update(value for value in relevant if value in files)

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
            if pending_user_review(data):
                candidates.add(name)
                specific = data.get("candidate") if isinstance(data.get("candidate"), dict) else data
                for key in ("file", "source", "generationRecord", "processingRecord", "qaRecord"):
                    value = specific.get(key)
                    if value in files:
                        candidates.add(value)
                candidates.update(value for value in specific.get("previews", []) if value in files)

        # Newly introduced master pixels are pending by default. A directory
        # named delivery or a file's existence never supplies user approval.
        candidates.update(name for name in added if MASTER_IMAGE.fullmatch(name))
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
            if name in candidates:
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
