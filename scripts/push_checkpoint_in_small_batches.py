"""Preload one existing checkpoint through small fast-forward backup commits.

The worktree and main index are never changed. The original main history stays
intact: after all exact target blobs are reachable from the backup branch, the
original checkpoint itself is pushed normally to main. No force push or reset.
"""
import hashlib,json,os,subprocess
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE='4806d3d59bb9b0a0f7a2effbfc2925d7e5b21eb7'
TARGET='f30429fc0f5dfb2353379beb637d1fbf365803e1'
REF='refs/heads/backup/continuation-20261127-f30429f'
AREA=ROOT/'.work/continuation-20261127/small-upload'
AREA.mkdir(parents=True,exist_ok=True)
STATE=AREA/'state.json'
INDEX=AREA/'transport.index'
assert AREA.resolve().is_relative_to(ROOT) and INDEX.resolve().is_relative_to(AREA)
ENV={**os.environ,'GIT_TERMINAL_PROMPT':'0','GCM_INTERACTIVE':'never'}
ALT={**ENV,'GIT_INDEX_FILE':str(INDEX)}
CONFIG=['-c','http.sslBackend=schannel','-c','http.sslVerify=true','-c','http.proxy=',
 '-c','http.https://github.com.proxy=','-c','http.version=HTTP/1.1',
 '-c','http.curloptResolve=github.com:443:'+os.environ.get('LFD_GIT_RESOLVE_IP','140.82.112.3'),
 '-c','http.postBuffer=1073741824','-c','http.lowSpeedLimit=1024','-c','http.lowSpeedTime=60']
def run(args,input=None,alt=False):
    return subprocess.run(['git',*args],cwd=ROOT,input=input,capture_output=True,env=ALT if alt else ENV,check=True).stdout
def save(data):
    STATE.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def stamp(): return datetime.now(timezone.utc).isoformat()
def push(oid,ref,label):
    log=AREA/f'{label}.log'
    with log.open('wb') as stream:
        result=subprocess.run(['git',*CONFIG,'push','--porcelain','--progress','origin',oid+':'+ref],cwd=ROOT,env=ENV,stdout=stream,stderr=subprocess.STDOUT)
    if result.returncode:
        print({'uploadStopped':label,'exit':result.returncode,'log':str(log)},flush=True)
        print(log.read_text(encoding='utf-8',errors='replace')[-1200:],flush=True)
        raise SystemExit(result.returncode)
    return str(log.relative_to(ROOT))

assert run(['merge-base','--is-ancestor',BASE,TARGET])==b''
main_index_before=hashlib.sha256(run(['ls-files','--stage','-z'])).hexdigest()
if STATE.exists():
    data=json.loads(STATE.read_text(encoding='utf-8'))
    assert data['target']==TARGET and data['base']==BASE and data['backupRef']==REF
else:
    changed=[p.decode('utf-8') for p in run(['diff','--name-only','-z',BASE,TARGET]).split(b'\0') if p]
    tree={}
    for record in run(['ls-tree','-r','-l','-z',TARGET]).split(b'\0'):
        if not record: continue
        metadata,path=record.split(b'\t',1);mode,kind,oid,size=metadata.split()
        tree[path.decode('utf-8')]=dict(mode=mode.decode(),oid=oid.decode(),bytes=int(size))
    groups=[];current=[];total=0
    for name in changed:
        assert not Path(name).is_absolute() and '..' not in Path(name).parts
        item=dict(path=name,**tree.get(name,dict(mode='0',oid='0'*40,bytes=0)))
        if current and total+item['bytes']>8*1024*1024:
            groups.append(current);current=[];total=0
        current.append(item);total+=item['bytes']
    if current: groups.append(current)
    run(['read-tree',BASE],alt=True);parent=BASE;commits=[]
    for number,group in enumerate(groups,1):
        payload=b''.join(f"{e['mode']} {e['oid']}\t{e['path']}\0".encode('utf-8') for e in group)
        run(['update-index','-z','--index-info'],input=payload,alt=True)
        tree_oid=run(['write-tree'],alt=True).decode().strip()
        message=f'Recovery transport batch {number}/{len(groups)} for checkpoint {TARGET[:7]}\n\nPartial backup transport only; exact final checkpoint tree is the completion criterion. Original main history is unchanged.\n'.encode()
        oid=run(['commit-tree',tree_oid,'-p',parent],input=message).decode().strip()
        commits.append(dict(number=number,oid=oid,tree=tree_oid,fileCount=len(group),rawBytes=sum(e['bytes'] for e in group)))
        parent=oid
    target_tree=run(['rev-parse',TARGET+'^{tree}']).decode().strip()
    assert commits[-1]['tree']==target_tree
    run(['update-ref',REF,parent,'0'*40])
    data=dict(recordedAt=stamp(),base=BASE,target=TARGET,targetTree=target_tree,backupRef=REF,
        commits=commits,pushedBatches=0,complete=False,originalMainHistoryChanged=False)
    save(data)
print({'smallBackupBatches':len(data['commits']),'alreadyPushed':data['pushedBatches'],'originalCheckpoint':TARGET},flush=True)
for commit in data['commits'][data['pushedBatches']:]:
    log=push(commit['oid'],REF,f'batch-{commit["number"]:02d}')
    data['pushedBatches']=commit['number'];data['latestPushedBackupCommit']=commit['oid'];data['lastPushLog']=log;save(data)
    print({'backupBatchPushed':commit['number'],'total':len(data['commits']),'rawBytes':commit['rawBytes'],'backupCommit':commit['oid']},flush=True)
assert run(['rev-parse',data['commits'][-1]['oid']+'^{tree}']).decode().strip()==data['targetTree']
data['mainPushLog']=push(TARGET,'refs/heads/main','original-checkpoint-to-main')
remote=run([*CONFIG,'ls-remote','origin','refs/heads/main']).decode().strip().split()[0]
assert remote==TARGET
assert hashlib.sha256(run(['ls-files','--stage','-z'])).hexdigest()==main_index_before
data.update(complete=True,completedAt=stamp(),remoteMainSha=remote,mainIndexUnchanged=True,forcePushUsed=False)
save(data)
print({'checkpointPushVerified':remote,'backupRef':REF,'backupFinalTreeEqualsCheckpoint':True,'mainIndexUnchanged':True},flush=True)
