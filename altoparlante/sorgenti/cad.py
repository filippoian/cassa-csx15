# Master Audio CSX15 ricostruito da scheda + fotogrammetria. mm, asse +z verso il magnete, z=0 bordo anteriore della flangia, terminali a phi=0 (+y)
import cadquery as cq,math,json,time; from math import radians as rd,sin,cos,pi
t0=time.time(); A=cq.Assembly(name="CSX15"); B={}
def riv(pts,spl=()): # profilo (r,z) in rivoluzione; spl = lista di gruppi interpolati
    w=cq.Workplane("XZ").moveTo(*pts[0])
    for q in pts[1:]: w=w.spline(q,includeCurrent=True) if isinstance(q,list) else w.lineTo(*q)
    return w.close().revolve(360,(0,0,0),(0,1,0))
def polar(w,f): return w.rotate((0,0,0),(0,0,1),-f) # phi positivo da +y verso +x
def al(k): return (187.5*sin(rd(45*k)),187.5*cos(rd(45*k)))
def fil(w,sel,r):
    try: return w.edges(sel).fillet(r)
    except Exception as e: print("  raccordo saltato",sel,r); return w
# --- cestello in alluminio
fl=riv([(176.5,2.2),(192.8,2.2),(193.6,0),(196,0),(197,1),(197,12.4),(196.2,13.2),(176,13.2),(175.2,20),(173.5,23.5),(170,23.5),(170,9),(176.5,9)])
sh=riv([(175.2,14),[(156,62),(134,93),(113,113.5),(97,118.5)],(60,118.5),(60,111),(72,111),(72,95.2),(82,95.2),[(100,91),(124,79),(144,56),(163,21)],(166,14)])
# razze: lame verticali di 8 mm a coppie, si allargano al piede; mozzo chiuso e raccordo pieno in cima a ogni coppia
def lama(x0,y0,x1,y1,h0,h1,h2):
    d=math.hypot(x1-x0,y1-y0); u=((x1-x0)/d,(y1-y0)/d); nn=(u[1],-u[0]); pt=lambda t,h:(x0+u[0]*t+nn[0]*h,y0+u[1]*t+nn[1]*h)
    q=cq.Workplane("XY").workplane(offset=5).moveTo(*pt(-25,h0)).lineTo(*pt(d-24,h1)).threePointArc(pt(d-9,h1+1.6),pt(d+4,h2)).lineTo(*pt(d+14,h2+6)).lineTo(*pt(d+14,-h2-6)).lineTo(*pt(d+4,-h2)).threePointArc(pt(d-9,-h1-1.6),pt(d-24,-h1)).lineTo(*pt(-25,-h0)).close().extrude(125); return q
K=cq.Workplane("XY").workplane(offset=5).circle(86).extrude(125).union(cq.Workplane("XY").workplane(offset=5).circle(200).extrude(17.5))
for k in range(5):
    for s_ in(-1,1): K=K.union(polar(lama(39.6*s_,75.2,65.8*s_,151.3,4.4,3.9,9),72*k))
    K=K.union(polar(cq.Workplane("XY").workplane(offset=101).polyline([(-11,60),(11,60),(16,135),(-16,135)]).close().extrude(30),36+72*k))
sh=sh.intersect(K)
b=fl.union(sh)
for k in range(8):
    b=b.cut(polar(cq.Workplane("XY").center(0,187.5).slot2D(8.4,6.8).extrude(20),45*k)).cut(polar(cq.Workplane("XY").center(0,188.5).rect(15,9.6).extrude(5).edges("|Z").fillet(2),45*k))
    for a,c in((3.9,14.9),(15.8,27.),(28.,39.6)):
        s=riv([(179.5,8.6),(190,8.6),(190,14),(179.5,14)]); m=(a+c)/2+45*k; h=(c-a)/2; se=cq.Workplane("XY").polyline([(0,0),(260*sin(rd(-h)),260*cos(rd(-h))),(260*sin(rd(h)),260*cos(rd(h)))]).close().extrude(20); b=b.cut(polar(s.intersect(se),m))
for k in range(0): b=b.cut(polar(cq.Workplane("XY").center(0,86).slot2D(13,6).extrude(130),30+60*k))
B["Cestello"]=b
# --- guarnizione in schiuma, 4 spezzoni a incastro
g=riv([(176.6,2.2),(176.6,-2.2),(177.4,-3),(191.8,-3),(192.6,-2.2),(192.6,2.2)])
for k in range(8): g=g.cut(polar(cq.Workplane("XY").workplane(offset=-4).center(0,190.5).rect(16.5,13).extrude(8).edges("|Z").fillet(2.6),45*k+6.5*0))
for k in range(4):
    j=cq.Workplane("XY").workplane(offset=-4).center(0,184.5).rect(.5,18).extrude(2).union(cq.Workplane("XY").workplane(offset=-4).center(2.4,184.5).circle(2.9).circle(2.45).extrude(2)); g=g.cut(polar(j,22.5+90*k))
