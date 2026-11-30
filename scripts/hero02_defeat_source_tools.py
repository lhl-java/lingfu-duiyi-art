"""Local bookkeeping/diagnostic tools for hero02 defeat only. No image/API/Git generation."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, hashlib, json, shutil
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / 'records/continuation-20261127/hero02-defeat-generation-plan-v2.json'
PHASES = ['startle','droop','sink','crouch','bow','sad_hold']
MASTER = 'art/characters/hero-02-master-v1.png'
FIRST = 'animations/hero-02/front3q/defeat/source/frame-01-v2.png'
STATUS = 'candidate_pending_user_review'
def stamp(): return datetime.now(timezone.utc).isoformat()
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,v):
    p = Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def refs(i):
    values = [(MASTER,'已验收苏小铃原生母图；锁定道家Q版脸部、体型、配色、双黄符与原生持侧')]
    if i > 1: values.append((FIRST,'本次败退第1帧候选；仅约束镜头、角色实际尺寸、画布位置和服饰连续性，不继承姿势'))
    return [{'path':p,'absolutePath':str(ROOT/p),'sha256':sha(ROOT/p) if (ROOT/p).exists() else None,'role':r,'inputImageIndex':n} for n,(p,r) in enumerate(values,1)]
def prepare():
    frames=[]
    for i,phase in enumerate(PHASES,1):
        frames.append({'frame':i,'phase':phase,'source':f'animations/hero-02/front3q/defeat/source/frame-{i:02d}-v2.png','prompt':f'prompts/continuation-20261127/hero-02-defeat/frame-{i:02d}-{phase}-v2.txt','references':refs(i)})
    v={'recordedAt':stamp(),'entityId':'hero-02','master':'delivery/characters/hero-02/master.png','nativeIdentityMaster':MASTER,'scope':'Only hero02 defeat; original v1 prompts and other actions retained','motionSource':'direct_ai_drawn_2d_keyframes','tool':'image_gen.imagegen','route':'builtin','actualModel':None,'actualQuality':None,'artAcceptance':STATUS,'userReviewConfirmed':False,'contractSnapshot':{'id':'anim-hero-02-portrait-defeat','targetFrames':6,'targetDurationMs':720,'events':[{'name':'custom:defeated','atMs':480}],'motion':'直接绘制失落、法器下垂和终止姿态，亲切无血腥；消散特效另交付'},'actions':{'defeat':{'durationsMs':[120,120,120,120,120,120],'events':[{'name':'custom:defeated','atMs':480}],'frames':frames}}}
    write(PLAN,v); print(str(PLAN))
def adopt(i,generated):
    plan=json.loads(PLAN.read_text(encoding='utf-8-sig')); f=plan['actions']['defeat']['frames'][i-1]
    src=Path(generated).resolve(); dst=ROOT/f['source']
    assert src.is_file() and not dst.exists(), 'source must exist; refuse overwrite'
    im=Image.open(src); im.load(); assert im.mode=='RGBA' and im.size==(1254,1254),(im.mode,im.size)
    assert im.getchannel('A').getextrema()==(0,255),'real alpha required'
    dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,dst)
    assert sha(src)==sha(dst)
    rr=refs(i)
    for r in rr: r.update(actuallyViewedBeforeCall=True,actuallyAttached=True)
    p=ROOT/f['prompt']; prompt=p.read_text(encoding='utf-8-sig').strip()
    invocation={'prompt':prompt,'referenced_image_paths':[r['absolutePath'] for r in rr],'transparent_background':True}
    rec={'recordedAt':stamp(),'entityId':'hero-02','actionId':'defeat','frame':i,'phase':f['phase'],'file':f['source'],'absoluteSourcePath':str(dst),'sha256':sha(dst),'sourcePixelSha256':hashlib.sha256(im.tobytes()).hexdigest(),'nativeCanvas':list(im.size),'nativeMode':im.mode,'sourceOriginalToolOutput':str(src),'sourceOriginalToolOutputSha256':sha(src),'sourceCopiedWithoutModification':True,'motionSource':'direct_ai_drawn_2d_keyframes','tool':'image_gen.imagegen','route':'builtin','actualModel':None,'actualQuality':None,'prompt':f['prompt'],'promptSha256':sha(p),'references':rr,'submittedParameters':invocation,'successfulBuiltinCallsForThisSource':1,'networkAttempt':1,'artAcceptance':STATUS,'userReviewConfirmed':False}
    write(str(dst)+'.generation.json',rec)
    recordbase=ROOT/f'records/continuation-20261127/hero-02-defeat-frame-{i:02d}-v2'
    write(str(recordbase)+'-reference-inputs.json',{'frame':i,'phase':f['phase'],'source':f['source'],'references':rr,'referenceCollage':None,'referenceCollageOriginals':[]})
    write(str(recordbase)+'-invocation.json',{'recordedAt':rec['recordedAt'],'tool':'image_gen.imagegen','route':'builtin','actualModel':None,'actualQuality':None,'parameters':invocation,'networkAttempt':1,'result':'success','source':f['source'],'sourceSHA256':rec['sha256']})
    f['references']=rr; write(PLAN,plan)
    print(json.dumps({'source':str(dst),'sha256':rec['sha256'],'size':im.size,'mode':im.mode,'alphaBBox':im.getchannel('A').getbbox()},ensure_ascii=False))
def bootgrid():
    out=ROOT/'qa/continuation-20261127/hero-02-defeat-boot-grid.png'
    sheet=Image.new('RGB',(1500,900),'#123c36'); draw=ImageDraw.Draw(sheet)
    for i in range(1,7):
        im=Image.open(ROOT/f'animations/hero-02/front3q/defeat/source/frame-{i:02d}-v2.png').convert('RGBA')
        tile=Image.new('RGBA',(750,450),'#123c36'); tile.alpha_composite(im.crop((250,850,1000,1254)),(0,25))
        x=(i-1)%2*750;y=(i-1)//2*300
        tile=tile.resize((500,300),Image.Resampling.LANCZOS)
        x=(i-1)%3*500;y=(i-1)//3*450
        sheet.paste(tile.convert('RGB'),(x,y+35))
        draw.text((x+6,y+6),f'Frame{i}: source x250..1000 y850..1254; grid every50px',fill='white')
        for sx in range(250,1001,50):
            xx=x+(sx-250)*2/3; draw.line((xx,y+35,xx,y+321),fill='#48746f',width=1);draw.text((xx+2,y+325),str(sx),fill='white')
        for sy in range(850,1255,50):
            yy=y+35+(25+sy-850)*2/3;draw.line((x,yy,x+499,yy),fill='#48746f',width=1);draw.text((x+2,yy),str(sy),fill='white')
    out.parent.mkdir(parents=True,exist_ok=True);sheet.save(out); print(str(out))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('operation',choices=['prepare','adopt','bootgrid']);ap.add_argument('--frame',type=int);ap.add_argument('--generated');a=ap.parse_args()
    if a.operation=='prepare':prepare()
    elif a.operation=='adopt':adopt(a.frame,a.generated)
    else:bootgrid()
