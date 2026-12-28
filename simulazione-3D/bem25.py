from bem5 import *
up=-ng; fw=np.array([0,-1.,0]); fw=fw-(fw@up)*up; fw/=np.linalg.norm(fw); O=[]; src=np.array([0,YF,zc])
g0=np.array([0,0.,0]); g0=g0-((g0@ng)+dg)*ng
for dist in(2.,3.,4.5):
    for hh in(1.1,1.4,1.7):
        for az in(0,20): th=np.radians(az); O.append(g0+fw*dist*np.cos(th)+np.array([1,0,0])*dist*np.sin(th)+up*hh)
O=np.array(O); RO=np.linalg.norm(O-src,axis=1)
if __name__=="__main__":
    j,nj=int(sys.argv[1]),int(sys.argv[2]); t,C,n,A=prep(.045); F=np.r_[np.array([40,60,80,100,130]),np.arange(160,1000,30.),np.arange(1000,1301,50.)][j::nj]
    rr=np.hypot(C[:,0],C[:,2]-zc); bf=abs(C[:,1]-YF)<1e-6; cone=bf&(rr<.167)&(rr>.091); mo=bf&((np.c_[C,np.ones(len(C))]@Pi[0])>-G4["Hp"]); out=[]
    for f in F:
        w=2*np.pi*f; y=[]
        for s in(cone,mo): vn=np.zeros(len(C),complex); vn[s]=1/(2*A[s].sum()); y.append(solveb(t,C,n,A,w,vn,O)*np.exp(1j*w/c*RO)*RO)
        out.append(np.r_[f,y[0],y[1]])
    np.save(f"b5_{j}.npy",np.array(out))
