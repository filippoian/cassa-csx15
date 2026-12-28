from rb import *; import json,sys,time
T,YF,TB=.018,.022,.012; YB=YF+T; TILT=np.tan(np.radians(9))
def planes(g,D_):
    """anello frontale e posteriore (ottagoni con lati paralleli) -> 8 piani esterni, basso per primo"""
    W,H,Wr,Hr,xo,cf,cr=[g[k] for k in("W","H","Wr","Hr","xo","cf","cr")]; ri=TILT*D_
    def ring(x0,x1,z0,z1,q,y): # q: BR,TR,TL,BL
        return [np.array(p) for p in((x0+q[3],y,z0),(x1-q[0],y,z0),(x1,y,z0+q[0]),(x1,y,z1-q[1]),(x1-q[1],y,z1),(x0+q[2],y,z1),(x0,y,z1-q[2]),(x0,y,z0+q[3]))]
    A=ring(-W/2,W/2,0,H,cf,0.); B=ring(xo-Wr/2,xo+Wr/2,ri,ri+Hr,cr,D_); ce=(sum(A)+sum(B))/16; P=[]
    for i in range(8):
        j=(i+1)%8; n=np.cross(A[j]-A[i],B[i]-A[i]); n/=np.linalg.norm(n); d=-n@A[i]
        if n@ce+d>0: n,d=-n,-d
        assert abs(n@B[j]+d)<1e-9; P.append([*n,d])
    return np.array(P),A,B
def geo(g,D_):
    P,A,B=planes(g,D_); Pi=P.copy(); Pi[:,3]+=T; slab=lambda a,b:[[0,1,0,-b],[0,-1,0,a]]
    zi=lambda y:-(Pi[0,3]+Pi[0,1]*y)/Pi[0,2]
    zc=zi(YF)+g["Hp"]/abs(Pi[0,2])+TB+.197+.010
    return P,Pi,slab,zi,zc
def lt(P,d): # punti entro d dal piano interno del fondo
    return [[-P[0,0],-P[0,1],-P[0,2],-P[0,3]-d]]
def vols(g,D_,yp):
    P,Pi,sl,zi,zc=geo(g,D_); H=[list(x) for x in Pi]; hp=g["Hp"]; ym=(YB+D_-T)/2; c0=[g["xo"]*.5,ym,zi(ym)+.2]
    V=poly(H+sl(YB,D_-T),c0).volume; q=[0,YB+.05,zi(YB+.05)+(hp+TB)*.5]
    Vd=poly(H+lt(Pi,hp+TB)+sl(YB,yp),q).volume; ext=poly([list(x) for x in P]+sl(0,D_),c0).volume
    dr=np.pi*(.07/3*(.1755**2+.1755*.05+.05**2)+.05**2*.017+.097**2*.045+.067**2*.03)
    q2=[0,YF+.009,zi(YF+.009)+hp/2]; S=poly(H+lt(Pi,hp)+sl(YF,YB),q2).volume/T
    return V-Vd-dr,ext,S
def fit(g,Vt=.065,Fb=51.,ec=.15):
    D_,yp=.48,.3
    for _ in range(25):
        V,ext,S=vols(g,D_,yp); D_=np.clip(D_+(Vt-V)/.16,.36,.75); L=c*c*S/((2*np.pi*Fb)**2*Vt)-ec-g.get("dL",0); yp=min(max(YF+L,YB+.06),D_-T-.06)
    return D_,yp,V,ext,S,L
def ok(g,D_):
    P,Pi,sl,zi,zc=geo(g,D_); t=np.linspace(0,2*np.pi,48)
    for r,y,m in((.197,YF,.004),(.1755,YB,.012),(.1,YB+.105,.012),(.097,YB+.13,.012),(.067,YB+.165,.012)):
        X=np.c_[r*np.cos(t),0*t+y,zc+r*np.sin(t),0*t+1]
        if (X@Pi.T).max()>-m: return False
    return True
def fem(g,D_,yp,h=.07,cases=None):
    P,Pi,sl,zi,zc=geo(g,D_); H=[list(x) for x in Pi]; hp=g["Hp"]
    def build():
        o=gmsh.model.occ; ym=(YB+D_-T)/2; A=occ_poly(poly(H+sl(YB,D_-T),[g["xo"]*.5,ym,zi(ym)+.2]))
        bd=[[*(Pi[0,:3]),Pi[0,3]+hp]]+lt(Pi,hp+TB); y=(YB+yp)/2
        tool=driver(0,zc,YB)+[occ_poly(poly(H+bd+sl(YB-.0005,yp),[0,y,zi(y)+(hp+TB/2)/abs(Pi[0,2])]))]
        a=o.cut([A],tool)[0]; y=YF+.009; o.fuse(a,[occ_poly(poly(H+lt(Pi,hp)+sl(YF,YB),[0,y,zi(y)+hp/2]))])
    m=mesh(build,h)
    def ab(x):
        d=np.c_[x.T,np.ones(x.shape[1])]@Pi.T; s=(abs(d[:,1:])<1e-5).any(1)&(x[1]>YB+.09); return (x[1]>D_-T-1e-6)|(s&(d[:,0]<-hp-TB-.01))
    return solve_rb(m,Mouth(YF,1),conesel(0,zc,YB),cases(ab) if cases else {"nudo":None,"assorb":ab})
