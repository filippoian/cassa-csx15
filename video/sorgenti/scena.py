import sys,math,json,re,numpy as np
SC="LAVORO/"
_a=sys.argv; sys.argv=["x","hero",".5","8","1000"]
src=open(SC+"v3/rend7.py").read(); src=src[:src.index("# camere")]
src=src.replace('if k[:3]=="Ass" and not intr: continue','').replace("ALT=rmat.carica(monta)",'ALT=rmat.carica(monta,pk=V3+"../alt/mesh.pkl",smooth=35)')
exec(src); sys.argv=_a
from mathutils import Matrix,Vector,Quaternion
D=bpy.data; coll=sc.collection
RM=Matrix(Rm.tolist()); W=lambda u:np.asarray(u,float)@Rm.T      # telaio cassa -> mondo (metri)
AX=W([0,1,0]); Zc=J["zc"]
PL={k:np.array(v) for k,v in J["parts"].items()}
# ---------- materiali
def legno(vena=(38,2.2,38)):
    m=D.materials.new("Betulla2"); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N["Principled BSDF"]; b.inputs["Roughness"].default_value=.55; b.inputs["Specular IOR Level"].default_value=.35
    tc=N.new("ShaderNodeTexCoord"); mp=N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=vena; L.new(tc.outputs["Object"],mp.inputs[0]); n=N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=1.6; n.inputs["Detail"].default_value=7; n.inputs["Distortion"].default_value=.6; L.new(mp.outputs[0],n.inputs["Vector"])
    r=N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[0].color=(.40,.225,.105,1); r.color_ramp.elements[1].position=.68; r.color_ramp.elements[1].color=(.60,.385,.20,1); L.new(n.outputs["Fac"],r.inputs[0])
    a=N.new("ShaderNodeAttribute"); a.attribute_name="sp"; q=N.new("ShaderNodeMath"); q.operation="MULTIPLY"; q.inputs[1].default_value=13*math.pi; L.new(a.outputs["Fac"],q.inputs[0]); s=N.new("ShaderNodeMath"); s.operation="SINE"; L.new(q.outputs[0],s.inputs[0]); g=N.new("ShaderNodeMapRange"); g.inputs[1].default_value=-.25; g.inputs[2].default_value=.25; g.inputs[3].default_value=.62; g.inputs[4].default_value=0; L.new(s.outputs[0],g.inputs[0])
    x=N.new("ShaderNodeMix"); x.data_type="RGBA"; L.new(g.outputs[0],x.inputs[0]); L.new(r.outputs[0],x.inputs[6]); x.inputs[7].default_value=(.24,.13,.06,1); L.new(x.outputs[2],b.inputs["Base Color"])
    bu=N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.12; bu.inputs["Distance"].default_value=.0004; L.new(n.outputs["Fac"],bu.inputs["Height"]); L.new(bu.outputs[0],b.inputs["Normal"]); return m
