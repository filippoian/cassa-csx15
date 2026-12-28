from drv import *
d=Drv(); print("coerente: Vas %.1f L Qes %.3f Qts %.3f  sens 1W %.1f dB, 2.83V %.1f dB"%(d.Vas*1e3,d.Qes,d.Qts,d.eta,d.sens))
f=np.geomspace(30,300,160); at=lambda y,q:np.interp(q,f,y)
print("Vb Fb | F3 F6 picco | SPLmax 45 50 55 60 70 80 100 | min 50-100, 55-100")
for Vb in(.055,.065,.075,.085,.100,.120):
    for Fb in(48,52,56,60):
        r=box(d,f,Vb,Fb); y=r['spl']-at(r['spl'],250); m,Vv,u=maxspl(d,f,Vb,Fb); g=lambda a:m[(f>=a)&(f<=100)].min()
        print("%3.0f %d | %.0f %.0f %+.1f |"%(Vb*1e3,Fb,f[y>-3][0],f[y>-6][0],y.max()),' '.join("%.1f"%at(m,q) for q in(45,50,55,60,70,80,100)),"| %.1f %.1f"%(g(50),g(55)))
