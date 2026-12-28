from bem import *
O,L=obs_pts(); n=len(O); B=np.vstack([np.load(f"bem0.034_{j}.npy") for j in range(3)]); B=B[B[:,0].real.argsort()]; np.save("bem.npy",B); f=B[:,0].real; ref=2*np.pi*f*rho/(2*np.pi*2.)
print("dB rispetto a sorgente puntiforme su semispazio (2 m)\nHz ",L)
for k in range(0,len(f),2): print(int(f[k]),"cono",(20*np.log10(abs(B[k,1:1+n])/ref[k])).round(1),"| bocca asse",(20*np.log10(abs(B[k,1+n])/ref[k])).round(1))
t,C,nn,A=prep(.05); print("mesh rada N",len(C)); rr=np.hypot(C[:,0],C[:,2]-zc); co=(abs(C[:,1]-YF)<1e-6)&(rr<.167)&(rr>.091)
for q in(100,400,800): vn=np.zeros(len(C),complex); vn[co]=1/(2*A[co].sum()); y=solveb(t,C,nn,A,2*np.pi*q,vn,O); k=abs(f-q).argmin(); print(q,"scarto dB",(20*np.log10(abs(y)/abs(B[k,1:1+n]))).round(2))
