from shape import *
seed,n=int(sys.argv[1]),int(sys.argv[2]); base=json.loads(sys.argv[3]) if len(sys.argv)>3 else None; r=np.random.default_rng(seed); t0=time.time(); done=0
def draw():
    if base:
        g=json.loads(json.dumps(base)); s=.35
        for k,a in(("H",.03),("Wr",.05),("Hr",.05),("xo",.03),("Hp",.008)): g[k]+=r.normal()*a*s
        g["cf"]=list(np.clip(np.array(g["cf"])+r.normal(size=4)*.03*s,.03,.20)); g["cr"]=list(np.clip(np.array(g["cr"])+r.normal(size=4)*.02*s,.02,.12)); return g
    cf=[r.uniform(.03,.08),r.uniform(.05,.20),r.uniform(.05,.20),r.uniform(.03,.08)]
    return dict(W=.48,H=r.uniform(.57,.66),Wr=r.uniform(.22,.42),Hr=r.uniform(.26,.50),xo=r.uniform(-.06,.06),cf=cf,cr=[max(.02,x*r.uniform(.35,.8)) for x in cf],Hp=r.uniform(.050,.080))
tr=0
while done<n and tr<4000 and time.time()-t0<95:
    tr+=1; g=draw()
    try:
        D_,yp,V,ext,S,L=fit(g)
        if abs(V-.065)>5e-4 or ext>.122 or S<.0195 or D_>.60 or yp>D_-T-.08 or not ok(g,D_): continue
        R,i=fem(g,D_,yp)
    except Exception as e: continue
    done+=1; a,b=score(R["nudo"]),score(R["assorb"]); g={k:(list(map(float,v)) if isinstance(v,(list,np.ndarray)) else float(v)) for k,v in g.items()}
    print("RES",json.dumps(dict(g=g,D=float(D_),yp=float(yp),ext=float(ext),S=float(S),nudo=a,ass=b)),flush=True)
