# convierte el panorama de día en noche: cielo oscuro, faroles, ventanas encendidas. Usa sky.npy (cielo.py). Salidas: 3d/cielo-noche.jpg y noche.hdr (luz ambiente para Blender)
import numpy as np,os
from PIL import Image
from scipy import ndimage as nd
S=os.environ['TRABAJO']+'/'; W=os.path.abspath(__file__+'/../../../3d')+'/'; rng=np.random.default_rng(4)
a=np.load(S+'sky.npy').astype('f4'); h,w=a.shape[:2]; k=w/2400; r,g,b=a[...,0],a[...,1],a[...,2]; L=a.mean(2); yy,xx=np.mgrid[0:h,0:w].astype('f4')
ref=nd.gaussian_filter1d(np.median(L[int(352*k):int(364*k)],0),6*k,mode='wrap')[None]; sky=(b>r*1.02)&(b>g*.93)&(L>ref*np.where(yy<520*k,.70,.52))&(yy<612*k)|(L>1.6)&(yy<520*k); lab,n=nd.label(sky); top=np.unique(lab[int(100*k)]); sz=nd.sum(sky,lab,np.arange(n+1)); keep=np.isin(np.arange(n+1),top)|(sz>400); keep[0]=False; sky=keep[lab]
sky=sky|(yy<350*k); m=nd.gaussian_filter(sky.astype('f4'),.8)[...,None]
e=np.clip((600*k-yy)/(600*k),1e-6,1)[...,None]; H=np.array([.075,.062,.070]); Z=np.array([.006,.011,.030]); mid=np.array([.020,.030,.066]); cielo=np.where(e<.35,H+(mid-H)*(e/.35)**.7,mid+(Z-mid)*((e-.35)/.65)**.8)
nz=lambda s,q:nd.zoom(np.random.default_rng(q).random((s,2*s)),(h/s,w/2/s),order=3)[:h,:w]
nub=np.clip(.55*nz(6,1)+.3*nz(16,2)+.15*nz(40,3)-.42,0,1)[...,None]; cielo=cielo*(1+1.5*nub*(1-e)); star=(rng.random((h,w))>.99985)&(yy<430*k); cielo=cielo+nd.gaussian_filter(star*rng.random((h,w)),.7)[...,None]*1.0
# luz de los faroles sobre árboles, banquetas y fachadas
F=[(400,449,1),(474,425,1),(848,438,1),(932,452,1),(1645,448,1),(1702,442,1),(2022,441,1),(2092,458,1),(575,549,.45),(602,546,.45),(722,547,.45),(753,545,.45),(1790,531,.4),(1812,531,.4),(1940,536,.45),(1958,540,.35),(622,567,.3),(705,570,.3),(1825,560,.3),(1920,563,.3)]
luz=np.zeros((h,w),'f4'); hal=np.zeros((h,w),'f4'); core=np.zeros((h,w),'f4')
for x,y,s in F:
    dx=np.minimum(np.abs(xx-x*k),w-np.abs(xx-x*k)); dy=yy-y*k; luz+=s*np.exp(-(dx/(150*k*s))**2)*np.exp(-((dy-150*k*s)/(130*k*s))**2); d=np.hypot(dx,dy); hal+=s*np.exp(-d/(9*k*s)); core+=np.exp(-(d/(3.2*k*max(s,.4)))**2)
gris=L[...,None]; base=np.clip(.45*a+.55*gris,0,1.2); amb=np.array([.035,.045,.075]); cal=np.array([1,.74,.42]); esc=base*(amb+.42*cal*np.clip(luz,0,1.4)[...,None])
# ventanas: huecos oscuros dentro de las fachadas, sobre los árboles
foli=nd.uniform_filter(((g>r*1.04)&(g>b*1.2)).astype('f4'),int(7*k))>.3; on=np.zeros((h,w,3),'f4'); c=0
for x0,x1,a0,a1,b0,b1 in((1200,1285,449,445,500,505),(1335,1405,443,450,497,500),(1415,1462,455,460,500,505),(1470,1530,463,473,505,512),(1558,1592,484,490,512,515),(950,1090,497,470,515,512),(2222,2284,404,398,488,492),(2300,2340,405,400,490,492),(150,215,489,489,512,512),(232,400,494,520,506,528),(497,545,522,525,566,566),(2030,2160,540,522,552,540)):
    nx,ny=round((x1-x0)/6.2),max(1,round((b0-a0)/6.4))
    for u in range(nx):
        for v in range(ny):
            if rng.random()>.24: continue
            q=(u+.5)/nx; X=x0+(x1-x0)*q; T=a0+(a1-a0)*q; B=b0+(b1-b0)*q; Y=T+(B-T)*(v+.5)/ny; W_=rng.choice([1.5,1.5,2.6]); s=(slice(int((Y-1.35)*k),int((Y+1.35)*k)+1),slice(int((X-W_)*k),int((X+W_)*k)+1))
            if foli[s].mean()>.15 or sky[s].any(): continue
            on[s]=np.array([[1,.70,.36],[1,.80,.52],[.8,.88,1]][rng.choice(3,p=[.5,.38,.12])])*rng.uniform(.14,.6)*(.75+.5*rng.random((on[s].shape[0],on[s].shape[1],1))); c+=1
on=nd.gaussian_filter(on,(.5,.5,0)); print('ventanas',c)
o=cielo*m+esc*(1-m)+on*(1-m)+hal[...,None]*cal*.55+core[...,None]*np.array([1,.86,.62])*3
np.save(S+'noche.npy',o.astype('f4')); Image.fromarray((np.clip(np.clip(o,0,1)**(1/2.2)+(rng.random(o.shape)-.5)*.006,0,1)*255+.5).astype('uint8')).save(W+'cielo-noche.jpg',quality=84)
import bpy
q=nd.zoom(o,(512/h,1024/w,1),order=1).astype('f4'); i=bpy.data.images.new('n',1024,512,float_buffer=True); i.pixels.foreach_set(np.dstack([q[::-1],np.ones((512,1024),'f4')]).astype('f4').ravel()); i.filepath_raw=S+'noche.hdr'; i.file_format='HDR'; i.save()
