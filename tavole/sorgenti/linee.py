import cadquery as cq,os,sys,json,math,time,numpy as np
from OCP.HLRBRep import HLRBRep_Algo,HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir,gp_Trsf,gp_Pln,gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepLib import BRepLib
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GCPnts import GCPnts_TangentialDeflection
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
D=os.path.expanduser("~/Documents/Cassa-CSX15/"); SC="LAVORO/"
J=json.load(open(SC+"v3/parts4.json")); ZC=J["zc"]*1000; a9=math.radians(-9); RM=np.array([[1,0,0],[0,math.cos(a9),-math.sin(a9)],[0,math.sin(a9),math.cos(a9)]])
def trasf(s,M,t=(0,0,0)):
    q=gp_Trsf(); M=np.asarray(M,float); q.SetValues(*M[0],float(t[0]),*M[1],float(t[1]),*M[2],float(t[2])); return cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped,q,True).Shape())
sol=lambda f:cq.importers.importStep(D+f).solids().vals()
NF=["frontale","schienale","mensola","N_schienale","N_fianco_DX","N_spigolo_DX","N_cielo","N_spigolo_SX","N_fianco_SX","ingombro","piastra","man_DX","man_DX","man_DX","man_DX","man_SX","man_SX","man_SX","man_SX","piede","piede","piede","piede","griglia"]+["dist"]*6+["guscio"]
def cassa(): return [(n,s) for n,s in zip(NF,sol("Cassa-CSX15-v4.2-finale.step")) if n!="ingombro"]
def nomi_alt():
    import re; tx=open(D+"altoparlante/CSX15.step",errors="ignore").read(); return re.findall(r"PRODUCT\('([^']*)'",tx)[1:]
IA={0:"Cestello",1:"Guarnizione",2:"Sospensione",3:"Cono",4:"Centratore",5:"Supporto_bobina",6:"Bobina",7:"Tromba",8:"Retina_gola",9:"Fondo_gola",13:"Piastra_anteriore",14:"Ferrite",15:"Colla",16:"Piastra_posteriore",17:"Calotta_acuti",18:"Etichetta",36:"Morsettiera"}
def altop():
    R=[]
    for i,s in enumerate(sol("altoparlante/CSX15.step")): R.append((IA.get(i) or ("Viti_gola" if i<13 else "Scritta" if i<32 else "Morsetti_acuti" if i<36 else "Linguette" if i<39 else "Morsettiera" if i==39 else "Trecce"),s))
    return R
def alt_in_cassa():
    b=math.radians(22.5); A=np.array([[-1,0,0],[0,0,1],[0,1,0]],float); B=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]); M=RM@B@A; t=RM@np.array([0,8.8,ZC]); return [(n,trasf(s,M,t)) for n,s in altop()]
PANN=["fondo","spigolo_basso_DX","fianco_DX","spigolo_alto_DX","cielo","spigolo_alto_SX","fianco_SX","spigolo_basso_SX","frontale","schienale","mensola","N_schienale","N_fianco_DX","N_spigolo_DX","N_cielo","N_spigolo_SX","N_fianco_SX"]
def pannelli(): return {n:trasf(s,RM) for n,s in zip(PANN,sol("Cassa-CSX15-v4.2-pannelli-da-tagliare.step"))}
SOLO=set()
def poli(sh,defl):
    o=[]
    if sh is None or sh.IsNull(): return o
    BRepLib.BuildCurves3d_s(sh)
    for e in cq.Shape.cast(sh).Edges():
        try: p=GCPnts_TangentialDeflection(BRepAdaptor_Curve(e.wrapped),.06,defl)
        except Exception: continue
        P=[(p.Value(i).X(),p.Value(i).Y()) for i in range(1,p.NbPoints()+1)]
        if sum(math.dist(a,b) for a,b in zip(P,P[1:]))>.15: o.append([(round(x,2),round(y,2)) for x,y in P])
    return o
