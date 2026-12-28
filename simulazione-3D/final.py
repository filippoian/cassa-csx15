from fem2 import *
G4=dict(W=.49,H=.61,Wr=.38,Hr=.52,xo=0.,cf=[.09]*4,cr=[.05]*4,Hp=.08); D4,YP4=.49,.27
if __name__=="__main__":
    o=run(G4,D4,YP4,.06,full=True); FS=FF; p=o["m"].p; ok4=o["ib"].nodal_dofs[0]
    np.savez("ac.npz",F=FF,v=o["v"],Qp=o["Qp"],P=o["P"][:,ok4],X=p,tot=o["tot"],port=o["port"],cone=o["cone"],x=o["x"],S=o["S"],zc=o["zc"],Pi=o["Pi"]); print(sc2(o),"Vair",o["Vair"],"Vpor",o["Vpor"],"S",o["S"],"zc",o["zc"])
    for n,k in(("senza assorbente",dict(absorb=False)),("assorb. 2x resistivo",dict(sig=8000.)),("Fs+10%",dict(d=Drv(Fs=62.7)))): q=run(G4,D4,YP4,.07,**k); print(n,sc2(q)); np.save("alt_%s.npy"%n[:6].replace(" ","_"),q["tot"])
