"""Project-local candidate motion plan; never changes shared action acceptance."""
from pathlib import Path
from review_batch_utils import ROOT, read, write, sha, stamp

MASTER = 'delivery/characters/hero-03/master.png'
STATUS = 'candidate_pending_user_review'
CONFIG = {
 'idle': dict(name='待机', phases=['neutral','inhale','blink','settle'], durations=[500,420,180,500], loop=True, events=[]),
 'hurt': dict(name='受击', phases=['contact','recoil','brace','regain_guard'], durations=[70,90,100,140], loop=False, events=[dict(name='custom:recoil',atMs=160)]),
 'cast': dict(name='施法', phases=['prepare','gather','intensify','release','follow','settle'], durations=[100,120,100,90,140,170], loop=False, events=[dict(name='custom:cast',atMs=320)]),
 'enter': dict(name='出场', phases=['gather_stance','rise','reveal','open_gesture','settle','ready'], durations=[70,80,90,90,100,130], loop=False, events=[dict(name='custom:reveal',atMs=240)]),
 'attack': dict(name='普通攻击', phases=['ready','windup','strike','follow','recover','guard'], durations=[100,140,70,90,110,130], loop=False, events=[dict(name='hit',atMs=240)]),
 'victory': dict(name='胜利', phases=['notice','smile','cheer','lift','victory_pose','hold'], durations=[100,140,180,220,160,160], loop=False, events=[dict(name='custom:victory_pose',atMs=640)]),
 'defeat': dict(name='失败', phases=['reaction','sink','lower_gourd','bow','defeated','hold'], durations=[90,110,130,150,120,120], loop=False, events=[dict(name='custom:defeated',atMs=480)])
}

def prompt_name(action, frame, version=1):
    return f'prompts/continuation-20261127/hero-03-{action}/frame-{frame:02d}-{CONFIG[action]["phases"][frame-1]}-v{version}.txt'

def refs_name(action, frame, version=1):
    suffix = '' if version == 1 else f'-v{version}'
    return f'records/continuation-20261127/hero-03-{action}-frame-{frame:02d}{suffix}-reference-inputs.json'

def source_name(action, frame, version=1):
    return f'animations/hero-03/front3q/{action}/source/frame-{frame:02d}-v{version}.png'

def selected_sources():
    name='records/continuation-20261127/hero03-current-frame-sources.json'
    return read(name) if (ROOT/name).exists() else dict(entityId='hero-03', actions={})

def record_source(action, frame, name):
    data=selected_sources()
    data['actions'].setdefault(action,{})[str(frame)]=name
    data.update(recordedAt=stamp(), userReviewConfirmed=False)
    write('records/continuation-20261127/hero03-current-frame-sources.json',data)
