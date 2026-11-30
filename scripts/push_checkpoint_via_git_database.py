#!/usr/bin/env python3
"""Transport existing Git objects to GitHub without changing their SHA or history.

Default: anonymous, read-only remote planning; no credential helper is called.
Only --execute obtains the existing origin credential in memory and writes GitHub
objects, then fast-forwards main with force:false after exact SHA verification.
No local Git index, ref, history, worktree file, or LFS object is changed. Receipts
contain only SHAs/counts and live under the project's ignored .work directory.

Official API contracts used:
https://docs.github.com/en/rest/git/blobs
https://docs.github.com/en/rest/git/trees
https://docs.github.com/en/rest/git/commits
https://docs.github.com/en/rest/git/refs
https://docs.github.com/en/rest/repos/repos#get-a-repository
https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api
"""

from __future__ import annotations

import argparse
import base64
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from typing import Any
import urllib.error
import urllib.parse
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "lhl-java/lingfu-duiyi-art"
API_ROOT = f"https://api.github.com/repos/{REPOSITORY}"
AREA = ROOT / ".work/continuation-20261127/api-upload"
SHA_RE = re.compile(r"[0-9a-f]{40}\Z")
LFS_HEADER = b"version https://git-lfs.github.com/spec/"
INLINE_LIMIT = 256 * 1024
ENV = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never",
       "GIT_OPTIONAL_LOCKS": "0", "GIT_NO_REPLACE_OBJECTS": "1"}


class Blocked(Exception):
    """An intentionally safe stop; exception strings never include API bodies."""


def require(condition: Any, reason: str) -> None:
    if not condition:
        raise Blocked(reason)


def emit(**data: Any) -> None:
    print(json.dumps(data, ensure_ascii=True, sort_keys=True), flush=True)


def git(*args: str, input_data: bytes | None = None,
        allow_failure: bool = False) -> bytes:
    result = subprocess.run(["git", "--no-replace-objects", *args], cwd=ROOT,
                            env=ENV, input=input_data, capture_output=True)
    if result.returncode and not allow_failure:
        # stderr from credential helpers or remote URLs must never be printed.
        raise Blocked(f"local Git operation failed ({args[0]}; exit {result.returncode})")
    return result.stdout if result.returncode == 0 else b""


def oid(value: Any) -> str:
    require(isinstance(value, str) and SHA_RE.fullmatch(value), "invalid SHA-1")
    return value


def object_hash(kind: str, raw: bytes) -> str:
    return hashlib.sha1(f"{kind} {len(raw)}\0".encode("ascii") + raw).hexdigest()