def vista(L,occhio,su,nascoste=True,defl=.08):
    """L: [(gruppo, solido)]; occhio: direzione verso chi guarda. Uscita {gruppo:{v,h}} in mm, y verso l'alto"""
    z=np.array(occhio,float); z/=np.linalg.norm(z); x=np.cross(su,z); x/=np.linalg.norm(x); pr=HLRAlgo_Projector(gp_Ax2(gp_Pnt(0,0,0),gp_Dir(*z),gp_Dir(*x))); G={}
    for n,s in L: G.setdefault(n,[]).append(s)
    C={n:cq.Compound.makeCompound(q).wrapped for n,q in G.items()}; h=HLRBRep_Algo(); [h.Add(c,0) for c in C.values()]; h.Projector(pr); h.Update(); h.Hide(); T=HLRBRep_HLRToShape(h); R={}
    for n,c in C.items():
        v=[];d=[]
        for f in("OutLineVCompound",) if n in SOLO else("VCompound","OutLineVCompound"): 
            q=getattr(T,f)(c); v+=poli(q,defl) if q is not None else []
        if nascoste:
            for f in("HCompound","OutLineHCompound"): q=getattr(T,f)(c); d+=poli(q,defl) if q is not None else []
        R[n]=dict(v=v,h=d)
    return R
def taglio_x(L,x=0.,tieni=-1):
    """meta' con x<piano e contorni della sezione (coordinate y,z)"""
    b=cq.Workplane("XY").box(2000,4000,4000).translate((x+tieni*1000,0,0)).val(); pl=cq.Face.makePlane(4000,4000,(x,0,0),(1,0,0)); M=[];S={}
    for n,s in L:
        bb=s.BoundingBox()
        if bb.xmin>=x-1e-6: continue
        if bb.xmax<=x: M.append((n,s)); continue
        for q in cq.Shape.cast(BRepAlgoAPI_Common(s.wrapped,b.wrapped).Shape()).Solids(): M.append((n,q))
        for f in cq.Shape.cast(BRepAlgoAPI_Common(s.wrapped,pl.wrapped).Shape()).Faces():
            W=[]
            for w in [f.outerWire()]+f.innerWires():
                T=[]
                for e in w.Edges():
                    p=GCPnts_TangentialDeflection(BRepAdaptor_Curve(e.wrapped),.05,.05); T.append([(p.Value(i).Y(),p.Value(i).Z()) for i in range(1,p.NbPoints()+1)])
                P=T.pop(0)
                while T: # concatena sempre il tratto piu' vicino, nel verso giusto
                    d,i,r=min((math.dist(P[-1],q[-1 if r else 0]),i,r) for i,q in enumerate(T) for r in(0,1))
                    if d>.5 and min(math.dist(P[0],q[r]) for q in T for r in(0,-1))<d: P=P[::-1]; d,i,r=min((math.dist(P[-1],q[-1 if r else 0]),i,r) for i,q in enumerate(T) for r in(0,1))
                    q=T.pop(i); P+=q[::-1] if r else q
                W.append([(round(u,2),round(v,2)) for u,v in P])
            S.setdefault(n,[]).append(W)
    return M,S
def ordina(w):
    from OCP.BRepTools import BRepTools_WireExplorer
    x=BRepTools_WireExplorer(w.wrapped); E=[]
    while x.More(): E.append(cq.Edge(x.Current())); x.Next()
    if len(E)>1: # verso del primo spigolo
        a=E[0]; p=[tuple(a.startPoint().toTuple()),tuple(a.endPoint().toTuple())]; b=[tuple(E[1].startPoint().toTuple()),tuple(E[1].endPoint().toTuple())]
        if min(math.dist(p[0],q) for q in b)<min(math.dist(p[1],q) for q in b): E=E[1:]+E[:1]
    return E
# cerniere come nel video
PO={k[7:]:np.array(v) for k,v in J["parts"].items() if k[:7]=="Guscio_"}; WW=lambda u:RM@np.asarray(u,float)
CAT=[("fondo",None),("spigolo_basso_DX","fondo"),("fianco_DX","spigolo_basso_DX"),("spigolo_alto_DX","fianco_DX"),("cielo","spigolo_alto_DX"),("spigolo_basso_SX","fondo"),("fianco_SX","spigolo_basso_SX"),("spigolo_alto_SX","fianco_SX")]
def rod(d,t): K=np.array([[0,-d[2],d[1]],[d[2],0,-d[0]],[-d[1],d[0],0]]); return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K
def piega(f):
    T={"fondo":np.eye(4)}
    for b,a in CAT:
        if not a: continue
        A,B=PO[a][0],PO[b][0]; d=np.cross(B[:3],A[:3]); th=math.atan2(np.linalg.norm(d),A[:3]@B[:3]); d/=np.linalg.norm(d); p=np.linalg.lstsq(np.array([A[:3],B[:3],[0,1,0]]),-np.array([A[3],B[3],-.245]),rcond=None)[0]*1000; R=rod(WW(d),th*f); p=WW(p); M=np.eye(4); M[:3,:3]=R; M[:3,3]=p-R@p; T[b]=T[a]@M
    return T
