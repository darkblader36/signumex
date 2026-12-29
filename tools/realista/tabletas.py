# tabletas.py manual.pdf: arma 3d/tabletas.jpg con las tabletas del manual (288 x 70 cm c/u). Precios de muestra
import sys,os,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
S=os.environ['TRABAJO']+'/'; W,H=1440,350; A=Image.new('RGB',(W,H*6)); PR={23:'23.74',24:'25.89',25:'26.49'}
CO={21:(702,2130,2855,2650),22:(654,1772,2812,2299),23:(621,2796,2655,3296),24:(619,2813,2652,3308),25:(621,2774,2655,3270),29:(508,3031,2762,3585)}
SEG={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abcdfg'}
def digs(s,col):
    im=Image.new('RGB',(W//2,H),'#0b0c0d'); m=Image.new('L',(W//2,H)); d=ImageDraw.Draw(m); w,h,t=122,232,27; x,y=62,92
    for c in s:
        if c=='.': d.rectangle((x-2,y+h-t,x+t-4,y+h),fill=255); x+=52; continue
        q=dict(a=(8,0,w-8,t),g=(8,h/2-t/2,w-8,h/2+t/2),d=(8,h-t,w-8,h),f=(0,10,t,h/2-5),b=(w-t,10,w,h/2-5),e=(0,h/2+5,t,h-10),c=(w-t,h/2+5,w,h-10))
        for k,v in q.items(): d.rounded_rectangle((x+v[0],y+v[1],x+v[2],y+v[3]),6,fill=255 if k in SEG[c] else 14)
        x+=w+29
    yy,xx=np.mgrid[0:H,0:W//2]; dot=np.clip(1.5-np.hypot(xx%7-3,yy%7-3)/2.6,.72,1); a=np.asarray(im,float)+(np.asarray(m,float)/255*dot)[...,None]*np.array(col); im=Image.fromarray(np.clip(a,0,255).astype('uint8'))
    ImageDraw.Draw(im).text((W//4,52),'$ / LITRO',font=ImageFont.truetype(S+'dc/outfit600.ttf',44),fill='#f2f2f2',anchor='mm'); return im
for i,p in enumerate(CO):
    subprocess.run(['pdftoppm','-r','400','-f',str(p),'-l',str(p),'-png','-singlefile',sys.argv[1],S+f'mt/tab{p}'],check=True); im=Image.open(S+f'mt/tab{p}.png').convert('RGB').crop(CO[p]).crop((6,6,CO[p][2]-CO[p][0]-6,CO[p][3]-CO[p][1]-6)).resize((W,H),Image.LANCZOS)
    A.paste(im,(0,i*H))
    if p in PR: A.paste(digs(PR[p],(245,248,250)),(W//2,i*H))
A.save(S+'dc/tabletas.jpg',quality=90)
