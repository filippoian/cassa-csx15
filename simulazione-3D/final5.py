from fem3 import *
G4=dict(W=.49,H=.61,Wr=.38,Hr=.52,xo=0.,cf=[.09]*4,cr=[.05]*4,Hp=.08); D4,YP4=.49,.27
if __name__=="__main__":
    k=sys.argv[1]
    if k=="ac":
        o=run(G4,D4,YP4,.06,full=True); p=o["m"].p; q=o["ib"].nodal_dofs[0]; np.savez("ac5.npz",F=FF,v=o["v"],Qp=o["Qp"],P=o["P"][:,q],X=p,tot=o["tot"],port=o["port"],cone=o["cone"],x=o["x"],S=o["S"],zc=o["zc"],Pi=o["Pi"]); print(k,sc2(o),"Vair",o["Vair"]*1e3,"Vpor",o["Vpor"]*1e3)
    elif k=="senza": o=run(G4,D4,YP4,.07,absorb=False); np.save("alt5_senza_.npy",o["tot"]); print(k,sc2(o))
    elif k=="sig": print(k,sc2(run(G4,D4,YP4,.07,sig=8000.)))
    elif k=="fs": print(k,sc2(run(G4,D4,YP4,.07,d=Drv(Fs=62.7))))
    else:
        for y in map(float,sys.argv[2:]): o=run(G4,D4,y,.07); print("yp",y,sc2(o),flush=True)