WOOD=legno(); WOODF=legno((38,38,2.2))
def luce(n,col,f):
    m=D.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; N.clear(); e=N.new("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=f; o=N.new("ShaderNodeOutputMaterial"); m.node_tree.links.new(e.outputs[0],o.inputs[0]); return m
ARD=luce("Taglio",(1,.23,.03),5.); COL=mat("Colla vinilica",(.80,.78,.70),.25,coat=.5); CIN=mat("Cinghia",(.75,.16,.02),.7,bump=[(700,.4,.0004)]); BIT=mat("Bitume",(.03,.03,.034),.5,bump=[(240,.5,.0008)]); FEL.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.60,.59,.56,1)
CARN=CAR.node_tree.nodes["Principled BSDF"].inputs; CARN["Base Color"].default_value=(.011,.011,.012,1); CARN["Sheen Weight"].default_value=.12
def clippa(m,vec,linea=False,tappo=None,verso=1):
    """nasconde i punti con verso*(vec.p) > verso*soglia; restituisce (materiale, nodo soglia)"""
    m=m.copy(); N=m.node_tree.nodes; L=m.node_tree.links; out=[n for n in N if n.type=="OUTPUT_MATERIAL"][0]; sf=out.inputs[0].links[0].from_socket
    g=N.new("ShaderNodeNewGeometry"); d=N.new("ShaderNodeVectorMath"); d.operation="DOT_PRODUCT"; d.inputs[1].default_value=vec; L.new(g.outputs["Position"],d.inputs[0]); th=N.new("ShaderNodeValue"); 
    su=N.new("ShaderNodeMath"); su.operation="SUBTRACT"; L.new(d.outputs["Value"],su.inputs[0]); L.new(th.outputs[0],su.inputs[1]); mu=N.new("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.inputs[1].default_value=verso; L.new(su.outputs[0],mu.inputs[0])
    if tappo is not None:
        e=N.new("ShaderNodeEmission"); e.inputs[0].default_value=(*tappo,1); x=N.new("ShaderNodeMixShader"); L.new(g.outputs["Backfacing"],x.inputs[0]); L.new(sf,x.inputs[1]); L.new(e.outputs[0],x.inputs[2]); sf=x.outputs[0]
    if linea:
        c=N.new("ShaderNodeMath"); c.operation="GREATER_THAN"; c.inputs[1].default_value=-.0035; L.new(mu.outputs[0],c.inputs[0]); e=N.new("ShaderNodeEmission"); e.inputs[0].default_value=(1,.25,.03,1); e.inputs[1].default_value=4; x=N.new("ShaderNodeMixShader"); L.new(c.outputs[0],x.inputs[0]); L.new(sf,x.inputs[1]); L.new(e.outputs[0],x.inputs[2]); sf=x.outputs[0]
    c=N.new("ShaderNodeMath"); c.operation="GREATER_THAN"; c.inputs[1].default_value=0; L.new(mu.outputs[0],c.inputs[0]); t=N.new("ShaderNodeBsdfTransparent"); x=N.new("ShaderNodeMixShader"); L.new(c.outputs[0],x.inputs[0]); L.new(sf,x.inputs[1]); L.new(t.outputs[0],x.inputs[2]); L.new(x.outputs[0],out.inputs[0]); return m,th.outputs[0]
def sp_attr(o,f):
    X=np.array([v.co[:] for v in o.data.vertices]); a=o.data.attributes.new("sp","FLOAT","POINT"); a.data.foreach_set("value",np.clip(f(X@Rm),0,1).astype(np.float32))
PO=np.array([PL[k][0] for k in PL if k[:7]=="Guscio_"]); fuori=lambda U:(U@PO[:,:3].T+PO[:,3]).max(1)
# ---------- pannelli del guscio, spigolo vivo
def poliedro(H):
    V=[];F=[[] for _ in H]
    for i in range(len(H)):
        for j in range(i):
            for k in range(j):
                A=H[[i,j,k],:3]
                if abs(np.linalg.det(A))<1e-5: continue
                p=np.linalg.solve(A,-H[[i,j,k],3])
                if (H[:,:3]@p+H[:,3]).max()>1e-6: continue
                q=[n for n,v in enumerate(V) if np.linalg.norm(v-p)<1e-6]
                if q: q=q[0]
                else: V.append(p); q=len(V)-1
                for f in(i,j,k):
                    if q not in F[f]: F[f].append(q)
    V=np.array(V); R=[]
    for h,f in zip(H,F):
        if len(f)<3: continue
        n=h[:3]/np.linalg.norm(h[:3]); c=V[f].mean(0); u=V[f[0]]-c; u/=np.linalg.norm(u); w=np.cross(n,u); R.append(sorted(f,key=lambda q:math.atan2((V[q]-c)@w,(V[q]-c)@u)))
    return V,R
G={}   # gruppi: nome -> oggetti
NOMI=["fondo","spigolo_basso_DX","fianco_DX","spigolo_alto_DX","cielo","spigolo_alto_SX","fianco_SX","spigolo_basso_SX"]
def centro_man(s): X=np.array(M["Maniglia_"+s]["v"]).reshape(-1,3)*.01; return (X.max(0)+X.min(0))/2
PV={}
for n in NOMI:
    H=PL["Guscio_"+n]; V,F=poliedro(H); PV[n]=V; me=D.meshes.new("P_"+n); me.from_pydata(W(V).tolist(),[],F); me.update(); o=D.objects.new("P_"+n,me); coll.objects.link(o); me.materials.append(WOOD)
    if n[:6]=="fianco":
        s=n[-2:]; nn=W(H[0,:3]); nn/=np.linalg.norm(nn); B=np.array(M["Barra_"+s]["v"]).reshape(-1,3); a_=np.linalg.svd(B-B.mean(0),full_matrices=False)[2][0]; a_-=a_@nn*nn; a_/=np.linalg.norm(a_); b_=np.cross(nn,a_)
        bpy.ops.mesh.primitive_cube_add(size=1); c=bpy.context.object; c.matrix_world=Matrix.Translation(centro_man(s))@Matrix(np.c_[a_,b_,nn].tolist()).to_4x4()@Matrix.Diagonal((.1715,.112,.3,1)); bpy.context.view_layer.update()
        q=o.modifiers.new("f","BOOLEAN"); q.object=c; q.solver="EXACT"; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier="f"); D.objects.remove(c)
    sp_attr(o,lambda U:-(U@H[0,:3]+H[0,3])/.018); q=o.modifiers.new("b","BEVEL"); q.width=.0006; q.segments=1; q.limit_method="ANGLE"; G["P_"+n]=[o]