B["Guarnizione"]=g
# --- sospensione in tela: due onde grandi e bordo incollato
def onda(r0,r1,h,n=18,z=8.): return [(r0+(r1-r0)*i/n,z-h*abs(sin(pi*i/n))**.75) for i in range(1,n+1)]
zs=8.; up=[(176.4,zs)]+[(175,zs)]+onda(175,165,5.4)+onda(165,155.6,5.2)+[(154.6,zs+.6),(150.5,zs+3.6)]; th=.7
w=cq.Workplane("XZ").polyline(up+[(r-.1,z+th) for r,z in up[::-1]]).close().revolve(360,(0,0,0),(0,1,0)); B["Sospensione"]=w
co=[(153.6,8.9),(130,23.5),(102,42),(77,60.5),(59,76),(43,93.5)]
B["Cono"]=riv([co[0],co[1:],(41.2,94.2),[(57.6,77.4),(75.8,61.8),(101,43.4),(129.2,24.8),(153.2,10.3)]])
# --- centratore ondulato
n=78; pr=[(39+ (78-39)*i/n, 94.4+(1.25*sin(2*pi*6*(i/n-.06)) if .08<i/n<.93 else 0)) for i in range(n+1)]
B["Centratore"]=cq.Workplane("XZ").polyline(pr+[(r,z+.6) for r,z in pr[::-1]]).close().revolve(360,(0,0,0),(0,1,0))
B["Supporto_bobina"]=riv([(37.6,89),(38.3,89),(38.3,136),(37.6,136)]); B["Bobina"]=riv([(38.3,114),(39.8,114),(39.8,128),(38.3,128)])
# --- tromba degli acuti
i_=[(86,7.2),(74,10.8),(61,16.8),(50,26),(42,38),(36.4,53),(32,72),(27.5,96)]; o_=[(29.5,96),(35,74),(39.4,55),(44.6,41),(52,29.6),(62,19.6),(75,12.6),(86,8.6)]
tr=riv([(91,5.5),(90.4,5.5),i_,(27.5,98.5),(12.2,98.5),(12.2,103),(33.2,103),(33.2,96),o_[1:],(91,7.)])
for k in range(3): tr=tr.cut(polar(cq.Workplane("XY").workplane(offset=97.6).center(0,19.8).circle(3.).extrude(1),-33.8+120*k))
B["Tromba"]=tr
r=riv([(0,99.2),(12.2,99.2),(12.2,99.6),(0,99.6)]); B["Retina_gola"]=r; B["Fondo_gola"]=riv([(12.2,98.2),(27.2,98.2),(27.2,98.5),(12.2,98.5)])
v=None
for k in range(3):
    q=cq.Workplane("XY").workplane(offset=96.4).center(0,19.8).circle(2.7).extrude(2.2).faces("<Z").edges().fillet(.8).cut(cq.Workplane("XY").workplane(offset=96.2).center(0,19.8).rect(3,.7).extrude(1)).cut(cq.Workplane("XY").workplane(offset=96.2).center(0,19.8).rect(.7,3).extrude(1)); q=polar(q,-33.8+120*k); v=q if v is None else v.union(q)
B["Viti_gola"]=v
# --- gruppo magnetico
B["Piastra_anteriore"]=riv([(41,117.2),(89.5,117.2),(90.5,118.2),(90.5,124.6),(41,124.6)])
B["Ferrite"]=riv([(50,124.6),(92.3,124.6),(93.5,125.8),(93.5,150.8),(92.3,152),(50,152)])
B["Colla"]=riv([(86,152),(91,152),(90.6,152.8),(86,152.8)])
B["Piastra_posteriore"]=riv([(12.7,152.6),(88,152.6),(88.8,153.4),(88.8,157.7),(88,158.5),(12.7,158.5)]).union(riv([(12.7,103.2),(36.6,103.2),(36.6,153),(12.7,153)]))
# --- calotta dell'unita' acuti con 24 alette
ca=riv([(0,158.5),(64.3,158.5),(64.3,169),(63.2,170),(33,181.5),(30,186.2),(29,187),(24,187),(23.4,186.3),(0,186.3)]); ca0=ca
mancano={3,4,15,16}
for k in range(24):
    f=10.5+15*(k-1)
    if k in(4,16): continue
    corto=False; pf=[(27,176),(27,187),(33,188.6),(38,189.4),(61.5,179.8),(63.8,178.4),(63.8,166),(40,166)]
    a=cq.Workplane("YZ").polyline(pf).close().extrude(2.3,both=True); a=a.cut(cq.Workplane("XY").workplane(offset=160).polyline([(1.45,20),(3,20),(3,70),(2.3,70)]).close().extrude(40)).cut(cq.Workplane("XY").workplane(offset=160).polyline([(-1.45,20),(-3,20),(-3,70),(-2.3,70)]).close().extrude(40))
    try: a=a.faces(">Z").edges().fillet(.5)
    except Exception: pass
    ca=ca.union(polar(a,-f))