class Objects:
    """Read exact local object bytes through one read-only cat-file process."""

    def __init__(self) -> None:
        self.process = subprocess.Popen(["git", "--no-replace-objects", "cat-file", "--batch"],
                                        cwd=ROOT, env=ENV, stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

    def read(self, sha: str, expected_kind: str | None = None) -> tuple[str, bytes]:
        oid(sha)
        assert self.process.stdin is not None and self.process.stdout is not None
        self.process.stdin.write((sha + "\n").encode("ascii"))
        self.process.stdin.flush()
        parts = self.process.stdout.readline().rstrip(b"\n").split()
        require(len(parts) == 3, f"local object unavailable: {sha}")
        actual, kind, size = parts
        require(actual.decode("ascii") == sha, "cat-file returned a different object")
        kind_text = kind.decode("ascii")
        require(expected_kind is None or kind_text == expected_kind,
                f"unexpected object type: {sha}")
        remaining = int(size)
        chunks = []
        while remaining:
            chunk = self.process.stdout.read(remaining)
            require(chunk, f"incomplete local object: {sha}")
            chunks.append(chunk)
            remaining -= len(chunk)
        raw = b"".join(chunks)
        require(self.process.stdout.read(1) == b"\n", "cat-file framing failure")
        require(object_hash(kind_text, raw) == sha, f"local object hash mismatch: {sha}")
        return kind_text, raw

    def close(self) -> None:
        if self.process.stdin:
            self.process.stdin.close()
        self.process.wait(timeout=10)


def local_snapshot() -> dict[str, Any]:
    index_path = Path(os.fsdecode(git("rev-parse", "--git-path", "index").strip()))
    if not index_path.is_absolute():
        index_path = ROOT / index_path
    return {
        "head": oid(git("rev-parse", "HEAD").decode().strip()),
        "indexSha256": hashlib.sha256(index_path.read_bytes()).hexdigest()
        if index_path.exists() else None,
        "indexEntriesSha256": hashlib.sha256(git("ls-files", "--stage", "-z")).hexdigest(),
        "refsSha256": hashlib.sha256(git("for-each-ref", "--format=%(refname) %(objectname)")).hexdigest(),
    }


def verify_origin() -> str:
    raw_url = git("remote", "get-url", "origin").decode("utf-8").strip()
    parsed = urllib.parse.urlsplit(raw_url)
    require(parsed.scheme == "https" and parsed.hostname == "github.com"
            and parsed.password is None and parsed.port is None
            and not parsed.query and not parsed.fragment
            and parsed.path.rstrip("/") in (f"/{REPOSITORY}", f"/{REPOSITORY}.git"),
            "origin is not the expected credential-free HTTPS project URL")
    return raw_url


def has_local_commit(sha: str) -> bool:
    value = git("cat-file", "-t", oid(sha), allow_failure=True)
    return value == b"commit\n"


def is_ancestor(ancestor: str, target: str) -> bool:
    result = subprocess.run(["git", "--no-replace-objects", "merge-base", "--is-ancestor",
                             oid(ancestor), oid(target)], cwd=ROOT, env=ENV,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    require(result.returncode in (0, 1), "local ancestry check failed")
    return result.returncode == 0


@dataclass
class Person:
    name: str
    email: str
    epoch: int
    offset: str
    date: str

    def api(self) -> dict[str, str]:
        return {"name": self.name, "email": self.email, "date": self.date}

    def raw(self) -> bytes:
        return f"{self.name} <{self.email}> {self.epoch} {self.offset}".encode("utf-8")


def parse_person(raw: bytes) -> Person:
    match = re.fullmatch(rb"([^\n<>]+) <([^\n<>]+)> ([0-9]+) ([+-][0-9]{4})", raw)
    require(match is not None, "unsupported author/committer identity format")
    assert match is not None
    name_raw, email_raw, epoch_raw, offset_raw = match.groups()
    try:
        name, email = name_raw.decode("utf-8"), email_raw.decode("utf-8")
    except UnicodeDecodeError:
        raise Blocked("non-UTF8 author/committer identity is unsupported") from None
    epoch = int(epoch_raw)
    require(str(epoch).encode() == epoch_raw, "noncanonical Git identity timestamp")
    offset = offset_raw.decode("ascii")
    hours, minutes = int(offset[1:3]), int(offset[3:5])
    require(hours < 24 and minutes < 60, "unsupported Git timezone offset")
    delta = (hours * 60 + minutes) * (1 if offset[0] == "+" else -1)
    try:
        date = datetime.fromtimestamp(epoch, timezone(timedelta(minutes=delta))).isoformat(timespec="seconds")
    except (ValueError, OverflowError, OSError):
        raise Blocked("Git timestamp is outside the supported ISO date range") from None
    # Preserve even Git's uncommon negative-zero offset in the API parameter.
    if offset == "-0000":
        date = date[:-6] + "-00:00"
    person = Person(name, email, epoch, offset, date)
    require(person.raw() == raw, "Git identity cannot be reconstructed exactly")
    parsed_date = datetime.fromisoformat(date)
    require(int(parsed_date.timestamp()) == epoch
            and date[-6:].replace(":", "") == offset,
            "Git identity ISO date round-trip mismatch")
    return person


@dataclass
class Commit:
    sha: str
    tree: str
    parents: list[str]
    author: Person
    committer: Person
    message: str

    def payload(self) -> dict[str, Any]:
        return {"tree": self.tree, "parents": self.parents,
                "author": self.author.api(), "committer": self.committer.api(),
                "message": self.message}

    def raw(self) -> bytes:
        lines = [f"tree {self.tree}".encode("ascii")]
        lines.extend(f"parent {parent}".encode("ascii") for parent in self.parents)
        lines.extend([b"author " + self.author.raw(), b"committer " + self.committer.raw()])
        return b"\n".join(lines) + b"\n\n" + self.message.encode("utf-8")


def parse_commit(sha: str, raw: bytes) -> Commit:
    require(object_hash("commit", raw) == oid(sha), "source commit hash mismatch")
    header, separator, message_raw = raw.partition(b"\n\n")
    require(separator, "commit has no message separator")
    lines = header.split(b"\n")
    require(all(b" " in line and not line.startswith(b" ") for line in lines),
            "multiline or malformed commit headers are unsupported")
    fields = [line.split(b" ", 1) for line in lines]
    names = [key for key, _ in fields]
    expected = [b"tree"] + [b"parent"] * names.count(b"parent") + [b"author", b"committer"]
    require(names == expected, "unsupported or noncanonical commit headers (encoding/gpgsig included)")
    try:
        tree = oid(fields[0][1].decode("ascii"))
        parents = [oid(value.decode("ascii")) for key, value in fields if key == b"parent"]
        message = message_raw.decode("utf-8")
    except UnicodeDecodeError:
        raise Blocked("non-UTF8 commit content is unsupported") from None
    commit = Commit(sha, tree, parents, parse_person(fields[-2][1]),
                    parse_person(fields[-1][1]), message)
    require(commit.raw() == raw and object_hash("commit", commit.raw()) == sha,
            "commit serialization cannot preserve the original SHA")
    return commit


class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request: Any, fp: Any, code: int, msg: str,
                         headers: Any, newurl: str) -> Any:
        parsed = urllib.parse.urlsplit(newurl)
        require(parsed.scheme == "https" and parsed.hostname == "api.github.com"
                and parsed.port is None and parsed.username is None,
                "API redirected outside its HTTPS host; stopped without forwarding credentials")
        return super().redirect_request(request, fp, code, msg, headers, newurl)


class API:
    def __init__(self, execute: bool = False) -> None:
        self.execute = execute
        self.token: str | None = None
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), SafeRedirect())
        self.last_write = 0.0
        self.reads = 0
        self.writes = 0

    def credential(self, origin: str) -> None:
        require(self.execute, "dry-run cannot read credentials")
        raw = git("credential", "fill", input_data=f"url={origin}\n\n".encode("utf-8"))
        fields = dict(line.split(b"=", 1) for line in raw.splitlines() if b"=" in line)
        token_raw = fields.get(b"password", b"")
        require(token_raw and b"\n" not in token_raw and b"\r" not in token_raw,
                "origin credential helper supplied no usable password/token")
        try:
            self.token = token_raw.decode("utf-8")
        except UnicodeDecodeError:
            raise Blocked("origin credential has unsupported encoding") from None

    def request(self, method: str, suffix: str, payload: Any = None,
                allow_missing: bool = False) -> Any:
        writing = method != "GET"
        require(not writing or (self.execute and self.token), "write requires explicit --execute and credential")
        require(suffix == "" or (suffix.startswith("/") and not suffix.startswith("//")), "invalid API path")
        data = None if payload is None else json.dumps(payload, ensure_ascii=False,
                                                     separators=(",", ":")).encode("utf-8")
        headers = {"Accept": "application/vnd.github+json", "User-Agent": "lingfu-exact-checkpoint/1",
                   "X-GitHub-Api-Version": "2022-11-28", "Cache-Control": "no-cache"}
        if data is not None:
            headers["Content-Type"] = "application/json"
        if self.token:
            headers["Authorization"] = "Bearer " + self.token
        waited_for_limit = False
        for attempt in range(3):
            if writing:
                time.sleep(max(0.0, 1.1 - (time.monotonic() - self.last_write)))
                self.last_write = time.monotonic()
                self.writes += 1
            else:
                self.reads += 1
            request = urllib.request.Request(API_ROOT + suffix, data=data, headers=headers, method=method)
            try:
                with self.opener.open(request, timeout=45) as response:
                    return json.load(response)
            except urllib.error.HTTPError as error:
                status = error.code
                if status == 404 and allow_missing:
                    error.close()
                    return None
                retry_after = error.headers.get("Retry-After")
                remaining = error.headers.get("X-RateLimit-Remaining")
                reset = error.headers.get("X-RateLimit-Reset")
                error.close()
                if status in (403, 429):
                    if retry_after:
                        try:
                            delay = float(retry_after)
                        except ValueError:
                            try:
                                delay = parsedate_to_datetime(retry_after).timestamp() - time.time()
                            except (ValueError, TypeError, OverflowError):
                                raise Blocked(f"API HTTP {status}; invalid Retry-After; resume later") from None
                    elif remaining == "0" and reset:
                        try:
                            delay = float(reset) - time.time()
                        except ValueError:
                            raise Blocked(f"API HTTP {status}; invalid reset time; resume later") from None
                    else:
                        delay = 60.0
                    if waited_for_limit or delay > 60 or attempt == 2:
                        raise Blocked(f"API HTTP {status}; rate/access limit; resume after the server wait period") from None
                    delay = max(1.1, delay)
                    emit(apiRateLimited=status, waitSeconds=round(delay, 1))
                    time.sleep(delay)
                    waited_for_limit = True
                    continue
                if status in (408, 500, 502, 503, 504) and attempt < 2:
                    time.sleep(2.0 * (attempt + 1))
                    continue
                raise Blocked(f"API {method} stopped: HTTP {status}; no response body logged") from None
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError):
                if attempt < 2:
                    time.sleep(2.0 * (attempt + 1))
                    continue
                raise Blocked(f"API {method} network failure after 2 controlled retries; resume safely") from None
            except (ValueError, UnicodeDecodeError):
                raise Blocked("API returned invalid JSON; no response body logged") from None
        raise Blocked("API retry budget exhausted")


