# Draws our own simplified siren emblem (bold shapes) -> elements/shop_emblem.png
import math,sys
from PIL import Image,ImageDraw
S=4096;G=(0,94,61);W=(244,241,234)
im=Image.new('RGB',(S,S),G);d=ImageDraw.Draw(im)
def P(x,y):return (x*S,y*S)
def poly(pts,c=W):d.polygon([P(*p) for p in pts],fill=c)
def ell(cx,cy,rx,ry,c=W):d.ellipse([P(cx-rx,cy-ry),P(cx+rx,cy+ry)],fill=c)
def band(f,t0,t1,w,c=W,n=80):  # thick curve: f(t)->(x,y)
    for i in range(n+1):
        t=t0+(t1-t0)*i/n;x,y=f(t);ell(x,y,w/2,w/2,c)
ell(.5,.5,.485,.485,W);ell(.5,.5,.455,.455,G)            # ring
for s in (-1,1):                                          # mirrored halves
    X=lambda x:.5+s*x
    # tail: rises from bottom centre out and up to the side, fin on top
    tail=lambda t:(X(.10+.27*math.sin(t*math.pi/2)), .86-.44*t**1.15)
    band(tail,0,1,.085)
    fx,fy=tail(1)
    poly([(fx-s*.02,fy+.03),(X(.44),fy-.10),(X(.345),fy-.085),(X(.30),fy-.17),(X(.275),fy-.02),(fx-s*.05,fy+.05)])  # forked fin
    for k in (.3,.52,.74):                                 # scale cuts
        x,y=tail(k);d.line([P(x-.06,y-.012*s),P(x+.06,y+.012*s)],fill=G,width=int(.012*S))
    # two wavy hair streams beside the face, down to the chest
    for j,(x0,w) in enumerate(((.125,.06),(.215,.05))):
        hair=lambda t,x0=x0,j=j:(X(x0+.022*math.sin(t*math.pi*2.2+j)+.03*t), .30+.40*t)
        band(hair,0,1,w)
    # arm holding the tail
    band(lambda t:(X(.07+.19*t), .70-.10*t),0,1,.04)
# body, face, crown, star
poly([(.44,.60),(.56,.60),(.585,.88),(.415,.88)])
ell(.5,.415,.095,.125)
ell(.5,.30,.125,.05)                                       # hair cap
poly([(.38,.275),(.36,.155),(.435,.215),(.5,.13),(.565,.215),(.64,.155),(.62,.275)])
st=[];r1,r2=.052,.021
for i in range(10):
    a=-math.pi/2+i*math.pi/5;r=r1 if i%2==0 else r2;st.append((.5+r*math.cos(a),.10+r*math.sin(a)))
poly(st)
for s in (-1,1):ell(.5+s*.038,.405,.016,.009,G)            # eyes
d.rectangle([P(.494,.425),P(.506,.468)],fill=G)            # nose
# keep everything inside the ring
m=Image.new('L',(S,S),0);ImageDraw.Draw(m).ellipse([P(.5-.44,.5-.44),P(.5+.44,.5+.44)],fill=255)
base=Image.new('RGB',(S,S),G);bd=ImageDraw.Draw(base)
bd.ellipse([P(.015,.015),P(.985,.985)],fill=W);bd.ellipse([P(.045,.045),P(.955,.955)],fill=G)
out=Image.composite(im,base,m).resize((1024,1024),Image.LANCZOS)
out.save(sys.argv[1])
sheet=Image.new('RGB',(1024+120,1024),(128,128,128));sheet.paste(out,(0,0))
sheet.paste(out.resize((95,95),Image.LANCZOS),(1036,20));sheet.paste(out.resize((63,63),Image.LANCZOS),(1050,140))
sheet.resize((572,512)).save(sys.argv[2])
