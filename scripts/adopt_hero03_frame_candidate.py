"""Record one actual host-generated pose after the specific inputs were viewed."""
import argparse, subprocess, sys
from pathlib import Path
from hero03_motion_plan import ROOT, read, write, sha, CONFIG, prompt_name, refs_name, source_name, record_source

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--action', choices=list(CONFIG), required=True)
parser.add_argument('--frame',type=int,required=True)
parser.add_argument('--version',type=int,default=1)
parser.add_argument('--source',required=True)
parser.add_argument('--call-id',required=True)
args=parser.parse_args()
assert 1 <= args.frame <= len(CONFIG[args.action]['phases'])
target=source_name(args.action,args.frame,args.version)
subprocess.run([sys.executable,'-B',str(ROOT/'scripts/adopt_builtin_candidate.py'),
    '--source',args.source,'--target',target,'--prompt',prompt_name(args.action,args.frame,args.version),
    '--call-id',args.call_id,'--references',refs_name(args.action,args.frame,args.version),'--transparent'],cwd=ROOT,check=True)
generation=read(target+'.generation.json')
generation.update(entityId='hero-03',actionId=args.action,frame=args.frame,
    phase=CONFIG[args.action]['phases'][args.frame-1],durationMs=CONFIG[args.action]['durations'][args.frame-1],
    motionSource='direct_ai_drawn_2d_keyframes',referenceObservation='All actual inputs were opened through view_image before this call; no GUI.')
assert generation['width']==generation['height']==1254 and generation['mode']=='RGBA'
for reference in generation['references']:
    assert reference['actuallyViewedBeforeCall'] and reference['actuallyAttached']
write(target+'.generation.json',generation)
record_source(args.action,args.frame,target)
print(dict(action=args.action,frame=args.frame,version=args.version,source=target,sha256=sha(target),accepted=False))
