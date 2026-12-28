from v2val import *; from rb import solve_rb,score,FF
t=time.time(); m=mesh(build,.07); R,i=solve_rb(m,Mouth(y0,4),conesel(0,0,yb),{"nudo":None,"assorb":absb}); print("v2",i,{k:score(v) for k,v in R.items()},round(time.time()-t,1),"s")
o=json.load(open("v2.json")); f=np.array(o["F"]); k=f<800
for n in R: d=abs(np.interp(f[k],FF,R[n][:,0])-np.array(o[n+"0.07"])[k,0]); print(n,"scarto base ridotta vs pieno: mediano %.2f max %.2f dB"%(np.median(d),d.max()))
np.save("v2R.npy",np.array([R["nudo"],R["assorb"]]))