def salva(n,R): json.dump(R,open(SC+f"blu/{n}.json","w")); print("OK",n,{k:(len(v["v"]),len(v["h"])) for k,v in R.items()} if n[0]!="s" else list(R),round(time.time()-t0,1),"s",flush=True)
t0=time.time()
if __name__=="__main__":
    q=sys.argv[1]
    if q=="fronte":
        C=cassa(); A=alt_in_cassa(); F=(0,-1,0); U=(0,0,1); salva("fronte1",vista([c for c in C if c[0][:2]!="N_"],F,U)); salva("fronte2",vista([c for c in C if c[0] not in("griglia","dist") and c[0][:2]!="N_"]+A,F,U))
    if q=="lato":
        C=cassa(); A=alt_in_cassa(); L=C+A; salva("lato",vista([c for c in C if c[0][-2:]!="SX"]+[a for a in A if a[0] in("Cestello","Ferrite","Piastra_posteriore","Calotta_acuti","Cono","Tromba")],(1,0,0),(0,0,1)))
        M,S=taglio_x(L); salva("sezl",vista(M,(1,0,0),(0,0,1),False)); salva("sez_c",{k:v for k,v in S.items()})
    if q=="alt":
        A=altop(); salva("alt_f",vista(A,(0,0,-1),(0,1,0),False)); salva("alt_r",vista(A,(0,0,1),(0,1,0),False)); M,S=taglio_x(A); salva("alt_l",vista(M,(1,0,0),(0,1,0),False)); salva("salt_c",S); salva("alt_s",vista(A,(1,0,0),(0,1,0),False))
    if q=="piani":
        P=pannelli(); F=piega(1.); salva("sviluppo",vista([(n,trasf(P[n],F[n][:3,:3],F[n][:3,3])) for n in PO],(0,0,1),(0,1,0)))
        AX=RM@np.array([0,1.,0]); R={}
        for n in list(PO)+["frontale","schienale","mensola"]:
            nn=WW(PO[n][0,:3]) if n in PO else -AX if n!="mensola" else np.array([0,0,-1.]); ey=AX if n in PO else RM@np.array([0,0,1.]) if n!="mensola" else AX; nn=nn/np.linalg.norm(nn); ey=ey-ey@nn*nn; ey/=np.linalg.norm(ey); s=trasf(P[n],np.array([np.cross(ey,-nn),ey,-nn])); R[n]=vista([("p",s)],(0,0,1),(0,1,0))["p"]
        salva("taglio",R)
    if q=="piega":
        P=pannelli()
        for i,f in enumerate((1.,.8,.6,.4,.2,0.)): F=piega(f); salva(f"piega{i}",vista([(n,trasf(P[n],F[n][:3,:3],F[n][:3,3])) for n in PO],(.42,-.80,.46),(0,0,1),False))
    if q=="esploso":
        SOLO.add("Sospensione")
        P=pannelli(); C=cassa(); A=alt_in_cassa(); AX=RM@np.array([0,1.,0]); L=[]; sp=lambda s,v:trasf(s,np.eye(3),v)
        for n,s in C:
            if n=="griglia": L.append((n,sp(s,AX*-760)))
            elif n=="dist": L.append((n,sp(s,AX*-690)))
            elif n=="piastra": L.append((n,sp(s,AX*560)))
            elif n[:3]=="man": L.append((n,sp(s,np.array([190 if n[-2:]=="DX" else -190,0,0]))))
            elif n=="piede": L.append((n,sp(s,(0,0,-150))))
        L+=[(n,sp(s,AX*-430)) for n,s in A]
        for n,s in P.items(): L.append((n,sp(s,WW(PO[n][0,:3])*70 if n in PO else AX*{"frontale":-215,"mensola":-90,"schienale":400}[n] if n[:2]!="N_" else AX*230)))
        a,e=math.radians(58),math.radians(20); salva("esploso",vista(L,(-math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)),(0,0,1),False,.12))
    if q=="profilo":
        P=pannelli(); F=piega(1.); salva("profilo",vista([(n,trasf(P[n],F[n][:3,:3],F[n][:3,3])) for n in PO],(0,-1,0),(0,0,1),False))