# cerniere: child ruota attorno allo spigolo esterno comune
def cern(a,b):
    A,B=PL["Guscio_"+a][0],PL["Guscio_"+b][0]; d=np.cross(B[:3],A[:3]); th=math.atan2(np.linalg.norm(d),A[:3]@B[:3]); d/=np.linalg.norm(d); p=np.linalg.lstsq(np.array([A[:3],B[:3],[0,1,0]]),-np.array([A[3],B[3],-.245]),rcond=None)[0]; return Vector(W(p)),Vector(W(d)),th
CAT=[("fondo",None),("spigolo_basso_DX","fondo"),("fianco_DX","spigolo_basso_DX"),("spigolo_alto_DX","fianco_DX"),("cielo","spigolo_alto_DX"),("spigolo_basso_SX","fondo"),("fianco_SX","spigolo_basso_SX"),("spigolo_alto_SX","fianco_SX")]
CE={b:cern(a,b) for b,a in CAT if a}
def piega(f): # f: dizionario o funzione nome->apertura 0..1
    T={"fondo":Matrix.Identity(4)}
    for b,a in CAT:
        if a: p,d,th=CE[b]; T[b]=T[a]@Matrix.Translation(p)@Matrix.Rotation(th*f(b),4,d)@Matrix.Translation(-p)
    return T
# colla: cordone sul giunto, solidale al pannello figlio
def tubo(n,pts,r,m,ciclo=False):
    c=D.curves.new(n,"CURVE"); c.dimensions="3D"; c.bevel_depth=r; c.bevel_resolution=3; s=c.splines.new("POLY"); s.points.add(len(pts)-1); s.use_cyclic_u=ciclo
    for q,p in zip(s.points,pts): q.co=(*p,1)
    c.materials.append(m); o=D.objects.new(n,c); coll.objects.link(o); return o
COLLA={}
for b,a in CAT:
    if not a: continue
    A,B=PL["Guscio_"+a][0],PL["Guscio_"+b][0]; bis=-(A[:3]+B[:3]); bis/=np.linalg.norm(bis); P=[]
    for y in np.linspace(.012,.478,24): p=np.linalg.solve(np.array([A[:3],B[:3],[0,1,0]]),np.array([-A[3],-B[3],y])); P.append(W(p+bis*(.0095+.0012*math.sin(y*160))))
    COLLA[b]=tubo("colla_"+b,P,.0028,COL)
p_=PL["Guscio_spigolo_alto_SX"][0],PL["Guscio_cielo"][0]
# ---------- pannelli dal modello (gia' forati)
def sposta_mat(o,f):
    for i,s in enumerate(o.data.materials): o.data.materials[i]=f(s)
FR=D.objects["Frontale"]; SH=D.objects["Schienale"]; ME=D.objects["Mensola_reflex"]; GU=D.objects["Guscio"]
sp_attr(FR,lambda U:(U[:,1]-.022)/.018); sp_attr(SH,lambda U:(U[:,1]-.472)/.018); sp_attr(GU,lambda U:-fuori(U)/.018)
def doppione(o,n): q=D.objects.new(n,o.data.copy()); coll.objects.link(q); return q
def materia(o,L): 
    for i,m in enumerate(L): o.data.materials[i]=m
