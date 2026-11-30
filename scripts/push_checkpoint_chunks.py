#!/usr/bin/env python3
"""Back up an existing checkpoint through bounded ordinary Git transport chunks.

Read-only local plan (default; no credentials, network, Git writes, or state writes):
  python scripts/push_checkpoint_chunks.py --base FULL_SHA --target FULL_SHA \
    --backup-branch backup/continuation-TARGET --resolve-ip 20.26.156.215

The project owner may run the same command with --execute after the earlier phase
has put --base on remote main. Keep HEAD and the main index unchanged throughout.
Use only a GitHub IP independently verified by the owner; TLS verification remains
enabled. --resolve-ip is optional and affects only per-command Git configuration.

Execution creates deterministic transport commits on the dedicated backup branch
using a separate index. Each successful chunk is reconciled with ls-remote before
resuming. Finally it normally pushes the ORIGINAL target SHA to main, without a
force update or history replacement. An unknown tip, changed main, or modified
HEAD/index stops the run. Rerun identical arguments after a recoverable failure.

Only .work/checkpoint-chunks/<target>/ contains state, a lock, and the transport
index. Logs contain safe counts/SHAs/statuses, never raw Git/credential output.
Normal Git hooks (including Git LFS) remain enabled. No global config is changed.
Default limit: 8 MiB. --allow-single-oversize-blob explicitly permits a new blob
larger than the chunk limit in its own single-file chunk, never above 16 MiB.
The plan lists each such file/SHA/size. Every multi-file chunk stays <=8 MiB.

Contracts: https://git-scm.com/docs/git-commit-tree
https://git-scm.com/docs/git-update-index https://git-scm.com/docs/git-ls-remote
https://git-scm.com/docs/git-push https://git-scm.com/docs/git-config
"""

from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Any, Iterator
import urllib.parse


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_ROOT = Path("E:/work/lingfu-duiyi-art")
REPOSITORY = "lhl-java/lingfu-duiyi-art"
MAX_CHUNK_BYTES = 8 * 1024 * 1024
MAX_SINGLE_BLOB_BYTES = 16 * 1024 * 1024
MAIN_REF = "refs/heads/main"
SHA_PATTERN = re.compile(r"[0-9a-f]{40}\Z")
ZERO = "0" * 40


class Blocked(Exception):
    pass


def require(value: Any, reason: str) -> None:
    if not value:
        raise Blocked(reason)


def emit(**data: Any) -> None:
    print(json.dumps(data, sort_keys=True, ensure_ascii=True), flush=True)


def sha(value: Any) -> str:
    require(isinstance(value, str) and SHA_PATTERN.fullmatch(value), "invalid full SHA-1")
    return value


def stamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def git_hash(kind: str, raw: bytes) -> str:
    return hashlib.sha1(f"{kind} {len(raw)}\0".encode("ascii") + raw).hexdigest()


