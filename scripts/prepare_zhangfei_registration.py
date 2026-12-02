"""Measure Zhang Fei's accepted native boots; no generation, shared state or Git."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1];EID='classic-sanguo-zhangfei';REC='records/continuation-20261127'
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def main():
 out=f'{REC}/zhangfei-registration-plan.json';assert not (ROOT/out).exists()
 c=read('animations/action-contract.json');e=next(x for x in c['entities'] if x['id']==EID);v=next(x for x in read('records/art-inventory.json')['items'] if x['id']=='master-'+EID);a=e['approvedMaster'];native=v['sourceDesignPath'];formal=v['formalOutputPath']
 assert e['masterStatus']=='accepted_master_identity' and v['artAcceptance']=='accepted' and a['userReview']['status']=='confirmed' and a['source']==native and a['file']==formal
 assert sha(native)==a['sourceSha256']=='6f459e03c5dabb880bbfb784f1e0d344f92f39ffd95324626bcc71fa850d96ac' and sha(formal)==a['sha256']=='2366cc0c47811c5e0124d49c9429722152ba4cf68be61423238afd6c911b6403'
 for k in ['generationRecord','processingRecord','originalPackageManifest']:assert sha(a[k])==a[k+'Sha256']
 im=Image.open(ROOT/native);im.load();assert im.size==(1254,1254) and im.mode=='RGBA';alpha=im.getchannel('A');mask=alpha.point(lambda v:255 if v>8 else 0);feet=[]
 for side,box in [('viewer-left-boot',(400,1140,565,1210)),('viewer-right-boot',(730,1140,930,1210))]:
  b=mask.crop(box).getbbox();assert b;bottom=b[3]+box[1];band=mask.crop((box[0],bottom-7,box[2],bottom)).getbbox();assert band;feet.append(dict(side=side,region=list(box),visibleLowerBootBBox=[b[0]+box[0],b[1]+box[1],b[2]+box[0],bottom],soleBottomYExclusive=bottom,bottom7pxSupportXProxy=box[0]+(band[0]+band[2])/2))
 clean=im.copy();clean.putalpha(alpha.point(lambda v:0 if v<=8 else v));bg=Image.new('RGBA',im.size,'#eee6d4');bg.alpha_composite(clean);grid=bg.convert('RGB').crop((340,1020,970,1220));d=ImageDraw.Draw(grid)
 for gx in range(340,971,20):d.line((gx-340,0,gx-340,199),fill='#91b4a3');d.text((gx-338,2),str(gx),fill='#123c36')
 for gy in range(1020,1221,20):d.line((0,gy-1020,629,gy-1020),fill='#91b4a3');d.text((2,gy-1018),str(gy),fill='#123c36')
 for f in feet:
  xx=f['bottom7pxSupportXProxy']-340;yy=f['soleBottomYExclusive']-1021;d.line((xx-10,yy,xx+10,yy),fill='#ca3121',width=3);d.line((xx,yy-8,xx,yy+8),fill='#ca3121',width=3)
 file='qa/continuation-20261127/zhangfei-master-foot-grid.png';grid.save(ROOT/file)
 report=dict(entityId=EID,entityName='张飞',recordedAt=datetime.now(timezone.utc).isoformat(),scope='Own idle/hurt registration only. Original classic package unchanged; no shared/index/Git writes.',nativeMaster=dict(path=native,absolutePath=str(ROOT/native),sha256=sha(native)),formalApprovedMaster=dict(path=formal,absolutePath=str(ROOT/formal),sha256=sha(formal)),approvalEvidence=a['userReview']['evidence'],approvalEvidenceSha256=sha(a['userReview']['evidence']),batchApprovalReceipt='records/user-reviews/20261130/received-nine-classic-masters-reply.json',nativeCanvas=list(im.size),mode=im.mode,visibleAlphaAbove8BBox=list(mask.getbbox()),rawAlphaBBox=list(alpha.getbbox()),feet=feet,measurementMethod='Native alpha>8 bottom7px support measured separately in ZhangFei lower-boot ROIs. Snake-spear gold/jade ferrule ends above left sole ROI and is excluded; no root copied from GuanYu.',footGrid=file,footGridSha256=sha(file),actualNativeAndFormalViewed=True,sourceRootDecision='pending_actual_boot_grid_view',sourceScale=1,sourceOffset=[45,45],unityValidation='not_started',actionAcceptance='candidate_pending_user_review')
 (ROOT/out).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