def check_sha(response: Any, expected: str, label: str) -> None:
    actual = response.get("sha") if isinstance(response, dict) else None
    safe_actual = actual if isinstance(actual, str) and SHA_RE.fullmatch(actual) else "invalid"
    require(isinstance(response, dict) and response.get("sha") == expected,
            f"{label} SHA mismatch: expected {expected}, received {safe_actual}; stopped")


def get_main(api: API) -> str:
    response = api.request("GET", "/git/ref/heads/main")
    require(response.get("ref") == "refs/heads/main"
            and response.get("object", {}).get("type") == "commit", "unexpected remote main reference")
    return oid(response["object"]["sha"])


def verify_repository(api: API, expected_id: int | None = None,
                      require_push: bool = False) -> dict[str, Any]:
    response = api.request("GET", "")  # Official /repos/{owner}/{repo}, with no trailing slash.
    require(isinstance(response, dict), "unexpected repository metadata response")
    full_name = response.get("full_name")
    owner = response.get("owner", {})
    owner_login = owner.get("login") if isinstance(owner, dict) else None
    repository_id = response.get("id")
    require(isinstance(full_name, str) and full_name.casefold() == REPOSITORY.casefold()
            and isinstance(owner_login, str)
            and owner_login.casefold() == REPOSITORY.split("/", 1)[0].casefold(),
            "API repository identity does not match the expected project and owner")
    require(type(repository_id) is int and repository_id > 0,
            "API repository metadata has no usable numeric repository ID")
    require(expected_id is None or repository_id == expected_id,
            "authenticated API repository ID differs from the anonymous plan")
    if require_push:
        permissions = response.get("permissions")
        require(isinstance(permissions, dict) and permissions.get("push") is True,
                "authenticated repository metadata does not affirm permissions.push=true; no write attempted")
    return {"repositoryId": repository_id, "repositoryFullName": full_name,
            "repositoryOwner": owner_login}


