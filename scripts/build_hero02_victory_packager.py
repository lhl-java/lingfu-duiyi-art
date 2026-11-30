"""Create the victory-only packager from the established reviewed attack packaging machinery."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
src=root/'scripts/package_hero02_attack_candidate.py'
dst=root/'scripts/package_hero02_victory_candidate.py'
assert not dst.exists(), 'Refuse overwrite'
s=src.read_text(encoding='utf-8-sig')
a=s.index('LEGACY_ATTACK_REFERENCES = ['); b=s.index('NATIVE = ',a)
s=s[:a]+"FIRST_VICTORY_SOURCE = 'animations/hero-02/front3q/victory/source/frame-01-v2.png'\n"+s[b:]
a=s.index('        expected_paths = LEGACY_ATTACK_REFERENCES');b=s.index('        identity_paths = ',a)
s=s[:a]+'''        expected_paths = [NATIVE_MASTER] if index == 1 else [NATIVE_MASTER, FIRST_VICTORY_SOURCE]
        require(normalized_paths([r['path'] for r in actual_refs]) == normalized_paths(expected_paths),
                f'Frame{index} must retain its own actual native-master/victory01 reference chain')
'''+s[b:]
s=s.replace('attack','victory').replace('Attack','Victory').replace('普通攻击','胜利')
s=s.replace('hero02-victory-continuation-plan.json','hero02-victory-generation-plan-v2.json')
s=s.replace('six real hero02 ordinary-weapon victory poses','six real hero02 victory poses')
s=s.replace('ordinary-weapon victory','victory').replace('ordinary victory','victory')
s=s.replace('[100, 140, 70, 90, 100, 140]','[120, 140, 160, 180, 180, 180]')
s=s.replace('timings must retain100/140/70/90/100/140ms','timings must retain120/140/160/180/180/180ms')
s=s.replace('[{"name": "hit", "atMs": 240}]','[{"name": "custom:victory_pose", "atMs": 640}]')
s=s.replace('hit@240ms','custom:victory_pose@640ms')
s=s.replace('"legacy01And02ReferencesPreserved": True, "newFramesFourActualInputsVerified": True,','"nativeMasterInputForEveryFrameVerified": True, "victory01ContinuityInputForFrames02To06Verified": True,')
s=s.replace('双符/法器持侧','双黄符持侧').replace('胜利与施法分别审核。','胜利为独立完整候选动作。')
s=s.replace('hand/weapon side','talisman ownership side')
s=s.replace('six real hero02 ordinary-weapon','six real hero02')
assert 'LEGACY_ATTACK' not in s and 'CONTINUATION_ATTACK' not in s
assert 'newFramesFourActualInputsVerified' not in s
dst.write_text(s,encoding='utf-8')
print(dst)
