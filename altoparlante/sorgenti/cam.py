import numpy as np; from scipy.optimize import least_squares
# asse z lungo l'altoparlante (0 = faccia guarnizione, + verso il magnete), x a destra, y verso chi guarda
def proj(P,c,front):
    D,e,f,cy=c; P=np.atleast_2d(P).astype(float); x,y,z=P.T; u=-z if front else z # u = alto
    # camera a distanza D, altezza angolare e sopra il piano, guarda l'origine
    dep=D-(y*np.cos(e)+u*np.sin(e)); up=u*np.cos(e)-y*np.sin(e); return np.c_[750+f*x/dep,cy-f*up/dep]
th=np.radians(np.arange(0,360,1.))
def ring(R,z): return np.c_[R*np.sin(th),R*np.cos(th),np.full(360,z)]
def ext(R,z,c,fr): q=proj(ring(R,z),c,fr); return q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max()
def res(p,out=False):
    c1=p[:4]; c2=p[4:8]; Rm,z1,z2,Rb,zb,Rc,zc0,zc1,Rh,zh,tf=p[8:]; r=[]
    a=ext(197,3,c1,1); r+=[a[1]-a[0]-1404]; r+=[ext(197,0,c1,1)[2]-413, ext(197,tf,c1,1)[3]-833]
    a=ext(Rm,(z1+z2)/2,c1,1); r+=[a[1]-a[0]-646]; r+=[ext(Rm,z2,c1,1)[3]-1200,ext(Rm,z1,c1,1)[3]-1103]
    a=ext(Rh,zh,c1,1); r+=[a[1]-a[0]-641,a[2]-502,a[3]-684]
    a=ext(197,tf/2,c2,0); r+=[a[1]-a[0]-1388]; r+=[ext(197,0,c2,0)[3]-1226,ext(197,tf,c2,0)[3]-1172]
    a=ext(Rm,(z1+z2)/2,c2,0); r+=[a[1]-a[0]-680]; r+=[ext(Rm,z2,c2,0)[3]-497,ext(Rm,z1,c2,0)[3]-600]
    a=ext(Rb,zb,c2,0); r+=[a[1]-a[0]-651,a[3]-473,a[2]-328]
    a=ext(Rc,zc0,c2,0); r+=[a[1]-a[0]-471,a[3]-443]; r+=[ext(Rc,zc1,c2,0)[3]-403]
    r+=[(tf-13)*4,(Rh-91)*8]
    q=proj([[0,45,193]],c1,1)[0]; r+=[(q[1]-1262)*.3]
    return np.array(r)
p0=[1500,.26,5300,600,1500,.3,5300,1000,95,125,155,90,163,66,164,174,91,2,13]
s=least_squares(res,p0,loss="soft_l1",f_scale=2,x_scale=np.abs(p0)); p=s.x
print("foto1 D %.0f e %.1f° f %.0f cy %.0f"%(p[0],np.degrees(p[1]),p[2],p[3])); print("foto2 D %.0f e %.1f° f %.0f cy %.0f"%(p[4],np.degrees(p[5]),p[6],p[7]))
for n,v in zip("R_ferrite z_ferr1 z_ferr2 R_piastra_post z_piastra R_calotta z_cal0 z_cal1 R_tromba z_tromba sp_flangia".split(),p[8:]): print(n,round(v,1))
print("residui px",np.round(res(p),1)); np.save("cam.npy",p)
