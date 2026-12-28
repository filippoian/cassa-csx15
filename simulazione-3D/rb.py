from fem import *
SN=np.array([30,45,60,100,160,230,300,350,390,430,470,520,580,650,730,820.])
FF=np.unique(np.r_[np.arange(30,100,1.),np.arange(100,801,4.)])
def solve_rb(m,mouth,cone,cases,F=FF):
    """cases: {nome:(selettore assorbente|None)}; base ridotta di soluzioni piene, poi sweep fitto"""
    e=fe.ElementTetP2(); ib=fe.Basis(m,e,intorder=4)
    K=fe.asm(fe.BilinearForm(lambda u,v,w:dot(grad(u),grad(v))),ib); M=fe.asm(fe.BilinearForm(lambda u,v,w:u*v),ib)
    bf=m.boundary_facets(); mid=m.p[:,m.facets[:,bf]].mean(1); fb=lambda s:fe.FacetBasis(m,e,facets=bf[s],intorder=4)
    mass=fe.BilinearForm(lambda u,v,w:u*v); one=fe.LinearForm(lambda v,w:v); sm,sc=mouth(mid),cone(mid); assert sm.any() and sc.any()
    Bm=fe.asm(mass,fb(sm)); bm=fe.asm(one,fb(sm)); S=bm.sum(); Bw=fe.asm(mass,fb(~sm&~sc))
    wc=fe.asm(fe.LinearForm(lambda v,w:v*w.n[1]),fb(sc)); wc*=D['Sd']/abs(wc.sum()); assert wc.sum()<0
    out={}
    for n,a in cases.items():
        Ba=fe.asm(mass,fb(a(mid))) if a is not None else None
        co=lambda w:(-(w/c)**2*(1-.006j),1j*w*rho/zrad(S/mouth.n,w),1j*w*rho*.002/(rho*c),1j*w*rho*miki(w) if Ba is not None else 0)
        X=[]
        for f in SN:
            w=2*np.pi*f; q=co(w); A=K+q[0]*M+q[1]*Bm+q[2]*Bw+(q[3]*Ba if Ba is not None else 0*M)
            p=splu(A.tocsc()).solve(-1j*w*rho*wc.astype(complex)); X+=[p.real/abs(p).max(),p.imag/abs(p).max()]
        U,s,_=np.linalg.svd(np.array(X).T,full_matrices=False); U=U[:,s>s[0]*1e-9]
        r=[U.T@(Z@U) for Z in(K,M,Bm,Bw)]+[U.T@(Ba@U) if Ba is not None else 0]; g0,b0=U.T@wc,U.T@bm; R=[]
        for f in F:
            w=2*np.pi*f; q=co(w); p=np.linalg.solve(r[0]+q[0]*r[1]+q[1]*r[2]+q[2]*r[3]+q[3]*r[4],-1j*w*rho*g0)
            ZL=-(g0@p); v=2.83*Bl/D['Re']/(Rms+1j*w*Mms+1/(1j*w*Cms)+Bl**2/D['Re']+ZL); Qp=(b0@p)/zrad(S/mouth.n,w)*v; Qc=-v*D['Sd']
            g=lambda Q:20*np.log10(abs(w*rho*Q/2/np.pi)/2e-5); R.append((g(Qp+Qc),g(Qp),g(Qc),abs(v/w)))
        out[n]=np.array(R)
    return out,dict(S=S,V=fe.asm(fe.Functional(lambda w:1.+0*w.x[0]),ib),dof=K.shape[0])
def score(R,F=FF):
    k=(F>=120)&(F<=700); y=R[k,0]; l=(F<75)&(F>38); a=R[l,3]; i=[j for j in range(1,len(a)-1) if a[j]<a[j-1] and a[j]<=a[j+1]]
    lo=(F>=150)&(F<=700)
    return dict(ripple=float(y.max()-y.min()),std=float(y.std()),port=float((R[lo,1]-R[lo,2]).max()),fb=float(F[l][i[0]]) if i else None)
