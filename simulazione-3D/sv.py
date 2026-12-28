from fem2 import *
a=json.loads(sys.argv[1]); W,H,Wr,Hr,ct,cb,rt,rb_,Hp,dL=a; g=dict(W=W,H=H,Wr=Wr,Hr=Hr,xo=0.,cf=[cb,ct,ct,cb],cr=[rb_,rt,rt,rb_],Hp=Hp,dL=dL)
D_,yp,V,ext,S,L=fit(g,.076,53.,.165); D_=round(D_,3); yp=round(yp*200)/200; s=sc2(run(g,D_,yp)); print(a,"D",D_,"yp",yp,"ext %.4f S %.4f ok %s"%(ext,S,ok(g,D_)),{k:round(v,2) for k,v in s.items()})