for f in(-44,136):
    n_=cq.Workplane("XY").workplane(offset=167.5).center(0,60).circle(15.5).extrude(30); ca=ca.cut(polar(n_,f)); ca=ca.union(polar(cq.Workplane("XY").workplane(offset=164).center(0,54).rect(9,9).extrude(5).edges("|Z").fillet(1.2),f))
B["Calotta_acuti"]=ca.intersect(riv([(0,150),(64.3,150),(64.3,200),(0,200)]))
B["Etichetta"]=riv([(0,186.3),(23,186.3),(23,186.55),(0,186.55)])
def scr(t,h,y): return cq.Workplane("XY").workplane(offset=186.5).center(0,y).text(t,h,.12)
B["Scritta"]=scr("CSX15",8,-4).union(scr("8 ohm  400 W",3.6,4.5)).rotate((0,0,0),(0,0,1),180)
def mors(f): 
    m=cq.Workplane("XY").workplane(offset=168).center(0,53.5).circle(3.1).extrude(9).faces(">Z").workplane().circle(3.7).extrude(7.5); m=m.cut(cq.Workplane("XZ").center(0,174).circle(1.4).extrude(-80)).edges(">Z").fillet(.5); return polar(m,f)
B["Morsetti_acuti"]=mors(-44).union(mors(136)); B["Tappi_morsetti"]=polar(cq.Workplane("XY").workplane(offset=184.4).center(0,53.5).circle(2.7).extrude(.8),-44)
B["Tappo_nero"]=polar(cq.Workplane("XY").workplane(offset=184.4).center(0,53.5).circle(2.7).extrude(.8),136)
# --- morsettiera del woofer e trecce
bl=cq.Workplane("XY").box(42,9,12).translate((0,97.5,105)).edges("|Y").fillet(1.6).cut(cq.Workplane("XY").box(17,5,6).translate((0,101,109.5))).union(cq.Workplane("XY").box(16,6,16).translate((0,94,104)))
B["Morsettiera"]=bl
lg=None
for s in(-1,1):
    q=cq.Workplane("XZ").center(14.7*s,115).rect(6.3,11).extrude(-.8).translate((0,101.4,0)).edges("|Y and >Z").chamfer(1.4).cut(cq.Workplane("XZ").center(14.7*s,117).circle(.95).extrude(-120)).union(cq.Workplane("XY").box(8.4,3.4,4).translate((14.7*s,101,110))); lg=q if lg is None else lg.union(q)
B["Linguette"]=lg; B["Vite_morsettiera"]=cq.Workplane("XZ").center(0,109.4).circle(2.7).extrude(-1.8).translate((0,98.4,0)).faces(">Y").edges().fillet(.9)
tz=None
for s in(-1,1):
    P=[(20*s,54,80.),(19*s,68,82),(16.5*s,82,94),(15*s,92,101)]; pa=cq.Workplane("XY").spline([cq.Vector(*q) for q in P]); d=cq.Vector(*P[1])-cq.Vector(*P[0]); q=cq.Workplane(cq.Plane(origin=P[0],normal=d.toTuple())).circle(1.15).sweep(pa); tz=q if tz is None else tz.union(q)
B["Trecce"]=tz
B["Colla_trecce"]=cq.Workplane("XY").sphere(3.6).translate((20,54.5,80)).union(cq.Workplane("XY").sphere(3.6).translate((-20,54.5,80)))
COL={"Cestello":(.05,.05,.055),"Calotta_acuti":(.13,.19,.33),"Centratore":(.55,.40,.17),"Ferrite":(.16,.17,.18),"Morsetti_acuti":(.8,.6,.2),"Linguette":(.8,.8,.8)}
for n,w in B.items():
    s=w.val(); so=w.solids().vals(); assert so,n
    A.add(w,name=n,color=cq.Color(*COL.get(n,(.08,.08,.085)))); bb=w.combine().val().BoundingBox() if False else w.val().BoundingBox()
    print(f"{n:20s} solidi {len(so)} valido {all(x.isValid() for x in so)} vol {sum(x.Volume() for x in so)/1000:8.1f} cm3 z {bb.zmin:.1f}..{bb.zmax:.1f}")
A.export("CSX15.step"); import pickle
M={}
for n,w in B.items():
    vv,tt=[],[]; 
    for x in w.solids().vals(): v_,t_=x.tessellate(.06,.12); o=len(vv); vv+=[(q.x,q.y,q.z) for q in v_]; tt+=[tuple(i+o for i in q) for q in t_]
    M[n]=(vv,tt)
pickle.dump(M,open("mesh.pkl","wb")); rho={"Cestello":2.75,"Piastra_anteriore":7.85,"Piastra_posteriore":7.85,"Ferrite":4.9,"Calotta_acuti":1.3,"Tromba":1.3}
print("massa stimata kg",round(sum(sum(x.Volume() for x in B[n].solids().vals())*r/1e6 for n,r in rho.items()),2),"tri",sum(len(m[1]) for m in M.values()),"tempo",round(time.time()-t0,1))
