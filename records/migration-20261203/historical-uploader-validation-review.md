# Historical ancestor-transport script review — 2026-12-03

Scope: `scripts/push_private_migration_ancestors.py` only. No network operations, Git index/HEAD/commit changes, artwork changes, or interference with existing transport processes.

## Saved fixes

- Push uses the same fixed authorized private repository URL as remote reads. It no longer relies on the mutable local remote name `migration-private` for writes.
- Each command uses `Popen`. Windows starts a one-byte gated Python child, assigns it to a newly created Windows Job Object with `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`, then releases the gate to start Git. Git, SSH and bridge descendants therefore belong to this command's own job before execution. Timeout terminates this job only. Capture drain has a 10-second bound; there is no indefinite `communicate()` after killing just Git's parent.
- Read timeout defaults to 45 seconds; push is bounded to 1,800 seconds. Timeout returns code 124 and a `timed_out` flag. Parent callers can reconcile the remote ref after timeout.
- Failures print fixed categories, output lengths and SHA-256 digests; the same sanitized information is appended to `.work/private-migration-20261203/ancestor-transport-failures.jsonl`. Raw SSH/authentication output is neither printed nor persisted.
- This remains a historical ancestor transport option. No execution against a Git remote was performed during review.

## Local verification actually run

- Python AST parsing passed without bytecode output.
- A fresh owned Python process spawned a sleeping descendant. A 1.5-second timeout returned 124 in 1.532 seconds; the descendant was confirmed no longer running.
- A normal local child preserved an argument containing spaces, returned zero and produced the expected bytes.
- Network calls: zero.

The first gated-runner test exposed Windows `os.execvp` argument splitting; it was corrected to `subprocess.call(sys.argv[1:])` before the successful checks above. No version using the failed runner was executed against Git or a network.

## Independent-restore verifier observations (not modified)

`scripts/verify_migration_restore.py` fails closed on the actual missing objects, partial/shallow/borrowed-object checkouts, wrong commit, dirty worktree, LFS pointers and material byte/hash errors it checks. Its current full-clone intent is coherent for the original-history migration branch.

Remaining limits to account for in the root migration workflow:

1. It validates every listed manifest row but does not assert that row paths are unique or that their set exactly equals tracked checkout files excluding the manifest. Add or separately perform that exact set comparison when using a new reconstructed/overlay branch.
2. `origin` URL plus a supplied expected SHA does not independently attest a network clone or remote-ref observation. Keep the separate actual private ref read and network-clone/overlay-reconstruction receipt, with exact prerequisite SHAs and no local object borrowing.
3. `fsck` stderr is not included in the saved output. Nonzero fsck still fails, but warnings are omitted from the receipt.
4. Some failure assertions (for example, missing files causing total byte count mismatch) occur before writing a diagnostic report. This does not falsely pass; retain the command failure and external logs if validation stops early.
5. Acceptance counts are pinned to this migration snapshot (456/69), and all checks use Python `assert`. Use normal Python without `-O`; revise snapshot-specific expectations explicitly if the final recovery format changes.

The TCP bridge's binary I/O and network-order `IP_UNICAST_IF` representation show no obvious data-corruption defect. Its first-gateway selection is a best-effort adapter choice, and swallowed socket-send errors can hide the immediate cause; sanitized transport categories are now available from the outer command. No claim is made that review diagnosed the earlier network failures.
