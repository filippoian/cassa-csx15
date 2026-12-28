from shape import *
g=dict(W=.48,H=.60,Wr=.34,Hr=.40,xo=.03,cf=[.06,.15,.07,.05],cr=[.04,.08,.04,.03],Hp=.072); t=time.time()
D_,yp,V,ext,S,L=fit(g); print("D",D_,"yp",yp,"V",V,"ext",ext,"S",S,"L",L,"ok",ok(g,D_)); R,i=fem(g,D_,yp); print(i,{k:score(v) for k,v in R.items()},round(time.time()-t,1),"s")
