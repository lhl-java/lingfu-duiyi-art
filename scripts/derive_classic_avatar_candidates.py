"""Create one static classic avatar from existing accepted native pixels only."""
import argparse,hashlib,json
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];PLAN='records/continuation-20261127/classic-avatars-v1-plan.json';REC='records/continuation-20261127/classic-avatars-v1'
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def stamp():return datetime.now(timezone.utc).isoformat()
def write(p,d):
 q=ROOT/p;q.parent.mkdir(parents=True,exist_ok=True);assert not q.exists();q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
 a=argparse.ArgumentParser();a.add_argument('entity');a.add_argument('--crop',type=int,nargs=4,required=True);a.add_argument('--note',required=True);v=a.parse_args();p=read(PLAN);r=next(x for x in p['rows'] if x['entityId']==v.entity)
 for k in ['acceptedMaster','nativeSource','sourceGenerationRecord']:assert sha(r[k]['path'])==r[k]['sha256']
 assert sha(p['reference']['path'])==p['reference']['sha256'];im=Image.open(ROOT/r['nativeSource']['path']);im.load();assert im.mode=='RGBA'
 x,y,w,h=v.crop;assert w==h and w>=512 and x>=0 and y>=0 and x+w<=im.width and y+h<=im.height
 viewed=[dict(**r['acceptedMaster'],role='Matching human-accepted full-body master actually viewed; identity/approval authority, not additional pixel input.'),dict(**r['nativeSource'],role='Matching native source actually viewed and the ONLY original pixel input for this crop.'),dict(**p['reference'],pixelInput=False)]
 view=dict(entityId=r['entityId'],recordedAt=stamp(),tool='tools.view_image',actuallyViewedImmediatelyBeforeDerivation=True,inputs=viewed,cropSelection='Manually selected after viewing original mother art; no face detection or generated replacement.',cropRectTopLeftXYWH=v.crop,identityRetentionNote=v.note,newImageGeneration=False,newAiCalls=0)
 write(f'{REC}/{r["entityId"]}-input-views.json',view)
 crop=im.crop((x,y,x+w,y+h));alpha=crop.getchannel('A');hist=alpha.histogram();crop.putalpha(alpha.point(lambda v:0 if v<=8 else v));d=r['outputDirectory'];outputs=[]
 for size in [512,128]:
  out=crop.convert('RGBa').resize((size,size),Image.Resampling.LANCZOS).convert('RGBA');file=d+('/avatar-512.png' if size==512 else '/avatar-128.png');q=ROOT/file;q.parent.mkdir(parents=True,exist_ok=True);assert not q.exists();out.save(q)
  side=dict(schema='lingfu-duiyi.classic-avatar-static-derivative.v1',entityId=r['entityId'],name=r['name'],file=file,absolutePath=str(q),sha256=sha(file),recordedAt=stamp(),operation='manual_square_native_crop_alpha_le8_cleanup_then_premultiplied_lanczos_uniform_downsample',artSource='existing_accepted_native_master_pixels',newImageGeneration=False,newAiCalls=0,actualModel=None,actualQuality=None,acceptedMaster=r['acceptedMaster'],nativeSource=r['nativeSource'],sourceGenerationRecord=r['sourceGenerationRecord'],sourceBridgeRecord=r['bridgeGenerationRecord'],existingMotherActualOriginalReferences=r['originalGenerationReferences'],originalReferencesDisclosure='These references were used for the already accepted source AI master. This static crop made no imagegen call and did not resubmit them.',allViewedInputsAbsolutePathsAndUses=viewed,soleOriginalPixelInputAbsolutePath=r['nativeSource']['absolutePath'],pixelInputCount=1,inputViewRecord=f'{REC}/{r["entityId"]}-input-views.json',cropRectTopLeftXYWH=v.crop,sourceNativeCanvas=list(im.size),outputCanvas=[size,size],scale=size/w,scaleXY=[size/w,size/w],resampler='Pillow premultiplied RGBa LANCZOS to RGBA',upscaled=False,stretched=False,mirrored=False,rotationDegrees=0,redrawnPixels=False,alphaStrategy='Uniform native crop alpha<=8 to0, RGB retained before downsampling; premultiplied RGBA downsample. No circle mask, matte, feathered vignette or opaque plate.',alphaLe8NativePixelsCleared=sum(hist[1:9]),intentionalCrop='Static UI head/bust viewport cuts lower body, chest and outer equipment where applicable. Complete signature weapon remains in accepted full-body master.',identityRetentionNote=v.note,pivotNormalizedBottomLeft=[0.5,0.5],pivotScope='static_UI_viewport_center_not_action_root',scope='One front3q static avatar; no new direction,3D,action,card,faction or rules.',artAcceptance='candidate_pending_user_review',status='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started')
  write(file+'.processing.json',side);outputs.append(dict(file=file,sha256=sha(file),size=size,scale=size/w))
 write(f'{REC}/{r["entityId"]}-derivation.json',dict(**view,outputs=outputs,acceptedMaster=r['acceptedMaster'],nativeSource=r['nativeSource'],artAcceptance='candidate_pending_user_review',userReviewConfirmed=False,unityValidation='not_started'))
 print(json.dumps(dict(entityId=r['entityId'],crop=v.crop,outputs=outputs),ensure_ascii=False))
if __name__=='__main__':main()
