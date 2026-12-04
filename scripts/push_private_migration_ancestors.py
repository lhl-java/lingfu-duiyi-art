"""Normally fast-forward the authorized private migration branch by real ancestors."""
import argparse
import hashlib
from datetime import datetime, timezone
import ipaddress
import json
import os
from pathlib import Path
import re
import subprocess
import time
import sys

ROOT = Path(__file__).resolve().parents[1]
URL = 'ssh://git@ssh.github.com:443/luyuan-cpp/lingfu-duiyi-art-backup.git'
REF = 'refs/heads/migration/lingfu-art-20261203'


def run_owned_process(command, *, cwd, env, timeout):
    """Bound the command and terminate only its newly created process tree."""
    job = None
    kernel = None
    if os.name == 'nt':
        import ctypes
        from ctypes import wintypes

        class BasicLimits(ctypes.Structure):
            _fields_ = [('ProcessTime', ctypes.c_longlong), ('JobTime', ctypes.c_longlong),
                        ('Flags', wintypes.DWORD), ('MinWorkingSet', ctypes.c_size_t),
                        ('MaxWorkingSet', ctypes.c_size_t), ('ActiveProcesses', wintypes.DWORD),
                        ('Affinity', ctypes.c_size_t), ('Priority', wintypes.DWORD),
                        ('Scheduling', wintypes.DWORD)]

        class IOCounters(ctypes.Structure):
            _fields_ = [(name, ctypes.c_ulonglong) for name in
                        ('ReadOps', 'WriteOps', 'OtherOps', 'ReadBytes', 'WriteBytes', 'OtherBytes')]

        class ExtendedLimits(ctypes.Structure):
            _fields_ = [('Basic', BasicLimits), ('IO', IOCounters),
                        ('ProcessMemory', ctypes.c_size_t), ('JobMemory', ctypes.c_size_t),
                        ('PeakProcessMemory', ctypes.c_size_t), ('PeakJobMemory', ctypes.c_size_t)]

        kernel = ctypes.WinDLL('kernel32', use_last_error=True)
        kernel.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
        kernel.CreateJobObjectW.restype = wintypes.HANDLE
        kernel.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int,
                                                  ctypes.c_void_p, wintypes.DWORD]
        kernel.SetInformationJobObject.restype = wintypes.BOOL
        kernel.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
        kernel.AssignProcessToJobObject.restype = wintypes.BOOL
        kernel.TerminateJobObject.argtypes = [wintypes.HANDLE, wintypes.UINT]
        kernel.TerminateJobObject.restype = wintypes.BOOL
        kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel.CloseHandle.restype = wintypes.BOOL
        job = kernel.CreateJobObjectW(None, None)
        if not job:
            raise RuntimeError('Could not create the command-specific Windows job.')
        limits = ExtendedLimits()
        limits.Basic.Flags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        if not kernel.SetInformationJobObject(job, 9, ctypes.byref(limits), ctypes.sizeof(limits)):
            kernel.CloseHandle(job)
            raise RuntimeError('Could not configure the command-specific Windows job.')
        # The child waits for one byte before starting Git. Assign it to our job
        # before releasing the gate, so no SSH/bridge descendant can escape.
        gate = ('import os,sys,subprocess; '
                'token=os.read(0,1); '
                'sys.exit(125) if token!=b"1" else None; '
                'sys.exit(subprocess.call(sys.argv[1:]))')
        actual_command = [sys.executable, '-c', gate, *command]
        options = dict(stdin=subprocess.PIPE)
    else:
        actual_command = command
        options = dict(stdin=subprocess.DEVNULL, start_new_session=True)
    process = None
    try:
        process = subprocess.Popen(actual_command, cwd=cwd, env=env,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, **options)
        if job and not kernel.AssignProcessToJobObject(job, int(process._handle)):
            # Git has not started: the gate is still waiting, with no descendants.
            process.kill()
            process.communicate(timeout=10)
            raise RuntimeError('Could not isolate the command in its Windows job; Git was not started.')
        timed_out = False
        try:
            stdout, stderr = process.communicate(input=b'1' if job else None, timeout=timeout)
        except subprocess.TimeoutExpired as expired:
            timed_out = True
            if job:
                kernel.TerminateJobObject(job, 124)
            else:
                import signal
                os.killpg(process.pid, signal.SIGKILL)
            try:
                stdout, stderr = process.communicate(timeout=10)
            except subprocess.TimeoutExpired:
                # Never wait indefinitely for an inherited pipe after timeout.
                stdout, stderr = expired.output or b'', expired.stderr or b''
                process.stdout.close()
                process.stderr.close()
                process.kill()
                process.wait(timeout=10)
        result = subprocess.CompletedProcess(command, 124 if timed_out else process.returncode,
                                             stdout, stderr)
        result.timed_out = timed_out
        return result
    finally:
        if job:
            kernel.CloseHandle(job)


