"""Record actual layout review and retain all missing native-art dependencies."""
from pathlib import Path
from PIL import Image
from continue_card_production import ROOT,read,write,rel,sha,stamp
from ui_batch_tools import rank_variant

inv=read(ROOT/'records/art-inventory.json');rows={x['id']:x for x in inv['items']};valid_states={v['id'] for x in inv['items'] for v in x['variants']};results=[]
batches=[('collection','records/ui-collection-state-production.json'),('account','records/ui-account-state-production.json'),('support','records/ui-support-state-production.json'),('play-entry','records/ui-play-entry-state-production.json'),('battle-design','records/ui-battle-design-state-production.json')]
board=['board-01-background','board-01-table','board-01-foreground','board-01-props']
def required_art(sid,state):
    ids=[]
    ids+= {'ui-001':['scene-01'],'ui-002':['scene-03'],'ui-004':['scene-01'],'ui-008':['scene-02'],'ui-019':['scene-03'],
      'ui-026':['scene-06'],'ui-027':['scene-04']+[f'lesson-prop-{n:02d}' for n in range(1,7)],
      'ui-033':['scene-05','pack-01'],'ui-039':[f'rank-{n:02d}' for n in range(1,7)]}.get(sid,[])
    # stage_detail uses the first lesson except for the locked second lesson.
    # Dependencies follow the actual composition, not the full tutorial roster.
    if sid=='ui-028':ids+=['master-enemy-02' if state=='locked' else 'master-enemy-01']
    if sid in ['ui-021','ui-022','ui-023','ui-024','ui-048']:ids+=board
    if sid=='ui-026' and state in ['rank_up','rank_down']:ids+=['rank-03' if state=='rank_up' else 'rank-02']
    if sid in ['ui-030','ui-031'] or sid=='ui-029' and state not in ['empty','error'] or sid=='ui-032' and state!='empty':ids+=['pack-01']
    empty={('ui-010','search_empty'):'empty-06',('ui-010','error'):'empty-08',('ui-014','empty'):'empty-02',
      ('ui-035','empty'):'empty-05',('ui-040','empty'):'empty-04',('ui-040','search_empty'):'empty-06',('ui-044','empty'):'empty-03',
      ('ui-047','no_results'):'empty-06',('ui-003','error'):'empty-08',('ui-038','error'):'empty-08',('ui-029','error'):'empty-08',
      ('ui-017','locked'):'empty-07',('ui-037','locked'):'empty-07'}
    if (sid,state) in empty:ids.append(empty[(sid,state)])
    return list(dict.fromkeys(rows[r]['id'] for r in ids))

# Resolve entity-based master IDs from actual existing inventory, never invent paths.
for key in ['enemy-05-master','enemy-06-master']:
    rows[key]=next(x for x in inv['items'] if x['category']=='character-master' and x['entityId']==key.removesuffix('-master'))
replacement_path=ROOT/'records/ui-native-replacements-accepted.json'
if not replacement_path.exists():write(replacement_path,{'schemaVersion':1,'reviews':{},'instruction':'After generating each missing native asset, actually adopt it into the UI, inspect the complete screen/state, then record screenSha256, dependencyHashes, reviewedAt and reviewNote here. Asset existence alone must never auto-complete a UI state.'})
replacement_reviews=read(replacement_path)['reviews']

def required_art_file(asset, sid, state):
    row=rows[asset]
    if row['category']=='badge':
        use=rank_variant(asset,sid,state)
        return ROOT/next(v['outputPath'] for v in row['variants'] if v['state']==use)
    return ROOT/row['formalOutputPath']

