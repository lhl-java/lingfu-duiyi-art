"""Normally fast-forward the authorized private migration branch by real ancestors."""
import argparse
from datetime import datetime, timezone
import ipaddress
import json
import os
from pathlib import Path
import re
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
URL = 'ssh://git@ssh.github.com:443/luyuan-cpp/lingfu-duiyi-art-backup.git'
REF = 'refs/heads/migration/lingfu-art-20261203'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--target', required=True)
    p.add_argument('--ssh-ip', required=True)
    p.add_argument('--execute', action='store_true')
    a = p.parse_args()
    assert re.fullmatch('[0-9a-f]{40}', a.target)
    assert ipaddress.ip_address(a.ssh_ip).is_global
    env = {k: v for k, v in os.environ.items() if k not in {
        'GIT_DIR', 'GIT_WORK_TREE', 'GIT_COMMON_DIR', 'GIT_INDEX_FILE',
        'GIT_OBJECT_DIRECTORY', 'GIT_ALTERNATE_OBJECT_DIRECTORIES',
        'GIT_CURL_VERBOSE', 'GCM_TRACE'} and not k.startswith('GIT_TRACE')}
    env.update(GIT_OPTIONAL_LOCKS='0', GIT_TERMINAL_PROMPT='0', GIT_NO_LAZY_FETCH='1')
    ssh = ('ssh -o HostName=' + a.ssh_ip + ' -o HostKeyAlias=github.com'
           ' -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=15'
           ' -o ServerAliveInterval=15 -o ServerAliveCountMax=3')
    prefix = ['git', '-c', 'core.sshCommand=' + ssh, '-c', 'push.followTags=false',
              '-c', 'push.recurseSubmodules=no', '-c', 'pack.useSparse=false']

    def git(args, timeout=None):
        return subprocess.run(prefix + args, cwd=ROOT, env=env,
                              capture_output=True, timeout=timeout)

    def read(args):
        r = git(args)
        assert r.returncode == 0, 'Read failed: ' + args[0]
        return r.stdout.decode().strip()

    def remote():
        for attempt in range(3):
            r = git(['ls-remote', '--refs', URL, REF], timeout=45)
            if r.returncode == 0:
                lines = r.stdout.decode().strip().splitlines()
                assert len(lines) <= 1
                return lines[0].split()[0] if lines else None
            if attempt < 2:
                time.sleep(2)
        raise RuntimeError('Private remote read failed; no raw authentication output logged.')

    ancestors = read(['rev-list', '--reverse', '--first-parent', a.target]).splitlines()
    assert ancestors[-1] == a.target
    print(json.dumps(dict(target=a.target, privateRemote=URL, branch=REF,
                          realAncestorCommits=len(ancestors), forcePush=False,
                          execute=a.execute)), flush=True)
    if not a.execute:
        return
    tip = remote()
    assert tip is None or tip in ancestors, 'Private branch contains an unexpected tip; do not overwrite.'
    start = ancestors.index(tip) + 1 if tip else 0
    results = []
    for number, commit in enumerate(ancestors[start:], start + 1):
        succeeded = False
        for attempt in range(1, 4):
            before = remote()
            if before == commit:
                succeeded = True
                break
            expected_before = ancestors[number - 2] if number > 1 else None
            assert before == expected_before, 'Remote changed; no force or lease override allowed.'
            print(json.dumps(dict(pushStarting=commit, ancestor=number,
                                  count=len(ancestors), attempt=attempt)), flush=True)
            r = git(['push', '--porcelain', 'migration-private', commit + ':' + REF])
            after = remote()
            print(json.dumps(dict(pushExit=r.returncode, intended=commit,
                                  observedRemoteSHA=after, ancestor=number)), flush=True)
            if after == commit:
                succeeded = True
                break
            assert after == before, 'Unexpected remote SHA after push; stop.'
            if attempt < 3:
                time.sleep(3)
        assert succeeded, 'Push failed after bounded retries; local checkpoint is intact.'
        results.append(dict(ancestor=number, commit=commit))
    assert remote() == a.target
    folder = ROOT / '.work/private-migration-20261203'
    folder.mkdir(parents=True, exist_ok=True)
    receipt = dict(completedAt=datetime.now(timezone.utc).isoformat(),
                   privateRemote=URL, branch=REF, target=a.target,
                   remoteTargetVerified=True, forcePush=False, historyRewritten=False,
                   originalAncestorsPreserved=True, transferredThisRun=results,
                   independentRestoreStillRequired=True)
    (folder / ('push-' + a.target + '.json')).write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(privateBranchVerified=REF, commit=a.target,
                          independentRestoreStillRequired=True)), flush=True)


if __name__ == '__main__':
    main()