def failure_summary(result, operation):
    """Record fixed error categories and hashes, never authentication output."""
    content = (result.stdout + result.stderr).lower()
    categories = []
    signatures = {
        'authentication_denied': (b'permission denied', b'authentication failed'),
        'host_key_verification': (b'host key verification failed', b'host identification has changed'),
        'connectivity': (b'connection reset', b'connection closed', b'could not resolve',
                         b'connection timed out', b'broken pipe', b'connection refused'),
        'remote_rejected': (b'remote rejected', b'non-fast-forward', b'not our ref'),
        'pack_transfer': (b'pack exceeds', b'unpack failed', b'index-pack failed', b'early eof'),
    }
    if result.timed_out:
        categories.append('command_timeout')
    categories.extend(name for name, needles in signatures.items()
                      if any(needle in content for needle in needles))
    data = dict(operation=operation, exitCode=result.returncode,
                categories=categories or ['unclassified_failure'], timedOut=result.timed_out,
                stdoutBytes=len(result.stdout), stderrBytes=len(result.stderr),
                stdoutSHA256=hashlib.sha256(result.stdout).hexdigest(),
                stderrSHA256=hashlib.sha256(result.stderr).hexdigest(), rawOutputStored=False)
    folder = ROOT / '.work/private-migration-20261203'
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / 'ancestor-transport-failures.jsonl').open('a', encoding='utf-8') as stream:
        stream.write(json.dumps(dict(at=datetime.now(timezone.utc).isoformat(), **data)) + '\n')
    print(json.dumps(dict(transportFailure=data)), flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--target', required=True)
    p.add_argument('--ssh-ip', required=True)
    p.add_argument('--execute', action='store_true')
    p.add_argument('--tcp-bridge', action='store_true',
                   help='Use the project TCP bridge with Windows native SSH for this process only.')
    p.add_argument('--auto-physical', action='store_true',
                   help='Discover the current physical adapter for each bridged connection; no routing changes.')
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
    if a.tcp_bridge:
        assert os.name == 'nt'
        bridge = ROOT / 'scripts/migration_ssh_tcp_connect.py'
        assert bridge.is_file()
        ssh = ('C:/Windows/System32/OpenSSH/ssh.exe' + ssh[len('ssh'):]
               + ' -o IPQoS=none -o "ProxyCommand='
               + Path(sys.executable).as_posix() + ' ' + bridge.as_posix() + ' %h %p"')
        env['GIT_SSH_COMMAND'] = ssh
        if a.auto_physical:
            env['LINGFU_MIGRATION_AUTO_PHYSICAL'] = '1'
    prefix = ['git', '-c', 'core.sshCommand=' + ssh, '-c', 'push.followTags=false',
              '-c', 'push.recurseSubmodules=no', '-c', 'pack.useSparse=false']

    def git(args, timeout=45):
        result = run_owned_process(prefix + args, cwd=ROOT, env=env, timeout=timeout)
        if result.returncode:
            failure_summary(result, args[0])
        return result

    def read(args):
        r = git(args)
        assert r.returncode == 0, 'Read failed: ' + args[0]
        return r.stdout.decode().strip()

    def remote():
        for attempt in range(3):
            r = git(['ls-remote', '--refs', URL, REF], timeout=45)
            if r.timed_out:
                print(json.dumps(dict(privateReadTimedOut=True, attempt=attempt + 1)), flush=True)
                if attempt < 2:
                    time.sleep(2)
                continue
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
            r = git(['push', '--porcelain', URL, commit + ':' + REF], timeout=1800)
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
