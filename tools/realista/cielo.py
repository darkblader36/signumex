import bpy,numpy as np
from PIL import Image
S=__import__('os').environ['TRABAJO']+'/'; W=__import__('os').path.abspath(__file__+'/../../../3d')+'/'
def load(p): i=bpy.data.images.load(p); w,h=i.size; a=np.empty(w*h*4,'f4'); i.pixels.foreach_get(a); return a.reshape(h,w,4)[::-1,:,:3],w,h
import sys,os; SOLO=os.environ.get('ESCENA')=='plz'; NO='noche' in sys.argv  # con «noche» solo convierte los reflejos nocturnos
if not NO and not SOLO:
    a,w,h=load(S+'sky4k.hdr'); a=np.roll(a,-int(round(w*35/360)),1); a=np.clip(a,0,None)
    print(np.percentile(a,[5,50,90,99])); np.save(S+'sky.npy',a)
    Image.fromarray((np.clip(a/1.0,0,1)**(1/2.2)*255).astype('uint8')).save(W+'cielo.jpg',quality=82)
for q,f in(('pano.hdr','reflejos.hdr'),('ext-pano.hdr','reflejos-ext.hdr'),('log-pano.hdr','reflejos-log.hdr'),('n-pano.hdr','reflejos-n.hdr'),('n-ext-pano.hdr','reflejos-n-ext.hdr'),('n-log-pano.hdr','reflejos-n-log.hdr'),('plz-pano.hdr','reflejos-plz.hdr'),('n-plz-pano.hdr','reflejos-n-plz.hdr')):
    if SOLO!=('plz' in q) or NO!=q.startswith('n-') or not os.path.exists(S+q): continue
    i=bpy.data.images.load(S+q); i.scale(512,256); i.filepath_raw=W+f; i.file_format='HDR'; i.save()
