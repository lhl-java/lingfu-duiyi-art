"""Derive hurt-only pack/verify helpers, preserving shared idle/hurt tools unchanged."""
from pathlib import Path
import hashlib
ROOT=Path(__file__).resolve().parents[1]

def once(s,old,new):
    assert s.count(old)==1,(old,s.count(old))
    return s.replace(old,new,1)

base=ROOT/'scripts/package_linchong_idle_hurt_candidate.py'
s=base.read_text(encoding='utf-8')
s=once(s,"plan=f'records/continuation-20261127/linchong-{action}-native-plan.json'","plan='records/continuation-20261127/linchong-hurt-runtime-plan-v2.json'")
s=once(s,"for f in p['frames']:\n  files +=", "for old in p.get('supersededSources',[]):\n  files += [old['path'],old['generationRecord']]\n  og=read(old['generationRecord']);files += [og['prompt'],og['referenceInputRecord'],og['evidence']['receipt']]\n files += [p['sourceCaptureBirthPlan'],'scripts/capture_linchong_hurt_frame01_edit.py','scripts/derive_linchong_hurt_runtime_helpers.py']\n for f in p['frames']:\n  files +=")
s=once(s,"return [dict(path=f,sha256=sha(f)) for f in sorted(set(files))]", "for f in p['frames']:\n  g=read(f['source']+'.generation.json');files += [g['evidence']['receipt'],g['generationPlan']]\n  files += [rel(q) for q in (ROOT/'records/continuation-20261127').glob(f'linchong-hurt-native-frame-{f[\"frame\"]:02d}-v2-call*.json')]\n return [dict(path=f,sha256=sha(f)) for f in sorted(set(files))]")
s=once(s,"assert g['references']==ri['referenceImages'] and len(rr)==1 and rr[0]['path']==MASTER and rr[0]['sha256']==sha(MASTER) and rr[0]['actuallyViewedBeforeCall'] and rr[0]['actuallyAttached']", "assert g['references']==ri['referenceImages'] and len(rr) in [1,2] and rr[0]['path']==MASTER and rr[0]['sha256']==sha(MASTER)\n  assert all(r['actuallyViewedBeforeCall'] and r['actuallyAttached'] and sha(r['path'])==r['sha256'] and Path(r['absolutePath']).is_absolute() for r in rr)\n  assert sha(g['generationPlan'])==g['generationPlanSha256']\n  if len(rr)==2:assert action=='hurt' and f['frame']==1 and rr[1]['path']==f'animations/{EID}/front3q/hurt/source/frame-01-v1.png' and g['editTarget']==rr[1]\n  else:assert f['frame'] in [2,3,4]")
s=once(s,"referenced_image_paths=[str(ROOT/MASTER)]) and rc['captureSameExec']", "referenced_image_paths=[r['absolutePath'] for r in rr]) and rc['captureSameExec']")
s=once(s,'每帧均实际使用tools.view_image打开已验收林冲原生母图后，将同一绝对路径传入内置image_gen.imagegen。原图、回执、generation同exec保存。无拼图，未使用其他角色或动作候选作输入。模型和质量由宿主管理，未披露，记录null。','帧2/3/4实际打开已验收林冲原生母图并作为唯一输入；帧1-v2为唯一一次直枪纠正，实际打开同母图和本帧真实v1编辑目标并同时作为输入。五次builtin返回均同exec逐字节保存原图、generation和回执。帧1-v1弯杆稿保留且不进入runtime。无拼图、无其他角色或其他动作输入。模型和质量由宿主管理，未披露，记录null。')
old="f'- 参考图：`{f[\"references\"][0][\"absolutePath\"]}`',f'- 用途：{f[\"references\"][0][\"role\"]}','- 拼图：未使用。']"
new="]\n  for r in f['references']:lines += [f'- 参考图：`{r[\"absolutePath\"]}`',f'- 用途：{r[\"role\"]}']\n  lines += ['- 拼图：未使用。']"
s=once(s,old,new)
s=once(s,"r=f['references'][0];url=quote(os.path.relpath(ROOT/r['path'],page.parent).replace('\\\\','/'),safe='/');links.append(f'<li>成图{f[\"frame\"]} {f[\"phase\"]}<br><a href=\"{url}\">{html.escape(r[\"absolutePath\"])}</a><br>{html.escape(r[\"role\"])}</li>')", "for r in f['references']:\n   url=quote(os.path.relpath(ROOT/r['path'],page.parent).replace('\\\\','/'),safe='/');links.append(f'<li>成图{f[\"frame\"]} {f[\"phase\"]}<br><a href=\"{url}\">{html.escape(r[\"absolutePath\"])}</a><br>{html.escape(r[\"role\"])}</li>')")
s=once(s,"files=sorted(set(files));assert all((ROOT/f).is_file() for f in files)", "files += ['scripts/capture_linchong_hurt_frame01_edit.py','scripts/derive_linchong_hurt_runtime_helpers.py','scripts/package_linchong_hurt_candidate.py','scripts/verify_linchong_hurt_candidate.py','records/continuation-20261127/linchong-hurt-native-plan.json','records/continuation-20261127/linchong-hurt-runtime-plan-v2.json']\n files=sorted(set(files));assert all((ROOT/f).is_file() for f in files)")
s=once(s,"choices=list(SPECS)","choices=['hurt']")
s='"""Hurt-only runtime derivative; shared helper SHA256 '+hashlib.sha256(base.read_bytes()).hexdigest()+' unchanged."""\n'+s
target=ROOT/'scripts/package_linchong_hurt_candidate.py';assert not target.exists();compile(s,str(target),'exec');target.write_text(s,encoding='utf-8')

base=ROOT/'scripts/verify_linchong_idle_hurt_candidate.py';s=base.read_text(encoding='utf-8')
s=once(s,'from package_linchong_idle_hurt_candidate import','from package_linchong_hurt_candidate import')
s=once(s,"choices=['idle','hurt']","choices=['hurt']")
s=once(s,"len(g['references'])==1", "len(g['references']) in [1,2]")
s=once(s,"referenced_image_paths=[ref['absolutePath']])", "referenced_image_paths=[r['absolutePath'] for r in g['references']])\n  assert all(r['actuallyViewedBeforeCall'] and r['actuallyAttached'] and sha(r['path'])==r['sha256'] and Path(r['absolutePath']).is_absolute() for r in g['references'])\n  assert sha(g['generationPlan'])==g['generationPlanSha256']\n  if len(g['references'])==2:assert f['frame']==1 and g['editTarget']==g['references'][1] and g['references'][1]['path']==f'animations/classic-shuihu-linchong/front3q/hurt/source/frame-01-v1.png'\n  else:assert f['frame'] in [2,3,4]")
s='"""Hurt-only runtime verification derivative; shared verifier SHA256 '+hashlib.sha256(base.read_bytes()).hexdigest()+' unchanged."""\n'+s
target=ROOT/'scripts/verify_linchong_hurt_candidate.py';assert not target.exists();compile(s,str(target),'exec');target.write_text(s,encoding='utf-8')
print('Created hurt-only package and verify helpers; shared helpers unchanged.')
