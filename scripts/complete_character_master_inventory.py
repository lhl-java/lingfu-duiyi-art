"""List every mother required by the existing81-entity action contract.

This adds missing inventory entries, not new game entities or produced pictures.
"""
from copy import deepcopy
from continue_card_production import ROOT,read,write,sha,stamp
d=read(ROOT/'records/art-inventory.json');contract=read(ROOT/'animations/action-contract.json');cards={x['card']['cardId']:x for x in d['items'] if x['category']=='card-art'}
masters={x['entityId']:x for x in d['items'] if x['category']=='character-master'};ids={x['id'] for x in d['items']};added=[]
template=next(x for x in d['items'] if x['category']=='character-master')
base_keys=['id','name','system','category','entityId','basis','evidence','quantity','usage','specification','sourceDesignPath','formalOutputPath','previewPath','production','artAcceptance','unityValidation','variants','directions','actions','gaps']
for entity in contract['entities']:
    eid=entity['id']
    if eid not in masters:
        card=cards[eid];rid='master-'+eid;path=f'delivery/characters/{eid}/master.png';row={k:deepcopy(template[k]) for k in base_keys if k in template}
        row.update({'id':rid,'name':card['name']+'·完整角色母图','system':'character_action_master','category':'character-master','entityId':eid,
          'basis':'required_by_existing_action_contract_previously_missing_from_static_inventory','evidence':['animations/action-contract.json','docs/standard-2d-animation-plan.md',card['id']],
          'quantity':1,'usage':'该实体全部2D动作的完整透明母图；卡图、框内肖像不能替代。','sourceDesignPath':None,'formalOutputPath':path,
          'previewPath':f'previews/characters/{eid}-master.png','production':'not_started','artAcceptance':'not_reviewed','unityValidation':'not_started',
          'variants':[{'id':rid+'::default','state':'default','outputPath':path,'production':'not_started','artAcceptance':'not_reviewed','unityValidation':'not_started','actualCanvas':None,'sha256':None,'generationRecord':None}],
          'directions':entity['viewIds'],'actions':list(entity['actions']),'gaps':['尚未生成独立完整透明母图','生成前实际查看卡图，确定全身、脸部、服饰、法器和持械侧','母图验收后才能制作该角色动作','待Unity下一阶段接入'],
          'referenceCardArt':{'assetId':card['id'],'file':card['formalOutputPath'],'sha256':sha(ROOT/card['formalOutputPath']),'relation':'identity_reference_only_not_character_master'},
          'isProducedByBattlefieldPortraitCrop':False})
        row['specification'].update({'requestedCanvas':[1344,1344],'actualNativeCanvas':None,'actualOutputCanvas':None,'alphaRequired':True,
          'nativeSourceMinimum':[1024,1024],'noUpscaleClaim':True,'exportCanvasMayUsePaddingWithoutUpscale':True})
        d['items'].append(row);masters[eid]=row;added.append(rid)
    master=masters[eid];entity['masterAssetId']=master['id'];entity['requiredMasterFile']=master['formalOutputPath']
    if master.get('basis')=='required_by_existing_action_contract_previously_missing_from_static_inventory' and master['artAcceptance']!='accepted':
        for key in ['actualNativeSourceCanvases','initialRecommendedCanvas','revision']:master['specification'].pop(key,None)
        master['specification']['basisNote']='既有81实体动作合同补列的未制作母图；目标画布1344，原生最少1024，实际生成尺寸尚未确认。'
    if eid in cards:
        entity['name']=cards[eid]['name'];entity['referenceCardArt']=master['referenceCardArt'];cards[eid]['relatedCharacterMasterAssetId']=master['id']
        if not entity.get('identity'):entity['identity']='以关联卡图中的身份为参考，独立完整透明母图尚未制作；全身细节须在母图阶段确认。'
    if entity.get('approvedMaster'):
        assert master['artAcceptance']=='accepted';assert sha(ROOT/entity['approvedMaster']['file'])==entity['approvedMaster']['sha256']
entities={x['id']:x for x in contract['entities']}
for action in contract['actions']:
    entity=entities[action['entityId']];action['entityName']=entity['name'];action['masterAssetId']=entity['masterAssetId']
    if entity.get('approvedMaster'):
        if not action.get('approvedMaster'):action['approvedMaster']=deepcopy(entity['approvedMaster'])
        action['blockers']=[b for b in action.get('blockers',[]) if b!='approved_character_master_missing']
contract['masterInventoryCoverage']='records/character-master-coverage.json'
contract['viewContractNote']='稳定viewId中的portrait沿用历史标识；当前标准2D路线仍须独立完整透明母图。卡框内肖像不能代替角色母图或动作。'
d['updatedAt']=stamp();write(ROOT/'records/art-inventory.json',d);contract['updatedAt']=stamp();write(ROOT/'animations/action-contract.json',contract)
coverage=[{'entityId':e['id'],'name':e['name'],'role':e['role'],'masterAssetId':masters[e['id']]['id'],'requiredMasterFile':masters[e['id']]['formalOutputPath'],
  'artAcceptance':masters[e['id']]['artAcceptance'],'formalFileExists':(ROOT/masters[e['id']]['formalOutputPath']).is_file(),'approvedForActions':bool(e.get('approvedMaster')),
  'directions':e['viewIds'],'requiredActions':e['actions'],'referenceCardArt':e.get('referenceCardArt')} for e in contract['entities']]
write(ROOT/'records/character-master-coverage.json',{'recordedAt':stamp(),'requiredEntities':len(coverage),'requiredMasters':len(coverage),'acceptedMasters':sum(x['approvedForActions'] for x in coverage),
  'unacceptedMasters':sum(not x['approvedForActions'] for x in coverage),'newInventoryRowsAddedThisRun':added,
  'gapRowsForExistingEntities':[x['id'] for x in d['items'] if x.get('basis')=='required_by_existing_action_contract_previously_missing_from_static_inventory'],
  'newCharactersAdded':0,'newImagesProduced':0,'entities':coverage})
print({'requiredMasters':len(coverage),'acceptedMasters':sum(x['approvedForActions'] for x in coverage),'addedMissingInventoryRows':len(added),'newImagesProduced':0,'requiredActionsUnchanged':len(contract['actions'])})
