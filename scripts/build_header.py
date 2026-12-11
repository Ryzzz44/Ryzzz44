# usage: python scripts/build_header.py assets/campus.png assets/citu-logo.png assets/header.gif
import math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S=2; W,H=1200*S,280*S
FB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'; FR='/usr/share/fonts/opentype/inter/Inter-Regular.otf'; FS='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
f=lambda p,s: ImageFont.truetype(p,s*S)

def base(photo, logo):
    src=Image.open(photo).convert('RGB'); sw=src.width; band=int(sw*H/W); top=int(src.height*0.30)
    bg=src.crop((0,top,sw,top+band)).resize((W,H),Image.LANCZOS).convert('RGBA')
    scrim=Image.new('RGBA',(W,H)); sd=ImageDraw.Draw(scrim)
    for x in range(W):
        t=x/W; sd.line([(x,0),(x,H)],fill=(14,32,52,min(240,int(235*(1-t)**1.4+60))))
    img=Image.alpha_composite(bg,scrim); d=ImageDraw.Draw(img)
    lg=Image.open(logo).convert('RGBA').resize((124*S,124*S),Image.LANCZOS); img.alpha_composite(lg,(52*S,(H-124*S)//2))
    d.text((200*S,82*S),"Samuel Ong Salado",font=f(FB,56),fill=(247,249,251))
    d.text((202*S,158*S),"BSIT student at CIT-U, Cebu City",font=f(FR,22),fill=(205,220,232))
    d.rounded_rectangle([202*S,200*S,250*S,204*S],radius=2*S,fill=(242,179,61))
    return img

SW,SH=112*S,232*S   # screen size
SLIDES=[
  dict(bg=(46,134,171),bg2=(19,41,61),kicker="Group project",title="DormSweet\nDorm",body="Find your safe space\nnear campus.",cta="View on GitHub"),
  dict(bg=(242,179,61),bg2=(160,100,20),kicker="Web app",title="QueueLess",body="Built with HTML.\nOpen source.",cta="View on GitHub",dark=True),
  dict(bg=(110,60,180),bg2=(40,20,80),kicker="Java",title="JavaFX\nProjects",body="Desktop apps from\nmy Java classes.",cta="View on GitHub"),
  dict(bg=(30,30,40),bg2=(70,80,100),kicker="Portfolio",title="See my\nwork",body="github.com/Ryzzz44",cta="Follow me"),
]
def slide(sd):
    im=Image.new('RGBA',(SW,SH)); d=ImageDraw.Draw(im)
    for y in range(SH):
        t=y/SH; c=tuple(int(sd['bg'][i]*(1-t)+sd['bg2'][i]*t) for i in range(3)); d.line([(0,y),(SW,y)],fill=c+(255,))
    ink=(20,24,38) if sd.get('dark') else (255,255,255)
    sub=(60,50,30) if sd.get('dark') else (220,230,240)
    d.text((10*S,30*S),"Ad · sponsored by me".replace(' · ',' – '),font=f(FR,7),fill=sub)
    d.text((10*S,56*S),sd['kicker'],font=f(FS,9),fill=sub)
    d.multiline_text((10*S,72*S),sd['title'],font=f(FB,16),fill=ink,spacing=2*S)
    d.multiline_text((10*S,128*S),sd['body'],font=f(FR,9),fill=sub,spacing=3*S)
    d.rounded_rectangle([10*S,190*S,SW-10*S,208*S],radius=9*S,fill=ink)
    tw=d.textlength(sd['cta'],font=f(FS,8))
    d.text(((SW-tw)/2,194*S),sd['cta'],font=f(FS,8),fill=sd['bg'] if not sd.get('dark') else (242,179,61))
    return im

SL=[slide(s) for s in SLIDES]
def screen(t):
    # t in [0,len) ; hold then slide
    n=len(SL); i=int(t)%n; frac=t-int(t)
    hold=0.78
    im=Image.new('RGBA',(SW,SH))
    if frac<hold: im.alpha_composite(SL[i]); return im
    p=(frac-hold)/(1-hold); p=1-(1-p)**4  # GSAP power3.out
    off=int(SW*p)
    im.alpha_composite(SL[i],(-off,0)); im.alpha_composite(SL[(i+1)%n],(SW-off,0)); return im

def phone(scr, k):
    B=7*S; PW,PH=SW+2*B,SH+2*B
    ph=Image.new('RGBA',(PW,PH)); d=ImageDraw.Draw(ph)
    d.rounded_rectangle([0,0,PW-1,PH-1],radius=22*S,fill=(22,24,30),outline=(90,98,112),width=S*2)
    m=Image.new('L',(SW,SH),0); ImageDraw.Draw(m).rounded_rectangle([0,0,SW-1,SH-1],radius=16*S,fill=255)
    ph.paste(scr,(B,B),m)
    d.ellipse([PW//2-4*S,B+6*S,PW//2+4*S,B+14*S],fill=(10,10,14))
    # pagination dots
    n=len(SL); cx=PW//2-(n-1)*6*S//2
    for j in range(n):
        d.ellipse([cx+j*6*S-2*S,PH-B-10*S,cx+j*6*S+2*S,PH-B-6*S],fill=(255,255,255,230 if j==k else 110))
    # glass sheen
    sheen=Image.new('RGBA',(PW,PH)); sd=ImageDraw.Draw(sheen)
    sd.polygon([(PW*0.55,0),(PW,0),(PW,PH*0.35)],fill=(255,255,255,28)); ph=Image.alpha_composite(ph,Image.composite(sheen,Image.new('RGBA',(PW,PH)),ph.split()[3]))
    ph=ph.rotate(-8,resample=Image.BICUBIC,expand=True); return ph.resize((int(ph.width*0.8),int(ph.height*0.8)),Image.LANCZOS)

def frames(photo,logo,N=96):
    bg=base(photo,logo); out=[]
    n=len(SL)
    for fi in range(N):
        t=fi/N*n
        ph_=fi/(N/2)%1; bob=-math.cos(2*math.pi*ph_)  # sine.inOut yoyo, like gsap.to(y, {yoyo:true, ease:'sine.inOut'})
        ph=phone(screen(t), int(t+0.22)%n if (t-int(t))>0.89 else int(t)%n)
        fr=bg.copy()
        cx=W-150*S; cy=H//2 + int(-7*S*bob)
        # shadow
        sh=Image.new('RGBA',(W,H)); ImageDraw.Draw(sh).ellipse([cx-50*S+int(8*S*bob),H-22*S,cx+50*S-int(8*S*bob),H-8*S],fill=(0,0,0,int(90+30*bob)))
        fr=Image.alpha_composite(fr,sh.filter(ImageFilter.GaussianBlur(6*S)))
        fr.alpha_composite(ph,(cx-ph.width//2, cy-ph.height//2+6*S))
        out.append(fr.resize((1200,280),Image.LANCZOS))
    return out

if __name__=='__main__':
    fs=frames(sys.argv[1],sys.argv[2])
    mask=Image.new('L',(1200,280),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,1199,279],radius=16,fill=255)
    pal=fs[0].convert('RGB').quantize(255,method=Image.MEDIANCUT)
    # add phone colors into palette by building from a montage
    mont=Image.new('RGB',(1200,280*4))
    for i,k in enumerate([0,18,36,54]): mont.paste(fs[k].convert('RGB'),(0,280*i))
    pal=mont.quantize(255,method=Image.MEDIANCUT)
    q=[]
    for fr in fs:
        p=fr.convert('RGB').quantize(palette=pal,dither=Image.Dither.NONE)
        # transparent corners -> index 255
        p.paste(255,mask=Image.eval(mask,lambda v:255-v))
        q.append(p)
    q[0].save(sys.argv[3],save_all=True,append_images=q[1:],duration=55,loop=0,optimize=False,transparency=255,disposal=1)
    fs[0].save('/tmp/phone_f0.png'); fs[60].save('/tmp/phone_f60.png')
