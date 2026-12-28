from fem2 import *
seed,n=int(sys.argv[1]),int(sys.argv[2]); base=json.loads(sys.argv[3]) if len(sys.argv)>3 else None; r=np.random.default_rng(seed); t0=time.time(); done=0; tr=0; e=None
while done<n and tr<5000 and time.time()-t0<60:
    tr+=1
    if base: W,H,Wr,Hr,ct,cb,kr,Hp=[b+r.normal()*s for b,s in zip(base,(.006,.012,.018,.018,.012,.010,.05,.003))]
    else: W,H,Wr,Hr,ct,kr,Hp=r.uniform(.47,.52),r.uniform(.60,.72),r.uniform(.24,.46),r.uniform(.28,.56),r.uniform(.05,.15),r.uniform(.35,.9),r.uniform(.055,.08); cb=ct*r.choice([1,.7,.5])
    g=dict(W=W,H=H,Wr=Wr,Hr=Hr,xo=0.,cf=[cb,ct,ct,cb],cr=[max(.02,cb*kr),ct*kr,ct*kr,max(.02,cb*kr)],Hp=Hp)
    try:
        D_,yp,V,ext,S,L=fit(g,.076,53.,.165)
        if abs(V-.076)>5e-4 or ext>.130 or S<.0215 or D_>.56 or yp>D_-T-.10 or not ok(g,D_): continue
        s=sc2(run(g,D_,yp))
    except Exception as ex: e=ex; continue
    done+=1; print("RES",json.dumps(dict(p=[float(x) for x in(W,H,Wr,Hr,ct,cb,kr,Hp)],D=float(D_),yp=float(yp),ext=float(ext),S=float(S),**s)),flush=True)
print("INFO",tr,done,repr(e))