def entries_for(sha: str) -> list[dict[str, str]]:
    entries = []
    for row in git("ls-tree", "-r", "-t", "-z", oid(sha)).split(b"\0"):
        if not row:
            continue
        meta, raw_path = row.split(b"\t", 1)
        mode, kind, object_id = meta.decode("ascii").split()
        try:
            path = raw_path.decode("utf-8")
        except UnicodeDecodeError:
            raise Blocked("non-UTF8 tree path is unsupported") from None
        require(path and not path.startswith("/") and "\x00" not in path
                and all(part not in ("", ".", "..") for part in path.split("/")),
                "unsafe tree entry path")
        require(kind in ("blob", "tree") and mode in ("100644", "100755", "120000", "040000"),
                "submodule or unsupported tree mode; stopped")
        entries.append({"path": path, "mode": mode, "type": kind, "sha": oid(object_id)})
    leaf_paths = {entry["path"] for entry in entries if entry["type"] == "blob"}
    populated_dirs = set()
    for path in leaf_paths:
        pieces = path.split("/")
        populated_dirs.update("/".join(pieces[:n]) for n in range(1, len(pieces)))
    require(all(entry["path"] in populated_dirs for entry in entries if entry["type"] == "tree"),
            "empty subtree is unsupported; cannot faithfully reproduce this tree")
    return entries


