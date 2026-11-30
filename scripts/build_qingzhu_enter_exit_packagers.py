"""Build separate fresh-candidate enter/exit packagers; read accepted attack machinery only."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
template=(ROOT/'scripts/package_qingzhu_attack_candidate.py').read_text(encoding='utf-8-sig')
for action,label,timing,event,at in [('enter','出场',[80,80,80,120,100,100],'custom:reveal',240),('exit','退场',[80,80,80,80,80,160],'custom:leave',400)]:
 dst=ROOT/f'scripts/package_qingzhu_{action}_candidate.py';assert not dst.exists()
 s=template.replace('attack',action).replace('Attack',action.title()).replace('普通攻击',label)
 a=s.index('IDLE_SOURCE = ');b=s.index('NATIVE = ',a)
 s=s[:a]+"ACCEPTED_GUARD = 'animations/collectible-f01-minion-02/front3q/attack/source/frame-06-v1.png'\n"+s[b:]
 s=s.replace('expected_paths = [NATIVE_MASTER, IDLE_SOURCE, HURT_SOURCE]','expected_paths = [NATIVE_MASTER, ACCEPTED_GUARD]')
 s=s.replace('native-master/idle01/hurt04 reference chain','native-master/accepted-attack06 reference chain')
 s=s.replace('"acceptedIdle01Hurt04InputsForEveryFrameVerified": True','"acceptedAttack06InputForEveryFrameVerified": True')
 s=s.replace('[100, 140, 70, 90, 100, 140]',str(timing)).replace('100/140/70/90/100/140ms','/'.join(str(x) for x in timing)+'ms')
 s=s.replace('[{"name": "hit", "atMs": 240}]',f'[{{"name": "{event}", "atMs": {at}}}]').replace('hit@240ms',f'{event}@{at}ms')
 s=s.replace('"contactSheet": rel(contact_path),','"contactSheet": rel(contact_path), "contactSheetSHA256": sha(contact_path),')
 s=s.replace('"contactSheet": rel(contact_path),\n','"contactSheet": rel(contact_path), "contactSheetSHA256": sha(contact_path),\n')
 assert 'STATUS = "candidate_pending_user_review"' in s and 'IDLE_SOURCE' not in s and 'HURT_SOURCE' not in s and '"name": "hit"' not in s
 dst.write_text(s,encoding='utf-8');print(dst)
