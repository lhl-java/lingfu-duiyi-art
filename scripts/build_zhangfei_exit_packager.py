"""Reuse established packaging mechanics; only creates new ZhangFei EXIT helper."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 s=(ROOT/'scripts/package_guanyu_attack_exit_candidate.py').read_text(encoding='utf-8').replace('guanyu','zhangfei').replace('GuanYu','ZhangFei').replace('关羽','张飞')
 s=s.replace(" 'attack':dict(name='攻击',durations=[100,140,70,90,100,140],phases=['ready','windup','strike','followthrough','retract','recover'],event=dict(name='hit',atMs=240),eventFrame=2),\n",'')
 s=s.replace("['lower','prepare','sidestep','farewell','collect','settle']","['lower','prepare','sidestep','nod','collect','settle']")
 s=s.replace('ANCHOR=[657,1270]','ANCHOR=[706,1232]').replace('[612,1225]','[661,1187]').replace('固定逻辑根[657,1270]','固定逻辑根[706,1232]')
 s=s.replace('prepare_zhangfei_attack_exit_native.py','prepare_zhangfei_exit_native.py').replace('package_zhangfei_attack_exit_candidate.py','package_zhangfei_exit_candidate.py').replace('record_zhangfei_attack_exit_observation.py','record_zhangfei_exit_observation.py').replace('verify_zhangfei_attack_exit_candidate.py','verify_zhangfei_exit_candidate.py')
 s=s.replace('(280,1040,580,1240)','(390,1140,590,1225)').replace('(620,1040,1050,1240)','(580,1120,1020,1225)')
 s=s.replace('guandao\'s far-left shaft','snake spear ferrule above the left lower-boot ROI').replace('Attack boots can change contour/position','Exit boots can change contour/position')
 s=s.replace("[(1225,'#c24938'),(1220,'#7964ad')]","[(1187,'#c24938'),(1180,'#7964ad')]")
 s=s.replace('requested20pxMarginSatisfied','requested24pxMarginSatisfied').replace('min(margins)>=20','min(margins)>=24').replace('native_visible_margin_below_requested20','native_visible_margin_below_requested24')
 s=s.replace('Fixed boot-only regions excluding far-left guandao finial.','Own exit lower-boot ROIs left39011405901225/right580112010201225 exclude spear ferrule above lower-left sole ROI; right ROI intentionally covers the actual collect-step foot rather than clipping it. Read-only actor root unchanged.')
 s=s.replace("if not mm['colorEncodingTagged']:warnings.append(dict(id='source_color_encoding_unverified',frame=f['frame'],value='Native has no ICC/sRGB tag; no verified sRGB claim.',files=[src]))", "if not mm['colorEncodingTagged']:warnings.append(dict(id='source_color_encoding_unverified',frame=f['frame'],value='Native has no ICC/sRGB tag; no verified sRGB claim.',threshold='Color encoding remains unverified; source bytes retained without color conversion.',files=[src]))\n  rb=mm['rawNonzeroAlphaBBox']\n  if min(rb[0],rb[1],1254-rb[2],1254-rb[3])==0:warnings.append(dict(id='faint_native_alpha_edge',frame=f['frame'],value=dict(rawNonzeroAlphaBBox=rb,alpha1To8Pixels=mm['alpha1To8Pixels'],visibleMargins=mm['visibleMarginsLTRBPx']),threshold='Only native alpha<=8 is uniformly cleared; visible alpha>8 must remain at least24px inside. Native source unchanged.',files=[src]))")
 s=s.replace("files=[src],note='Raw source retained.","files=[src],threshold='Visible alpha>8 must have at least24nativepx margin; never shrink or fit artwork.',note='Raw source retained.")
 s=s.replace(" blockers=[w for w in warnings if w.get('severity')=='release_blocker'];manifest", " warnings.append(dict(id='atlas_filtering_unverified',value='4080x2720 untrimmed3x2 atlas,8px outer padding,16px gaps,no extrusion.',threshold='Unity import/maxTextureSize/filtering/compression/runtime validation remains not_started.',files=[af]))\n blockers=[w for w in warnings if w.get('severity')=='release_blocker'];manifest")
 s=s.replace('具体原生边缘与连贯性问题见QA记录。透明留边不能补回原生画布外缺失部分。','具体脚步、体量、武器与衣纹连贯性问题见QA记录。')
 s=s.replace("'scripts/prepare_zhangfei_exit_native.py',f'scripts/capture_zhangfei_{action}_native.py'","'scripts/prepare_zhangfei_exit_native.py','scripts/build_zhangfei_exit_packager.py','scripts/build_zhangfei_exit_verifier.py',f'scripts/capture_zhangfei_{action}_native.py'")
 s=s.replace(".glob('zhangfei-attack-exit-*')", ".glob('zhangfei-exit-*')")
 s=s.replace("files=sorted(set(files));assert all((ROOT/f).is_file() for f in files)","files=sorted(set(files)-{ps['owned']});assert all((ROOT/f).is_file() for f in files)")
 s=s.replace('Only ZhangFei attack/exit own independent files.','Only NEW ZhangFei exit own independent files. Prior idle/hurt/registration and other actions frozen read only.')
 q=ROOT/'scripts/package_zhangfei_exit_candidate.py';assert not q.exists();q.write_text(s,encoding='utf-8');print(q)
if __name__=='__main__':main()