def clean_environment(source: dict[str, str] | None = None) -> dict[str, str]:
    # Ignore inherited alternate repositories/indices and trace settings; every
    # operation belongs to this fixed project, and trace output may expose auth.
    removed = {"GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE",
               "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES",
               "GIT_CURL_VERBOSE", "GCM_TRACE", "GIT_SSL_NO_VERIFY"}
    inherited = dict(os.environ if source is None else source)
    result = {key: value for key, value in inherited.items()
              if key.upper() not in removed and not key.upper().startswith("GIT_TRACE")}
    # Keep the host's credential helper/header injection in memory. Inherited
    # transport, URL-rewrite and push settings must not override this uploader.
    require(not inherited.get('GIT_CONFIG_PARAMETERS'),
            'legacy inherited Git config parameters require explicit reconciliation')
    try:
        count = int(inherited.get('GIT_CONFIG_COUNT', '0'))
    except ValueError:
        raise Blocked('invalid inherited Git config count') from None
    require(0 <= count <= 256, 'invalid inherited Git config count')
    retained = []
    for number in range(count):
        key = inherited.get(f'GIT_CONFIG_KEY_{number}')
        value = inherited.get(f'GIT_CONFIG_VALUE_{number}')
        require(isinstance(key, str) and isinstance(value, str), 'incomplete inherited Git config entry')
        lower = key.casefold()
        authentication = (lower.startswith('credential.') or lower == 'core.askpass'
            or lower == 'http.extraheader' or (lower.startswith('http.') and lower.endswith('.extraheader')))
        dangerous = (lower.startswith(('http.', 'https.', 'url.', 'remote.', 'push.', 'protocol.'))
            or lower in {'core.worktree', 'core.bare', 'core.hookspath', 'core.repositoryformatversion',
                         'extensions.objectformat', 'extensions.worktreeconfig'})
        if authentication or not dangerous:
            retained.append((key, value))
    result = {key: value for key, value in result.items()
        if key.upper() not in {'GIT_CONFIG_COUNT', 'GIT_CONFIG_PARAMETERS'}
        and not key.upper().startswith(('GIT_CONFIG_KEY_', 'GIT_CONFIG_VALUE_'))}
    result['GIT_CONFIG_COUNT'] = str(len(retained))
    for number, (key, value) in enumerate(retained):
        result[f'GIT_CONFIG_KEY_{number}'] = key
        result[f'GIT_CONFIG_VALUE_{number}'] = value
    result.update(GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never",
                  GIT_OPTIONAL_LOCKS="0", GIT_NO_REPLACE_OBJECTS="1")
    return result


