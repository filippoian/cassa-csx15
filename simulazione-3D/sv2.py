from fem2 import *
W,H,Wr,Hr,ct,cb,rt,rb_,Hp,D_,yp,h=json.loads(sys.argv[1]); g=dict(W=W,H=H,Wr=Wr,Hr=Hr,xo=0.,cf=[cb,ct,ct,cb],cr=[rb_,rt,rt,rb_],Hp=Hp)
V,ext,S=vols(g,D_,yp); o=run(g,D_,yp,h); s=sc2(o); print(sys.argv[1],"V %.4f ext %.4f S %.4f ok %s dof %d"%(V,ext,S,ok(g,D_),o["dof"]),{k:round(v,2) for k,v in s.items()})
