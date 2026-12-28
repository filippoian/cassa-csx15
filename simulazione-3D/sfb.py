from final5 import *; from scipy.sparse.linalg import eigsh; from scipy.spatial import cKDTree; import time
brace=sys.argv[1]; h=float(sys.argv[2]); a=np.load("ac5.npz"); zc=float(a["zc"]); P,Pi,sl,zi,_=geo(G4,D4); H=[list(x) for x in Pi]; hp=G4["Hp"]; t0=time.time()
E,nu,rw,eta=8.7e9,.2,690.,(.043 if 'bit' in brace else .02)
def build():
    o=gmsh.model.occ; c0=[0,.2,.3]; A=occ_poly(poly([list(x) for x in P]+sl(0,D4),c0)); B=occ_poly(poly(H+sl(-.01,YF),[0,.005,.3])); K=occ_poly(poly(H+sl(YB,D4-T),c0)); m=occ_poly(poly(H+lt(Pi,hp)+sl(YF-.001,YB+.001),[0,.03,zi(.03)+.04])); d=(3,o.addCylinder(0,YF-.001,zc,0,T+.002,0,.1755))
    s=o.cut([A],[B,K,m,d]+[cupv(P,zc,q,-.01,.0179) for q in(1,-1)])[0]; add=[occ_poly(poly(H+[[*Pi[0,:3],Pi[0,3]+hp]]+lt(Pi,hp+TB)+sl(YB,YP4),[0,.15,zi(.15)+hp+TB/2]))]
    if brace=="telaio":
        q=[0,.36,.3]; R=occ_poly(poly(H+sl(.352,.370),q)); Hi=[[*p[:3],p[3]+.045] for p in Pi]; R2=occ_poly(poly(Hi+sl(.34,.38),q)); r=o.cut([R],[R2])[0]; bar=occ_poly(poly(H+sl(.352,.370)+[[0,0,1,-(.345)],[0,0,-1,.300]],[0,.36,.32])); add+=r+[bar]
    if 'tir' in brace: add+=[occ_poly(poly(H+sl(.33,.39)+[[0,0,1,-.409],[0,0,-1,.391]],[0,.36,.40])),occ_poly(poly(H+sl(.33,.39)+[[1,0,0,-.009],[-1,0,0,-.009]],[0,.36,.35]))]
    CU=[]
    for q in(1,-1): CU+=o.cut([cupv(P,zc,q,.0,HDP,.004)],[cupv(P,zc,q,-.01,HDP-.004)])[0]
    b_=o.fuse(s,add)[0]; o.fuse(b_,CU)
