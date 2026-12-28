from shape import *
g=dict(W=.48,H=.625,Wr=.36,Hr=.51,xo=.03,cf=[.04,.18,.075,.08],cr=[.025,.075,.04,.035],Hp=.055); D_=.45
if __name__=="__main__":
    yp,h=float(sys.argv[1]),float(sys.argv[2]); V,ext,S=vols(g,D_,yp); R,i=fem(g,D_,yp,h)
    print("yp",yp,"h",h,"V %.4f ext %.4f S %.4f ok %s dof %d"%(V,ext,S,ok(g,D_),i["dof"]),{k:{a:(round(b,2) if b else b) for a,b in score(v).items()} for k,v in R.items()})
    if h<.06: np.save("v3R.npy",np.array([R["nudo"],R["assorb"]]))
