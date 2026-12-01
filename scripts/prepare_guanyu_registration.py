"""Only derive a read-only boot-grid/registration plan from accepted Guan Yu sources."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1];EID='classic-sanguo-guanyu';REC='records/continuation-20261127';OUT=f'{REC}/guanyu-registration-plan.json'
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def main():
    assert not (ROOT/OUT).exists();c=read('animations/action-contract.json');e=next(x for x in c['entities'] if x['id']==EID);v=next(x for x in read('records/art-inventory.json')['items'] if x['id']=='master-'+EID);a=e['approvedMaster'];native=v['sourceDesignPath'];formal=v['formalOutputPath']
    assert e['masterStatus']=='accepted_master_identity' and v['artAcceptance']=='accepted' and a['userReview']['status']=='confirmed' and a['source']==native and a['file']==formal
    assert sha(native)==a['sourceSha256']=='53291fe8b3a49a31d49c4771a4347318b173aa89edd49069eba10ee8dabcb717' and sha(formal)==a['sha256']=='3a2a5956bb7a0385e836c1ada72660de7fba2dd00541944dfd0136a1a57608bc'
    for k in ['generationRecord','processingRecord','originalPackageManifest']:assert sha(a[k])==a[k+'Sha256']
    im=Image.open(ROOT/native);im.load();assert im.size==(1254,1254) and im.mode=='RGBA';alpha=im.getchannel('A');mask=alpha.point(lambda v:255 if v>8 else 0);feet=[]
    for side,box in [('viewer-left-boot',(350,1040,560,1240)),('viewer-right-boot',(650,1040,890,1240))]:
        b=mask.crop(box).getbbox();assert b;bottom=b[3]+box[1];band=mask.crop((box[0],bottom-7,box[2],bottom)).getbbox();assert band;feet.append(dict(side=side,region=list(box),visibleBBox=[b[0]+box[0],b[1]+box[1],b[2]+box[0],bottom],soleBottomYExclusive=bottom,bottom7pxSupportXProxy=box[0]+(band[0]+band[2])/2))
    clean=im.copy();clean.putalpha(alpha.point(lambda v:0 if v<=8 else v));bg=Image.new('RGBA',im.size,'#eee6d4');bg.alpha_composite(clean);grid=bg.convert('RGB').crop((260,1020,920,1245));d=ImageDraw.Draw(grid)
    for gx in range(260,921,20):d.line((gx-260,0,gx-260,224),fill='#91b4a3')
    for gy in range(1020,1246,20):d.line((0,gy-1020,659,gy-1020),fill='#91b4a3')
    for f in feet:
        xx=f['bottom7pxSupportXProxy']-260;yy=f['soleBottomYExclusive']-1021;d.line((xx-10,yy,xx+10,yy),fill='#ca3121',width=3);d.line((xx,yy-8,xx,yy+8),fill='#ca3121',width=3)
    file='qa/continuation-20261127/guanyu-master-foot-grid.png';grid.save(ROOT/file)
    report=dict(entityId=EID,entityName='关羽',recordedAt=datetime.now(timezone.utc).isoformat(),scope='Shared root measurement only, owned by idle/hurt group. Original classic180files unchanged; no global/index/Git mutation.',nativeMaster=dict(path=native,absolutePath=str(ROOT/native),sha256=sha(native)),formalApprovedMaster=dict(path=formal,absolutePath=str(ROOT/formal),sha256=sha(formal)),approvalEvidence=a['userReview']['evidence'],approvalEvidenceSha256=sha(a['userReview']['evidence']),batchApprovalReceipt='records/user-reviews/20261130/received-nine-classic-masters-reply.json',nativeCanvas=list(im.size),mode=im.mode,visibleAlphaAbove8BBox=list(mask.getbbox()),rawAlphaBBox=list(alpha.getbbox()),feet=feet,measurementMethod='Native alpha>8 bottom7px boot support in separate fixed ROIs. Long guandao shaft-end at viewer-leftx~310 is deliberately outside boot regions and never defines root baseline.',footGrid=file,footGridSha256=sha(file),actualNativeAndFormalViewed=True,sourceRootDecision='pending_actual_boot_grid_view',sourceScale=1,sourceOffset=[45,45],unityValidation='not_started',actionAcceptance='candidate_pending_user_review')
    (ROOT/OUT).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
