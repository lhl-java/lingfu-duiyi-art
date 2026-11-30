"""Build only Qingzhu attack packaging from established fixed-canvas packaging. No Git."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
dst=root/'scripts/package_qingzhu_attack_candidate.py';assert not dst.exists()
s=(root/'scripts/package_hero02_defeat_candidate.py').read_text(encoding='utf-8-sig')
s=s.replace('hero02','qingzhu-attack').replace('hero-02','collectible-f01-minion-02').replace('苏小铃','青竹剑客')
s=s.replace('DEFEAT','ATTACK').replace('defeat','attack').replace('Defeat','Attack').replace('战败','普通攻击')
s=s.replace('qingzhu-attack-attack','qingzhu-attack')
s=s.replace('qingzhu-attack-generation-plan-v2','qingzhu-attack-generation-plan-v1')
s=s.replace('collectible-f01-minion-02-attack-candidate.json','qingzhu-attack-candidate.json')
s=s.replace('f"qa/continuation-20261127/collectible-f01-minion-02-{action}-candidate.json"','"qa/continuation-20261127/qingzhu-attack-candidate.json"')
s=s.replace('[120, 120, 120, 120, 120, 120]','[100, 140, 70, 90, 100, 140]').replace('120/120/120/120/120/120ms','100/140/70/90/100/140ms')
s=s.replace('custom:attacked','hit').replace('"atMs": 480','"atMs": 240').replace('@480ms','@240ms')
# Exact accepted same-character reference set for every generation, no candidate01 input.
s=s.replace("FIRST_ATTACK_SOURCE = 'animations/collectible-f01-minion-02/front3q/attack/source/frame-01-v2.png'", "IDLE_SOURCE = 'animations/collectible-f01-minion-02/front3q/idle/source/frame-01-v1.png'\nHURT_SOURCE = 'animations/collectible-f01-minion-02/front3q/hurt/source/frame-04-v1.png'")
s=s.replace('expected_paths = [NATIVE_MASTER] if index == 1 else [NATIVE_MASTER, FIRST_ATTACK_SOURCE]', 'expected_paths = [NATIVE_MASTER, IDLE_SOURCE, HURT_SOURCE]')
s=s.replace('its own actual native-master/attack01 reference chain','the actual accepted native-master/idle01/hurt04 reference chain')
s=s.replace('"attack01ContinuityInputForFrames02To06Verified": True','"acceptedIdle01Hurt04InputsForEveryFrameVerified": True')
s=s.replace('双黄符持侧','双手握剑次序与单剑').replace('talisman ownership side','sword grip order and ownership')
s=s.replace('"timingMode": "variable_integer_frame_durations"','"timingMode": "variable_integer_frame_durations"')
s=s.replace('ms / pending user review','ms')
s=s.replace('    contact_path = previews / "contact-light-dark.png"', '    ImageDraw.Draw(contact).text((8, 2180), "Candidate pending user review / Unity not verified", fill="#eee6d4")\n    contact_path = previews / "contact-light-dark.png"')
needle='        require(min(margins) >= 4, f"Visible source clearance below4px requires redraw, not padding: frame{index}, margins={margins}")'
assert needle in s
s=s.replace(needle,needle+'\n        if min(margins) < 24:\n            warnings.append({"id": "source_requested24px_clearance_not_met", "frame": index, "visibleMarginsLTRBPixels": margins, "detail": "Actual native silhouette is complete but has less than the requested24px margin; retained without per-frame shrinking, crop or recentering."})')
assert 'FIRST_ATTACK_SOURCE' not in s and 'custom:' not in s and 'hero02' not in s and 'hero-02' not in s
dst.write_text(s,encoding='utf-8');print(dst)
