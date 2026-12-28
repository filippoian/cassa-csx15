from drv import *
a=np.load("ac.npz"); s=np.load("sys.npz"); F=a["F"]; x=a["x"]*2**.5/2.83
for Va in(24.,32.): V=np.minimum(Va,3.5e-3/x); L=np.interp(F,s["F"],s["LW"])+20*np.log10(V/2.83); print(Va,"V:",{f:(round(float(L[abs(F-f).argmin()]),1),round(float(V[abs(F-f).argmin()]),1)) for f in(45,50,60,70,80,100,150,200)})
k=(F>=45); print("limite V per escursione min %.1f a %d Hz"%((3.5e-3/x)[k].min(),F[k][(3.5e-3/x)[k].argmin()]))
