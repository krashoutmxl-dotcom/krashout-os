import sys, subprocess, os, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
S='/home/claude/krashout-os/shop/'
FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',76)
FS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',44)
LOGO=Image.open(S+'logo/krashout-metal.png').convert('RGBA')
def cover(p,scale=1.12,fit=False):
    im=Image.open(p).convert('RGB')
    if fit:  # producto en fondo blanco: centrado sobre fondo
        bg=Image.new('RGB',(int(W*scale),int(H*scale)),im.getpixel((3,3)))
        r=min(bg.width*0.86/im.width, bg.height*0.6/im.height); im=im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
        bg.paste(im,((bg.width-im.width)//2,(bg.height-im.height)//2+80)); return bg
    tw,th=int(W*scale),int(H*scale); r=max(tw/im.width,th/im.height)
    im=im.resize((int(im.width*r)+1,int(im.height*r)+1),Image.LANCZOS)
    x=(im.width-tw)//2; y=(im.height-th)//2
    return im.crop((x,y,x+tw,y+th))
def kb(base,t,zin=True):
    s=1/1.12; z=(s+(1-s)*t) if zin else (1-(1-s)*t)
    cw,ch=int(base.width*z*1.0/1.0*(W/base.width)/ (W/base.width)) ,0
    cw=int(W/ (W/base.width) * (1/1.12) / (1/1.12) * (1/1.12) / (1/1.12)) # placeholder
    f=1.0+0.12*(t if zin else 1-t)   # zoom factor 1..1.12
    cw=int(base.width/f*1.0/ (base.width/W) * (base.width/W)) if False else int(W*1.12/f)
    ch=int(H*1.12/f); x=(base.width-cw)//2; y=(base.height-ch)//2
    return base.crop((x,y,x+cw,y+ch)).resize((W,H),Image.BILINEAR)
def caption(img,text,prog,y=360):
    d=ImageDraw.Draw(img); words=text.split(); k=min(len(words)-1,int(prog*len(words)))
    lines=[];cur=[]
    for i,w in enumerate(words):
        test=' '.join(x for x,_ in cur+[(w,i)])
        if cur and d.textlength(test,font=FB)>W-140: lines.append(cur); cur=[]
        cur.append((w,i))
    lines.append(cur)
    yy=y
    for ln in lines:
        lw=d.textlength(' '.join(w for w,_ in ln),font=FB); x=(W-lw)/2
        for w,i in ln:
            ww=d.textlength(w,font=FB)
            if i==k:
                d.rounded_rectangle((x-12,yy-6,x+ww+12,yy+92),10,fill=(210,38,26))
                d.text((x,yy),w,font=FB,fill=(255,255,255))
            elif i<=k:
                d.text((x,yy),w,font=FB,fill=(241,233,220),stroke_width=6,stroke_fill=(0,0,0))
            x+=ww+d.textlength(' ',font=FB)
        yy+=104
def tag(img):
    d=ImageDraw.Draw(img); t='@krashoutco'; d.text(((W-d.textlength(t,font=FS))/2,H-210),t,font=FS,fill=(255,255,255),stroke_width=4,stroke_fill=(0,0,0))
def endcard(t):
    img=Image.new('RGB',(W,H),(13,12,11)); lw=int(760*(0.92+0.08*min(1,t*3))); lg=LOGO.resize((lw,int(LOGO.height*lw/LOGO.width)),Image.LANCZOS)
    img.paste(lg,((W-lw)//2,(H-lg.height)//2-120),lg); d=ImageDraw.Draw(img)
    for i,(s,f) in enumerate([('Pide por WhatsApp',FB),('@krashoutco · link en bio',FS)]):
        tw=d.textlength(s,font=f); d.text(((W-tw)/2,H//2+180+i*110),s,font=f,fill=(240,240,240))
    return img
def render(spec,out):
    scenes=spec['scenes']; caps=spec['caps']; dur=sum(s['d'] for s in scenes)+1.8
    bases=[cover(s['img'],fit=s.get('fit',False)) for s in scenes]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',out+'.tmp.mp4'],stdin=subprocess.PIPE)
    n=int(dur*FPS)
    for f in range(n):
        t=f/FPS; acc=0; img=None
        for i,s in enumerate(scenes):
            if t<acc+s['d']:
                lt=(t-acc)/s['d']; img=kb(bases[i],lt,i%2==0)
                if t-acc<2/FPS and i>0: img=Image.blend(img,Image.new('RGB',(W,H),'white'),0.6)
                break
            acc+=s['d']
        if img is None: img=endcard((t-acc)/1.8)
        else:
            img=img.convert('RGB')
            for c in caps:
                if c[0]<=t<c[1]: caption(img,c[2],(t-c[0])/(c[1]-c[0])*1.6)
            tag(img)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()
    if p.returncode==0: os.replace(out+'.tmp.mp4',out)
if __name__=='__main__':
    specs=json.load(open(sys.argv[1]))
    for name in sys.argv[2:]:
        render(specs[name],f'/home/claude/reels/out/{name}.mp4'); print('ok',name)
