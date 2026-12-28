import json,os
def lib_():return [l for l in app.materialLibraries if l.name.startswith("Libreria aspetti di Fusio")][0].appearances
def color(des,n,r,g,b):
    a=des.appearances.addByCopy(lib_().itemByName("Plastica - Opaco (rosso)"),n)
    for p in a.appearanceProperties:
        if p.objectType==adsk.core.ColorProperty.classType():
            try: p.value=adsk.core.Color.create(r,g,b,255)
            except Exception: pass
    return a
def b5():
    J=json.load(open("LAVORO/v3/parts4.json"))
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType); des=adsk.fusion.Design.cast(app.activeProduct); des.designType=adsk.fusion.DesignTypes.DirectDesignType; root=des.rootComponent
    T=adsk.fusion.TemporaryBRepManager.get(); BT=adsk.fusion.BooleanTypes; P=adsk.core.Point3D.create; V=adsk.core.Vector3D.create
    U,D,I=BT.UnionBooleanType,BT.DifferenceBooleanType,BT.IntersectionBooleanType; op=T.booleanOperation
    def frame(n):
        u=(0,1,0) if abs(n[1])<.9 else (1,0,0); w=[n[1]*u[2]-n[2]*u[1],n[2]*u[0]-n[0]*u[2],n[0]*u[1]-n[1]*u[0]]; k=math.sqrt(sum(x*x for x in w)); w=[x/k for x in w]; return w,[w[1]*n[2]-w[2]*n[1],w[2]*n[0]-w[0]*n[2],w[0]*n[1]-w[1]*n[0]]
    def obox(c,n,w,l,b,h): return T.createBox(adsk.core.OrientedBoundingBox3D.create(P(*c),V(*n),V(*w),l,b,h))
    def half(a,L=400.):
        m=math.sqrt(sum(x*x for x in a[:3])); n=[x/m for x in a[:3]]; d=a[3]/m*100; return obox([x*(-d+L/2) for x in n],n,frame(n)[0],L,L,L)
    cyl=lambda p,q,r0,r1=None:T.createCylinderOrCone(P(*p),r0,P(*q),r0 if r1 is None else r1)
    zc=J["zc"]*100; B={}; f=2.2; Dp=J["D"]*100
    for k,H in J["parts"].items():
        b=obox((0,25,30),(1,0,0),(0,1,0),150,150,150)
        for a in H: op(b,half(a),D)
        B[k]=b
    ax=lambda y0,y1,r0,r1=None:cyl((0,y0,zc),(0,y1,zc),r0,r1)
    op(B["Frontale"],ax(0,6,17.55),D)
    for i in range(8): a=math.radians(22.5+45*i); x,z=18.75*math.cos(a),zc+18.75*math.sin(a); op(B["Frontale"],cyl((x,0,z),(x,6,z),.325),D)
    d=ax(f-1.3,f,19.7)
    for q in(ax(f-.01,f+1.8,17.5),ax(f+1.79,f+10.5,17.5,9.7),ax(f+10.49,f+15,9.7),ax(f+14.99,f+18,6.7)): op(d,q,U)
    for q in(ax(f-2,f-.5,17.2),ax(f-.51,f+6,16.3,7.5)): op(d,q,D)
    h=ax(f+.3,f+7,9.1,4.5); op(h,ax(f+.2,f+6.5,8.8,2.6),D); op(d,h,U); B["CSX15_ingombro"]=d
    # connettori
    z0=J["zb"]*100+11
    for k in("Schienale","Assorbente_schienale"): op(B[k],cyl((0,Dp-10,z0),(0,Dp+5,z0),3.),D)
    pl=obox((0,Dp+.15,z0),(1,0,0),(0,1,0),10,.3,10); op(pl,cyl((0,Dp-1,z0),(0,Dp+1,z0),1.2),D); B["Piastra_connettori"]=pl
    HF={}
    # maniglie sui fianchi
    for s,a in J["sides"].items():
        m=math.sqrt(sum(x*x for x in a[:3])); n=[x/m for x in a[:3]]; w,t=frame(n); t=[-x for x in t] if t[1]<0 else t; y=20.; z=zc+5; x=(-a[3]*100/m-n[1]*y-n[2]*z)/n[0]; c=[x,y,z]; at=lambda q,e,c=c,t=t,n=n:[c[i]+t[i]*q+n[i]*e for i in range(3)]
        H=obox(at(0,5.0),n,w,1.6,2.2,17.2)
        for q in(-7.5,7.5):
            op(H,obox(at(q,2.9),n,w,5.8,2.2,2.2),U); B[f'Rosetta_{s}_{1 if q<0 else 2}']=cyl(at(q,0),at(q,.7),1.9)
            for k in("Guscio_fianco_"+s,"Assorbente_fianco_"+s): op(B[k],cyl(at(q,-3 if k[0]=="G" else -8),at(q,1),.325 if k[0]=="G" else 1.5),D)
        op(H,obox(at(0,-.5),n,w,1.7,5,30),D); HF[s]=(at,n,w); [op(H,cyl(at(q,0),at(q,.7),1.9),D) for q in(-7.5,7.5)]; B["Maniglia_"+s]=H
    a=J["bottom"]; m=math.sqrt(sum(x*x for x in a[:3])); n=[x/m for x in a[:3]]
    for i,(x,y) in enumerate(((-13,6),(13,6),(-12,43),(12,43))): z=(-a[3]*100/m-n[1]*y)/n[2]; c=[x,y,z]; B[f"Piedino_{i+1}"]=cyl(c,[c[k]+n[k]*1. for k in range(3)],2.)
    # griglia: lamiera bordata, sopra la bocca reflex, su 6 distanziali
    def octb(y0,y1,ins,dn=0.):
        b=obox((0,25,30),(1,0,0),(0,1,0),150,150,150)
        for a in J["parts"]["Frontale"][:9]:
            m=math.sqrt(sum(x*x for x in a[:3])); top=a is J["parts"]["Frontale"][0]
            if top: continue
            op(b,half([*a[:3],a[3]+ins/100*m]),D)
        op(b,half([0,1,0,-y1/100]),D); op(b,half([0,-1,0,y0/100]),D); return b
    gr=octb(.15,1.15,.75); op(gr,octb(.30,2.,.95),D); B["Griglia_lamiera_forata"]=gr
    for i,(x,z) in enumerate(((20.4,zc-20.0),(-20.4,zc-20.0),(17.2,zc+19.4),(-17.2,zc+19.4),(0,zc+22.6),(0,zc-20.6))):
        q=cyl((x,.31,z),(x,f,z),.5); B[f"Distanziale_{i+1}"]=q
    # spigoli stondati: prima di ruotare, su corpi veri
    fl=root.features.filletFeatures; VI=adsk.core.ValueInput.createByReal; NB=adsk.fusion.FeatureOperations; rep=[]
    def oc(e): c=adsk.core.ObjectCollection.create(); [c.add(q) for q in e]; return c
    def rnd(b,sets):
        ip=fl.createInput(); [ip.addConstantRadiusEdgeSet(oc(e),VI(q),True) for e,q in sets]; fl.add(ip)
    ends=lambda e:(e.startVertex.geometry,e.endVertex.geometry) if e.startVertex and e.endVertex else (e.pointOnEdge,)*2
    sh=None; P0=[J["parts"][k][0] for k in B if k[:7]=="Guscio_"]
    for k in [k for k in B if k[:7]=="Guscio_"]:
        q=T.copy(B[k]); sh=q if sh is None else (op(sh,q,U),sh)[1]
    b=root.bRepBodies.add(sh); on=lambda p:sum(abs(a[0]*p.x+a[1]*p.y+a[2]*p.z+a[3]*100)<2e-3 for a in P0)
    L=[e for e in b.edges if abs(ends(e)[0].y-ends(e)[1].y)>40 and on(e.pointOnEdge)>=2]; rep.append(("spigoli lunghi",len(L))); rnd(b,[(L,8.)])
    for y,rr in((0,1.0),(Dp,1.0)):
        fc=[q for q in b.faces if abs(q.pointOnFace.y-y)<1e-4 and q.geometry.objectType==adsk.core.Plane.classType()][0]; E=[]
        for lp in fc.loops:
            if lp.isOuter: E.append(([e for e in lp.edges],rr))
            elif y==0: E.append(([e for e in lp.edges],.3))
        rnd(b,E[:1]); 
        if y==0:
            fc=[q for q in b.faces if abs(q.pointOnFace.y-y)<1e-4 and q.geometry.objectType==adsk.core.Plane.classType()][0]; rnd(b,[([e for lp in fc.loops if not lp.isOuter for e in lp.edges],.25)])
    shell=T.copy(b); b.deleteMe()
    b=root.bRepBodies.add(B["Mensola_reflex"]); ym=max(ends(e)[0].y for e in b.edges); rnd(b,[([e for e in b.edges if abs(ends(e)[0].y-ym)<.25 and abs(ends(e)[1].y-ym)<.25 and e.length>20],.55)]); B["Mensola_reflex"]=T.copy(b); b.deleteMe()
    b=root.bRepBodies.add(B["Piastra_connettori"]); rnd(b,[([e for e in b.edges if abs(ends(e)[0].y-ends(e)[1].y)>.2 and e.geometry.objectType==adsk.core.Line3D.classType()],.8)]); B["Piastra_connettori"]=T.copy(b); b.deleteMe()
    for s_,(at,n,w) in HF.items():
        b=root.bRepBodies.add(B["Maniglia_"+s_]); c0=at(0,0); u=lambda p:sum((v-c)*m for v,c,m in zip((p.x,p.y,p.z),c0,n)); al=lambda e:abs(sum((getattr(ends(e)[0],k)-getattr(ends(e)[1],k))*w[i] for i,k in enumerate("xyz")))
        W=[e for e in b.edges if al(e)>2.]; rnd(b,[([e for e in W if u(e.pointOnEdge)>5.5],1.7),([e for e in W if 3.5<u(e.pointOnEdge)<4.6],.9)])
        try: rnd(b,[([e for e in b.edges if e.length>1. and u(e.pointOnEdge)>1.],.65)])
        except Exception as x: rep.append(("maniglia",str(x)[:80]))
        B["Maniglia_"+s_]=T.copy(b); b.deleteMe()
    b=root.bRepBodies.add(B["Griglia_lamiera_forata"]); fc=[q for q in b.faces if abs(q.pointOnFace.y-.15)<1e-4][0]
    try: rnd(b,[([e for e in b.edges if abs(ends(e)[0].y-ends(e)[1].y)>.5 and e.pointOnEdge.z>25],3.5),([e for e in b.edges if abs(ends(e)[0].y-ends(e)[1].y)>.5 and e.pointOnEdge.z<25],.8)]); fc=[q for q in b.faces if abs(q.pointOnFace.y-.15)<1e-4][0]; rnd(b,[([e for e in fc.loops.item(0).edges],.12)])
    except Exception as x: rep.append(("griglia",str(x)[:80]))
    B["Griglia_lamiera_forata"]=T.copy(b); b.deleteMe()
    bad=[]; nn=list(B); errs=0
    for i in range(len(nn)):
        for j in range(i+1,len(nn)):
            q=T.copy(B[nn[i]])
            try:
                op(q,T.copy(B[nn[j]]),I)
                if q.volume>1e-2: bad.append((nn[i],nn[j],round(q.volume,3)))
            except Exception: errs+=1
    for k in [k for k in B if k[:7]=="Guscio_"]: del B[k]
    # fori maniglie nel guscio unito
    for s_,(at,n,w) in HF.items():
        for q in(-7.5,7.5): op(shell,cyl(at(q,-3),at(q,1),.325),D)
    B["Guscio"]=shell
    R=adsk.core.Matrix3D.create(); R.setToRotation(math.radians(-9),V(1,0,0),P(0,0,0)); blk=lib_().itemByName("Plastica - Opaco (nero)"); org=color(des,"Arancio",235,95,20); fel=color(des,"Fonoassorbente",225,225,215)
    vol={}
    for k,b in B.items(): T.transform(b,R); r=root.bRepBodies.add(b); r.name=k; vol[k]=r.volume; r.appearance=blk if k[:3] in("Gri","Dis","Ros") else org if k[:4]=="Mens" else fel if k[:3]=="Ass" else lib_().itemByName("Plastica - Opaco (grigio)") if k[:3]=="CSX" else blk
    o=os.path.expanduser("~/Documents/Cassa-CSX15/Cassa-CSX15-v4.1-moquette"); em=des.exportManager; e=[em.execute(em.createFusionArchiveExportOptions(o+".f3d")),em.execute(em.createSTEPExportOptions(o+".step"))]
    out={}
    for b in root.bRepBodies:
        c=b.meshManager.createMeshCalculator(); c.surfaceTolerance=.004; c.maxNormalDeviation=.12; m=c.calculate(); out[b.name]=dict(v=list(m.nodeCoordinatesAsDouble),t=list(m.nodeIndices),n=list(m.normalVectorsAsDouble))
    json.dump(out,open("LAVORO/v3/mesh5.json","w")); e.append(rep); e.append({k:round(v,1) for k,v in vol.items() if k in("Guscio","Maniglia_DX","Griglia_lamiera_forata","Frontale","Schienale")})
    g=root.boundingBox; return bad,"test non riusciti",errs,[[round(getattr(p,k)*10) for k in "xyz"] for p in(g.minPoint,g.maxPoint)],e
