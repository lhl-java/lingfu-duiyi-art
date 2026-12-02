"""Create own exit verification mechanics from six-frame project template."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 s=(ROOT/'scripts/verify_guanyu_enter_candidate.py').read_text(encoding='utf-8').replace('guanyu','zhangfei').replace('GuanYu','ZhangFei').replace('enter','exit')
 s=s.replace('DURATIONS = [80, 80, 80, 120, 100, 100]','DURATIONS = [80, 80, 80, 80, 80, 160]')
 s=s.replace('[657, 1270]','[706, 1232]').replace('[612, 1225]','[661, 1187]')
 s=s.replace("[{'name': 'custom:reveal', 'atMs': 240}]","[{'name': 'custom:leave', 'atMs': 400}]")
 s=s.replace('[0, 80, 160, 240, 360, 460]','[0, 80, 160, 240, 320, 400]').replace("['eventAtFrameIndex'] == 3","['eventAtFrameIndex'] == 5")
 s=s.replace("'t>=240'","'t>=400'").replace('-post-package-visual-observation.json','-delivery-observation.json')
 s=s.replace("'scripts/verify_zhangfei_exit_candidate.py'","'scripts/verify_zhangfei_exit_candidate.py'")
 s=s.replace("    print(json.dumps(dict(verification=PREFIX + '-final-verification.json'", """    warnings=animation['warnings']
    lines=['# 张飞退场候选：全部WARN原文','','每条保留发布QA中的id/value/threshold/files。共'+str(len(warnings))+'条，其中发布阻塞'+str(animation['releaseBlockerCount'])+'条。']
    for w in warnings:lines += ['', '```json',json.dumps(w,ensure_ascii=False,indent=2),'```']
    (ROOT/REC/'zhangfei-exit-warnings.md').write_text('\\n'.join(lines)+'\\n',encoding='utf-8')
    frozen=[]
    for oldaction in ['idle','hurt']:
        oldowned=read(REC+f'/zhangfei-{oldaction}-owned-files.json')
        for row in oldowned['files']:assert sha(row['path'])==row['sha256']
        frozen.append(dict(action=oldaction,allOldOwnedFileHashesUnchanged=True))
    report.update(frozenPriorPackages=frozen,releaseReady=False,releaseBlockerCount=animation['releaseBlockerCount'],warnings=warnings,minimumVisibleMarginPx=min(min(r['visibleMarginsLTRBPx']) for r in measure['frames'][1:]),allSixMarginsAtLeast24Px=all(min(r['visibleMarginsLTRBPx'])>=24 for r in measure['frames'][1:]),sourceAnchorTopLeft=[661,1187],anchorTopLeft=[706,1232],gitTouched=False,allGameArtComplete=False)
    write(PREFIX + '-final-verification.json', report)
    print(json.dumps(dict(verification=PREFIX + '-final-verification.json'""")
 q=ROOT/'scripts/verify_zhangfei_exit_candidate.py';assert not q.exists();q.write_text(s,encoding='utf-8');print(q)
if __name__=='__main__':main()
