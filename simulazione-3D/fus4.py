import json,os
def lib_():return [l for l in app.materialLibraries if l.name.startswith("Libreria aspetti di Fusio")][0].appearances
def color(des,n,r,g,b):
    a=des.appearances.addByCopy(lib_().itemByName("Plastica - Opaco (rosso)"),n)
    for p in a.appearanceProperties:
        if p.objectType==adsk.core.ColorProperty.classType():
            try: p.value=adsk.core.Color.create(r,g,b,255)
            except Exception: pass
    return a
def b4():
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
    # maniglie sui fianchi
    for s,a in J["sides"].items():
        m=math.sqrt(sum(x*x for x in a[:3])); n=[x/m for x in a[:3]]; w,t=frame(n); t=[-x for x in t] if t[1]<0 else t; y=20.; z=zc+5; x=(-a[3]*100/m-n[1]*y-n[2]*z)/n[0]; c=[x,y,z]; at=lambda q,e:[c[i]+t[i]*q+n[i]*e for i in range(3)]
        H=obox(at(0,3.3),n,w,1.4,2.4,17.4)
        for q in(-7.5,7.5):
            op(H,obox(at(q,2.),n,w,4.,2.4,2.4),U)
            for k in("Guscio_fianco_"+s,"Assorbente_fianco_"+s): op(B[k],cyl(at(q,-3 if k[0]=="G" else -8),at(q,1),.325 if k[0]=="G" else 1.5),D)
        B["Maniglia_"+s]=H
    a=J["bottom"]; m=math.sqrt(sum(x*x for x in a[:3])); n=[x/m for x in a[:3]]
    for i,(x,y) in enumerate(((-13,6),(13,6),(-12,43),(12,43))): z=(-a[3]*100/m-n[1]*y)/n[2]; c=[x,y,z]; B[f"Piedino_{i+1}"]=cyl(c,[c[k]+n[k]*1. for k in range(3)],2.)
    bad=[]; nn=list(B); errs=0
    for i in range(len(nn)):
        for j in range(i+1,len(nn)):
            q=T.copy(B[nn[i]])
            try:
                op(q,T.copy(B[nn[j]]),I)
                if q.volume>1e-2: bad.append((nn[i],nn[j],round(q.volume,3)))
            except Exception: errs+=1
    R=adsk.core.Matrix3D.create(); R.setToRotation(math.radians(-9),V(1,0,0),P(0,0,0)); blk=lib_().itemByName("Plastica - Opaco (nero)"); org=color(des,"Arancio",235,95,20); fel=color(des,"Fonoassorbente",225,225,215)
    vol={}
    for k,b in B.items(): T.transform(b,R); r=root.bRepBodies.add(b); r.name=k; vol[k]=r.volume; r.appearance=org if k[:4]=="Mens" else fel if k[:3]=="Ass" else lib_().itemByName("Plastica - Opaco (grigio)") if k[:3]=="CSX" else blk
    o=os.path.expanduser("~/Documents/Cassa-CSX15/Cassa-CSX15-v4-simmetrica"); em=des.exportManager; e=[em.execute(em.createFusionArchiveExportOptions(o+".f3d")),em.execute(em.createSTEPExportOptions(o+".step"))]
    g=root.boundingBox; return bad,"test non riusciti",errs,[[round(getattr(p,k)*10) for k in "xyz"] for p in(g.minPoint,g.maxPoint)],e
def shots4():
    src=app.activeDocument; sr=app.activeProduct.rootComponent; T=adsk.fusion.TemporaryBRepManager.get()
    if not sr.bRepBodies.itemByName("Assorbente_schienale"): raise RuntimeError("doc sbagliato")
    B=[(b.name,T.copy(b)) for b in sr.bRepBodies]; doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType); log=[]
    try:
        des=adsk.fusion.Design.cast(app.activeProduct); des.designType=adsk.fusion.DesignTypes.DirectDesignType; root=des.rootComponent
        sh,bl,org,gr,fe=color(des,"G",125,125,129),color(des,"I",88,88,92),color(des,"A",235,95,20),color(des,"S",165,165,168),color(des,"F",230,228,215)
        for n,b in B: r=root.bRepBodies.add(b); r.name=n; r.appearance=gr if n[:3]=="CSX" else org if n[:4]=="Mens" else fe if n[:3]=="Ass" else sh if n[:3]=="Gus" else bl
        vp=app.activeViewport; P=adsk.core.Point3D.create; vp.visualStyle=adsk.core.VisualStyles.ShadedWithVisibleEdgesOnlyVisualStyle; root.isOriginFolderLightBulbOn=False
        def shot(f,eye,hide=()):
            for b in root.bRepBodies: b.isLightBulbOn=not any(h in b.name for h in hide)
            cam=vp.camera; cam.isSmoothTransition=False; cam.cameraType=adsk.core.CameraTypes.PerspectiveCameraType; cam.target=P(0,25,30); cam.eye=P(*eye); cam.upVector=adsk.core.Vector3D.create(0,0,1); vp.camera=cam; vp.fit(); adsk.doEvents()
            cam=vp.camera; cam.isSmoothTransition=False; e,t=cam.eye,cam.target; cam.eye=P(*[getattr(t,q)+1.25*(getattr(e,q)-getattr(t,q)) for q in "xyz"]); vp.camera=cam; adsk.doEvents()
            o=adsk.core.SaveImageFileOptions.create(f"LAVORO/img/v4_{f}.png"); o.width=1600; o.height=1400; o.isBackgroundTransparent=True; o.isAntiAliased=True; log.append(vp.saveAsImageFileWithOptions(o))
        shot("tre",(120,-170,75)); shot("fronte",(0,-280,30)); shot("retro",(140,210,95)); shot("lato",(300,25,30)); shot("interno",(210,-50,75),("Guscio_fianco_DX","Guscio_spigolo_alto_DX","Guscio_spigolo_basso_DX","Maniglia_DX","Assorbente_fianco_DX","Assorbente_spigolo_alto_DX","Assorbente_spigolo_basso_DX")); shot("retro_aperto",(70,230,75),("Schienale","Assorbente_schienale","Piastra","Assorbente_cielo","Guscio_cielo"))
    finally: doc.close(False); src.activate()
    return log