FRL=doppione(FR,"FrontaleLegno"); FRL.data.materials[0]=WOODF
SHL=doppione(SH,"SchienaleLegno"); materia(SHL,[WOODF]*len(SHL.data.materials))
GUL=doppione(GU,"GuscioLegno"); materia(GUL,[WOOD]*3)
TH={}
yv=tuple(AX); zv=(0,0,1)
WP,TH["vivo"]=clippa(WOOD,yv,verso=-1)       # pannelli vivi: si vedono dietro il fronte
WT,TH["tondo"]=clippa(WOOD,yv,linea=True)     # guscio stondato: davanti al fronte
WM,TH["legno_su"]=clippa(WOOD,zv,verso=-1)    # legno sopra il fronte della moquette
CM,TH["moq"]=clippa(CAR,zv,linea=True); PM,TH["ver"]=clippa(PNT,zv,linea=True); WV,TH["legno_ver"]=clippa(WOOD,zv,verso=-1); WVF,TH["legno_verF"]=clippa(WOODF,zv,verso=-1); WMF,TH["legno_suF"]=clippa(WOODF,zv,verso=-1)
# ---------- gruppi
pre=lambda *p:[o for o in D.objects if o.name.split(".")[0] in p]
SOL=lambda *n:[D.objects[q] for q in n]
ALTO=list(ALT.values())
G.update(frontaleL=[FRL],frontale=[FR],schienaleL=[SHL],schienale=[SH],mensola=[ME],guscioL=[GUL],guscio=[GU],alto=ALTO,man_DX=SOL("Maniglia_DX","Barra_DX","Impugnatura_DX"),man_SX=SOL("Maniglia_SX","Barra_SX","Impugnatura_SX"),griglia=pre("Griglia_lamiera_forata","Bordo","Lamiera"),dist=[o for o in D.objects if o.name[:9]=="Distanzia"],conn=pre("Piastra_connettori","sp1","sp2"),pv=pre("pv"))
for i in range(1,5): G[f"piede{i}"]=SOL(f"Piedino_{i}")
nm=lambda b,i:b if i==0 else f"{b}.{i:03d}"
for i in range(8): G[f"v{i}"]=SOL(nm("v",i),nm("r",i))
for i in range(6): G[f"gv{i}"]=SOL(nm("vite",i),nm("rond",i))
FOAM=["schienale","fianco_DX","fianco_SX","spigolo_alto_DX","spigolo_alto_SX","cielo"]
for f in FOAM: G["N_"+f]=SOL("Assorbente_"+f)
for o in list(D.objects):
    if o.name.split(".")[0]=="CSX15_ingombro": D.objects.remove(o)
# fogli bituminosi
def foglio(n,H,c,la,lb):
    nn=H[:3]/np.linalg.norm(H[:3]); y=np.array([0,1.,0]); a=y-y@nn*nn; a/=np.linalg.norm(a); b=np.cross(nn,a); c=np.array(c,float); c-=nn*(nn@c+H[3])+nn*.0181
    P=[c+sx*a*la/2+sy*b*lb/2-nn*q for q in(0,.0025) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]; o=obj(n,W(np.array(P))*100,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],BIT); G[n]=[o]
foglio("B_cielo",PL["Guscio_cielo"][0],(0,.27,.6),.26,.2); foglio("B_DX",PL["Guscio_fianco_DX"][0],(.22,.32,.20),.26,.09); foglio("B_SX",PL["Guscio_fianco_SX"][0],(-.22,.32,.20),.26,.09)
o=obj("B_sch",W(np.array([[x,y,z] for y in(.4695,.472) for x,z in((-.11,.2),(.11,.2),(.11,.42),(-.11,.42))]))*100,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],BIT); G["B_sch"]=[o]
# cinghie
def contorno(y,off):
    P=[]
    for i in range(8):
        A,B=PO[i],PO[(i+1)%8]; nA,nB=[math.hypot(q[0],q[2]) for q in(A,B)]; P.append(np.linalg.solve([[A[0],A[2]],[B[0],B[2]]],[-A[3]-A[1]*y+off*nA,-B[3]-B[1]*y+off*nB]))
    return np.array(P)
