"""Add discovered necessary screens, preserving all existing production data."""
from copy import deepcopy
from continue_card_production import ROOT,read,write,stamp
d=read(ROOT/'records/art-inventory.json');ids={x['id'] for x in d['items']}
added=[]
for rid,name,stem,states,reason in [
 ('ui-052','七日签到','signin',['available','claimable','claimed','missed','all_complete'],'内容范围已含seven_day_signin，原总清单遗漏独立整屏与领取状态。'),
 ('ui-053','卡组管理','deck_manage',['rename','invalid_name','copy','limit_reached','delete_confirm','deleted'],'卡组列表文案已包含重命名、复制及删除，补齐对应操作及异常状态图。')]:
    if rid in ids:continue
    template=deepcopy(next(x for x in d['items'] if x['id']=='ui-050'))
    path=f'delivery/ui/screens/{stem}.png'
    template.update({'id':rid,'name':name,'system':'signin' if rid=='ui-052' else 'deck_management','category':'ui-screen','entityId':None,
      'basis':'required_scope_gap_discovered_during_UI_flow_review','quantity':len(states),'usage':reason,'sourceDesignPath':None,
      'formalOutputPath':path,'previewPath':f'previews/ui/{rid}.png','production':'not_started','artAcceptance':'not_reviewed',
      'variants':[],'gaps':['待状态图制作及逐张美术验收','待Unity下一阶段接入验证']})
    template['specification'].update({'requestedCanvas':[1920,1080],'actualNativeCanvas':None,'alphaRequired':False})
    for state in states:template['variants'].append({'id':rid+'::'+state,'state':state,'outputPath':f'delivery/ui/screens/{stem}--{state}.png',
      'production':'not_started','artAcceptance':'not_reviewed','unityValidation':'not_started','actualCanvas':None,'sha256':None,'generationRecord':None})
    d['items'].append(template);added.append({'id':rid,'reason':reason,'requiredStates':states})
d['updatedAt']=stamp();d['summary'].update({'resourceRows':len(d['items']),'requiredVariantOutputs':sum(len(x['variants']) for x in d['items'])});write(ROOT/'records/art-inventory.json',d)
if added:write(ROOT/'records/ui-scope-gap-additions.json',{'recordedAt':stamp(),'added':added,'existingResourcesRemoved':False,'scopeReduced':False})
print({'newRows':len(added),'totalRows':len(d['items']),'totalVariants':d['summary']['requiredVariantOutputs']})
