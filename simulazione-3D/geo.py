# geometria di ogni pannello letta dallo STEP -> pezzi.json (mm, faccia di riferimento vista di fronte)
import gmsh,numpy as np,json,os
S=os.path.expanduser("~/Documents/Cassa-CSX15/Cassa-CSX15-v4.2-pannelli-da-tagliare.step")
gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0); gmsh.option.setString("Geometry.OCCTargetUnit","MM")
gmsh.model.occ.importShapes(S); gmsh.model.occ.synchronize(); o=gmsh.model
ID={"Guscio_fondo":"A","Guscio_cielo":"B","Guscio_spigolo_basso_DX":"C-dx","Guscio_spigolo_basso_SX":"C-sx","Guscio_fianco_DX":"D-dx","Guscio_fianco_SX":"D-sx","Guscio_spigolo_alto_DX":"E-dx","Guscio_spigolo_alto_SX":"E-sx","Frontale":"F","Schienale":"G","Mensola_reflex":"H"}
def loops(f):
    R=[]
    for cs in o.occ.getCurveLoops(f)[1]:
        cs=[abs(c) for c in cs]
        if len(cs)<=2 and o.getType(1,cs[0])=="Circle":
            c=np.array(o.occ.getCenterOfMass(1,cs[0])); R.append(("c",c,sum(o.occ.getMass(1,x) for x in cs)/2/np.pi)); continue
        E=[[p[1] for p in o.getBoundary([(1,c)],oriented=False)] for c in cs]; seq=E[0][:]; E=E[1:]
        while E:
            for e in E:
                if seq[-1] in e: seq.append(e[1] if e[0]==seq[-1] else e[0]); E.remove(e); break
            else: raise RuntimeError("contorno aperto")
        R.append(("p",np.array([o.getValue(0,p,[]) for p in seq[:-1]])))
    return R
P={}
for _,t in o.getEntities(3):
    k=o.getEntityName(3,t).split("/")[-1]
    if k not in ID: continue
    fs=[f for _,f in o.getBoundary([(3,t)],oriented=False)]
    pl=sorted((f for f in fs if o.getType(2,f)=="Plane"),key=lambda f:-o.occ.getMass(2,f)); a,b=pl[:2]
    nn=lambda f:np.array(o.getNormal(f,[.5,.5]))
    if k=="Mensola_reflex" and nn(a)[2]<0: a,b=b,a
    n=nn(a); ca,cb=(np.array(o.occ.getCenterOfMass(2,f)) for f in(a,b)); n=n*np.sign((ca-cb)@n)
    if k[:3]=="Gus": e=np.array([0,-1. if k.endswith("SX") else 1.,0])
    else: e=np.array([1.,0,0])
    e=e-(e@n)*n; e/=np.linalg.norm(e); g=np.cross(n,e); th=(ca-cb)@n
    D={"id":ID[k],"spess":float(th),"vol":o.occ.getMass(3,t)}; L={}
    for nm,f in(("rif",a),("opp",b)):
        A=loops(f); A.sort(key=lambda q:-(np.ptp(q[1]@e)+np.ptp(q[1]@g)) if q[0]=="p" else 0); L[nm]=A
    pr=lambda X:np.c_[X@e,X@g]
    ra,rb=pr(L["rif"][0][1]),pr(L["opp"][0][1]); m=np.minimum(ra.min(0),rb.min(0))
    ccw=lambda X:X if sum(X[i-1][0]*X[i][1]-X[i][0]*X[i-1][1] for i in range(len(X)))>0 else X[::-1]
    ra,rb=ccw(ra-m),ccw(rb-m); j=min(range(len(rb)),key=lambda j:np.abs(np.roll(rb,-j,0)-ra).sum()); rb=np.roll(rb,-j,0)
    ang=[]
    for i in range(len(ra)):
        p,q=ra[i],ra[(i+1)%len(ra)]; d=(q-p)/np.linalg.norm(q-p); out=np.array([d[1],-d[0]]); ang.append(float(np.degrees(np.arctan2((rb[i]-p)@out,th)))) # + : la faccia opposta sporge
    D.update(rif=ra.tolist(),opp=rb.tolist(),ang=ang,fori=[],tasche=[])
    for q in L["rif"][1:]:
        if q[0]=="c": D["fori"].append([*(pr(q[1][None])[0]-m).tolist(),2*q[2]])
        else: D["tasche"].append((pr(q[1])-m).tolist())
    P[k]=D
f=P["Frontale"]; c=max(f["fori"],key=lambda q:q[2]); f["dist"]=[[c[0]+x,c[1]-y] for x,y in[(204,200),(-204,200),(172,-194),(-172,-194),(0,-226),(0,206)]]
json.dump(P,open("pezzi.json","w"),indent=1)
from shapely.geometry import Polygon,Point
old=json.load(open("../v3/poly4.json"))
for k,d in P.items():
    r,s=np.array(d["rif"]),np.array(d["opp"]); A=lambda X:Polygon(X).area; mid=(r+s)/2
    foro=sum(np.pi*q[2]**2/4 for q in d["fori"])+sum(A(q) for q in d["tasche"]); V=((A(r)+4*A(mid)+A(s))/6-foro)*d["spess"]
    pq=lambda k_:sorted(np.linalg.norm(np.roll(k_,-1,0)-k_,axis=1).round(1)); oo=max(np.abs(np.array(pq(r))-pq(np.array(old[k][w]))).max() for w in["fuori"]) if k not in("Schienale","Mensola_reflex") else "-"
    al=np.vstack([r,s]); print(d["id"],"sp",round(d["spess"],2),"ingombro",np.ptp(al,0).round(1),"ang",np.round(d["ang"],1),"vol err %",round((V/d["vol"]-1)*100,2),"vs PDF",oo,"fori",[[round(z,1) for z in q] for q in d["fori"]][:2],len(d["fori"]),"tasche",[np.round(q,1).tolist() for q in d["tasche"]])
print("distanza minima distanziali-bordo",[round(Polygon(f["opp"]).exterior.distance(Point(q)),1) for q in f["dist"]],"da fori viti",round(min(np.hypot(q[0]-h[0],q[1]-h[1]) for q in f["dist"] for h in f["fori"] if h[2]<50),1))
