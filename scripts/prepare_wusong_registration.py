"""Measure own accepted WuSong boots, excluding robe/sabre tips; no services/Git."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1];EID='classic-shuihu-wusong';REC='records/continuation-20261127'
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def main():
 out=f'{REC}/wusong-registration-plan.json';assert not (ROOT/out).exists();c=read('animations/action-contract.json');e=next(x for x in c['entities'] if x['id']==EID);a=e['approvedMaster'];v=next(x for x in read('records/art-inventory.json')['items'] if x['id']=='master-'+EID);native=v['sourceDesignPath'];formal=v['formalOutputPath']
 assert e['masterStatus']=='accepted_master_identity' and v['artAcceptance']=='accepted' and a['userReview']['status']=='confirmed' and a['source']==native and a['file']==formal
 assert sha(native)==a['sourceSha256']=='a4170ec838d07c51404961a875c64c5b5af7c0f7be1b4bcc6a293bf9d9c33b3f' and sha(formal)==a['sha256']=='bbdaf45487e90c26dbf2650168796f02a3397c31e17cb73f656c22acef1dd091'
 for k in ['generationRecord','processingRecord','originalPackageManifest']:assert sha(a[k])==a[k+'Sha256']
 im=Image.open(ROOT/native);im.load();assert im.mode=='RGBA' and im.size==(1254,1254);alpha=im.getchannel('A');mask=alpha.point(lambda x:255 if x>8 else 0);feet=[]
 for side,roi in [('viewer-left-boot',(320,1140,550,1240)),('viewer-right-boot',(700,1140,930,1240))]:
  b=mask.crop(roi).getbbox();assert b;sole=b[3]+roi[1];band=mask.crop((roi[0],sole-7,roi[2],sole)).getbbox();assert band;feet.append(dict(side=side,region=list(roi),lowerBootBBox=[b[0]+roi[0],b[1]+roi[1],b[2]+roi[0],sole],soleBottomYExclusive=sole,bottom7pxSupportXProxy=roi[0]+(band[0]+band[2])/2,bottom7pxSupportRange=[roi[0]+band[0],roi[0]+band[2]]))
 fixed=im.copy();fixed.putalpha(alpha.point(lambda x:0 if x<=8 else x));bg=Image.new('RGBA',im.size,'#eee6d4');bg.alpha_composite(fixed);crop=bg.convert('RGB').crop((280,1000,1000,1245));d=ImageDraw.Draw(crop)
 for gx in range(280,1001,20):d.line((gx-280,0,gx-280,244),fill='#91b4a3');d.text((gx-278,2),str(gx),fill='#123c36')
 for gy in range(1000,1246,20):d.line((0,gy-1000,719,gy-1000),fill='#91b4a3');d.text((2,gy-998),str(gy),fill='#123c36')
 for f in feet:
  x=f['bottom7pxSupportXProxy']-280;y=f['soleBottomYExclusive']-1001;d.line((x-10,y,x+10,y),fill='#c24938',width=3);d.line((x,y-8,x,y+8),fill='#c24938',width=3)
 grid='qa/continuation-20261127/wusong-master-boot-grid.png';crop.save(ROOT/grid)
 p=dict(entityId=EID,entityName='武松',recordedAt=datetime.now(timezone.utc).isoformat(),nativeMaster=dict(path=native,absolutePath=str(ROOT/native),sha256=sha(native)),formalApprovedMaster=dict(path=formal,absolutePath=str(ROOT/formal),sha256=sha(formal)),approvalEvidence=a['userReview']['evidence'],approvalEvidenceSha256=sha(a['userReview']['evidence']),nativeCanvas=list(im.size),mode=im.mode,visibleAlphaAbove8BBox=list(mask.getbbox()),rawAlphaBBox=list(alpha.getbbox()),feet=feet,measurementMethod='Independent own WuSong alpha>8 lower-boot ROIs and bottom7px sole support. Both sabre tips lie far outside boot ROIs and above these lower soles; green robe tails/ivory puffy trousers are not ground. No root copied from another actor.',bootGrid=grid,bootGridSha256=sha(grid),actualNativeAndFormalViewed=True,actualBootGridViewed=False,sourceRootDecision='pending_actual_native1to1_boot_grid_view',sourceOffset=[45,45],sourceScale=1,perFrameTransformsForbidden=True,identityObservation='Young heroic warm-fair face/brown eyes/thick brows/tiny moustache stubble; long shaggy dark-brown hair, green cloth gold-medallion headband/two right-flowing tails; sleeveless green gold-cloud vest/ivory scarf and puffy trousers/white forearm wraps/gold brown cuffs/large brown wooden neck beads/jade pendant/green tassels; TWO complete silver curved ring-pommel sabres, one in each own hand, right at viewer-left points down-left, left at viewer-right points down-right.',scope='Only own WuSong frozen actor registration for idle/hurt; original180classic files unchanged.',status='metadata_measurement_pending_grid_view',userReviewConfirmed=False,unityValidation='not_started')
 (ROOT/out).write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(p,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
