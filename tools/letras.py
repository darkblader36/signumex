# Convierte Archivo (ancho 125, peso 800) al formato JSON que usa FontLoader de Three.js
import json
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.basePen import BasePen
f=TTFont('fonts/archivo.woff2'); print([ (a.axisTag,a.minValue,a.maxValue) for a in f['fvar'].axes])
f=instantiateVariableFont(f,{'wght':800,'wdth':125}); gs=f.getGlyphSet(); cm=f.getBestCmap()
class P(BasePen):
    def __init__(s,g): super().__init__(g); s.o=[]
    def _moveTo(s,p): s.o.append(f'm {p[0]:.0f} {p[1]:.0f}')
    def _lineTo(s,p): s.o.append(f'l {p[0]:.0f} {p[1]:.0f}')
    def _qCurveToOne(s,c,p): s.o.append(f'q {p[0]:.0f} {p[1]:.0f} {c[0]:.0f} {c[1]:.0f}')
    def _curveToOne(s,a,b,p): s.o.append(f'b {p[0]:.0f} {p[1]:.0f} {a[0]:.0f} {a[1]:.0f} {b[0]:.0f} {b[1]:.0f}')
g={}
for ch in 'SIGNUMEXTADLOCR ':
    p=P(gs); gs[cm[ord(ch)]].draw(p); g[ch]={'ha':gs[cm[ord(ch)]].width,'o':' '.join(p.o)}
json.dump({'glyphs':g,'familyName':'Archivo','resolution':f['head'].unitsPerEm,'ascender':f['hhea'].ascent,'descender':f['hhea'].descent,'underlineThickness':50,'boundingBox':{'xMin':0,'xMax':1000,'yMin':-200,'yMax':1000}},open('js/letras.json','w'))
