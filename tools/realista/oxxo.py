# Prepara lo de la tienda OXXO: logo.svg → oxxo.json (contornos, ancho 1) y texturas genéricas de productos y refrigeradores (sin marcas). Uso: python oxxo.py logo.svg carpeta
import sys,json,random
from svgelements import SVG,Path
from shapely.geometry import Polygon
from shapely.ops import unary_union
from PIL import Image,ImageDraw,ImageFilter
s,D=sys.argv[1:3]; o={}
for i,p in enumerate(e for e in SVG.parse(s).elements() if isinstance(e,Path)):
    if i==0: continue
    g=None
    for q in p.as_subpaths():
        q=Path(q); P=[]
        for z in q:
            n=type(z).__name__
            if n=='Move': continue
            P+=[(z.point(t/(1 if n in('Line','Close') else 14)).x,z.point(t/(1 if n in('Line','Close') else 14)).y) for t in range(1 if n in('Line','Close') else 14)]
        if len(P)<3: continue
        a=Polygon(P).buffer(0); g=a if g is None else g.symmetric_difference(a)
    k=p.fill.hex; o.setdefault(k,[]).append(g)
B=(13,12.94,74,34.1); T=lambda c:[[round((x-B[0])/B[2]-.5,5),round(.5*B[3]/B[2]-(y-B[1])/B[2],5)] for x,y in c]
J={}
for k,g in o.items():
    u=unary_union(g); J[k]=[[T(q.exterior.coords[:-1])]+[T(r.coords[:-1]) for r in q.interiors] for q in getattr(u,'geoms',[u]) if q.area>.05]
json.dump(J,open(D+'/oxxo.json','w')); print({k:len(v) for k,v in J.items()})
r=random.Random(4); C=['#c8452c','#2b57c9','#e2b13c','#3c8b62','#6a4b86','#e8792b','#20242b','#7fb5d6','#b3202a','#4a7d2e','#efd75a','#8b5a33','#dd6f9b','#0f6f7a','#f3efe4','#1d9ab8']
# empaques: 8 × 4 celdas de 128 × 160
im=Image.new('RGB',(1024,640)); d=ImageDraw.Draw(im)
for i in range(32):
    x,y=i%8*128,i//8*160; a,b,c=r.sample(C,3); d.rectangle((x,y,x+128,y+160),fill=a); t=i%4
    if t==0: d.ellipse((x+18,y+34,x+110,y+104),fill=b); d.rectangle((x+30,y+58,x+98,y+72),fill='#f4f1e8'); d.rectangle((x,y+136,x+128,y+160),fill=c)
    if t==1: d.polygon([(x,y+60),(x+128,y+26),(x+128,y+92),(x,y+126)],fill=b); d.rectangle((x+22,y+66,x+106,y+84),fill='#f4f1e8'); d.ellipse((x+76,y+108,x+118,y+150),fill=c)
    if t==2: d.rectangle((x,y+38,x+128,y+108),fill='#f1eee6'); d.rectangle((x+16,y+52,x+112,y+72),fill=b); d.rectangle((x+16,y+82,x+84,y+90),fill=c); d.rectangle((x,y,x+128,y+14),fill=c)
    if t==3: d.rectangle((x+10,y+10,x+118,y+150),fill=b); d.ellipse((x+34,y+84,x+94,y+144),fill=c); d.rectangle((x+22,y+30,x+106,y+52),fill='#f4f1e8')
    for k in range(8): d.rectangle((x+k,y,x+k,y+160),fill=tuple(int(v*(.72+.035*k)) for v in im.getpixel((x+64,y+4)))); d.rectangle((x+127-k,y,x+127-k,y+160),fill=tuple(int(v*(.72+.035*k)) for v in im.getpixel((x+64,y+4))))
im.save(D+'/empaques.jpg',quality=92)
# refrigerador: 4 puertas de 256 × 880 con botellas y latas
im=Image.new('RGB',(1024,880),'#dfe6ea'); d=ImageDraw.Draw(im)
for p in range(4):
    X=p*256; d.rectangle((X,0,X+256,880),fill='#cfd8dd')
    for f in range(5):
        y1=170+f*172; d.rectangle((X,y1-166,X+256,y1),fill=('#e9eff2','#dde6ea')[f%2]); lata=(p+f)%3==2; n=7 if lata else 6; w=256/n; q=0
        for j in range(n):
            if j%r.choice((2,3))==0: a,b=r.sample(C,2)
            x=X+j*w+3; W=w-6; h=96 if lata else r.choice((138,146))
            if lata:
                for z in(0,1): t=y1-10-(z+1)*70; d.rounded_rectangle((x,t,x+W,t+68),6,fill=a); d.rectangle((x,t+24,x+W,t+44),fill=b); d.rectangle((x+3,t,x+W-3,t+5),fill='#c9ced2')
            else:
                t=y1-10-h; d.rounded_rectangle((x,t+44,x+W,y1-10),9,fill=a); d.polygon([(x+1,t+52),(x+W*.32,t+12),(x+W*.68,t+12),(x+W-1,t+52)],fill=a); d.rectangle((x+W*.3,t,x+W*.7,t+13),fill=b); d.rectangle((x,t+66,x+W,t+100),fill='#f2f0ea'); d.rectangle((x+4,t+74,x+W-4,t+90),fill=b)
            d.rectangle((x+W*.18,y1-10-h+50,x+W*.26,y1-16),fill=tuple(min(255,int(v*1.25)+18) for v in im.getpixel((int(x+W/2),int(y1-14)))))
        d.rectangle((X,y1-10,X+256,y1),fill='#f7f8f8'); 
        for j in range(4): d.rectangle((X+14+j*62,y1-9,X+48+j*62,y1-1),fill=('#e21c2a','#f0a929')[j%2])
    d.rectangle((X,860,X+256,880),fill='#3a3d40')
im.filter(ImageFilter.GaussianBlur(.6)).save(D+'/refri.jpg',quality=92)
