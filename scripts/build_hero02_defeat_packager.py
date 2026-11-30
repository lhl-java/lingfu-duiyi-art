"""Create defeat-only packaging from established victory machinery; no Git or generation."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
dst=root/'scripts/package_hero02_defeat_candidate.py'
assert not dst.exists(), 'Refuse overwrite'
s=(root/'scripts/package_hero02_victory_candidate.py').read_text(encoding='utf-8-sig')
s=s.replace('VICTORY','DEFEAT').replace('victory','defeat').replace('Victory','Defeat').replace('胜利','战败')
s=s.replace('[120, 140, 160, 180, 180, 180]','[120, 120, 120, 120, 120, 120]')
s=s.replace('120/140/160/180/180/180ms','120/120/120/120/120/120ms')
s=s.replace('custom:defeat_pose','custom:defeated').replace('"atMs": 640','"atMs": 480').replace('@640ms','@480ms')
assert 'victory' not in s and '640' not in s and 'custom:defeated' in s
dst.write_text(s,encoding='utf-8')
print(dst)