for batch,record_path in batches:
    production=read(ROOT/record_path)
    for output in production['outputs']:
        sid,state=output['id'].split('::');row=rows[sid];v=next(x for x in row['variants'] if x['id']==output['id']);file=ROOT/v['outputPath'];process=read(Path(str(file)+'.processing.json'));layout=read(file.with_suffix('.layout.json'))
        with Image.open(file) as im:im.verify()
        with Image.open(file) as im:canvas=list(im.size);mode=im.mode
        assert canvas==[1920,1080] and mode=='RGB' and sha(file)==process['sha256']==output['sha256']
        if process.get('layoutSha256'):assert process['layoutSha256']==sha(file.with_suffix('.layout.json'))
        for source in process['derivedFrom']:
            if sha(ROOT/source['path'])!=source['sha256']:raise ValueError('Stale UI source '+output['id']+' '+source['path'])
        for text in layout['textLayers']:
            x,y,w,h=text['rect']
            if min(x,y,w,h)<0 or x+w>1920.01 or y+h>1080.01:raise ValueError('Text out of canvas '+output['id']+' '+text['text'])
        for action in layout['actions']:
            target=action.get('nextDesignState')
            if target is not None and target not in valid_states:raise ValueError('Unknown UI target '+target)
        dependencies=required_art(sid,state);missing=[r for r in dependencies if rows[r]['artAcceptance']!='accepted']
        input_hashes={x['sha256'] for x in process['derivedFrom']}
        dependency_files={r:required_art_file(r,sid,state) for r in dependencies}
        dependency_hashes={r:sha(path) if path.is_file() else None for r,path in dependency_files.items()}
        unadopted=[r for r in dependencies if r not in missing and dependency_hashes[r] not in input_hashes]
        approval=replacement_reviews.get(output['id'],{})
        review_pending=bool(dependencies) and not (approval.get('screenSha256')==sha(file) and approval.get('dependencyHashes')==dependency_hashes and approval.get('reviewedAt') and approval.get('reviewNote'))
        accepted=not missing and not unadopted and not review_pending
        verdict='accepted' if accepted else 'in_review'
        output.update({'acceptance':verdict,'layoutAcceptance':'passed_actual_static_layout_review','uncompletedNativeArtDependencies':missing,'unadoptedNativeArtDependencies':unadopted,'nativeReplacementVisualReviewPending':review_pending})
        v.update({'production':'processed','artAcceptance':verdict,'layoutAcceptance':'accepted','actualCanvas':canvas,'actualOutputPath':rel(file),'formalFileExists':True,
          'sha256':sha(file),'mode':mode,'processingRecord':rel(file)+'.processing.json','layoutRecord':rel(file.with_suffix('.layout.json')),
          'qaEvidence':['qa/ui/state-layout-acceptance.json',f'qa/ui/{batch}/{sid}-states.jpg'],'nativeArtDependencies':dependencies,'uncompletedNativeArtDependencies':missing,'unadoptedNativeArtDependencies':unadopted,'nativeReplacementVisualReviewPending':review_pending,'unityValidation':'not_started'})
        process.update({'artAcceptance':'passed_static_UI_art_review_pending_unity' if accepted else 'layout_passed_pending_required_native_art',
          'layoutAcceptance':'passed_actual_static_layout_review','nativeArtDependencies':dependencies,'uncompletedNativeArtDependencies':missing,'unadoptedNativeArtDependencies':unadopted,'nativeReplacementVisualReviewPending':review_pending,
          'qaRecord':'qa/ui/state-layout-acceptance.json','doesNotCompleteAnimationFXOrScenes':True});write(Path(str(file)+'.processing.json'),process)
        write(Path(str(ROOT/process['sourceComposition'])+'.processing.json'),process)
        results.append({'id':v['id'],'file':rel(file),'sha256':sha(file),'layout':rel(file.with_suffix('.layout.json')),'layoutAcceptance':'accepted','artAcceptance':verdict,
          'nativeArtDependencies':dependencies,'uncompletedNativeArtDependencies':missing,'unadoptedNativeArtDependencies':unadopted,'nativeReplacementVisualReviewPending':review_pending,'businessLogicImplemented':False,'unityValidated':False})
    production.update({'artAcceptance':'see_per_state_native_art_dependencies','layoutAcceptance':'accepted_static_layouts','outputs':production['outputs']});write(ROOT/record_path,production)

ui_rows=[x for x in inv['items'] if x['category']=='ui-screen']
for row in ui_rows:
    assert all((ROOT/v['outputPath']).is_file() for v in row['variants'])
    missing=sorted({x for v in row['variants'] for x in v.get('uncompletedNativeArtDependencies',[])})
    row.update({'production':'processed','artAcceptance':'accepted' if all(v['artAcceptance']=='accepted' for v in row['variants']) else 'in_review',
      'layoutAcceptance':'accepted','sourceDesignPath':next(x['source'] for batch,rp in batches for x in read(ROOT/rp)['outputs'] if x['id']==row['variants'][0]['id']),
      'actualOutputCanvas':[1920,1080],'qaEvidence':['qa/ui/state-layout-acceptance.json'],'uncompletedNativeArtDependencies':missing,
      'gaps':(['待独立原画/场景补齐并替换当前设计中使用的图标/背景板：'+','.join(missing)] if missing else [])+['待Unity实际布局、输入、文字和业务接入验证'],
      'unityValidation':'not_started'})
    row['specification']['actualOutputCanvas']=[1920,1080]
write(ROOT/'records/art-inventory.json',inv)
report={'checkedAt':stamp(),'requiredScreens':len(ui_rows),'requiredStates':sum(len(x['variants']) for x in ui_rows),'observedScreens':len(ui_rows),'observedStates':len(results),
  'layoutAcceptedStates':len(results),'finalArtReadyScreens':sum(x['artAcceptance']=='accepted' for x in ui_rows),'finalArtReadyStates':sum(x['artAcceptance']=='accepted' for x in results),
  'allUIArtComplete':all(x['artAcceptance']=='accepted' for x in ui_rows),'allGameArtComplete':False,
  'technicalChecks':'PNG decode,1920x1080 RGB, exact output/source hashes, all text rectangles inside canvas, all named design-state targets exist.',
  'visualReview':'Actually viewed each system state contact sheet plus full-size collection/detail/craft/editor, product, secondary-player mulligan, mail error, resolution selector and battle states. Corrected patched main panels, card-window embedding, orphan lines, covered unit stats, blocked hero targeting, incorrect quest totals, ranking score/rank transitions, missing friend-request context, portrait framing and disabled confirmation states. Technical checks do not replace visual review.',
  'reviewLimit':'All files are static art/design compositions with separate controls/text/layouts. Dedicated missing scene, pack, rank and empty-state illustrations remain required. A key pose does not complete any animation or FX. No Unity implementation or gameplay validation occurred.',
  'states':results,'unityValidated':False}
write(ROOT/'qa/ui/state-layout-acceptance.json',report)
write(ROOT/'delivery/ui/screen-manifest.json',{'game':'灵符对弈','referenceCanvas':[1920,1080],'coordinateOrigin':'top-left','units':'pixels','screens':results,
  'textIndependentFromSkins':True,'allUIArtComplete':report['allUIArtComplete'],'allGameArtComplete':False,'unityValidated':False})
print({k:v for k,v in report.items() if k in ['requiredScreens','requiredStates','layoutAcceptedStates','finalArtReadyScreens','finalArtReadyStates','allUIArtComplete']})