class Git:
    def __init__(self, execute: bool, resolve_ip: str | None = None) -> None:
        self.execute = execute
        self.env = clean_environment()
        self.network_config = [
            "-c", "http.sslBackend=schannel", "-c", "http.sslVerify=true",
            "-c", "http.proxy=", "-c", "http.https://github.com.proxy=",
            "-c", "remote.origin.proxy=", "-c", "remote.origin.mirror=false",
            "-c", "push.followTags=false", "-c", "push.recurseSubmodules=no",
            "-c", "http.version=HTTP/1.1", "-c", "http.followRedirects=false",
            "-c", "http.postBuffer=16777216", "-c", "http.lowSpeedLimit=1024",
            "-c", "http.lowSpeedTime=60",
        ]
        if resolve_ip is not None:
            try:
                address = ipaddress.IPv4Address(resolve_ip)
            except ipaddress.AddressValueError:
                raise Blocked("--resolve-ip must be a literal verified IPv4 address") from None
            require(address.is_global, "--resolve-ip must be a public IPv4 address")
            self.network_config += ["-c", f"http.curloptResolve=github.com:443:{address}"]
        self.transport_urls: list[str] = []

    def verify_transport(self) -> None:
        require(self.transport_urls, 'origin identity must be checked before network access')
        for url in self.transport_urls:
            for key, expected in (('http.sslVerify', b'true'), ('http.sslBackend', b'schannel'),
                                  ('http.proxy', b''), ('http.version', b'HTTP/1.1'),
                                  ('http.followRedirects', b'false')):
                result = subprocess.run(['git', '--no-replace-objects', *self.network_config,
                    'config', '--get-urlmatch', key, url], cwd=ROOT, env=self.env,
                    capture_output=True, shell=False)
                require(result.returncode == 0 and result.stdout.strip() == expected,
                        'effective HTTPS transport differs from the pinned verified configuration')

    def call(self, args: list[str], *, mutation: bool = False, network: bool = False,
             input_data: bytes | None = None, index: Path | None = None,
             extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess[bytes]:
        require(not mutation or self.execute, "dry-run attempted a Git mutation")
        require(not network or self.execute, "dry-run attempted network/credential access")
        if network:
            self.verify_transport()
        if index is not None:
            require(self.execute and index.resolve().is_relative_to(ROOT / ".work"),
                    "alternate index escaped the ignored project area")
        env = dict(self.env)
        if index is not None:
            env["GIT_INDEX_FILE"] = str(index)
        if extra_env:
            env.update(extra_env)
        command = ["git", "--no-replace-objects"]
        command += self.network_config if network else []
        command += ["-c", "commit.gpgSign=false", "-c", "i18n.commitEncoding=UTF-8"]
        command += ["-c", "core.splitIndex=false"]
        command += args
        return subprocess.run(command, cwd=ROOT, env=env, input=input_data,
                              capture_output=True, shell=False)

    def read(self, *args: str, allow_missing: bool = False) -> bytes:
        result = self.call(list(args))
        if result.returncode == 1 and allow_missing:
            return b""
        require(result.returncode == 0, f"read-only Git {args[0]} failed (exit {result.returncode})")
        return result.stdout

    def write(self, *args: str, index: Path | None = None,
              input_data: bytes | None = None, extra_env: dict[str, str] | None = None) -> bytes:
        result = self.call(list(args), mutation=True, index=index,
                           input_data=input_data, extra_env=extra_env)
        require(result.returncode == 0, f"local transport Git {args[0]} failed (exit {result.returncode})")
        return result.stdout

    def remote(self, backup_ref: str) -> dict[str, str | None]:
        result = self.call(["ls-remote", "--refs", "origin", MAIN_REF, backup_ref], network=True)
        require(result.returncode == 0,
                f"Git ls-remote failed (exit {result.returncode}); remote response not logged")
        refs: dict[str, str | None] = {MAIN_REF: None, backup_ref: None}
        for line in result.stdout.decode("utf-8").splitlines():
            object_id, name = line.split()
            require(name in refs and refs[name] is None, "unexpected or duplicate remote reference")
            refs[name] = sha(object_id)
        require(refs[MAIN_REF] is not None, "remote main is missing; no branch will be overwritten")
        return refs

    def push(self, object_id: str, ref: str) -> int:
        # No '+' refspec, --force, --mirror, or implicit configured refspecs.
        emit(pushStarting=sha(object_id), remoteRef=ref)
        result = self.call(["push", "--porcelain", "--progress", "origin",
                            sha(object_id) + ":" + ref], mutation=True, network=True)
        diagnostics = {}
        if result.returncode:
            # Report only numeric protocol errors; remote URLs, auth headers
            # and arbitrary credential-helper messages never enter the log.
            errors = result.stderr.decode('utf-8', errors='replace')
            diagnostics = dict(
                httpStatusCodes=sorted(set(re.findall(r'returned error:\s*(\d{3})\b', errors))),
                curlErrorCodes=sorted(set(re.findall(r'\bcurl\s+(\d+)\b', errors))),
                authenticationFailed='authentication failed' in errors.casefold())
        emit(pushReturned=result.returncode, intendedSha=object_id, remoteRef=ref, **diagnostics)
        return result.returncode


def verify_project(git: Git) -> None:
    require(ROOT.resolve() == EXPECTED_ROOT.resolve(), "script is outside its fixed project")
    require(Path(git.read("rev-parse", "--show-toplevel").decode().strip()).resolve() == ROOT.resolve(),
            "Git root is not the expected project")
    require(git.read("rev-parse", "--show-object-format").strip() == b"sha1", "only SHA-1 Git is supported")
    require(git.read("check-ignore", "--no-index", ".work/checkpoint-chunks/check").strip(),
            "transport area is not gitignored")
    for flags in (("--all",), ("--push", "--all")):
        urls = git.read("remote", "get-url", *flags, "origin").decode("utf-8").splitlines()
        require(len(urls) == 1, "origin must have exactly one fetch and one push URL")
        parsed = urllib.parse.urlsplit(urls[0])
        require(parsed.scheme == "https" and parsed.hostname == "github.com"
                and parsed.password is None and parsed.port is None
                and not parsed.query and not parsed.fragment
                and parsed.path.rstrip("/").casefold() in
                (f"/{REPOSITORY}".casefold(), f"/{REPOSITORY}.git".casefold()),
                "origin fetch/push identity is not the expected HTTPS project")
        if urls[0] not in git.transport_urls:
            git.transport_urls.append(urls[0])
            for key, value in (('sslVerify', 'true'), ('sslBackend', 'schannel'),
                               ('proxy', ''), ('version', 'HTTP/1.1'), ('followRedirects', 'false')):
                git.network_config += ['-c', f'http.{urls[0]}.{key}={value}']


def snapshot(git: Git) -> dict[str, Any]:
    index_path = Path(os.fsdecode(git.read("rev-parse", "--git-path", "index").strip()))
    if not index_path.is_absolute():
        index_path = ROOT / index_path
    return {
        "head": sha(git.read("rev-parse", "HEAD").decode().strip()),
        "main": sha(git.read("rev-parse", MAIN_REF).decode().strip()),
        "headSymbolicRef": git.read("symbolic-ref", "-q", "HEAD", allow_missing=True).decode().strip(),
        "indexSha256": hashlib.sha256(index_path.read_bytes()).hexdigest() if index_path.exists() else None,
        "indexEntriesSha256": hashlib.sha256(git.read("ls-files", "--stage", "-z")).hexdigest(),
    }


def check_snapshot(git: Git, expected: dict[str, Any]) -> None:
    require(snapshot(git) == expected, "HEAD/main/index changed during transport; stop staging and rerun")


def check_backup_ref(git: Git, plan: dict[str, Any]) -> None:
    current = git.read("rev-parse", "--verify", "--quiet", plan["backupRef"], allow_missing=True).strip()
    require(current.decode("ascii") == plan["finalBackupCommit"],
            "local backup ref changed after preparation; no remote write attempted")


def read_leaves(git: Git, commit: str) -> dict[str, dict[str, Any]]:
    leaves = {}
    for row in git.read("ls-tree", "-r", "-l", "-z", sha(commit)).split(b"\0"):
        if not row:
            continue
        metadata, path_raw = row.split(b"\t", 1)
        mode, kind, object_id, size = metadata.decode("ascii").split()
        require(kind == "blob" and mode in ("100644", "100755", "120000"),
                "submodule or unsupported tree entry; no upstream clone will be included")
        path = path_raw.decode("utf-8")
        require(path and not path.startswith("/")
                and all(piece not in ("", ".", "..") for piece in path.split("/")),
                "unsafe Git tree path")
        leaves[path] = {"mode": mode, "oid": sha(object_id), "blobBytes": int(size)}
    return leaves


def hash_tree(leaves: dict[str, dict[str, Any]]) -> str:
    """Compute a Git root tree in memory; never write to the object database."""
    root: dict[str, Any] = {}
    for path, entry in leaves.items():
        pieces = path.split("/")
        node = root
        for piece in pieces[:-1]:
            require(piece not in node or isinstance(node[piece], dict), "file/directory collision")
            node = node.setdefault(piece, {})
        require(pieces[-1] not in node, "duplicate or colliding tree path")
        node[pieces[-1]] = (entry["mode"], sha(entry["oid"]))

    def digest(node: dict[str, Any]) -> str:
        rows = []
        for name, value in node.items():
            directory = isinstance(value, dict)
            mode, object_id = ("40000", digest(value)) if directory else value
            encoded_name = name.encode("utf-8")
            rows.append((encoded_name + (b"/" if directory else b""),
                         mode.lstrip("0").encode("ascii") + b" " + encoded_name
                         + b"\0" + bytes.fromhex(object_id)))
        return git_hash("tree", b"".join(raw for _, raw in sorted(rows)))

    return digest(root)


def identity_environment(git: Git, target: str) -> tuple[dict[str, str], bytes, bytes]:
    raw = git.read("cat-file", "commit", sha(target))
    require(git_hash("commit", raw) == target, "target commit bytes/hash mismatch")
    header = raw.partition(b"\n\n")[0].split(b"\n")
    env = {}
    values = []
    for role in ("author", "committer"):
        entries = [row[len(role) + 1:] for row in header if row.startswith(role.encode() + b" ")]
        require(len(entries) == 1, "target has ambiguous author/committer headers")
        value = entries[0]
        match = re.fullmatch(rb"([^\n<>]+) <([^\n<>]+)> ([0-9]+ [+-][0-9]{4})", value)
        require(match is not None, "target identity cannot make reproducible transport commits")
        assert match is not None
        name, email, date = (piece.decode("utf-8") for piece in match.groups())
        env.update({f"GIT_{role.upper()}_NAME": name, f"GIT_{role.upper()}_EMAIL": email,
                    f"GIT_{role.upper()}_DATE": date})
        values.append(value)
    return env, values[0], values[1]


def group_changes(changes: list[dict[str, Any]], limit: int,
                  allow_single_oversize: bool = False) -> list[list[dict[str, Any]]]:
    require(0 < limit <= MAX_CHUNK_BYTES, "chunk byte limit must be between 1 and 8 MiB")
    groups = []
    current = []
    total = 0
    for entry in changes:
        weight = entry["bytes"]
        require(weight >= 0, "negative chunk weight")
        if weight > limit:
            require(allow_single_oversize,
                    "a new single blob exceeds the chunk limit; explicit --allow-single-oversize-blob is required")
            require(weight <= MAX_SINGLE_BLOB_BYTES,
                    "new single blob exceeds the absolute 16 MiB exception limit")
            if current:
                groups.append(current)
                current, total = [], 0
            groups.append([entry])
            continue
        if current and total + weight > limit:
            groups.append(current)
            current, total = [], 0
        current.append(entry)
        total += weight
    if current:
        groups.append(current)
    return groups


def make_plan(git: Git, base: str, target: str, backup_ref: str,
              limit: int, allow_single_oversize: bool = False
              ) -> tuple[dict[str, Any], list[list[dict[str, Any]]], dict[str, str]]:
    for value in (base, target):
        require(git.read("cat-file", "-t", sha(value)).strip() == b"commit", "base/target must be local commits")
    ancestor = git.call(["merge-base", "--is-ancestor", base, target])
    require(ancestor.returncode == 0, "base is not an ancestor of the original target")
    before, after = read_leaves(git, base), read_leaves(git, target)
    base_tree = sha(git.read("rev-parse", base + "^{tree}").decode().strip())
    target_tree = sha(git.read("rev-parse", target + "^{tree}").decode().strip())
    require(hash_tree(before) == base_tree and hash_tree(after) == target_tree,
            "tree cannot be reproduced from leaf entries (empty subtrees are unsupported)")
    # Walk every original checkpoint tree, not only the final diff. Otherwise an
    # image added and then replaced/deleted in an intermediate commit would be
    # absent from the backup and could make the final original-history push huge.
    seen = set(git.read("rev-list", "--objects", "--no-object-names", base).decode().splitlines())
    original_commits = git.read("rev-list", "--reverse", "--topo-order", target, "^" + base).decode().splitlines()
    groups = []
    group_sources = []
    changes = []
    current_tree = before
    for source_commit in original_commits:
        destination = after if source_commit == target else read_leaves(git, sha(source_commit))
        expected_tree = sha(git.read("rev-parse", source_commit + "^{tree}").decode().strip())
        require(hash_tree(destination) == expected_tree,
                "an intermediate checkpoint tree has unsupported empty subtrees")
        stage_changes = [{"path": path, "mode": "0", "oid": ZERO, "blobBytes": 0, "bytes": 0}
                         for path in sorted(current_tree) if path not in destination]
        for path, entry in sorted(destination.items()):
            if current_tree.get(path) == entry:
                continue
            weight = 0 if entry["oid"] in seen else entry["blobBytes"]
            seen.add(entry["oid"])
            stage_changes.append({"path": path, **entry, "bytes": weight})
        stage_groups = group_changes(stage_changes, limit, allow_single_oversize)
        groups.extend(stage_groups)
        group_sources.extend([source_commit] * len(stage_groups))
        changes.extend(stage_changes)
        current_tree = destination
    env, author, committer = identity_environment(git, target)
    overlay = dict(before)
    parent = base
    chunks = []
    for number, group in enumerate(groups, 1):
        for entry in group:
            if entry["mode"] == "0":
                overlay.pop(entry["path"], None)
            else:
                overlay[entry["path"]] = {key: entry[key] for key in ("mode", "oid", "blobBytes")}
        tree = hash_tree(overlay)
        message = (f"Recovery transport batch {number}/{len(groups)} for checkpoint {target}\n\n"
                   f"Partial object backup only; original main history is preserved. Final checkpoint SHA: {target}.\n")
        raw = (f"tree {tree}\nparent {parent}\n".encode("ascii") + b"author " + author
               + b"\ncommitter " + committer + b"\n\n" + message.encode("utf-8"))
        object_id = git_hash("commit", raw)
        chunks.append({"number": number, "oid": object_id, "tree": tree, "parent": parent,
                       "sourceCommit": group_sources[number - 1],
                       "fileCount": len(group), "rawBytes": sum(item["bytes"] for item in group),
                       "message": message})
        parent = object_id
    require(overlay == after and hash_tree(overlay) == target_tree, "last transport tree differs from target")
    oversized = [{"path": item["path"], "bytes": item["bytes"], "sha": item["oid"]}
                 for item in changes if item["bytes"] > limit]
    require(all(sum(item["bytes"] for item in group) <= limit or len(group) == 1 for group in groups),
            "oversized blob was combined with another file")
    fingerprint_data = {"base": base, "target": target, "targetTree": target_tree,
                        "backupRef": backup_ref, "chunkByteLimit": limit,
                        "allowSingleOversizeBlob": allow_single_oversize, "changes": changes}
    fingerprint = hashlib.sha256(json.dumps(fingerprint_data, sort_keys=True,
                                           ensure_ascii=False).encode("utf-8")).hexdigest()
    plan = {"schema": 1, "repository": REPOSITORY, "base": base, "target": target,
            "baseTree": base_tree, "targetTree": target_tree, "backupRef": backup_ref,
            "chunkByteLimit": limit, "changedFileCount": len(changes), "chunkCount": len(chunks),
            "originalCommitCount": len(original_commits),
            "allowSingleOversizeBlob": allow_single_oversize, "overrideUsed": bool(oversized),
            "absoluteSingleBlobByteLimit": MAX_SINGLE_BLOB_BYTES,
            "oversizedSingleBlobFiles": oversized,
            "newBlobRawBytes": sum(item["bytes"] for item in changes),
            "maxChunkRawBytes": max((item["rawBytes"] for item in chunks), default=0),
            "chunks": chunks, "planFingerprint": fingerprint,
            "finalBackupCommit": parent, "finalBackupTreeEqualsTarget": True,
            "forcePushUsed": False}
    return plan, groups, env


def save_state(path: Path, data: dict[str, Any]) -> None:
    require(path.resolve().is_relative_to(ROOT / ".work/checkpoint-chunks"), "unsafe state destination")
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


@contextmanager
def execution_lock(area: Path) -> Iterator[None]:
    area.mkdir(parents=True, exist_ok=True)
    with (area / "run.lock").open("a+b") as handle:
        if handle.tell() == 0:
            handle.write(b"0")
            handle.flush()
        handle.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise Blocked("another process owns this target's transport lock") from None
        try:
            yield
        finally:
            if os.name == "nt":
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def reconcile(plan: dict[str, Any], refs: dict[str, str | None], saved_count: int) -> int:
    require(refs[MAIN_REF] in (plan["base"], plan["target"]),
            "remote main changed to another SHA; no ref will be overwritten")
    tip = refs[plan["backupRef"]]
    positions = {plan["base"]: 0}
    positions.update({entry["oid"]: entry["number"] for entry in plan["chunks"]})
    if tip is None:
        require(saved_count == 0, "remote backup branch disappeared after acknowledged chunks")
        return 0
    require(tip in positions, "remote backup branch has an unknown tip; stopped without overwriting")
    count = positions[tip]
    require(count >= saved_count, "remote backup branch moved backwards; stopped without overwriting")
    return count


def guard_verified_main(state: dict[str, Any], plan: dict[str, Any], refs: dict[str, str | None]) -> None:
    if state.get('complete') or state.get('remoteMainSha') == plan['target']:
        require(refs[MAIN_REF] == plan['target'],
                'previously verified remote main moved backwards or changed; explicit reconciliation required')


def execute(git: Git, plan: dict[str, Any], groups: list[list[dict[str, Any]]],
            identity_env: dict[str, str], original: dict[str, Any]) -> None:
    area = ROOT / ".work/checkpoint-chunks" / plan["target"]
    require(area.resolve().is_relative_to(ROOT / ".work/checkpoint-chunks"), "unsafe execution area")
    state_path = area / "state.json"
    index = area / "transport.index"
    with execution_lock(area):
        if state_path.exists():
            state = json.loads(state_path.read_text(encoding="utf-8"))
            require(state.get("repository") == REPOSITORY
                    and state.get("planFingerprint") == plan["planFingerprint"]
                    and state.get("chunks") == plan["chunks"], "saved transport plan differs from current exact plan")
        else:
            state = {**plan, "pushedChunks": 0, "complete": False, "createdAt": stamp()}
        saved_count = state.get("pushedChunks")
        require(type(saved_count) is int and 0 <= saved_count <= plan["chunkCount"], "invalid resume counter")
        local_tip_raw = git.read("rev-parse", "--verify", "--quiet", plan["backupRef"], allow_missing=True).strip()
        local_tip = sha(local_tip_raw.decode()) if local_tip_raw else None
        known = {plan["base"], *(item["oid"] for item in plan["chunks"])}
        require(local_tip is None or local_tip in known, "local backup ref points to an unknown object")
        check_snapshot(git, original)
        refs = git.remote(plan["backupRef"])
        guard_verified_main(state, plan, refs)
        count = reconcile(plan, refs, saved_count)
        if refs[MAIN_REF] == plan["target"]:
            check_snapshot(git, original)
            state.update(complete=True, remoteMainSha=plan["target"], pushedChunks=count,
                         verifiedAt=stamp(), mainIndexAndHeadUnchanged=True)
            save_state(state_path, state)
            emit(alreadyBackedUp=True, remoteMainSha=plan["target"], mainIndexAndHeadUnchanged=True)
            return
        state.update(complete=False, pushedChunks=count, lastReconciledAt=stamp())
        save_state(state_path, state)
        # Only --execute reaches these local object/index mutations. Every object
        # is checked against the hashes computed by the read-only in-memory plan.
        git.write("read-tree", plan["base"], index=index)
        for chunk, group in zip(plan["chunks"], groups):
            check_snapshot(git, original)
            payload = b"".join(f"{entry['mode']} {entry['oid']}\t{entry['path']}\0".encode("utf-8")
                               for entry in group)
            git.write("update-index", "-z", "--index-info", index=index, input_data=payload)
            tree = sha(git.write("write-tree", index=index).decode().strip())
            require(tree == chunk["tree"], "transport write-tree differs from in-memory plan")
            object_id = sha(git.write("commit-tree", tree, "-p", chunk["parent"],
                                     input_data=chunk["message"].encode("utf-8"),
                                     extra_env=identity_env).decode().strip())
            require(object_id == chunk["oid"], "transport commit SHA differs from deterministic plan")
        final_tree = sha(git.read("rev-parse", plan["finalBackupCommit"] + "^{tree}").decode().strip())
        require(final_tree == plan["targetTree"], "final backup tree is not the original target tree")
        check_snapshot(git, original)
        # Create or fast-forward only this known dedicated local backup ref.
        if local_tip != plan["finalBackupCommit"]:
            git.write("update-ref", plan["backupRef"], plan["finalBackupCommit"], local_tip or ZERO)
        while state["pushedChunks"] < plan["chunkCount"]:
            check_snapshot(git, original)
            refs = git.remote(plan["backupRef"])
            count = reconcile(plan, refs, state["pushedChunks"])
            require(refs[MAIN_REF] == plan["base"], "main changed during chunk transport; rerun to verify completion")
            state.update(pushedChunks=count, lastReconciledAt=stamp())
            save_state(state_path, state)
            if count == plan["chunkCount"]:
                break
            chunk = plan["chunks"][count]
            check_snapshot(git, original)
            check_backup_ref(git, plan)
            exit_code = git.push(chunk["oid"], plan["backupRef"])
            # Even a failed push may have succeeded remotely before its response
            # was lost. Exact ls-remote reconciliation takes precedence over rc.
            refs = git.remote(plan["backupRef"])
            observed = reconcile(plan, refs, count)
            require(refs[MAIN_REF] == plan["base"], "main changed while pushing a chunk; rerun safely")
            state.update(pushedChunks=observed, lastReconciledAt=stamp(), lastPushExit=exit_code)
            save_state(state_path, state)
            require(observed > count, f"chunk push did not advance the remote (exit {exit_code}); rerun identical arguments")
            emit(backupChunksVerified=observed, chunkCount=plan["chunkCount"],
                 remoteBackupSha=refs[plan["backupRef"]])
        check_snapshot(git, original)
        refs = git.remote(plan["backupRef"])
        require(reconcile(plan, refs, state["pushedChunks"]) == plan["chunkCount"],
                "not every transport chunk is reachable remotely")
        require(refs[MAIN_REF] in (plan["base"], plan["target"]), "main changed before final push")
        if refs[MAIN_REF] != plan["target"]:
            check_snapshot(git, original)
            check_backup_ref(git, plan)
            exit_code = git.push(plan["target"], MAIN_REF)
            state["mainPushExit"] = exit_code
            save_state(state_path, state)
        refs = git.remote(plan["backupRef"])
        require(refs[MAIN_REF] == plan["target"], "original target was not verified on remote main; resume safely")
        check_snapshot(git, original)
        state.update(complete=True, remoteMainSha=plan["target"], completedAt=stamp(),
                     mainIndexAndHeadUnchanged=True, forcePushUsed=False)
        save_state(state_path, state)
        emit(checkpointPushVerified=plan["target"], remoteBranch="main",
             backupRef=plan["backupRef"], chunksVerified=state["pushedChunks"],
             mainIndexAndHeadUnchanged=True, originalHistoryPreserved=True, forcePushUsed=False)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", required=True, help="full existing ancestor SHA; must equal remote main at execution")
    parser.add_argument("--target", required=True, help="full original checkpoint SHA to preserve")
    parser.add_argument("--backup-branch", required=True, help="dedicated backup/... branch; main is forbidden")
    parser.add_argument("--resolve-ip", help="owner-verified public GitHub IPv4; never disables TLS verification")
    parser.add_argument("--chunk-bytes", type=int, default=MAX_CHUNK_BYTES, help="maximum new raw blob bytes per chunk, <=8388608")
    parser.add_argument("--allow-single-oversize-blob", action="store_true",
                        help="explicitly allow one >chunk-limit blob alone per chunk, absolute maximum 16 MiB")
    parser.add_argument("--execute", action="store_true", help="create transport objects/branch, push chunks, then normally push original target")
    args = parser.parse_args()
    git = None
    original = None
    try:
        git = Git(args.execute, args.resolve_ip)
        verify_project(git)
        base, target = sha(args.base), sha(args.target)
        require(0 < args.chunk_bytes <= MAX_CHUNK_BYTES, "chunk byte limit must be between 1 and 8 MiB")
        name = args.backup_branch.removeprefix("refs/heads/")
        require(name.startswith("backup/") and name != "backup/", "use a dedicated backup/... branch")
        backup_ref = "refs/heads/" + name
        require(git.call(["check-ref-format", backup_ref]).returncode == 0, "invalid backup branch name")
        original = snapshot(git)
        plan, groups, identity_env = make_plan(git, base, target, backup_ref, args.chunk_bytes,
                                              args.allow_single_oversize_blob)
        check_snapshot(git, original)
        summary = {key: value for key, value in plan.items() if key != "chunks"}
        summary.update(chunkRawByteSizes=[chunk["rawBytes"] for chunk in plan["chunks"]],
                       plannedChunkShas=[chunk["oid"] for chunk in plan["chunks"]])
        emit(**summary, dryRun=not args.execute, networkUsed=False, credentialsRead=False,
             executionRequiresRemoteMain=base, sourceSnapshot=original)
        if args.execute:
            execute(git, plan, groups, identity_env, original)
        else:
            emit(dryRunComplete=True, localGitUnchanged=True, remoteWrites=0,
                 networkUsed=False, credentialsRead=False)
        return 0
    except (Blocked, OSError, ValueError, KeyError, UnicodeError) as error:
        unchanged = None
        if git is not None and original is not None:
            try:
                unchanged = snapshot(git) == original
            except Exception:
                pass
        emit(stopped=True, reason=str(error) if isinstance(error, Blocked) else type(error).__name__,
             mainIndexAndHeadUnchanged=unchanged, forcePushUsed=False)
        return 2


if __name__ == "__main__":
    sys.exit(main())
