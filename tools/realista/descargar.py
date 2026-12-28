import json,urllib.request as u,sys,os
from concurrent.futures import ThreadPoolExecutor as X
H={'User-Agent':'asset-fetch'}
def raw(x): return u.urlopen(u.Request(x,headers=H),timeout=40).read()
def g(x): return json.loads(raw('https://api.polyhaven.com/'+x))
def hd(k):
    f=g('files/'+k)['hdri']['1k']['hdr']['url']; open(f'hd/{k}.hdr','wb').write(raw(f)); return k
def tx(a):
    k,r=a; f=g('files/'+k); o=[]
    for m,n in(('Diffuse','d'),('Rough','r'),('nor_gl','n')):
        if m in f: open(f'tx/{k}_{n}.jpg','wb').write(raw(f[m][r]['jpg']['url'])); o.append(n)
    return k,o
def md(a):
    k,r=a; f=g('files/'+k)['gltf'][r]['gltf']; d=f'md/{k}'; os.makedirs(d,exist_ok=True); open(f'{d}/{k}.gltf','wb').write(raw(f['url']))
    for p,q in f['include'].items():
        os.makedirs(os.path.dirname(f'{d}/{p}'),exist_ok=True); open(f'{d}/{p}','wb').write(raw(q['url']))
    return k
def s(f):
    def w(a):
        try: return f(a)
        except Exception as e: return a,str(e)[:90]
    return w
with X(10) as p:
    A=p.map(s(hd),'driving_school mall_parking_lot skidpan zwartkops_straight_afternoon wide_street_01 wide_street_02 urban_street_04 pretville_street factory_yard stadium_exterior suburban_garden future_parking'.split())
    B=p.map(s(tx),[('concrete_floor_worn_001','2k'),('concrete_floor_02','2k'),('concrete_pavement','2k'),('smooth_concrete_floor','2k'),('asphalt_02','1k'),('granular_concrete','1k')])
    C=p.map(s(md),[('korean_fire_extinguisher_01','1k'),('covered_car','1k'),('shrub_02','1k'),('tree_small_02','1k')])
    print(list(A),list(B),list(C),sep='\n')