def save_json(path: Path, data: Any) -> None:
    require(path.parent.resolve() == AREA.resolve() and AREA.resolve().is_relative_to(ROOT.resolve()),
            "receipt destination escaped the project's ignored upload directory")
    path.parent.mkdir(parents=True, exist_ok=True)
    # A crash either leaves the previous receipt or this replacement, both replayable.
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(path)


def plan(api: API, target: str, objects: Objects) -> tuple[dict[str, Any], list[Commit],
                                                          dict[str, str | None], dict[str, int]]:
    repository_identity = verify_repository(api)
    main = get_main(api)
    require(has_local_commit(main), "remote main is unknown locally; do not overwrite; normal fetch required")
    require(is_ancestor(main, target), "remote main is not a local ancestor of target; do not overwrite")
    heads = api.request("GET", "/git/matching-refs/heads/")
    require(isinstance(heads, list), "unexpected remote heads response")
    verified_heads = {}
    for ref in heads:
        name = ref.get("ref", "")
        require(name.startswith("refs/heads/") and ref.get("object", {}).get("type") == "commit",
                "unexpected item in remote heads response")
        verified_heads[name] = oid(ref["object"]["sha"])
    require(verified_heads.get("refs/heads/main") == main,
            "remote main changed while planning; rerun the read-only plan")
    # Only freshly server-verified refs whose commits exist locally prove reachability.
    known = sorted({value for value in verified_heads.values() if has_local_commit(value)})
    require(main in known, "remote main is absent from verified local objects")
    if main != target:
        # Prove before any credential lookup that the existing-object API probe
        # can be represented exactly, including its timezone and message bytes.
        _, main_raw = objects.read(main, "commit")
        parse_commit(main, main_raw)
    missing = git("rev-list", "--objects", "--no-object-names", target, "--not", *known).decode().splitlines()
    kinds = {"blob": 0, "tree": 0, "commit": 0}
    bytes_by_blob = {}
    inline: dict[str, str | None] = {}
    lfs = set()
    for object_id in missing:
        kind, raw = objects.read(oid(object_id))
        require(kind in kinds, "unsupported reachable Git object")
        kinds[kind] += 1
        if kind != "blob":
            continue
        bytes_by_blob[object_id] = len(raw)
        require(len(raw) <= 100 * 1024 * 1024, "Git blob exceeds the API's 100 MiB limit")
        if raw.startswith(LFS_HEADER):
            lfs.add(object_id)
        text = None
        if len(raw) <= INLINE_LIMIT and b"\0" not in raw:
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                pass
        inline[object_id] = text
    commits = []
    for commit_id in git("rev-list", "--reverse", "--topo-order", target, "--not", *known).decode().splitlines():
        _, raw = objects.read(oid(commit_id), "commit")
        commits.append(parse_commit(commit_id, raw))
    # Validate every affected tree and its supported paths before reading credentials.
    file_counts = {}
    all_tree_blobs = set()
    for commit in commits:
        entries = entries_for(commit.sha)
        file_counts[commit.sha] = sum(entry["type"] == "blob" for entry in entries)
        require(len(entries) <= 100000, "tree exceeds independent recursive verification limit")
        all_tree_blobs.update(entry["sha"] for entry in entries if entry["type"] == "blob")
    all_tree_blobs.update(entry["sha"] for entry in entries_for(target) if entry["type"] == "blob")
    # A backup branch may already contain a pointer without containing its LFS
    # payload. Inspect small blobs throughout every to-be-published tree, not only
    # the objects missing from known remote refs (LFS pointers are small files).
    check_input = ("\n".join(sorted(all_tree_blobs)) + "\n").encode("ascii")
    checked_sizes = git("cat-file", "--batch-check=%(objectname) %(objecttype) %(objectsize)",
                        input_data=check_input).decode("ascii").splitlines()
    require(len(checked_sizes) == len(all_tree_blobs), "incomplete LFS pointer preflight")
    for row in checked_sizes:
        blob_sha, kind, size = row.split()
        require(kind == "blob", "unexpected type in LFS pointer preflight")
        if int(size) <= 4096 and blob_sha not in inline:
            _, raw = objects.read(oid(blob_sha), "blob")
            if raw.startswith(LFS_HEADER):
                lfs.add(blob_sha)
    # The Git Database API uploads only Git objects, never LFS content. Any pointer
    # requires a separate LFS transport/verification workflow before using this tool.
    require(not lfs, f"{len(lfs)} LFS pointer(s) need separately verified LFS upload; main update blocked")
    post_blobs = [sha for sha, text in inline.items() if text is None]
    result = {
        "schema": 1, "repository": REPOSITORY, **repository_identity, "target": target,
        "targetTree": git("rev-parse", target + "^{tree}").decode().strip(),
        "remoteMain": main, "verifiedRemoteHeads": verified_heads,
        "knownRemoteCommitCount": len(known), "missingObjects": kinds,
        "missingBlobBytes": sum(bytes_by_blob.values()),
        "blobPostCountUpperBound": len(post_blobs),
        "blobPostBytes": sum(bytes_by_blob[sha] for sha in post_blobs),
        "inlineTextBlobCount": len(inline) - len(post_blobs),
        "commitOrder": [commit.sha for commit in commits], "treeFileCounts": file_counts,
        "existingCommitPreflightPostCount": int(main != target),
        "writeRequestCountUpperBound": len(post_blobs) + 2 * len(commits) + 2 * (main != target),
        "newLfsPointerCount": 0, "lfsPreflightUniqueBlobCount": len(all_tree_blobs),
        "forcePushUsed": False,
    }
    return result, commits, inline, bytes_by_blob


