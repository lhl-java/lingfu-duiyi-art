"""Audit existing UI geometry and mask algebra, without changing any production pixels."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageChops

ROOT=Path(__file__).resolve().parents[1]
REC='records/continuation-20261127'
QA='qa/continuation-20261127'
PREFLIGHT=f'{QA}/spring-ui-placement-preflight-v1.json'
ORNAMENT='delivery/ui/candidates/continuation-20261127/spring-ornaments/lantern-knot-v1-display-110x126.png'
MASK='delivery/ui/controls/mask_dim.png'

def sha(name):return hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
def read(name):return json.loads((ROOT/name).read_text(encoding='utf-8-sig'))
def write(name,data):
    p=ROOT/name;assert not p.exists(),'Preserve previous audit snapshots'
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def alpha_count(alpha,slot,rect):
    x,y,w,h=slot;xx,yy,ww,hh=rect
    left=max(x,xx);top=max(y,yy);right=min(x+w,xx+ww);bottom=min(y+h,yy+hh)
    if left>=right or top>=bottom:return 0
    # Pixel coverage is conservative around fractional rectangle boundaries.
    import math
    crop=alpha.crop((math.floor(left-x),math.floor(top-y),math.ceil(right-x),math.ceil(bottom-y)))
    return sum(crop.histogram()[1:])

def main():
    now=datetime.now(timezone.utc).isoformat()
    inputs={};errors=[]
    def capture(name):
        assert (ROOT/name).is_file(),name
        inputs.setdefault(name,sha(name));return inputs[name]
    for n in [PREFLIGHT,ORNAMENT,MASK,MASK+'.processing.json','scripts/ui_art_compositor.py',
        'scripts/ui_batch_tools.py','scripts/compose_account_ui.py','scripts/compose_battle_ui_designs.py',
        'scripts/audit_spring_ui_exception_layouts.py']:capture(n)
    pre=read(PREFLIGHT);assert len(pre['screens'])==248
    exceptions=[s for s in pre['screens'] if s['checks']['left_header_single']['overlaps']]
    assert len(exceptions)==83
    with Image.open(ROOT/ORNAMENT) as im:ornament=im.convert('RGBA')
    alpha=ornament.getchannel('A');assert ornament.size==(110,126)
    with Image.open(ROOT/MASK) as im:mask=im.convert('RGBA')
    assert mask.size==(16,16) and set(mask.getdata())=={(10,35,30,150)}
    mask_large=mask.resize(ornament.size,Image.Resampling.NEAREST)
    opaque=ornament.copy();opaque.putalpha(255)
    tinted=Image.alpha_composite(opaque,mask_large);tinted.putalpha(alpha)
    maxdiff=[0,0,0,0]
    for b in range(256):
        source=Image.new('RGBA',ornament.size,(b,b,b,255))
        reference=Image.alpha_composite(Image.alpha_composite(source,ornament),mask_large)
        proposed=Image.alpha_composite(Image.alpha_composite(source,mask_large),tinted)
        ext=ImageChops.difference(reference,proposed).getextrema()
        maxdiff=[max(old,e[1]) for old,e in zip(maxdiff,ext)]
    assert maxdiff==[1,1,1,0]
    states=[]
    for state in exceptions:
        layout_name=state['layout'];layout=read(layout_name)
        assert capture(layout_name)==state['layoutSha256'],layout_name
        capture(state['file']);process=state['file']+'.processing.json';capture(process)
        with Image.open(ROOT/state['file']) as im:
            assert im.size==(1920,1080)
            extrema=im.convert('RGBA').getchannel('A').getextrema()
            assert extrema==(255,255),state['id']
        masks=[i for i,layer in enumerate(layout['layers']) if layer.get('file')==MASK]
        modal=bool(masks)
        assert not modal or len(masks)==1,state['id']
        slot=[330,24,110,126] if modal else [20,150,110,126]
        overlaps=[];ignored_containers=[];postmask=[]
        for group in ['textLayers','actions','layers']:
            for i,item in enumerate(layout[group]):
                rect=item.get('actualPlacedRect',item.get('rect'))
                if not rect:continue
                count=alpha_count(alpha,slot,rect)
                if not count:continue
                evidence=dict(group=group,index=i,rect=rect,nonzeroOrnamentAlphaPixels=count,
                    label=item.get('text',item.get('label',item.get('file',item.get('id')))))
                if group=='layers' and item.get('file')==MASK:continue
                if group=='layers' and item.get('kind')=='control' and item.get('id') in {'ctrl-001','ctrl-002','ctrl-003','ctrl-004'}:
                    ignored_containers.append(evidence);continue
                overlaps.append(evidence)
        if modal:
            for i,item in enumerate(layout['layers'][masks[0]+1:],masks[0]+1):
                rect=item.get('actualPlacedRect',item.get('rect'))
                if rect and alpha_count(alpha,slot,rect):postmask.append(dict(index=i,rect=rect,file=item.get('file'),kind=item.get('kind')))
        if overlaps or postmask:errors.append(dict(id=state['id'],overlaps=overlaps,postMask=postmask))
        bbox=alpha.getbbox();visible=[slot[0]+bbox[0],slot[1]+bbox[1],slot[0]+bbox[2],slot[1]+bbox[3]]
        states.append(dict(id=state['id'],baseFile=state['file'],baseSha256=capture(state['file']),
            baseProcessingRecord=process,baseProcessingSha256=capture(process),layout=layout_name,
            layoutSha256=capture(layout_name),classification='one_constant_dim_mask' if modal else 'startup_update_login_paper_border',
            slotXYWH=slot,actualNonzeroAlphaBoundsXYXY=visible,actualAlphaExtrema=list(extrema),
            existingMaskLayerIndex=masks[0] if modal else None,
            placementMethod='insert_ornament_before_existing_dim_mask' if modal else 'composite_ornament_on_left_paper_border',
            bakedBaseFallback='constant_mask_rgb_mix_keep_original_ornament_alpha' if modal else None,
            fallbackRoundingDifferenceMaximumPerRGBChannel=1 if modal else 0,
            futureLayerOrder=['base_before_mask','ornament',MASK,'existing_post_mask_foreground'] if modal else ['unchanged_base','ornament'],
            textActionAndNonContainerArtOverlaps=overlaps,postMaskForegroundOverlaps=postmask,
            allowedContainerOverlaps=ignored_containers,
            fullScreenContinueHitRegionLeftUnobscured=(state['id']=='ui-001::default'),
            geometryStatus='ready_for_candidate_composition' if not overlaps and not postmask else 'blocked',
            visualReviewStatus='not_yet_composited_or_human_reviewed',newArtAcceptances=0))
    assert not errors,errors
    viewed=[
      ('delivery/ui/screens/craft--confirm.png','Paper dialog remains bright while header/background are dimmed. The proposed header slot is outside the modal foreground; a bright unmasked lantern there would break existing depth.'),
      ('delivery/ui/screens/startup.png','Left paper frame is clear below its upper jade pin. Source background and the whole-screen continue hit rectangle begin atx124; ornament nonzero alpha atx40..108 stays outside both.'),
      ('delivery/ui/screens/login.png','Logo and login panel are centered; left paper margin has no text, input, agreement checkbox or button in the proposed slot.'),
      ('delivery/ui/screens/updater--progress.png','Progress/percentage and logo stay in the center. Left margin placement is outside painted scenery and progress controls.'),
      ('delivery/ui/screens/battle--board_full.png','Actual battle art starts below the header and uses central own/opponent units, bottom hand, side panels. It is not one of the11 background-rectangle exceptions; header placement is above the play area. Current screenshot has7 own and2 opponent units, not a claimed14-unit engine test.')]
    actual_views=[]
    for name,observation in viewed:
        actual_views.append(dict(file=name,sha256=capture(name),actuallyViewed=True,tool='tools.view_image',observation=observation))
    for name,digest in inputs.items():assert sha(name)==digest,'Input changed during audit: '+name
    common=dict(recordedAt=now,preflight=PREFLIGHT,preflightSha256=inputs[PREFLIGHT],
        ornament=ORNAMENT,ornamentSha256=inputs[ORNAMENT],ornamentCanvas=[110,126],ornamentAlphaBounds=list(alpha.getbbox()),
        noGUI=True,noGeneration=True,noProductionPixelOrRegistryChanges=True,noGitOperations=True,
        newArtAcceptances=0,allGameArtComplete=False,unityValidation='not_started')
    mask_proof=dict(file=MASK,sha256=inputs[MASK],canvas=[16,16],uniqueRGBA=[[10,35,30,150]],
        actualSourceMethod='Screen.dim: NEAREST resize to1920x1080 followed by PIL alpha_composite',
        maskOpacityNumerator=150,maskOpacityDenominator=255,
        opaqueBaseAssumptionVerifiedForAll72States=True,
        preferredMethod='Insert the unchanged ornament below the existing technical_dim layer; preserve all later dialog layers.',
        fallbackForAlreadyBakedOpaqueBase=dict(rgbFormula='O_rgb_new = (105 * O_rgb + 150 * [10,35,30]) / 255',
            alphaFormula='O_alpha_new = O_alpha',
            composition='alpha_composite(already_dimmed_opaque_base, masked_rgb_ornament_with_original_alpha)',
            derivation='D=(1-m)S+mC; Dnew=(1-a)D+a((1-m)O+mC). Channel arithmetic applies to the existing encoded-byte PIL pipeline, not a claim of linear-light rendering.',
            warning='Reducing ornament alpha alone does not reproduce the mask color or opacity. A bright foreground overlay is incorrect.',
            inMemoryPILNumericalCheck=dict(backgroundLevelsTested=256,allActualOrnamentPixelsIncluded=True,
                perChannelMaximumDifference=maxdiff,
                result='Equivalent in real arithmetic; observed8-bit PIL rounding differs by at most1RGB level. Never claim bit-identical to a full before-mask redraw.')))
    summary=dict(totalUIStates=248,originalRectangleClearStates=165,exceptionStates=83,
        constantMaskStates=72,startupUpdateLoginStates=11,battleStatesAmongElevenBackgroundExceptions=0,
        readyForCandidateComposition=83,blocked=0,humanVisualPasses=0)
    plan=dict(schema='lingfu-duiyi.spring-ui-exception-placement-plan.v1',**common,summary=summary,
        maskRule=mask_proof,states=states,limitations=[
        'Ready refers to geometry and compositing method only; no new composed state is produced or approved here.',
        'Only5 representative existing base images were visually inspected. All83 layouts and alpha intersections were checked mechanically.',
        'Preserve original base acceptance and separate pending base dependencies from the new Spring theme review.',
        'No client, input routing, animation bounds or Unity runtime verification was performed.'])
    write(f'{REC}/spring-ui-exception-placement-plan-v1.json',plan)
    report=dict(schema='lingfu-duiyi.spring-ui-exception-layout-audit.v1',**common,summary=summary,maskProof=mask_proof,
        actuallyViewedImages=actual_views,plan=f'{REC}/spring-ui-exception-placement-plan-v1.json',
        planSha256=sha(f'{REC}/spring-ui-exception-placement-plan-v1.json'),errors=errors,
        inputFiles=[dict(path=n,sha256=digest) for n,digest in sorted(inputs.items())],
        inputFileCount=len(inputs),allInputsUnchangedDuringAudit=True)
    write(f'{QA}/spring-ui-exception-layout-audit-v1.json',report)
    text='''# 春节UI异常状态布局核验\n\n83个原矩形异常已逐状态检查：72个遮罩状态、11个启动/更新/登录状态；这11个不是战斗界面。全部有可进入候选合成的几何方案，未生成新整屏、未授予视觉通过。\n\n72个状态各有1张精确RGBA(10,35,30,150)遮罩。源码按NEAREST扩到1920×1080，再alpha_composite。原左标题槽[330,24,110,126]内没有后置弹窗/文字/操作/非容器图层；装饰应插在遮罩之前。已经压暗的平面底图可用同遮罩混合挂饰RGB，保留挂饰原alpha，再覆盖底图：Onew=(105·O+150·(10,35,30))/255。仅降低alpha不能等效。真实数计算等效；对全部实际挂饰像素和0..255背景逐通道做PIL核验，8bit舍入最多相差1档RGB，不声称逐像素完全相同。\n\n11个启动/更新/登录状态使用左纸框槽[20,150,110,126]。110×126挂饰真实非零alpha局部bounds[20,0,89,126]，全屏bounds[40,150,109,276]，完全位于背景和启动页整屏继续热区左边界x124之外；逐状态文字/操作/其他图像alpha交叠为0。\n\n实际查看5张底图：craft confirm、startup、login、updater progress、battle board_full。战斗图实为7己方加2对方，不作为14单位引擎验收。其他83状态的核验是布局与alpha几何检查，仍需逐状态新成图视觉审核。原图、原验收、全局清单与Git均未修改。\n\n详细逐状态位置、SHA和证据见同目录JSON及 records/continuation-20261127/spring-ui-exception-placement-plan-v1.json。\n'''
    p=ROOT/f'{QA}/spring-ui-exception-layout-audit-v1.md';assert not p.exists();p.write_text(text,encoding='utf-8')
    owned=[f'{REC}/spring-ui-exception-layout-task-v1.json',f'{REC}/spring-ui-exception-placement-plan-v1.json',
        f'{QA}/spring-ui-exception-layout-audit-v1.json',f'{QA}/spring-ui-exception-layout-audit-v1.md',
        'scripts/audit_spring_ui_exception_layouts.py']
    write(f'{REC}/spring-ui-exception-layout-owned-files-v1.json',dict(recordedAt=now,
        scope='Only this read-only geometry audit and proposed placement plan; no production images or shared registries.',
        files=[dict(path=n,sha256=sha(n),bytes=(ROOT/n).stat().st_size) for n in owned],
        selfExcluded=True,noGitOperations=True))
    print(json.dumps(dict(summary=summary,report=f'{QA}/spring-ui-exception-layout-audit-v1.json',
        plan=f'{REC}/spring-ui-exception-placement-plan-v1.json',inputFiles=len(inputs),max8bitDifference=maxdiff,
        ownedFiles=len(owned)+1),ensure_ascii=False))

if __name__=='__main__':main()
