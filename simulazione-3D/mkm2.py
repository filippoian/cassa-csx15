def patch(src,dst,reps):
    s=open(src).read()
    for a,b in reps: assert s.count(a)>=1,(src,a); s=s.replace(a,b)
    open(dst,"w").write(s)
patch("bem.py","bem5.py",[("from final import *","from final5 import *"),("ac.npz","ac5.npz"),("s=o.cut([A],[B])[0]; X=","s=o.cut([A],[B,cupv(P,zc,1,-.01,HDP)])[0]; X="),("&(C[:,1]+n[:,1]*1e-4<YF)); n[ins]*=-1","&(C[:,1]+n[:,1]*1e-4<YF))&~incup(C+n*1e-4,P,zc,-.01,HDP); n[ins]*=-1")])
patch("bem2.py","bem25.py",[("from bem import *","from bem5 import *"),('f"b2_{j}.npy"','f"b5_{j}.npy"')])
patch("strutt.py","strutt5.py",[("from final import *","from final5 import *"),("ac.npz","ac5.npz"),('f"st_{brace}.npy"','f"st5_{brace}.npy"'),
 ("s=o.cut([A],[B,K,m,d])[0]","s=o.cut([A],[B,K,m,d]+[cupv(P,zc,q,-.01,.0179) for q in(1,-1)])[0]"),
 ("    o.fuse(s,add)\nm=None","    CU=[]\n    for q in(1,-1): CU+=o.cut([cupv(P,zc,q,.0,HDP,.004)],[cupv(P,zc,q,-.01,HDP-.004)])[0]\n    b_=o.fuse(s,add)[0]; o.fuse(b_,CU)\nm=None"),
 ("K=fe.asm(linear_elasticity(*lame_parameters(E,nu)),ib); M=rw*fe.asm(fe.BilinearForm(lambda u,v,w:dot(u,v)),ib); V=M.sum()/3",
  """cm=m.p[:,m.t].mean(1).T; st=incup(cm,P,zc,0.,HDP,.0045)&~incup(cm,P,zc,-.01,HDP-.0041); iw,is_=np.where(~st)[0],np.where(st)[0]; bs=lambda i:fe.Basis(m,e,intorder=4,elements=i); Bw,Bs=bs(iw),bs(is_); mf=fe.BilinearForm(lambda u,v,w:dot(u,v)); K=fe.asm(linear_elasticity(*lame_parameters(E,nu)),Bw)+fe.asm(linear_elasticity(*lame_parameters(5.7e9,.3)),Bs); Mw=rw*fe.asm(mf,Bw); Ms=2355.*fe.asm(mf,Bs); M=Mw+Ms; V=Mw.sum()/3; print("vaschette kg",round(Ms.sum()/3,2))"""),
 ("inn=((D1@Pi.T)<1e-6).all(1)&","cav=incup(mid.T,P,zc,-.01,HDP-.0035,.0005); inn=((D1@Pi.T)<1e-6).all(1)&~cav&"),
 ("|(abs(mid[1]-YF)<1e-6))","|(abs(mid[1]-YF)<1e-6)|cav)")])
s=open("sysm2.py").read()
for a,b in(("from bem2 import *","from bem25 import *"),('"ac.npz"','"ac5.npz"'),('f"b2_{j}.npy"','f"b5_{j}.npy"'),("for j in range(3)","for j in range(4)"),('"sys2.npz"','"sys5.npz"'),("sys2.png","sys5.png"),(".080,50.",".0784,50."),(".08,50.",".0784,50.")): assert a in s,a; s=s.replace(a,b)
open("sysm5.py","w").write(s)
