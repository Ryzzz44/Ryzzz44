from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = 2
W, H = 1200*S, 280*S
PAL = {'K':(20,24,38),'L':(232,238,244),'M':(150,170,190),'G':(242,179,61),'g':(190,130,30),
       'R':(226,72,72),'r':(150,36,48),'B':(138,90,43),'P':(160,100,230),'p':(110,60,180),
       'C':(80,200,240),'c':(40,130,190),'N':(90,205,150),'n':(40,140,100),'W':(255,255,255)}
ICONS = {
'sword': """
..........KK
.........KLK
........KLMK
.......KLMK.
......KLMK..
..KK.KLMK...
..KGKLMK....
...KGMK.....
...KBGGK....
..KBK.KGK...
.KBK...KK...
.KK.........""",
'shield': """
.KKKKKKKKKK.
KccCCCCCCccK
KcCCCGGCCCcK
KcCCCGGCCCcK
KcCGGGGGGCcK
KcCGGGGGGCcK
KcCCCGGCCCcK
.KcCCGGCCcK.
.KccCCCCccK.
..KccCCccK..
...KKccKK...
.....KK.....""",
'potion': """
....KKKK....
....KBBK....
....KLLK....
...KLLLLK...
..KLPPPPLK..
.KPPWPPPPpK.
.KPWPPPPPpK.
.KPPPPPPPpK.
.KpPPPPPppK.
..KppppppK..
...KKKKKK...
............""",
'heart': """
............
..KKK..KKK..
.KRWRK KRRRK
KRWRRRKRRRrK
KRRRRRRRRRrK
KRRRRRRRRRrK
.KRRRRRRRrK.
..KRRRRRrK..
...KRRRrK...
....KRrK....
.....KK.....
............""",
'key': """
............
.KKKK.......
KGGGGK......
KGKKGK......
KGKKGKKKKKKK
KGGGGGGGGGGK
.KKKKKKKGKGK
.......KGKGK
.......KKKKK
............
............
............""",
'terminal': """
KKKKKKKKKKKK
KccccccccccK
KKKKKKKKKKKK
K..........K
K.N........K
K..N.......K
K...N......K
K..N.......K
K.N..NNNN..K
K..........K
KKKKKKKKKKKK
............""",
}
def icon(name, px):
    rows=[r.replace(' ','.') for r in ICONS[name].strip('\n').split('\n')]
    im=Image.new('RGBA',(12*px,12*px),(0,0,0,0)); d=ImageDraw.Draw(im)
    for y,row in enumerate(rows):
        for x,ch in enumerate(row[:12]):
            if ch in PAL: d.rectangle([x*px,y*px,x*px+px-1,y*px+py-1] if False else [x*px,y*px,(x+1)*px-1,(y+1)*px-1], fill=PAL[ch]+(255,))
    return im

def build(photo, logo, out):
    src=Image.open(photo).convert('RGB')
    # crop a wide band: sky + top floors of the building
    sw=src.width; band=int(sw*H/W)
    top=int(src.height*0.30)
    bg=src.crop((0,top,sw,top+band)).resize((W,H),Image.LANCZOS)
    # left-to-right navy scrim so text reads, photo shows on the right
    scrim=Image.new('RGBA',(W,H)); sd=ImageDraw.Draw(scrim)
    for x in range(W):
        t=x/W
        a=int(235*(1-t)**1.4 + 60)
        sd.line([(x,0),(x,H)], fill=(14,32,52,min(a,240)))
    img=Image.alpha_composite(bg.convert('RGBA'),scrim)
    d=ImageDraw.Draw(img)
    lg=Image.open(logo).convert('RGBA').resize((124*S,124*S),Image.LANCZOS)
    img.alpha_composite(lg,(52*S,(H-124*S)//2))
    fb=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf',56*S)
    fr=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf',22*S)
    d.text((200*S,82*S),"Samuel Ong Salado",font=fb,fill=(247,249,251))
    d.text((202*S,158*S),"BSIT student at CIT-U, Cebu City",font=fr,fill=(205,220,232))
    d.rounded_rectangle([202*S,200*S,250*S,204*S],radius=2*S,fill=(242,179,61))
    # inventory: 3x2 slots of pixel icons
    slot, gap, px = 66*S, 10*S, 4*S
    names=['sword','shield','potion','heart','key','terminal']
    x0 = W - 48*S - 3*slot - 2*gap; y0=(H-2*slot-gap)//2
    for i,n in enumerate(names):
        cx=x0+(i%3)*(slot+gap); cy=y0+(i//3)*(slot+gap)
        tile=Image.new('RGBA',(slot,slot)); td=ImageDraw.Draw(tile)
        td.rounded_rectangle([0,0,slot-1,slot-1],radius=8*S,fill=(14,32,52,190),outline=(255,255,255,70),width=S*2)
        img.alpha_composite(tile,(cx,cy))
        ic=icon(n,px); img.alpha_composite(ic,(cx+(slot-ic.width)//2, cy+(slot-ic.height)//2))
    mask=Image.new('L',(W,H),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,W-1,H-1],radius=16*S,fill=255)
    img.putalpha(mask)
    img.save(out,optimize=True)

import sys
# usage: python scripts/build_header.py assets/campus.png assets/citu-logo.png assets/header.png
build(sys.argv[1], sys.argv[2], sys.argv[3])
