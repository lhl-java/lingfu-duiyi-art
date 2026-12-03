"""Freeze a file-based current action library; never accepts or regenerates art."""
import argparse
import hashlib
import json
import os
from datetime import datetime,timezone
from html import escape
from pathlib import Path
from PIL import Image
from review_batch_utils import ROOT,read,write,rel,sha,discover_pending

LABELS={'idle':'待机','enter':'出场','attack':'普通攻击','cast':'施法','hurt':'受击','victory':'胜利','defeat':'战败','exit':'退场'}

def normalize(name):
    value=str(name).replace('\\','/')
    path=(ROOT/value).resolve()
    assert path.is_relative_to(ROOT)
    return path

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version',required=True,type=int)
    args=parser.parse_args()
    assert args.version>0
    directory=ROOT/f'previews/continuation-20261127/character-action-library-v{args.version}'
    assert not directory.exists() or not any(directory.iterdir()),'Preserve previous snapshots'
    page=directory/'index.html'
    contract=read('animations/action-contract.json')
    pending={e['id']:e for e in discover_pending()['actions']}
    entities={}
    entries=[]
    def link(path):
        target=normalize(path)
        assert target.is_file(),str(target)
        return Path(os.path.relpath(target,directory)).as_posix()
    for action in contract['actions']:
        accepted=str(action.get('acceptanceStatus','')).startswith('passed_')
        candidate=pending.get(action['id'])
        proposed=(action.get('acceptedPackage') or {}).get('animation') or (candidate or {}).get('animation')
        if not proposed and accepted:
            proposed=rel(normalize(action['outputDirectory'])/'animation.json')
        manifest_path=normalize(proposed) if proposed else None
        produced=bool(manifest_path and manifest_path.is_file())
        assert not accepted or produced, f'Accepted package is missing: {action["id"]}'
        entity=entities.setdefault(action['entityId'],dict(id=action['entityId'],name=action.get('entityName',action['entityId']),actions=[]))
        entry=dict(id=action['id'],entityId=action['entityId'],entityName=entity['name'],actionId=action['actionId'],
            actionName=LABELS.get(action['actionId'],action['actionId']),produced=produced,
            status='accepted' if accepted else 'pending' if produced else 'unproduced')
        if produced:
            manifest=read(manifest_path)
            entry['releaseBlockerCount']=manifest.get('releaseBlockerCount',0)
            entry['requiresRevision']=not accepted and entry['releaseBlockerCount']>0
            assert manifest['entityId']==action['entityId'] and manifest.get('actionId',manifest.get('action'))==action['actionId']
            gifs=[]
            candidates=list(manifest_path.parent.rglob('*.gif'))
            if action.get('playbackPreview'):
                specified=normalize(action['playbackPreview'])
                if specified.is_file() and specified not in candidates:candidates.append(specified)
            for path in sorted(candidates):
                with Image.open(path) as image:
                    width,height=image.size
                gifs.append(dict(path=rel(path),src=link(rel(path)),sha256=sha(path),width=width,height=height,
                    name=('暗底' if 'dark' in path.name else '明底' if 'light' in path.name else '实速')+f' {width}px'))
            # Prefer native512 review GIFs; all remaining real files stay linked.
            gifs.sort(key=lambda item:(item['width']!=512,item['width']!=128,item['path']))
            assert gifs
            htmls=sorted(manifest_path.parent.rglob('index.html'))
            entry.update(manifest=rel(manifest_path),manifestSha256=sha(manifest_path),manifestHref=link(rel(manifest_path)),
                frameCount=manifest.get('frameCount',len(manifest.get('frames',[]))),
                durationMs=manifest.get('totalDurationMs',action.get('actualDurationMs')),
                loop=bool(manifest.get('loop',False)),gifs=gifs,
                playerHref=link(rel(htmls[0])) if htmls else None,
                qaHref=link(manifest['qaRecord']) if manifest.get('qaRecord') and normalize(manifest['qaRecord']).is_file() else None)
        entity['actions'].append(entry)
        entries.append(entry)
    counts=dict(required=len(entries),accepted=sum(e['status']=='accepted' for e in entries),
        completePackages=sum(e['produced'] for e in entries),pending=sum(e['status']=='pending' for e in entries),
        unproduced=sum(e['status']=='unproduced' for e in entries),
        blocked=sum(e.get('requiresRevision',False) for e in entries))
    assert counts['required']==counts['accepted']+counts['pending']+counts['unproduced']
    data=dict(recordedAt=datetime.now(timezone.utc).isoformat(),contract='animations/action-contract.json',
        contractSha256=sha(ROOT/'animations/action-contract.json'),counts=counts,entities=list(entities.values()),
        allGameArtComplete=False,unityValidation='not_started',scope='Existing complete action-art packages only; statuses follow exact human evidence. Missing actions are shown explicitly.')
    cards=[]
    for entity in entities.values():
        available=sum(a['produced'] for a in entity['actions'])
        buttons=[]
        for entry in entity['actions']:
            badge={'accepted':'已通过','pending':'待审核','unproduced':'未成包'}[entry['status']]
            if entry.get('requiresRevision'):badge='需返修（阻塞）'
            buttons.append(f'<button class="{entry["status"]}" data-id="{escape(entry["id"])}" '+('' if entry['produced'] else 'disabled')+f'>{escape(entry["actionName"])}<small>{badge}</small></button>')
        cards.append(f'<article data-produced="{available>0}"><h2>{escape(entity["name"])} <small>{available}/{len(entity["actions"])} 套已成包</small></h2><div class="actions">'+''.join(buttons)+'</div></article>')
    payload=json.dumps(data,ensure_ascii=False).replace('<','\\u003c')
    html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>角色动作库·当前制作进度</title><style>body{max-width:1380px;margin:auto;padding:24px;background:#eee6d4;color:#163e35;font:16px/1.7 system-ui}h1{font-size:30px}h2{font-size:21px}article,#viewer{background:#fffdf7;border:1px solid #c4ae7b;border-radius:10px;padding:16px;margin:16px 0}.actions{display:flex;flex-wrap:wrap;gap:10px}button{font:inherit;padding:9px 16px;border:1px solid #b6a478;background:#fffaf0;border-radius:8px;color:#163e35;cursor:pointer}button small{display:block;font-size:13px}.accepted{border-color:#38876a;background:#e2f1e8}.pending{border-color:#b88739;background:#fbefcd}.unproduced{opacity:.45;cursor:default}small{font-weight:normal}.pair{display:flex;gap:12px;flex-wrap:wrap}.pair img{width:min(512px,44vw);height:auto}a{color:#17634e}#viewer{position:sticky;top:0;z-index:1;box-shadow:0 4px 20px #163e3522}#viewer[hidden]{display:none}#links a{margin-right:16px}body.only-produced article[data-produced="False"]{display:none}</style><body class="only-produced"><h1>角色动作库 · 当前制作进度</h1><p>已通过 '''+str(counts['accepted'])+' / '+str(counts['required'])+' 套；完整包 '+str(counts['completePackages'])+' 套，其中未验收 '+str(counts['pending'])+' 套。尚无完整包 '+str(counts['unproduced'])+''' 套。美术通过按明确用户验收记录显示；整款游戏美术及Unity接入尚未完成。</p><p>每次仅加载选中的动作。GIF保持各包原速，供反复查看；单次播放请打开单套页面。绿色是已通过，黄色是完整待审，灰色尚无完整包，可能已有部分原画。</p><label><input id="only" type="checkbox" checked>只显示已有动作包的角色</label><section id="viewer" hidden><button id="close">关闭预览</button><h2 id="title"></h2><p id="timing"></p><div class="pair" id="images"></div><p id="links"></p></section>'''+''.join(cards)+'''<script type="application/json" id="data">'''+payload+'''</script><script>const library=JSON.parse(document.querySelector('#data').textContent),map=new Map(library.entities.flatMap(e=>e.actions).map(a=>[a.id,a]));document.querySelector('#only').onchange=e=>document.body.classList.toggle('only-produced',e.target.checked);document.querySelectorAll('[data-id]').forEach(button=>button.onclick=()=>{const a=map.get(button.dataset.id);if(!a.produced)return;document.querySelector('#viewer').hidden=false;document.querySelector('#title').textContent=a.entityName+' · '+a.actionName+' · '+(a.requiresRevision?'需返修（阻塞）':a.status==='accepted'?'已通过':'待审核');document.querySelector('#timing').textContent=a.frameCount+'帧 / '+a.durationMs+'ms / '+(a.loop?'循环动作':'单次动作（GIF预览重复）');const images=document.querySelector('#images');images.replaceChildren();const primary=a.gifs.filter(g=>g.width===512);(primary.length?primary.slice(0,2):a.gifs.slice(0,2)).forEach(g=>{const im=document.createElement('img');im.src=g.src;im.alt=a.entityName+a.actionName+g.name;images.append(im)});const links=document.querySelector('#links');links.replaceChildren();function add(label,href){if(!href)return;const link=document.createElement('a');link.textContent=label;link.href=href;link.target='_blank';links.append(link)}add('单套播放器/128像素',a.playerHref);add('时序与源链清单',a.manifestHref);add('QA与观察',a.qaHref);a.gifs.filter(g=>g.width===128).forEach(g=>add(g.name,g.src));});document.querySelector('#close').onclick=()=>{document.querySelector('#images').replaceChildren();document.querySelector('#viewer').hidden=true}</script></body></html>'''
    directory.mkdir(parents=True,exist_ok=True)
    page.write_text(html,encoding='utf-8')
    record=f'records/continuation-20261127/character-action-library-v{args.version}.json'
    write(record,dict(**data,page=rel(page),pageSha256=sha(page),newAcceptances=0))
    print(json.dumps(dict(page=rel(page),record=record,**counts,newAcceptances=0),ensure_ascii=False))

if __name__=='__main__':main()
