def patch(src,dst,reps):
    s=open(src).read()
    for a,b in reps: assert s.count(a)>=1,(src,a); s=s.replace(a,b)
    open(dst,"w").write(s)
patch("fem2.py","fem3.py",[("def setup(","""HY,HZ,HL,HH,HDP=.201,.052,.1715,.112,.060 # maniglia: centro (y, z sopra asse), foro, profondita' totale
def cup(P,zc,s,d0,d1,e=0.): # parallelepipedo tra profondita' d0 e d1 sotto la faccia esterna del fianco
    n=P[2 if s>0 else 6]; t=np.array([-n[1]*s,n[0]*s,0.]); t=t if t[1]>0 else -t; z=zc+HZ; x=-(n[3]+n[1]*HY)/n[0]; c0=np.array([x,HY,z]); H=[[*n[:3],n[3]+d0],[*(-n[:3]),-n[3]-d1]]
    for v,L in((t,HL),(np.array([0,0,1.]),HH)): H+=[[*v,-(v@c0)-L/2-e],[*(-v),(v@c0)-L/2-e]]
    return H,c0-n[:3]*(d0+d1)/2
cupv=lambda P,zc,s,d0,d1,e=0.:occ_poly(poly(*cup(P,zc,s,d0,d1,e)))
def incup(X,P,zc,d0,d1,e=0.):
    q=np.c_[X,np.ones(len(X))]; return np.any([(q@np.array(cup(P,zc,s,d0,d1,e)[0]).T<1e-6).all(1) for s in(1,-1)],0)
CUPS=True
def setup("""),
 ("tool=driver(0,zc,YB)+[","tool=driver(0,zc,YB)+([cupv(P,zc,s,.0175,HDP) for s in(1,-1)] if CUPS else [])+["),
 ("C2=o.cut([Q],[C])[0]","C2=o.cut([Q],[C]+([cupv(P,zc,s,.0175,HDP) for s in(1,-1)] if CUPS else []))[0]")])
patch("final.py","final5.py",[("from fem2 import *","from fem3 import *"),('"ac.npz"','"ac5.npz"'),('"alt_%s.npy"','"alt5_%s.npy"')])
s=open("final5.py").read(); i=s.index('if __name__'); open("final5.py","w").write(s[:i]+'''if __name__=="__main__":
    k=sys.argv[1]
    if k=="ac":
        o=run(G4,D4,YP4,.06,full=True); p=o["m"].p; q=o["ib"].nodal_dofs[0]; np.savez("ac5.npz",F=FF,v=o["v"],Qp=o["Qp"],P=o["P"][:,q],X=p,tot=o["tot"],port=o["port"],cone=o["cone"],x=o["x"],S=o["S"],zc=o["zc"],Pi=o["Pi"]); print(k,sc2(o),"Vair",o["Vair"]*1e3,"Vpor",o["Vpor"]*1e3)
    elif k=="senza": o=run(G4,D4,YP4,.07,absorb=False); np.save("alt5_senza_.npy",o["tot"]); print(k,sc2(o))
    elif k=="sig": print(k,sc2(run(G4,D4,YP4,.07,sig=8000.)))
    elif k=="fs": print(k,sc2(run(G4,D4,YP4,.07,d=Drv(Fs=62.7))))
    else:
        for y in map(float,sys.argv[2:]): o=run(G4,D4,y,.07); print("yp",y,sc2(o),flush=True)
''')
