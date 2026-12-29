# limpia el ruido de los mapas de luz (OIDN) y los guarda como WebP; reduce cielo, reflejos y texturas
import numpy as np,subprocess,sys,os
from PIL import Image,ImageFilter
S=__import__('os').environ['TRABAJO']+'/'; W=__import__('os').path.abspath(__file__+'/../../../3d')+'/'; os.makedirs(W,exist_ok=True); RANGE=12
import pyoidn; B=os.path.dirname(pyoidn.__file__)+'/oidn'; env=dict(os.environ,LD_LIBRARY_PATH=B+'/lib')
def pfm(p,a): open(p,'wb').write(b'PF\n%d %d\n-1.0\n'%(a.shape[1],a.shape[0])+a[::-1].astype('<f4').tobytes())
def rd(p):
    f=open(p,'rb'); f.readline(); w,h=map(int,f.readline().split()); f.readline(); return np.frombuffer(f.read(),'<f4').reshape(h,w,3)[::-1]
def den(a,k):
    pfm(S+k+'.pfm',a); os.chmod(B+'/bin/oidnDenoise',0o755); r=subprocess.run([B+'/bin/oidnDenoise','-f','RTLightmap','--hdr',S+k+'.pfm','-o',S+k+'o.pfm'],env=env,capture_output=True,text=True)
    if r.returncode: print(r.stdout[-300:],r.stderr[-300:])
    return np.maximum(rd(S+k+'o.pfm'),0)
if 'log-sombra' in sys.argv: # sombra del camión sobre la avenida: qué fracción de luz quita
    sys.argv.remove('log-sombra'); a,b=(den(np.load(f'{S}lm_log-{k}.npy').copy(),k).mean(2) for k in('sombra','sombra0')); s=np.clip(1-a/np.maximum(b,1e-3),0,1); s[s<.02]=0
    Image.fromarray((s*255+.5).astype('uint8')).resize((1024,480),1).convert('RGB').save(W+'sombra-camion.webp',quality=90); print('sombra',s.max())
for g in sys.argv[1:]:
    a=np.load(f'{S}lm_{g}.npy').copy(); a=den(a,g)
    if g=='ext-calle': # rodadas y manchas del asfalto
        n=a.shape[0]; yy,xx=np.mgrid[0:n,0:n]; X=(xx+.5)/n*160-76; Z=(yy+.5)/n*160-78; m=np.ones((n,n))
        nz=lambda s,k:np.asarray(Image.fromarray((np.random.default_rng(k).random((s,s))*255).astype('uint8')).resize((n,n),3).filter(ImageFilter.GaussianBlur(3)),float)/255
        m=.74+.22*nz(14,1)+.16*nz(90,2)+.14*nz(300,3); f=(Z>23.4)&(Z<35.6); l=(X>29.4)&(X<38.4)&~f
        for c in(26.7,32.3):
            for q in(-.85,.85): m*=1-.16*f*np.exp(-((Z-c-q)/.32)**2)
        for c in(31.6,36.2):
            for q in(-.85,.85): m*=1-.16*l*np.exp(-((X-c-q)/.32)**2)
        a=a*m[...,None]
    if g in('piso','ext-patio'):
        # juntas, desgaste, huellas y pintura: varían el color del concreto
        n=a.shape[0]; rng=np.random.default_rng(3); yy,xx=np.mgrid[0:n,0:n]; X0,PR=(-24,34) if g=='piso' else (-19,38); X=(xx+.5)/n*46+X0; Z=(yy+.5)/n*PR-17  # coordenadas web
        def nz(s,seed):
            r=np.random.default_rng(seed).random((s,s)); return np.asarray(Image.fromarray((r*255).astype('uint8')).resize((n,n),3).filter(ImageFilter.GaussianBlur(4)),float)/255
        m=.80+.16*nz(9,1)+.12*nz(40,2)+.10*nz(160,4)
        for v,o in((X,1.85),(Z,1.75)): d=np.abs((v+o)%3.7-1.85) if v is X else np.abs((v+o)%3.5-1.75); m*=1-.62*np.exp(-(d/.012)**2)-.10*np.exp(-(d/.10)**2)
        tone=np.random.default_rng(5).random((40,40)); m*=.95+.09*tone[((Z+30)//3.5).astype(int)%40,((X+35)//3.7).astype(int)%40]
        for c in(3.7,-3.7,11.1,-11.1):   # rodadas en cada carril
            for q in(-.78,.78): m*=1-.13*np.exp(-((X-c-q+.12*np.sin(Z*.35))/.2)**2)*(.6+.8*nz(60,7))
            oil=np.zeros_like(m)
            for i in range(26):
                cx,cz,r=c+rng.normal(0,.5),rng.uniform(-6,7),rng.uniform(.03,.22); oil+=rng.uniform(.1,.4)*np.exp(-(((X-cx)**2+((Z-cz)*rng.uniform(.7,1.3))**2)/r**2)**1.5)
            m*=1-np.clip(oil,0,.5)
        a=a*m[...,None]; line=np.zeros_like(m)
        for c in(-3.7,3.7,-11.1,11.1):
            u,w=np.abs(X-c),Z-9.2; line=np.maximum(line,((u<.14)&(w>-1)&(w<.35))|((w>=.35)&(w<1.15)&(u<(1.15-w)*.55)))
        if g!='piso': line*=0  # en el exterior la pintura es parte del modelo
        line=line*(.55+.45*(nz(220,9)>.42)); a=a*(1+line[...,None]*(np.array([1.25,.80,.10])-1))
    e=np.sqrt(np.clip(a/RANGE,0,1)); e=e+(np.random.default_rng(1).random(e.shape)-.5)/255; Image.fromarray((np.clip(e,0,1)*255+.5).astype('uint8')).save(f'{W}luz-{g}.webp',quality=100 if g in('ext-techo','ext-totem') else 95,method=5); print(g,os.path.getsize(f'{W}luz-{g}.webp')//1024,'KB',a.max())
