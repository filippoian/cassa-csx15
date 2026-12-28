# versione leggera dal file STEP -> mesh2.pkl
import cadquery as cq,pickle; from OCP.STEPCAFControl import STEPCAFControl_Reader as R; from OCP.TDocStd import TDocStd_Document as Doc; from OCP.TCollection import TCollection_ExtendedString as ES
a=cq.Assembly.importStep("CSX15.step") if hasattr(cq.Assembly,"importStep") else None
from OCP.TopLoc import TopLoc_Location
M={}
def giro(n):
    for c in n.children: giro(c)
    if n.obj is not None:
        nm=n.name.split("/")[-1]; sh=n.obj if isinstance(n.obj,cq.Shape) else n.obj.val(); vv,tt=[],[]
        from OCP.BRepTools import BRepTools; BRepTools.Clean_s(sh.wrapped)
        tol,an=(.12,.28) if nm in("Tromba","Cono","Sospensione","Ferrite") else (.3,.42)
        for x in sh.Solids(): v,t=x.tessellate(tol,an); o=len(vv); vv+=[(q.x,q.y,q.z) for q in v]; tt+=[tuple(i+o for i in q) for q in t]
        M[nm]=(vv,tt)
giro(a); pickle.dump(M,open("mesh2.pkl","wb")); print({k:len(v[1]) for k,v in M.items()},sum(len(v[1]) for v in M.values()))
