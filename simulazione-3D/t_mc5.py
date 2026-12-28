from drv import *
f=np.geomspace(30,300,160); r=np.random.default_rng(0); o=[]
for _ in range(500):
    n=lambda s:1+r.normal()*s
    d=Drv(Fs=57*n(.07),Mms=.087*n(.04),Bl=18*n(.04),Re=6.2*n(.03),Sd=.0876*n(.015)); Vb=.0784*n(.015); Fb=50*n(.03); y=box(d,f,Vb,Fb,iters=6)["spl"]; q=y-np.interp(250,f,y); m,V,u=maxspl(d,f,Vb,Fb,S=.0303,Vmax=32.); o.append((f[q>-3][0],f[q>-6][0],np.interp(60,f,m),np.interp(80,f,m),d.Qts))
for n,c in zip(("F3 senza EQ","F6 senza EQ","max 60Hz","max 80Hz","Qts"),np.array(o).T): print("MC",n,np.percentile(c,[5,50,95]).round(2))
d=Drv(); R={}
for Vb in(.05,.06,.07,.08,.09,.1,.12): m,V,u=maxspl(d,f,Vb,50.,S=.0303,Vmax=32.); R[int(Vb*1e3)]=[round(float(np.interp(q,f,m)),1) for q in(45,50,60,70,80,100)]
print("VOL32",R)
