"""Create public geometry only; never embed protected survey values."""
import json,math,sys,hashlib
src,out=sys.argv[1:3]
lgas=['Auyo','Babura','Biriniwa','Birnin Kudu','Buji','Dutse','Gagarawa','Garki','Gumel','Guri','Gwaram','Gwiwa','Hadejia','Jahun','Kafin Hausa','Kaugama','Kazaure','Kiri Kasama','Kiyawa','Maigatari','Malam Madori','Miga','Ringim','Roni','Sule Tankarkar','Taura','Yankwashi']
d=json.load(open(src));features=[]
for name in lgas:
 a=[f for f in d['features'] if f['properties']['shapeName'].lower()==name.lower()]
 assert len(a)==1,(name,len(a))
 features.append(a[0])
def polygons(f):return f['geometry']['coordinates'] if f['geometry']['type']=='MultiPolygon' else [f['geometry']['coordinates']]
points=[p for f in features for poly in polygons(f) for ring in poly for p in ring]
x0,y0=min(p[0] for p in points),min(p[1] for p in points);x1,y1=max(p[0] for p in points),max(p[1] for p in points)
assert 7.5<x0<x1<11 and 10<y0<y1<14,(x0,y0,x1,y1)
c=math.cos(math.radians((y0+y1)/2));scale=min(830/((x1-x0)*c),610/(y1-y0))
def proj(p):return [round(35+(p[0]-x0)*c*scale,2),round(30+(y1-p[1])*scale,2)]
def inside(p,ring):
 x,y=p;v=False
 for i in range(len(ring)):
  a,b=ring[i],ring[i-1]
  if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:v=not v
 return v
def dist(p,a,b):
 dx,dy=b[0]-a[0],b[1]-a[1];t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy))) if dx or dy else 0
 return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
rows=[]
for name,f in zip(lgas,features):
 ps=[[[proj(p) for p in ring] for ring in poly] for poly in polygons(f)];flat=[p for poly in ps for ring in poly for p in ring];bx0,by0=min(p[0] for p in flat),min(p[1] for p in flat);bx1,by1=max(p[0] for p in flat),max(p[1] for p in flat)
 # Choose a label point inside the largest polygon; do not invent location markers.
 poly=max(ps,key=lambda poly:abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly[0],poly[0][1:]))));ring=poly[0];best=(-1,None)
 for i in range(1,30):
  for j in range(1,30):
   p=[bx0+(bx1-bx0)*i/30,by0+(by1-by0)*j/30]
   if inside(p,ring) and not any(inside(p,h) for h in poly[1:]):
    delta=min(dist(p,a,b) for r in poly for a,b in zip(r,r[1:]))
    if delta>best[0]:best=(delta,p)
 assert best[1],name
 path=' '.join('M'+' L'.join(f'{p[0]},{p[1]}' for p in ring)+' Z' for poly in ps for ring in poly)
 rows.append({'name':name,'shapeId':f['properties']['shapeID'],'path':path,'bounds':[bx0,by0,bx1-bx0,by1-by0],'label':[round(v,2) for v in best[1]]})
meta={'source':'GRID3 / geoBoundaries gbOpen','year':'2022','license':'CC BY 4.0','sourceUrl':'https://www.geoboundaries.org/api/current/gbOpen/NGA/ADM2/','downloadUrl':'https://www.geoboundaries.org/data/snapshots/1c423398df24ddf6e730b116567d2181c9782778d0459c3f3b76ca2f9f12b6bc/gbOpen/NGA/ADM2/geoBoundaries-NGA-ADM2_simplified.geojson','boundaryId':'NGA-ADM2-84004449','sourceSha256':hashlib.sha256(open(src,'rb').read()).hexdigest(),'projection':'Local equirectangular, WGS84 coordinates, latitude-adjusted longitude','modifications':'27 named Jigawa LGAs extracted; projected to SVG and rounded to 0.01 screen units. Interior points are label anchors only.'}
with open(out,'w') as f:f.write('export const JIGAWA_MAP='+json.dumps({'width':900,'height':670,'source':meta,'features':rows},separators=(',',':'))+';\n')
print('Built',len(rows),'public LGA boundaries; bounds',x0,y0,x1,y1)
