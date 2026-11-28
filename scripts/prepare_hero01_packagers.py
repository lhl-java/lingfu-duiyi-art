"""Adapt the existing project packagers to five concrete hero01 actions."""
import re, json
from review_batch_utils import ROOT, read

plan=read('records/continuation-20261127/hero01-action-generation-plan.json')['actions']
titles={'idle':'待机','cast':'施法','enter':'出场','victory':'胜利','defeat':'失败'}
for action,data in plan.items():
    base='idle' if action=='idle' else 'cast'
    text=(ROOT/f'scripts/package_hero02_{base}_candidate.py').read_text(encoding='utf-8-sig')
    text=text.replace('hero-02','hero-01').replace('苏小铃','沈青岚').replace('双符','木剑')
    text=text.replace(base,action).replace('施法',titles[action])
    text=re.sub(r'^DURATIONS = .*$', 'DURATIONS = '+repr(data['durations']),text,flags=re.M)
    text=re.sub(r'^PHASES = .*$', 'PHASES = '+repr([f['phase'] for f in data['frames']]),text,flags=re.M)
    if base=='cast':
        text=text.replace('[100,120,100,90,140,170]',json.dumps(data['durations'],separators=(',',':')))
        text=text.replace('100/120/100/90/140/170','/'.join(map(str,data['durations'])))
        text=text.replace('720',str(sum(data['durations'])))
        if action!='cast':
            text=re.sub(r'        "events": .*$', '        "events": [],',text,flags=re.M)
            text=re.sub(r'        "eventNote": .*$', '        "eventNote": "Physical '+action+' pose progression only; no gameplay event is asserted by this candidate.",',text,flags=re.M)
    target=ROOT/f'scripts/package_hero01_{action}_candidate.py'
    assert not target.exists(),str(target)
    target.write_text(text,encoding='utf-8')
print({'hero01PackagersPrepared':len(plan),'imagesGenerated':0,'newAcceptances':0})
