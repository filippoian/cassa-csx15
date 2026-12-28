import ezdxf,glob,os,json,numpy as np
from shapely.geometry import Polygon
D=os.path.expanduser("~/Documents/Cassa-CSX15/pacchetto-falegname/"); P={d["id"]:d for d in json.load(open("pezzi.json")).values()}
for f in sorted(glob.glob(D+"dxf/*.dxf")):
    m=ezdxf.readfile(f); k=os.path.basename(f).split("_")[0]
    if k not in P or k=="H": continue
    g={n:[p[:2] for p in e.get_points()] for n in("FACCIA_RIFERIMENTO","FACCIA_OPPOSTA") for e in m.modelspace().query(f'LWPOLYLINE[layer=="{n}"]')}
    a=[np.array(v) for v in g.values()]; h=sum(np.pi*e.dxf.radius**2 for e in m.modelspace().query('CIRCLE') if e.dxf.radius>2.6)+sum(Polygon([p[:2] for p in e.get_points()]).area for e in m.modelspace().query('LWPOLYLINE[layer=="FORI_DA_CONFERMARE"]'))
    V=((Polygon(a[0]).area+4*Polygon((a[0]+a[1])/2).area+Polygon(a[1]).area)/6-h)*18; print(k,"unita",m.units,"volume DXF/STEP",round(V/P[k]["vol"],5))