m=None
gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0); gmsh.model.add("s"); build(); gmsh.model.occ.synchronize(); assert len(gmsh.model.getEntities(3))==1
gmsh.option.setNumber("Mesh.MeshSizeMax",h); gmsh.option.setNumber("Mesh.MeshSizeMin",h*.5); gmsh.model.mesh.generate(3); t,x,_=gmsh.model.mesh.getNodes(); el=gmsh.model.mesh.getElementsByType(4)[1]; ix=np.zeros(int(t.max())+1,int); ix[t.astype(int)]=np.arange(len(t)); TT=ix[el.astype(int)].reshape(-1,4); X=x.reshape(-1,3); us=np.unique(TT); k=-np.ones(len(X),int); k[us]=np.arange(len(us)); m=fe.MeshTet(np.ascontiguousarray(X[us].T),np.ascontiguousarray(k[TT].T)); gmsh.finalize()
from skfem.models.elasticity import linear_elasticity,lame_parameters
e=fe.ElementVector(fe.ElementTetP2()); ib=fe.Basis(m,e,intorder=4); cm=m.p[:,m.t].mean(1).T; st=incup(cm,P,zc,0.,HDP,.0045)&~incup(cm,P,zc,-.01,HDP-.0041); iw,is_=np.where(~st)[0],np.where(st)[0]; bs=lambda i:fe.Basis(m,e,intorder=4,elements=i); Bw,Bs=bs(iw),bs(is_); mf=fe.BilinearForm(lambda u,v,w:dot(u,v)); K=fe.asm(linear_elasticity(*lame_parameters(E,nu)),Bw)+fe.asm(linear_elasticity(*lame_parameters(5.7e9,.3)),Bs); Mw=rw*fe.asm(mf,Bw); Ms=2355.*fe.asm(mf,Bs); M=Mw+Ms; V=Mw.sum()/3; print("vaschette kg",round(Ms.sum()/3,2))
bf=m.boundary_facets(); mid=m.p[:,m.facets[:,bf]].mean(1); fb=lambda s,i=4:fe.FacetBasis(m,e,facets=bf[s],intorder=i); D1=np.c_[mid.T,np.ones(mid.shape[1])]
ring=(abs(mid[1]-YF)<1e-6)&(np.hypot(mid[0],mid[2]-zc)<.197); Br=fb(ring); Ar=fe.asm(fe.Functional(lambda w:1+0*w.x[0]),Br); M=M+9.3/Ar*fe.asm(fe.BilinearForm(lambda u,v,w:dot(u,v)),Br)
vals,vec=eigsh(K,k=45,M=M,sigma=-(2*np.pi*40)**2); fn=np.sqrt(np.maximum(vals,0))/2/np.pi; o=fn>20; vals,vec,fn=vals[o],vec[:,o],fn[o]
cav=incup(mid.T,P,zc,-.01,HDP-.0035,.0005); inn=((D1@Pi.T)<1e-6).all(1)&~cav&(mid[1]>YB-1e-6)&(mid[1]<D4-T+1e-6); out=((abs(D1@P.T)<1e-6).any(1)|(abs(mid[1]-D4)<1e-6)|(abs(mid[1]-YF)<1e-6)|cav); Bi=fb(inn); Bo=fb(out)
Fg=a["F"][a["F"]>=60]; Fg=np.unique(np.r_[Fg[Fg<220][::12],Fg[Fg>=220]]); T_=cKDTree(a["X"].T); xq=np.asarray(Bi.global_coordinates()); idx=T_.query(xq.reshape(3,-1).T)[1].reshape(xq.shape[1:])
Fy=fe.asm(fe.LinearForm(lambda v,w:v[1]),Br)/Ar; J=[abs(a["F"]-f).argmin() for f in Fg]
cN=fe.LinearForm(lambda v,w:-w["p"]*dot(v,w.n)); G=np.linspace(0,1,1); u=np.random.default_rng(0).normal(size=(60,3)); u/=np.linalg.norm(u,axis=1)[:,None]
xo_=np.asarray(Bo.global_coordinates()); nn=Bo.normals if hasattr(Bo,'normals') else None; phi=[Bo.interpolate(vec[:,i]) for i in range(len(fn))]; no=np.asarray(nn); W=Bo.dx; ph=np.array([(np.asarray(p.value)*no).sum(0) for p in phi]); R=[]
print(brace,"dof",K.shape[0],"massa legno %.1f kg"%V,"modi Hz",fn[:12].round(0),round(time.time()-t0,1),"s")
for f,j in zip(Fg,J):
    w=2*np.pi*f; p=a["P"][j][idx]; Fv=fe.asm(cN,Bi,p=p.real)+1j*fe.asm(cN,Bi,p=p.imag); Fv=Fv+(-1j*w*DR.Mms*a["v"][j])*Fy
    q=(vec.T@Fv)/(vals*(1+1j*eta)-w*w); vn=1j*w*np.tensordot(q,ph,1); s=0
    for d in u: s+=abs((vn*np.exp(1j*w/c*np.tensordot(d,xo_,1))*W).sum())**2
    pr=w*rho/(2*np.pi)*np.sqrt(s/len(u)); R.append(20*np.log10(pr/2e-5)-a["tot"][j])
R=np.array(R); np.save(f"sfb_{brace}.npy",np.c_[Fg,R]); z=(Fg>=220)&(Fg<=750); print(brace,"sfb_","n",len(Fg),"max %.1f a %d Hz"%(R[z].max(),Fg[z][R[z].argmax()]),"media energetica %.1f"%(10*np.log10(np.mean(10**(R[z]/10)))),"percentile95 %.1f"%np.percentile(R[z],95),round(time.time()-t0,1),"s")