for k,y in enumerate((.07,.245,.42)):
    a0,a1,b0,b1=contorno(y-.0175,.0015),contorno(y+.0175,.0015),contorno(y-.0175,.0035),contorno(y+.0175,.0035); X=np.array([[p[0],yy,p[1]] for Q,yy in((a0,y-.0175),(a1,y+.0175),(b0,y-.0175),(b1,y+.0175)) for p in Q]); F=[]
    for i in range(8): j=(i+1)%8; F+=[(16+i,16+j,24+j,24+i),(i,j,16+j,16+i),(8+i,24+i,24+j,8+j)]
    o=obj(f"cinghia{k}",W(X)*100,F,CIN); zt=contorno(y,.0035)[:,1].max(); c=np.array([[x,y+dy,zt+dz] for x in(-.045,.045) for dy in(-.022,.022) for dz in(0,.022)]); r=obj(f"crick{k}",W(c)*100,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)],STE); q=r.modifiers.new("b","BEVEL"); q.width=.005; q.segments=3; G[f"cin{k}"]=[o,r]
# ---------- foglio di compensato e piano di taglio
def posa_foglio(V,n,ey): # interno in alto
    n=n/np.linalg.norm(n); ey=ey-ey@n*n; ey/=np.linalg.norm(ey); up=-n; ex=np.cross(ey,up); R=np.array([ex,ey,up]); Q=V@R.T; return R,Q
def guscio2d(P):
    P=sorted(map(tuple,np.round(P,6))); cr=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); r=[]
    for S_ in(P,P[::-1]):
        h=[]
        for p in S_:
            while len(h)>1 and cr(h[-2],h[-1],p)<=1e-9: h.pop()
            h.append(p)
        r+=h[:-1]
    return np.array(r)
righe=[(["fianco_DX","fianco_SX","Frontale","Schienale","fondo","cielo"],.012),(["spigolo_basso_DX","spigolo_basso_SX","spigolo_alto_DX","spigolo_alto_SX"],.530)]
SX0,SY0=-1.25,-.375; FLZ=-.0101; POSA={}; CONT=[]
for L_,y0 in righe:
    x=.012
    for n in L_:
        if n in("Frontale","Schienale"): V=np.array([v.co[:] for v in D.objects[n].data.vertices]); nn=-AX; ey=W([0,0,1])
        else: V=W(PV[n]); nn=W(PL["Guscio_"+n][0,:3]); ey=AX
        R,Q=posa_foglio(V,nn,ey); lo,hi=Q.min(0),Q.max(0); t=np.array([SX0+x-lo[0],SY0+y0-lo[1],FLZ-lo[2]]); POSA[n]=Matrix.Translation(t.tolist())@Matrix(R.tolist()).to_4x4(); h=guscio2d((Q+t)[:,:2]); c=h.mean(0); CONT.append(h+(h-c)/np.linalg.norm(h-c,axis=1)[:,None]*.004); x+=hi[0]-lo[0]+.012
    print("fila lunga",round(x,3))
def lastra(n,buchi):
    c=D.curves.new(n,"CURVE"); c.dimensions="2D"; c.fill_mode="BOTH"; c.extrude=.009
    for P in [np.array([[SX0,SY0],[SX0+2.5,SY0],[SX0+2.5,SY0+1.25],[SX0,SY0+1.25]])]+buchi:
        s=c.splines.new("POLY"); s.points.add(len(P)-1); s.use_cyclic_u=True
        for q,p in zip(s.points,P): q.co=(*p,0,1)
    o=D.objects.new(n,c); coll.objects.link(o); c.materials.append(WOOD); o.location.z=FLZ+.009; dg=bpy.context.evaluated_depsgraph_get(); me=D.meshes.new_from_object(o.evaluated_get(dg)); D.objects.remove(o); o=D.objects.new(n,me); coll.objects.link(o); o.location.z=FLZ+.009
    a=me.attributes.new("sp","FLOAT","POINT"); a.data.foreach_set("value",np.array([.5+v.co.z/.018 for v in me.vertices],np.float32)); return o
