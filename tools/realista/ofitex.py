# ofitex.py <TRABAJO>/dc: texturas del interior de oficinas (madera, duela y un atlas con pantallas, cuadros y carpetas). Los cuadros son vistas del propio modelo.
import sys,os,numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
D=sys.argv[1]+'/'; W=os.path.abspath(__file__+'/../../../3d')+'/'; R=np.random.default_rng(4)
def veta(w,h,k,c): # veta a lo largo de x
    r=np.random.default_rng(k); g=lambda sx,sy:np.asarray(Image.fromarray((r.random((sy,sx))*255).astype('uint8')).resize((w,h),3),float)/255-.5
    v=.10*g(3,h//5)+.07*g(6,h//2)+.05*g(10,h)+.06*g(4,6); return np.clip(np.array(c)*(1+v[...,None]),0,255)
Image.fromarray(veta(512,512,1,(186,146,104)).astype('uint8')).save(D+'madera.jpg',quality=92)
a=np.zeros((512,512,3)); n=8; h=512//n # duela: 8 tablas de 15 cm; el cuadro mide 1.2 m
for i in range(n):
    f=np.roll(veta(512,h,20+i,np.array((176,158,136))*R.uniform(.93,1.06)),int(R.integers(512)),1); f[0]*=.72; f[:, [int(R.integers(512))]]*=.72; a[i*h:(i+1)*h]=f
Image.fromarray(np.clip(a,0,255).astype('uint8')).save(D+'duela.jpg',quality=92)
A=Image.new('RGB',(1024,1024),'#e9eaea'); d=ImageDraw.Draw(A); F=lambda s:ImageFont.truetype(D+'outfit600.ttf',s)
for (x,y),f in(((0,0),'estacion'),((512,0),'logistics'),((0,342),'estacion-noche')):
    i=Image.open(W+f+'.jpg').convert('RGB'); w,h=i.size; k=int(h*512/342); i=i.crop(((w-k)//2,0,(w+k)//2,h)).resize((512,342),1); A.paste(i,(x,y))
def pantalla(x,y,w,h,k): # hoja de datos o tablero, sin cifras
    r=np.random.default_rng(k); d.rectangle((x,y,x+w-1,y+h-1),fill='#f7f8f9'); d.rectangle((x,y,x+w-1,y+13),fill='#1c6b45' if k%2 else '#24435f')
    if k==1:
        for j in range(11):
            for c in range(6): X=x+8+c*41; Y=y+20+j*12; d.rectangle((X,Y,X+38,Y+9),fill='#e3efe8' if j==0 else '#ffffff',outline='#d3d8dc'); d.line((X+4,Y+5,X+4+int(r.integers(8,30)),Y+5),fill='#5d6870',width=2)
    else:
        for c in range(3): d.rounded_rectangle((x+8+c*82,y+20,x+82+c*82,y+50),4,fill='#ffffff',outline='#d3d8dc'); d.line((x+15+c*82,y+34,x+50+c*82,y+34),fill=('#1c6b45','#c4161a','#24435f')[c],width=5)
        for j in range(9): q=int(r.integers(15,72)); d.rectangle((x+14+j*15,y+h-12-q,x+24+j*15,y+h-12),fill='#2f8f62')
        p=[(x+162+j*12,y+h-20-int(r.integers(5,60))) for j in range(8)]; d.line(p,fill='#c4161a',width=3)
pantalla(512,342,256,160,1); pantalla(768,342,256,160,2)
d.rectangle((512,502,767,683),fill='#fbfcfc') # pizarrón de rutas
for j,c in enumerate(('#24435f','#1c6b45','#c4161a','#24435f')): Y=528+j*36; d.line((530,Y,570,Y),fill=c,width=5); d.line((585,Y,585+int(R.integers(60,150)),Y),fill='#59636b',width=3); d.ellipse((745,Y-4,753,Y+4),fill=c)
d.rectangle((768,502,1023,683),fill='#0e1113') # cámaras del control de gas: medidores de tanque
for j,(c,q) in enumerate((('#0a9a50',.72),('#c4161a',.55),('#8a8f94',.64))): X=792+j*76; d.rounded_rectangle((X,530,X+52,655),8,outline='#c9ced2',width=3); d.rectangle((X+6,int(649-113*q),X+46,649),fill=c)
x=0
while x<1024: # carpetas
    w=int(R.integers(26,40)); c=('#20262b','#24435f','#1c6b45','#8a1f24','#d9d7d0','#5b6268')[int(R.integers(6))]; t=int(R.integers(690,712)); d.rectangle((x,684,x+w,1023),fill='#6b5745'); d.rectangle((x+1,t,x+w-2,1023),fill=c); d.rectangle((x+6,t+40,x+w-7,t+130),fill='#f3f3f0'); d.ellipse((x+w/2-5,980,x+w/2+5,990),fill='#c9ced2'); x+=w
A.save(D+'ofi.jpg',quality=93)
