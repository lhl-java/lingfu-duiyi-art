"""Separate dynamic data intents from exact pre-rendered design navigation."""
from pathlib import Path
from continue_card_production import ROOT,read,write,rel,sha,stamp
records=[]
card_targets={'collectible-f01-minion-01':'ui-011::owned','collectible-f01-spell-01':'ui-011::spell_owned','collectible-f01-relic-01':'ui-011::relic_owned','token-01':'ui-011::token'}
for path in sorted((ROOT/'delivery/ui/screens').glob('*.layout.json')):
    d=read(path);sid=d['screenId'];cards=[x for x in d['layers'] if x['kind']=='card'];changes=[]
    for a in d['actions']:
        previous=a.get('nextDesignState');cid=None
        if '查看' in a['label']:
            hit=next((x for x in cards if x['rect']==a['rect']),None)
            if hit:cid=hit['cardId']
            elif a['label']=='查看详情' and cards:cid=cards[-1]['cardId']
        if cid and (previous or '').startswith('ui-011::'):
            a['dataBinding']={'intent':'inspect_card','selectedCardId':cid,'targetUITemplate':'ui-011','businessLogicImplemented':False}
            a['exampleTemplateState']=previous
            a['nextDesignState']=('ui-011::not_owned' if cid=='collectible-f01-minion-01' else None) if previous.endswith('not_owned') else card_targets.get(cid)
            changes.append({'label':a['label'],'cardId':cid,'exampleTemplateState':previous,'exactDesignJump':a['nextDesignState']})
        if sid=='ui-010' and a['label'] in ['剑修','符师','丹修','中立']:
            faction={'剑修':'f01','符师':'f02','丹修':'f03','中立':'neutral'}[a['label']];a['dataBinding']={'intent':'filter_faction','factionId':faction,'targetUITemplate':'ui-010','businessLogicImplemented':False};a['exampleTemplateState']='ui-010::filtered';a['nextDesignState']='ui-010::filtered' if faction=='f02' else None;changes.append({'label':a['label'],'factionId':faction,'exactDesignJump':a['nextDesignState']})
        if sid=='ui-029' and a['label'] in ['100 金币','300 金币','600 金币']:
            quantity={'100 金币':1,'300 金币':3,'600 金币':6}[a['label']];a['dataBinding']={'intent':'select_product','productId':'base_pack_bundle','packQuantity':quantity,'targetUITemplate':'ui-030','businessLogicImplemented':False};a['exampleTemplateState']='ui-030::available';a['nextDesignState']='ui-030::available' if quantity==1 else None
    d['dataBindingScope']='Dynamic selected objects and filters bind these independent text/image slots next stage. The static viewer navigates only exact pre-rendered examples, never silently substitutes another card or faction.'
    write(path,d);file=path.with_name(path.name.removesuffix('.layout.json')+'.png');process_path=Path(str(file)+'.processing.json');process=read(process_path);process['layoutSha256']=sha(path);write(process_path,process)
    if process.get('sourceComposition'):write(Path(str(ROOT/process['sourceComposition'])+'.processing.json'),process)
    if changes:records.append({'screen':sid,'state':d['state'],'layout':rel(path),'sha256':sha(path),'bindings':changes})
write(ROOT/'records/ui-data-bindings.json',{'recordedAt':stamp(),'records':records,'businessLogicImplemented':False,'purpose':'Prevent art-viewer template links from pretending to apply dynamic card/faction data.'})
print({'layoutsWithExplicitBindings':len(records),'gameplayImplemented':False})