def verify_remote_commit(api: API, commit: Commit) -> None:
    response = api.request("GET", "/git/commits/" + commit.sha)
    check_sha(response, commit.sha, "independent commit")
    require(response.get("tree", {}).get("sha") == commit.tree
            and [item.get("sha") for item in response.get("parents", [])] == commit.parents,
            "independent remote commit tree/parents mismatch")


def verify_remote_tree(api: API, target: str, tree: str) -> None:
    response = api.request("GET", "/git/trees/" + tree + "?recursive=1")
    check_sha(response, tree, "independent tree")
    require(response.get("truncated") is False, "remote tree verification was truncated")
    expected = {entry["path"]: {key: entry[key] for key in ("mode", "type", "sha")}
                for entry in entries_for(target)}
    actual = {}
    for entry in response.get("tree", []):
        require(entry.get("path") not in actual, "duplicate remote tree path")
        actual[entry.get("path")] = {key: entry.get(key) for key in ("mode", "type", "sha")}
    require(actual == expected, "independent recursive tree does not match every local path/mode/SHA")


def execute(api: API, origin: str, snapshot: dict[str, Any], upload_plan: dict[str, Any],
            commits: list[Commit], inline: dict[str, str | None], objects: Objects) -> None:
    target = upload_plan["target"]
    receipt_path = AREA / (target + ".receipt.json")
    receipt: dict[str, Any] = {"schema": 1, "repository": REPOSITORY, "target": target,
                               "verifiedBlobs": [], "verifiedTrees": [], "verifiedCommits": [],
                               "complete": False, "forcePushUsed": False}
    if receipt_path.exists():
        previous = json.loads(receipt_path.read_text(encoding="utf-8"))
        require(previous.get("repository") == REPOSITORY and previous.get("target") == target,
                "upload receipt belongs to another project/target")
        receipt = previous
    require(local_snapshot() == snapshot, "local HEAD/index/refs changed during planning; rerun")
    if upload_plan["remoteMain"] == target:
        _, raw = objects.read(target, "commit")
        verify_remote_commit(api, parse_commit(target, raw))
        verify_remote_tree(api, target, upload_plan["targetTree"])
        require(local_snapshot() == snapshot, "local HEAD/index/refs changed during verification")
        require(get_main(api) == target, "remote main changed during existing-backup verification")
        receipt.update(complete=True, remoteMainSha=target, remoteTreeSha=upload_plan["targetTree"],
                       localGitUnchanged=True, recursiveTreeVerified=True, newLfsPointerCount=0)
        save_json(receipt_path, receipt)
        emit(alreadyBackedUp=True, remoteMainSha=target, localGitUnchanged=True)
        return
    # Credentials are obtained only after every source object/header/path passes preflight.
    receipt.update(complete=False, forcePushUsed=False,
                   authenticatedPushPermissionVerified=False, existingCommitPreflightSha=None)
    save_json(receipt_path, receipt)
    api.credential(origin)
    identity = verify_repository(api, expected_id=upload_plan["repositoryId"], require_push=True)
    require(get_main(api) == upload_plan["remoteMain"],
            "remote main changed before existing-commit preflight; rerun the plan")
    # Idempotently recreate an object that already exists on remote main, before
    # any bulk blob upload. If GitHub normalizes the original timezone or message,
    # this exact-SHA hard gate stops without changing any ref or uploading images.
    _, main_raw = objects.read(upload_plan["remoteMain"], "commit")
    existing_commit = parse_commit(upload_plan["remoteMain"], main_raw)
    response = api.request("POST", "/git/commits", existing_commit.payload())
    check_sha(response, existing_commit.sha, "existing commit serialization preflight")
    require(response.get("tree", {}).get("sha") == existing_commit.tree
            and [item.get("sha") for item in response.get("parents", [])] == existing_commit.parents,
            "existing commit serialization preflight tree/parents mismatch")
    require(local_snapshot() == snapshot, "local HEAD/index/refs changed during API preflight")
    receipt.update(**identity, authenticatedPushPermissionVerified=True,
                   existingCommitPreflightSha=existing_commit.sha)
    save_json(receipt_path, receipt)
    emit(repositoryId=identity["repositoryId"], authenticatedPushPermissionVerified=True,
         existingCommitPreflightVerified=existing_commit.sha)
    verified_blobs = set()
    cached = {oid(sha) for sha in receipt.get("verifiedBlobs", [])}
    binary_shas = sorted(sha for sha, text in inline.items() if text is None)
    for number, sha in enumerate(binary_shas, 1):
        _, raw = objects.read(sha, "blob")
        if sha in cached:
            response = api.request("GET", "/git/blobs/" + sha, allow_missing=True)
            if response is not None:
                check_sha(response, sha, "resumed blob")
                require(response.get("encoding") == "base64", "unexpected resumed blob encoding")
                try:
                    server_raw = base64.b64decode(response["content"], validate=False)
                except (ValueError, KeyError):
                    raise Blocked("invalid resumed blob representation") from None
                require(server_raw == raw and object_hash("blob", server_raw) == sha,
                        "resumed remote blob bytes differ from source")
                verified_blobs.add(sha)
        if sha not in verified_blobs:
            response = api.request("POST", "/git/blobs", {
                "content": base64.b64encode(raw).decode("ascii"), "encoding": "base64"})
            check_sha(response, sha, "uploaded blob")
            verified_blobs.add(sha)
        receipt["verifiedBlobs"] = sorted(cached | verified_blobs)
        save_json(receipt_path, receipt)
        emit(blobVerified=sha, blobNumber=number, blobTotal=len(binary_shas))
    for commit in commits:
        tree = []
        inline_this_tree = set()
        for entry in entries_for(commit.sha):
            if entry["type"] == "tree":
                continue  # GitHub creates intermediate trees from full leaf paths.
            sha = entry["sha"]
            if sha in inline and inline[sha] is not None and sha not in verified_blobs:
                tree.append({key: value for key, value in entry.items() if key != "sha"}
                            | {"content": inline[sha]})
                inline_this_tree.add(sha)
            else:
                tree.append(entry)
        response = api.request("POST", "/git/trees", {"tree": tree})
        check_sha(response, commit.tree, "uploaded root tree")
        # An exact root tree cryptographically covers all inline blobs and nested trees.
        verified_blobs.update(inline_this_tree)
        receipt["verifiedBlobs"] = sorted(cached | verified_blobs)
        receipt["verifiedTrees"] = sorted(set(receipt.get("verifiedTrees", [])) | {commit.tree})
        save_json(receipt_path, receipt)
        response = api.request("POST", "/git/commits", commit.payload())
        check_sha(response, commit.sha, "uploaded original commit (API may normalize dates/messages)")
        require(response.get("tree", {}).get("sha") == commit.tree
                and [item.get("sha") for item in response.get("parents", [])] == commit.parents,
                "uploaded commit metadata mismatch")
        receipt["verifiedCommits"] = sorted(set(receipt.get("verifiedCommits", [])) | {commit.sha})
        save_json(receipt_path, receipt)
        emit(commitVerified=commit.sha, treeVerified=commit.tree)
    require(local_snapshot() == snapshot, "local HEAD/index/refs changed; remote main update blocked")
    # Do not trust receipts for the final gate: independently reread all commits and
    # the complete target tree, then reread main to detect another writer.
    for commit in commits:
        verify_remote_commit(api, commit)
    if not any(commit.sha == target for commit in commits):
        _, raw = objects.read(target, "commit")
        verify_remote_commit(api, parse_commit(target, raw))
    verify_remote_tree(api, target, upload_plan["targetTree"])
    current_main = get_main(api)
    if current_main != target:
        require(current_main == upload_plan["remoteMain"],
                "remote main changed since planning; rerun to verify ancestry; no ref overwritten")
        require(local_snapshot() == snapshot, "local HEAD/index/refs changed immediately before main update")
        response = api.request("PATCH", "/git/refs/heads/main", {"sha": target, "force": False})
        require(response.get("ref") == "refs/heads/main"
                and response.get("object", {}).get("sha") == target, "ref update response mismatch")
    require(get_main(api) == target, "independent main verification differs from target")
    _, raw = objects.read(target, "commit")
    verify_remote_commit(api, parse_commit(target, raw))
    verify_remote_tree(api, target, upload_plan["targetTree"])
    require(local_snapshot() == snapshot, "local HEAD/index/refs changed independently during upload")
    require(get_main(api) == target, "remote main changed during final verification")
    receipt.update(complete=True, remoteMainSha=target, remoteTreeSha=upload_plan["targetTree"],
                   localGitUnchanged=True, recursiveTreeVerified=True, newLfsPointerCount=0)
    save_json(receipt_path, receipt)
    emit(checkpointPushVerified=target, remoteBranch="main", localGitUnchanged=True,
         recursiveTreeVerified=True, forcePushUsed=False, apiReads=api.reads, apiWrites=api.writes)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", required=True, help="exact existing full 40-character checkpoint commit SHA")
    parser.add_argument("--execute", action="store_true", help="explicitly upload exact objects and fast-forward main")
    args = parser.parse_args()
    objects = None
    snapshot = None
    try:
        require(ROOT.resolve() == Path(git("rev-parse", "--show-toplevel").decode().strip()).resolve(),
                "script is not running in its project root")
        require(git("rev-parse", "--show-object-format").strip() == b"sha1",
                "only an existing SHA-1 repository is supported")
        target = oid(args.target)
        require(has_local_commit(target), "target is not an existing local commit")
        require(git("check-ignore", "--no-index", ".work/continuation-20261127/api-upload/check").strip(),
                "upload receipt directory is not gitignored")
        origin = verify_origin()
        snapshot = local_snapshot()
        api = API(args.execute)
        objects = Objects()
        upload_plan, commits, inline, sizes = plan(api, target, objects)
        upload_plan.update(dryRun=not args.execute, sourceSnapshot=snapshot,
                           targetIsHead=target == snapshot["head"], credentialsRead=False)
        require(local_snapshot() == snapshot, "local HEAD/index/refs changed during plan; rerun")
        save_json(AREA / (target + ".plan.json"), upload_plan)
        emit(**upload_plan)
        if args.execute:
            execute(api, origin, snapshot, upload_plan, commits, inline, objects)
        else:
            emit(dryRunComplete=True, credentialsRead=False, remoteWrites=0,
                 localGitUnchanged=local_snapshot() == snapshot)
        return 0
    except (Blocked, OSError, ValueError, KeyError) as error:
        # Only our safe Blocked messages are emitted; arbitrary exception text may
        # contain content, HTTP headers, credentials, or binary input.
        reason = str(error) if isinstance(error, Blocked) else type(error).__name__
        unchanged = None
        if snapshot is not None:
            try:
                unchanged = local_snapshot() == snapshot
            except Exception:
                pass
        emit(stopped=True, reason=reason, localGitUnchanged=unchanged,
             resumeDirectory=str(AREA), forcePushUsed=False)
        return 2
    finally:
        if objects is not None:
            objects.close()


if __name__ == "__main__":
    sys.exit(main())
