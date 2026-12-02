"""Create NEW exit-v2 packager; never mutates historical v1 helpers/packages."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 s=(ROOT/'scripts/package_zhangfei_exit_candidate.py').read_text(encoding='utf-8')
 s=s.replace("prefix=f'qa/continuation-20261127/zhangfei-{action}'","prefix=f'qa/continuation-20261127/zhangfei-{action}-v2'")
 s=s.replace("plan=f'records/continuation-20261127/zhangfei-{action}-native-plan.json'","plan='records/continuation-20261127/zhangfei-exit-v2-selected-plan.json'")
 s=s.replace("output=f'delivery/animations/{EID}/front3q/{action}'","output=f'delivery/animations/{EID}/front3q/{action}-v2'")
 for key in ['reference-list.json','reference-list.md','owned-files.json']:
  s=s.replace('zhangfei-{action}-'+key,'zhangfei-{action}-v2-'+key)
 s=s.replace('review-zhangfei-{action}-items.json','review-zhangfei-{action}-v2-items.json')
 a=s.index('def protected(action):');b=s.index('def clean(im):',a)
 s=s[:a]+'''def protected(action):
 p=read(paths(action)['plan']);files=[paths(action)['plan'],p['sharedRootRegistration'],p['originalV1Plan'],'scripts/prepare_zhangfei_exit_v2_native.py','scripts/capture_zhangfei_exit_v2_native.py']
 for f in p['frames']:
  g=read(f['source']+'.generation.json');files += [f['source'],f['source']+'.generation.json',f['prompt'],f['referenceInputRecord'],g['evidence']['receipt']]
 return [dict(path=f,sha256=sha(f)) for f in sorted(set(files))]

'''+s[b:]
 s=s.replace("assert g['references']==ri['referenceImages'] and len(rr)==1 and rr[0]['path']==MASTER and rr[0]['sha256']==sha(MASTER) and rr[0]['actuallyViewedBeforeCall'] and rr[0]['actuallyAttached']", "assert g['references']==ri['referenceImages'] and len(rr)==(3 if f['frame']==5 else 1) and rr[0]['path']==MASTER and rr[0]['sha256']==sha(MASTER)\n  for ref in rr:assert ref['sha256']==sha(ref['path']) and ref['actuallyViewedBeforeCall'] and ref['actuallyAttached']\n  if f['frame']==5:assert [ref['path'] for ref in rr]==[MASTER,'animations/classic-sanguo-zhangfei/front3q/exit/source/frame-05-v1.png','animations/classic-sanguo-zhangfei/front3q/exit/source/frame-06-v1.png']")
 s=s.replace("referenced_image_paths=[str(ROOT/MASTER)]) and rc['captureSameExec']", "referenced_image_paths=[ref['absolutePath'] for ref in rr]) and rc['captureSameExec']")
 s=s.replace('原图、回执、generation同exec保存。无拼图，未使用其他角色或动作候选作输入。','原图、回执、generation同exec保存。仅第5帧新作v2纠错并实际附入05v1上半身与06v1靴位参考，其余5帧原成功源复用，逐图保留原实际输入。无拼图。')
 s=s.replace("f'- 参考图：`{f[\"references\"][0][\"absolutePath\"]}`',f'- 用途：{f[\"references\"][0][\"role\"]}','- 拼图：未使用。'", "'- 拼图：未使用。'\n  ]\n  for ref in f['references']:lines += [f'- 参考图：`{ref[\"absolutePath\"]}`',f'- 用途：{ref[\"role\"]}',f'- 实际输入SHA256：`{ref[\"sha256\"]}`'")
 s=s.replace("  r=f['references'][0];url=quote(os.path.relpath(ROOT/r['path'],page.parent).replace('\\\\','/'),safe='/');links.append(f'<li>成图{f[\"frame\"]} {f[\"phase\"]}<br><a href=\"{url}\">{html.escape(r[\"absolutePath\"])}</a><br>{html.escape(r[\"role\"])}</li>')", "  for r in f['references']:\n   url=quote(os.path.relpath(ROOT/r['path'],page.parent).replace('\\\\','/'),safe='/');links.append(f'<li>成图{f[\"frame\"]} {f[\"phase\"]}<br><a href=\"{url}\">{html.escape(r[\"absolutePath\"])}</a><br>{html.escape(r[\"role\"])}</li>')")
 s=s.replace("write(ps['qa'],report);write(ps['review'],dict(", "report.update(version=2,newNativeGenerations=1,reusedSuccessfulNativeFrames=[1,2,3,4,6],supersededHistoricalAnimation='delivery/animations/classic-sanguo-zhangfei/front3q/exit/animation.json')\n write(ps['qa'],report);write(ps['review'],dict(supersededReviewItems=[dict(item=dict(animation='delivery/animations/classic-sanguo-zhangfei/front3q/exit/animation.json'))],version=2,")
 s=s.replace("write(ps['output']+'/animation.json',manifest)","manifest.update(version=2,newNativeGenerations=1,reusedSuccessfulNativeFrames=[1,2,3,4,6],supersedesAnimation='delivery/animations/classic-sanguo-zhangfei/front3q/exit/animation.json')\n write(ps['output']+'/animation.json',manifest)")
 a=s.index('def owned(action):');b=s.index("if __name__=='__main__':",a)
 s=s[:a]+'''def owned(action):
 ps=paths(action);p=read(ps['plan']);f=p['frames'][4]
 files=['scripts/prepare_zhangfei_exit_v2_native.py','scripts/capture_zhangfei_exit_v2_native.py','scripts/build_zhangfei_exit_v2_packager.py','scripts/package_zhangfei_exit_v2_candidate.py','scripts/record_zhangfei_exit_v2_observation.py','scripts/verify_zhangfei_exit_v2_candidate.py',ps['plan'],ps['refs'],ps['refmd'],ps['review'],f['source'],f['source']+'.generation.json',f['prompt']]
 files += [rel(q) for q in (ROOT/ps['output']).rglob('*') if q.is_file()]
 for folder,pattern in [('qa/continuation-20261127','zhangfei-exit-v2-*'),('records/continuation-20261127','zhangfei-exit-v2-*')]:files += [rel(q) for q in (ROOT/folder).glob(pattern) if q.is_file()]
 files=sorted(set(files)-{ps['owned']});assert all((ROOT/q).is_file() for q in files)
 deps=[MASTER,FORMAL,p['sharedRootRegistration'],p['originalV1Plan'],'records/continuation-20261127/zhangfei-exit-owned-files.json','delivery/fonts/NotoSansSC-Variable.ttf']
 for row in p['reusedOriginalSuccessfulSources']:deps += [row['source'],row['generationRecord']]
 write(ps['owned'],dict(entityId=EID,actionId='exit',version=2,recordedAt=stamp(),scope='Only NEW exit-v2 files and05-v2 native/prompt/provenance. V1 historical package and prior successful sources are dependencies only.',fileCount=len(files),files=[dict(path=q,absolutePath=str(ROOT/q),sha256=sha(q),bytes=(ROOT/q).stat().st_size) for q in files],dependencies=[dict(path=q,sha256=sha(q)) for q in sorted(set(deps))],selfExcludedBecause='Manifest hash reported separately.',userReviewConfirmed=False,unityValidation='not_started'))
 print(json.dumps(dict(owned=ps['owned'],fileCount=len(files),sha256=sha(ps['owned']))))

'''+s[b:]
 q=ROOT/'scripts/package_zhangfei_exit_v2_candidate.py';assert not q.exists();q.write_text(s,encoding='utf-8');print(q)
if __name__=='__main__':main()
