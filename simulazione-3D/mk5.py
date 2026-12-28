s=open("fus4.py").read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
i=s.index("def shots4()"); s=s[:i]
r("def b4():","def b5():")
# maniglie ad arco tondeggiante
r("H=obox(at(0,3.3),n,w,1.4,2.4,17.4)","H=obox(at(0,5.0),n,w,1.6,2.2,17.2)")
r("op(H,obox(at(q,2.),n,w,4.,2.4,2.4),U)","op(H,obox(at(q,2.9),n,w,5.8,2.2,2.2),U); B[f'Rosetta_{s}_{1 if q<0 else 2}']=cyl(at(q,0),at(q,.7),1.9)")
r('B["Maniglia_"+s]=H','op(H,obox(at(0,-.5),n,w,1.7,5,30),D); HF[s]=(at,n,w); [op(H,cyl(at(q,0),at(q,.7),1.9),D) for q in(-7.5,7.5)]; B["Maniglia_"+s]=H')
r("    # maniglie sui fianchi","    HF={}\n    # maniglie sui fianchi")
r("    bad=[]; nn=list(B); errs=0",'''    # griglia: lamiera bordata, sopra la bocca reflex, su 6 distanziali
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
    L=[e for e in b.edges if abs(ends(e)[0].y-ends(e)[1].y)>40 and on(e.pointOnEdge)>=2]; rep.append(("spigoli lunghi",len(L))); rnd(b,[(L,5.)])
    for y,rr in((0,1.2),(Dp,1.2)):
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
        W=[e for e in b.edges if al(e)>2.]; rnd(b,[([e for e in W if u(e.pointOnEdge)>5.5],2.2),([e for e in W if 3.5<u(e.pointOnEdge)<4.6],1.1)])
        try: rnd(b,[([e for e in b.edges if e.length>1. and u(e.pointOnEdge)>1.],.65)])
        except Exception as x: rep.append(("maniglia",str(x)[:80]))
        B["Maniglia_"+s_]=T.copy(b); b.deleteMe()
    b=root.bRepBodies.add(B["Griglia_lamiera_forata"]); fc=[q for q in b.faces if abs(q.pointOnFace.y-.15)<1e-4][0]
    try: rnd(b,[([e for e in b.edges if abs(ends(e)[0].y-ends(e)[1].y)>.5],.6)]); fc=[q for q in b.faces if abs(q.pointOnFace.y-.15)<1e-4][0]; rnd(b,[([e for e in fc.loops.item(0).edges],.12)])
    except Exception as x: rep.append(("griglia",str(x)[:80]))
    B["Griglia_lamiera_forata"]=T.copy(b); b.deleteMe()
    bad=[]; nn=list(B); errs=0''')
r("    R=adsk.core.Matrix3D.create()",'''    for k in [k for k in B if k[:7]=="Guscio_"]: del B[k]
    # fori maniglie nel guscio unito
    for s_,(at,n,w) in HF.items():
        for q in(-7.5,7.5): op(shell,cyl(at(q,-3),at(q,1),.325),D)
    B["Guscio"]=shell
    R=adsk.core.Matrix3D.create()''')
r('r.appearance=org if','r.appearance=blk if k[:3] in("Gri","Dis","Ros") else org if')
r("Cassa-CSX15-v4-simmetrica","Cassa-CSX15-v4.1-moquette")
r("    g=root.boundingBox;",'''    out={}
    for b in root.bRepBodies:
        c=b.meshManager.createMeshCalculator(); c.surfaceTolerance=.004; c.maxNormalDeviation=.12; m=c.calculate(); out[b.name]=dict(v=list(m.nodeCoordinatesAsDouble),t=list(m.nodeIndices),n=list(m.normalVectorsAsDouble))
    json.dump(out,open("LAVORO/v3/mesh5.json","w")); e.append(rep); e.append({k:round(v,1) for k,v in vol.items() if k in("Guscio","Maniglia_DX","Griglia_lamiera_forata")})
    g=root.boundingBox;''')
open("fus5.py","w").write(s)
