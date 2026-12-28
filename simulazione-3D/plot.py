import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from rb import FF
a,b=np.load("v2R.npy"),np.load("v3R.npy"); fig,ax=plt.subplots(1,2,figsize=(13,4.6),sharey=True)
for x,i,t in((ax[0],0,"Senza fonoassorbente"),(ax[1],1,"Con 40 mm di fonoassorbente")):
    x.semilogx(FF,a[i][:,0],color="#777",lw=1.6,label="Compatta (v2)"); x.semilogx(FF,b[i][:,0],color="#d9541e",lw=2.2,label="Sfaccettata (v3)"); x.set_title(t); x.set_ylim(75,112); x.set_xlim(40,800); x.set_xticks([50,100,200,400,800]); x.set_xticklabels([50,100,200,400,800]); x.minorticks_off(); x.grid(alpha=.3); x.set_xlabel("Hz"); x.legend(frameon=False,loc="lower right")
ax[0].set_ylabel("dB (2,83 V, 1 m)"); fig.tight_layout(); fig.savefig("cmp.png",dpi=85)
for n,r in(("v2",a),("v3",b)): print(n,[(f,r[1][abs(FF-f).argmin(),0].round(1)) for f in(50,60,80,100,200,400,600)])
