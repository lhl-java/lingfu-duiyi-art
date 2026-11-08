"""Preserve the original120 cards and add the omitted required system spell."""
from copy import deepcopy
from continue_card_production import ROOT,read,write,stamp
d=read(ROOT/'records/art-inventory.json');rid='card-system-compensation-01'
if not any(x['id']==rid for x in d['items']):
    row=deepcopy(next(x for x in d['items'] if x['id']=='card-collectible-neutral-spell-01'));cid='system-compensation-01'
    row.update({'id':rid,'name':'借气符','system':'battle_compensation','entityId':None,'basis':'existing_rules_assumption_missing_art_discovered_during_second_player_UI_review',
      'usage':'后手玩家换牌完成后获得的不可收集法术卡。不得用已有卡图替代未制作原画。','sourceDesignPath':None,
      'formalOutputPath':'delivery/cards/art/system-compensation-01.png','previewPath':'previews/cards/system-compensation-01.png',
      'production':'not_started','artAcceptance':'not_reviewed','sha256':None,'generationRecord':None,'generationRecords':[],
      'processingRecord':None,'qaEvidence':[],'actualOutputCanvas':None,'directions':[],'actions':[],
      'latestArtReview':None,
      'card':{'cardId':cid,'factionId':'neutral','type':'spell','collectible':False,'role':'system_compensation','costAssumption':0,
      'ruleAssumption':'本回合获得1点临时灵气。','notImplementedRules':True},
      'variants':[{'id':rid+'::default','state':'default','outputPath':'delivery/cards/art/system-compensation-01.png','production':'not_started','artAcceptance':'not_reviewed','unityValidation':'not_started','actualCanvas':None,'sha256':None,'generationRecord':None}],
      'gaps':['尚未生成独立借气符原画；内置生图额度恢复后制作','不得将其他灵符图复用冒充本项完成','待静态美术验收','待Unity下一阶段接入']})
    row['specification'].update({'actualNativeCanvas':None,'actualOutputCanvas':None});d['items'].append(row)
gap=next(x for x in d['items'] if x['id']==rid)
if gap['production']=='not_started':gap['latestArtReview']=None
row=next(x for x in d['items'] if x['id']=='ui-020')
if not any(v['state']=='second_player' for v in row['variants']):row['variants'].append({'id':'ui-020::second_player','state':'second_player','outputPath':'delivery/ui/screens/mulligan--second_player.png','production':'not_started','artAcceptance':'not_reviewed','unityValidation':'not_started','actualCanvas':None,'sha256':None,'generationRecord':None})
row['quantity']=len(row['variants']);d['summary'].update({'resourceRows':len(d['items']),'requiredVariantOutputs':sum(len(x['variants']) for x in d['items'])});d['updatedAt']=stamp();write(ROOT/'records/art-inventory.json',d)
c=read(ROOT/'config/content-scope.json');c['content_counts'].update({'initial_card_illustrations':120,'system_noncollectible_spell_cards':1,'unique_card_illustrations':121});c['scope_additions']=[x for x in c.get('scope_additions',[]) if x.get('id')!='system-compensation-01']+[{'id':'system-compensation-01','name':'借气符','reason':'规则假设早已要求后手补偿卡，原120张卡图漏列；新增1幅系统法术原画，不替换原有108+12内容。','produced':False}];write(ROOT/'config/content-scope.json',c)
write(ROOT/'records/compensation-card-gap.json',{'recordedAt':stamp(),'basis':'config/content-scope.json rules_assumptions.second_player_compensation_card','existing108Plus12Preserved':True,'newSystemSpellArtRequired':1,'production':'not_started_due_builtin_image_quota','allCardIllustrationsComplete':False})
print({'totalRows':len(d['items']),'totalVariants':d['summary']['requiredVariantOutputs'],'initialCardsAccepted':120,'systemSpellMissing':1})