G["lastra0"]=[lastra("lastra0",[])]; G["lastra1"]=[lastra("lastra1",CONT)]
TAG=[tubo(f"tag{i}",[(*p,FLZ+.0185) for p in np.vstack([P,P[:1]])],.0022,ARD) for i,P in enumerate(CONT)]
# ---------- cono che si muove: chiavi di forma
MOB={"Cono":None,"Sospensione":lambda r:(.1755-r)/.0205,"Centratore":lambda r:(.077-r)/.037,"Supporto_bobina":None,"Bobina":None,"Trecce":lambda r:(.092-r)/.036,"Colla_trecce":None}
for n,f in MOB.items():
    o=ALT.get(n)
    if o is None: print("manca",n); continue
    X=np.array([v.co[:] for v in o.data.vertices]); U=X@Rm; r=np.hypot(U[:,0],U[:,2]-Zc); k=np.ones(len(X)) if f is None else np.clip(f(r),0,1); o.shape_key_add(name="b"); q=o.shape_key_add(name="m"); q.slider_min=-10; q.slider_max=10; q.data.foreach_set("co",(X+k[:,None]*AX*.001).astype(np.float32).ravel()); MOB[n]=q
# ---------- studio
FC=(.235,.235,.24)
def pavimento():
    m=D.materials.new("Pavimento"); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N["Principled BSDF"]; b.inputs["Base Color"].default_value=(.27,.27,.275,1); b.inputs["Roughness"].default_value=.5; b.inputs["Specular IOR Level"].default_value=.3
    g=N.new("ShaderNodeNewGeometry"); ln=N.new("ShaderNodeVectorMath"); ln.operation="LENGTH"; L.new(g.outputs["Position"],ln.inputs[0]); r=N.new("ShaderNodeMapRange"); r.interpolation_type="SMOOTHSTEP"; r.inputs[1].default_value=.7; r.inputs[2].default_value=4.6; L.new(ln.outputs["Value"],r.inputs[0]); e=N.new("ShaderNodeEmission"); e.inputs[0].default_value=(*FC,1); x=N.new("ShaderNodeMixShader"); L.new(r.outputs[0],x.inputs[0]); L.new(b.outputs[0],x.inputs[1]); L.new(e.outputs[0],x.inputs[2]); L.new(x.outputs[0],N["Material Output"].inputs[0]); return m
PAV=obj("pav",np.array([[-60,-60,0],[60,-60,0],[60,60,0],[-60,60,0]])*100,[(0,1,2,3)],pavimento())
w=D.worlds.new("w"); sc.world=w; w.use_nodes=True; N=w.node_tree.nodes; L=w.node_tree.links; bg=N["Background"]; bg.inputs[0].default_value=(*FC,1); bg.inputs[1].default_value=1; b2=N.new("ShaderNodeBackground"); b2.inputs[0].default_value=(.8,.85,.9,1); b2.inputs[1].default_value=.22; lp=N.new("ShaderNodeLightPath"); x=N.new("ShaderNodeMixShader"); L.new(lp.outputs["Is Camera Ray"],x.inputs[0]); L.new(b2.outputs[0],x.inputs[1]); L.new(bg.outputs[0],x.inputs[2]); L.new(x.outputs[0],N["World Output"].inputs[0])
LUCI=[]
def area(loc,tgt,sx,sy,pw,col=(1,1,1)):
    l=D.lights.new("a","AREA"); l.shape="RECTANGLE"; l.size=sx; l.size_y=sy; l.energy=pw; l.color=col; o=D.objects.new("a",l); coll.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); LUCI.append(o); return o
T_=(0,.25,.3); area((-2.2,-2.0,2.3),T_,1.5,1.8,95,(1,.96,.91)); area((2.7,-.4,1.6),T_,.7,2.2,75,(.93,.96,1)); area((0,.7,3.0),T_,2.8,1.8,95); area((-1.6,2.7,1.7),T_,1.4,1.4,75,(1,.97,.94)); area((2.0,2.4,1.5),T_,.8,1.6,70)
INTL=area((0,-.75,1.0),(0,.3,.25),.5,.5,0)
cam=D.cameras.new("c"); CO=D.objects.new("c",cam); coll.objects.link(CO); sc.camera=CO; cam.clip_end=200; cam.sensor_width=36
