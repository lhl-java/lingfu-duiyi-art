"""Adapt packaging mechanics only to own ZhangFei native candidates, never images."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 s=(ROOT/'scripts/package_guanyu_idle_hurt_candidate.py').read_text(encoding='utf-8')
 s=s.replace('guanyu','zhangfei').replace('GuanYu','ZhangFei').replace('关羽','张飞')
 s=s.replace('ANCHOR=[657,1270]; SOURCE_ANCHOR=[612,1225]','ANCHOR=[706,1232]; SOURCE_ANCHOR=[661,1187]')
 s=s.replace('(350,1040,560,1240)','(400,1140,565,1210)').replace('(650,1040,890,1240)','(730,1140,930,1210)')
 s=s.replace("[(1225,'#c24938'),(1220,'#7964ad')]","[(1187,'#c24938'),(1180,'#7964ad')]")
 s=s.replace('Alpha>8 fixed boot-only ROIs left35010405601240/right65010408901240 deliberately exclude guandao shaft-endx310.','Alpha>8 own ZhangFei fixed lower-boot ROIs left40011405651210/right73011409301210 deliberately exclude snake-spear ferrule ending above1140.')
 s=s.replace('Own accepted ZhangFei boot-only proxiesx431/793 and soles1225/1220, excluding pole-endx310. Midpoint612/lowerboot1225 plus45padding gives6571270. Metadata never fits/moves artwork.','Own accepted ZhangFei boot-only proxiesx464/858 and soles1187/1180, excluding snake-spear ferrule above1140. Midpoint661/lowerboot1187 plus45padding gives7061232. Metadata never fits/moves artwork.')
 s=s.replace('右手屏左单把青龙刀与左手屏右腰侧归属、飘带/双流苏连续性','右手屏左单把丈八蛇矛与左手屏右腰侧归属、紫色头带/矛流苏和两根象牙白腰流苏连续性').replace('固定逻辑根[657,1270]','固定逻辑根[706,1232]')
 s=s.replace("'Begin logged before call; sameexec native bytecopy+generation+receipt before generatedImage.'","'Every call has actual pre-call and return records; idle01 recovered SAME retained result after hint-parser mismatch, remaining calls captured in same exec before generatedImage.'")
 s=s.replace("'scripts/zhangfei_idle_hurt_resume.py','scripts/package_zhangfei_idle_hurt_candidate.py'","'scripts/zhangfei_idle_hurt_resume.py','scripts/build_zhangfei_idle_hurt_packager.py','scripts/prepare_zhangfei_registration.py','scripts/package_zhangfei_idle_hurt_candidate.py'")
 s=s.replace("f'{REC}/zhangfei-idle-hurt-resume.json']","f'{REC}/zhangfei-idle-hurt-resume.json',f'{REC}/zhangfei-registration-plan.json','qa/continuation-20261127/zhangfei-master-foot-grid.png']")
 s=s.replace("'每一帧生成前实际以tools.view_image打开已验收同角色原生母图，并真实通过referenced_image_paths传入绝对路径。无参考拼图。模型、质量档未披露。'","'每一帧生成前实际以tools.view_image打开已验收同角色原生母图，并真实通过referenced_image_paths传入绝对路径。无参考拼图。模型、质量档未披露。待机01工具结果因路径解析不匹配在下一exec恢复同一原图，未重生，回执captureSameExec:false；余7帧同exec保存源图/生成记录/回执后展示。'")
 s=s.replace("f'{REC}/zhangfei-idle-hurt-final-audit.json','scripts/verify_zhangfei_idle_hurt_candidate.py'", "f'{REC}/zhangfei-idle-hurt-final-audit.json',f'{REC}/zhangfei-idle-hurt-warnings.md','qa/continuation-20261127/zhangfei-master-foot-grid.png.processing.json','scripts/verify_zhangfei_idle_hurt_candidate.py'")
 needle="    warnings.append(dict(id='atlas_filtering_unverified'"
 insert="""    write(x['output']+'/timing.json',dict(entityId=EID,actionId=action,frameCount=4,durationsMs=durations,frameStartsMs=[sum(durations[:i]) for i in range(4)],totalDurationMs=total,loop=loop,userReviewConfirmed=False,unityValidation='not_started'))
    write(x['output']+'/events.json',dict(entityId=EID,actionId=action,events=events,eventAtFrameIndex=2 if events else None,source='Existing action contract only; no gameplay semantics added',userReviewConfirmed=False,unityValidation='not_started'))
"""
 assert needle in s;s=s.replace(needle,insert+needle)
 q=ROOT/'scripts/package_zhangfei_idle_hurt_candidate.py';assert not q.exists();q.write_text(s,encoding='utf-8')
 print(q)
if __name__=='__main__':main()
