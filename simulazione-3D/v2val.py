from fem import *; import time,json
I,C,T2=.215,.110,.012; y0,yb,ye=.025,.043,.482; yp=.342
def build():
    o=gmsh.model.occ; box=[(3,o.addBox(-I,yb,-I,2*I,ye-yb,2*I))]; tool=driver(0,0,yb); port=[]
    for sx in(1,-1):
        for sz in(1,-1):
            n=np.array([sx,0,sz])/2**.5; q=(2*I-C)/2**.5
            W=[[sx,0,0,-I],[0,0,sz,-I]]
            tool.append(occ_poly(poly(W+[[*n,-q],[*-n,q-T2],[0,1,0,-yp],[0,-1,0,yb-.0005]],[sx*(I-C/2-.0042),.2,sz*(I-C/2-.0042)])))
            port.append(occ_poly(poly(W+[[*-n,q],[0,1,0,-yb],[0,-1,0,y0]],[sx*(I-.03),.034,sz*(I-.03)])))
    a=o.cut(box,tool)[0]; o.fuse(a,port)
absb=lambda x:(x[1]>ye-1e-6)|((x[1]>.12)&(x[1]<ye-.01)&((abs(abs(x[0])-I)<1e-6)&(abs(x[2])<.088)|(abs(abs(x[2])-I)<1e-6)&(abs(x[0])<.088)))
F=np.unique(np.r_[np.arange(35,80,2.5),np.arange(80,300,10),np.arange(300,460,6),np.arange(460,900,14)])
if __name__=="__main__":
    out={}
    for h in(.07,.05):
        t=time.time(); m=mesh(build,h); t1=time.time()
        for n,a in(("nudo",lambda x:0*x[0]>1),("assorb",absb)):
            if h==.05 and n=="assorb": continue
            R,i=solve(m,Mouth(y0,4),conesel(0,0,yb),a,F); out[f"{n}{h}"]=R.tolist()
            fb=F[(F<80)][R[F<80,3].argmin()]; print(h,n,i,"Fb(min escursione)",fb,"t",round(time.time()-t1,1)); 
            for f in(40,50,60,80,100,200,300,348,372,390,402,420,460,600,796): j=abs(F-f).argmin(); print(int(F[j]),R[j,:3].round(1),end=" | ")
            print()
    json.dump(dict(F=F.tolist(),**out),open("v2.json","w"))
