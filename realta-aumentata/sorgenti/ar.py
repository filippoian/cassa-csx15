import bpy,json,math,sys,time,numpy as np
from mathutils import Vector
t0=time.time(); shots=["ar"]
V3="LAVORO/v3/"; M=json.load(open(V3+"mesh6.json")); J=json.load(open(V3+"parts4.json")); zc=J["zc"]*100
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; rng=np.random.default_rng(3)
a=math.radians(-9); Rm=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
P0=np.array([J["parts"][k][0] for k in J["parts"] if k[:7]=="Guscio_"]); dist=lambda X:(X@P0[:,:3].T+P0[:,3]*100).max(1)
def mat(n,col,rough=.5,metal=0,bump=None,sheen=0,coat=0,spec=.5,emis=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal; b.inputs["Specular IOR Level"].default_value=spec
    if sheen: b.inputs["Sheen Weight"].default_value=sheen; b.inputs["Sheen Roughness"].default_value=.5
    if coat: b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=.25
    if bump:
        prev=None; tc=N.new("ShaderNodeTexCoord")
        for sca,st,ds in bump:
            t=N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=sca; t.inputs["Detail"].default_value=6; L.new(tc.outputs["Object"],t.inputs["Vector"]); q=N.new("ShaderNodeBump"); q.inputs["Strength"].default_value=st; q.inputs["Distance"].default_value=ds; L.new(t.outputs["Fac"],q.inputs["Height"])
            if prev: L.new(prev.outputs["Normal"],q.inputs["Normal"])
            prev=q
        L.new(prev.outputs["Normal"],b.inputs["Normal"])
    return m
CAR=mat("Moquette",(.007,.007,.0075),.95,bump=[(420,.9,.0012),(90,.5,.0015)],sheen=.35,spec=.15); FIB=mat("Fibre",(.011,.011,.012),.8,spec=.25)
PNT=mat("Vernice strutturata",(.010,.010,.011),.62,bump=[(700,.35,.0004)],spec=.4); ORA=mat("Arancio",(.55,.075,.006),.5,bump=[(500,.1,.0003)])
MET=mat("Polvere nera",(.013,.013,.014),.38,.0,bump=[(1500,.12,.0002)],coat=.25); RUB=mat("Gomma",(.014,.014,.015),.75,bump=[(900,.2,.0002)]); STE=mat("Brunito",(.09,.09,.095),.32,1.)
CON=mat("Cono",(.020,.020,.021),.85,bump=[(260,.45,.0008)],sheen=.1); TEL=mat("Tela",(.016,.016,.017),.7,bump=[(900,.4,.0004)]); HOR=mat("Tromba",(.011,.011,.012),.30,coat=.35); GUA=mat("Guarnizione",(.035,.035,.035),.95,bump=[(330,1.,.0015)]); ALU=mat("Cestello",(.012,.012,.013),.42,coat=.15); BLU=mat("Speakon",(.02,.07,.30),.35); OTT=mat("Rame",(.55,.38,.16),.3,1.)
FEL=mat("Poliestere",(.42,.41,.39),.95,bump=[(160,.8,.003)],sheen=.4)
def obj(n,X,T,m,nr=None,mi=None):
    me=bpy.data.meshes.new(n); X=np.asarray(X,float)
    if isinstance(T,np.ndarray):
        k=T.shape[1]; me.vertices.add(len(X)); me.vertices.foreach_set("co",(X*.01).ravel()); me.loops.add(T.size); me.loops.foreach_set("vertex_index",T.ravel().astype(np.int32)); me.polygons.add(len(T)); me.polygons.foreach_set("loop_start",np.arange(0,T.size,k,dtype=np.int32)); me.update(calc_edges=True)
    else: me.from_pydata((X*.01).tolist(),[],T)
    for q in(m if isinstance(m,list) else [m]): me.materials.append(q)
    if mi is not None: me.polygons.foreach_set("material_index",mi.astype(np.int32))
    if nr is not None: me.polygons.foreach_set("use_smooth",np.ones(len(me.polygons),bool)); me.normals_split_custom_set_from_vertices(nr.tolist())
    o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
def rot(X): return np.asarray(X)@Rm.T
def lathe(n,prof,m,cx=0,cz=None,seg=200,ax=1): # prof (r,y)
    cz=zc if cz is None else cz; th=np.linspace(0,2*np.pi,seg,endpoint=False); pr=np.array(prof,float); X=np.array([[cx+r*math.cos(t),y,cz+r*math.sin(t)] for r,y in pr for t in th]); F=[]
    for i in range(len(pr)-1):
        for j in range(seg): k=(j+1)%seg; F.append((i*seg+j,(i+1)*seg+j,(i+1)*seg+k,i*seg+k))
    o=obj(n,rot(X),np.array(F),m); o.data.polygons.foreach_set("use_smooth",np.ones(len(F),bool)); return o
def spl(p,k=10): # Catmull-Rom
    p=np.array(p,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        for t in np.linspace(0,1,k,endpoint=False): o.append(.5*((2*q[i])+(-q[i-1]+q[i+1])*t+(2*q[i-1]-5*q[i]+4*q[i+1]-q[i+2])*t*t+(-q[i-1]+3*q[i]-3*q[i+1]+q[i+2])*t**3))
    return np.array(o+[p[-1]])
MODO=sys.argv[1]; nogr=MODO=="vuota"; intr=False
if intr: M.update(json.load(open(V3+"mesh6i.json")))
BET=mat("Betulla",(.42,.27,.14),.6,bump=[(300,.25,.0004)])
FUR=[]
for k,d in M.items():
    if k=="CSX15_ingombro" or (nogr or intr) and k[:4] in("Grig","Dist"): continue
    
    X=np.array(d["v"]).reshape(-1,3); T=np.array(d["t"]).reshape(-1,3); n=np.array(d["n"]).reshape(-1,3); U=X@Rm; Cn=U[T].mean(1); nU=np.cross(U[T[:,1]]-U[T[:,0]],U[T[:,2]]-U[T[:,0]]); Ar=np.linalg.norm(nU,axis=1)/2; nU/=np.maximum(2*Ar[:,None],1e-12)
    if k in("Guscio","Schienale"):
        ds=dist(Cn); ext=(ds>-1.15)|(Cn[:,1]<2.2) if k=="Guscio" else Cn[:,1]>48.99
        if k=="Guscio": ext|=Cn[:,1]>48.9
        mi=ext.astype(int)
        if intr and k=="Guscio": pn=Cn[:,0]+Cn[:,1]*15/490-14.5; cap=(abs(pn)<.01)|((abs(Cn[:,1]-4)<.01)|(abs(Cn[:,1]-47.2)<.01))&(abs(nU[:,1])>.99); mi[cap]=2; ext=ext&~cap
        obj(k,X,T,[PNT,CAR,BET],n,mi); FUR.append((U,T[ext],Ar[ext],nU[ext])); continue
    if k=="Griglia_lamiera_forata": q=abs(nU[:,1])<.98; obj(k,X,T[q],MET,n); continue
    m=PNT if k=="Frontale" else ORA if k[:4]=="Mens" else FEL if k[:3]=="Ass" else STE if k[:4]=="Barr" else RUB if k[:4] in("Pied","Dist","Impu") else MET
    if intr and k in("Assorbente_fianco_DX","Assorbente_spigolo_alto_DX","Maniglia_DX","Barra_DX","Impugnatura_DX"): continue
    obj(k,X,T,m,n)
# griglia forata
def poly_(ins):
    Q=[np.array([-60.,-60.]),np.array([60.,-60.]),np.array([60.,90.]),np.array([-60.,90.])]
    for h in J["parts"]["Frontale"][1:9]:
        nn=np.array([h[0],h[2]]); mm=math.sqrt(sum(x*x for x in h[:3])); c=h[1]*.225+h[3]*100+ins*mm; out=[]
        for i in range(len(Q)):
            A,B=Q[i],Q[(i+1)%len(Q)]; da,db=A@nn+c,B@nn+c
            if da<=0: out.append(A)
            if (da<0)!=(db<0) and abs(da-db)>1e-12: out.append(A+(B-A)*da/(da-db))
        Q=out
    return Q
def rpoly(Q,r,k=8):
    o=[]
    for i in range(len(Q)):
        p,a_,b_=Q[i],Q[i-1],Q[(i+1)%len(Q)]; u=(a_-p)/np.linalg.norm(a_-p); v=(b_-p)/np.linalg.norm(b_-p); an=math.acos(np.clip(u@v,-1,1)); r2=r if p[1]>25 else .8; d=r2/math.tan(an/2)
        if an>3.0: o+= [p]*k; continue
        s_,e_=p+u*d,p+v*d; o+=[(1-t)**2*s_+2*t*(1-t)*p+t*t*e_ for t in np.linspace(0,1,k)]
    return np.array(o)
clean=lambda Q:[q for i,q in enumerate(Q) if np.linalg.norm(q-Q[i-1])>.3]
if not(nogr or intr):
    A=rpoly(clean(poly_(.87)),3.4); B=rpoly(clean(poly_(1.75)),3.0); assert len(A)==len(B); N_=len(A); X=np.vstack([np.c_[A[:,0],np.full(N_,.15),A[:,1]],np.c_[B[:,0],np.full(N_,.15),B[:,1]],np.c_[B[:,0],np.full(N_,.27),B[:,1]]]); F=np.array([(i,(i+1)%N_,N_+(i+1)%N_,N_+i) for i in range(N_)]+[(N_+i,N_+(i+1)%N_,2*N_+(i+1)%N_,2*N_+i) for i in range(N_)]); obj("Bordo",rot(X),F,MET)
    H=poly_(1.6); H=np.array(H); p=.62; ce=[]
    def ins(q): 
        d=[(lambda u,v:u[0]*v[1]-u[1]*v[0])(H[(i+1)%len(H)]-H[i],q-H[i]) for i in range(len(H))]; return all(x>0 for x in d) or all(x<0 for x in d)
    xs=np.arange(-24,24,p); 
    import warnings; warnings.filterwarnings("ignore")
    for r_ in range(int(56/(p*.866))):
        for x in xs+(r_%2)*p/2: 
            q=np.array([x,5+r_*p*.866]); 
            if ins(q): ce.append(q)
    ce=np.array(ce); K=6; th=np.arange(K)*2*np.pi/K+np.pi/6; hx=np.full(K,p/3**.5); one=np.vstack([np.c_[np.cos(th)*hx,np.full(K,.17),np.sin(th)*hx],np.c_[np.cos(th)*.272,np.full(K,.17),np.sin(th)*.272]]); f1=np.array([(i,(i+1)%K,K+(i+1)%K,K+i) for i in range(K)])
    X=(one[None]+np.c_[ce[:,0],0*ce[:,0],ce[:,1]][:,None]).reshape(-1,3); F=(f1[None]+2*K*np.arange(len(ce))[:,None,None]).reshape(-1,4); obj("Lamiera",rot(X),F,MET); print("fori",len(ce))
    for x,z in((20.4,zc-20.0),(-20.4,zc-20.0),(17.2,zc+19.4),(-17.2,zc+19.4),(0,zc+22.6),(0,zc-20.6)): lathe("vite",[(0,-.12),(.25,-.11),(.42,-.02),(.47,.1),(.47,.2)],STE,x,z,40); lathe("rond",[(.3,.10),(.75,.10),(.78,.16)],MET,x,z,40)
# altoparlante dal riferimento fotografico
sys.path.insert(0,V3+"../alt"); import rmat # altoparlante fedele, solo i pezzi che si vedono da davanti
def monta(X): b=math.radians(22.5); x,z=-X[:,0],X[:,1]; return rot(np.c_[x*math.cos(b)+z*math.sin(b),8.8+X[:,2],-x*math.sin(b)+z*math.cos(b)+zc*10])
ALT=rmat.carica(monta,pk=V3+"../alt/mesh2.pkl",smooth=40) if MODO!="vuota" else {}
if MODO!="vuota":
  for i in range(8): t=math.radians(22.5+45*i); x,z=18.75*math.cos(t),zc+18.75*math.sin(t); lathe("v",[(.01,1.12),(.22,1.12),(.25,.9),(.44,.88),(.48,.94),(.48,1.3)],STE,x,z,32); lathe("r",[(.4,1.28),(.56,1.27),(.58,1.4)],MET,x,z,32)
z0=J["zb"]*100+11; Y=49.3
def back(n,pr,m,x=0,z=z0,s=64): lathe(n,[(r,Y+y) for r,y in pr],m,x,z,s)
back("sp1",[(1.5,0),(1.5,.25),(1.42,.32),(1.22,.32),(1.18,.25),(1.18,-1.5),(.01,-1.5)],RUB); back("sp2",[(.85,-1.4),(.85,.1),(.78,.16),(.62,.16),(.6,.1),(.6,-1.4)],BLU)
for x in(-4.1,4.1):
    for z in(-4.1,4.1): back("pv",[(.01,.2),(.2,.19),(.36,.1),(.38,0)],STE,x,z0+z,32)

# ---- alleggerimento
D=bpy.data
LIM={"Guscio":16000,"Schienale":500,"Frontale":1500,"Mensola_reflex":300,"Piastra_connettori":700,"Griglia_lamiera_forata":3000}
def lim(n):
    n=n.split(".")[0]
    if n in LIM: return LIM[n]
    return 3500 if n[:4]=="Mani" else 1500 if n[:4]=="Impu" else 300 if n[:4] in("Barr","Pied","Dist") else 6000 if n in("cest","gua","sosp","cono","tromba","cupola") else None
for o in list(D.objects):
    me=o.data; me.materials.clear() if False else None; bpy.context.view_layer.objects.active=o; [q.select_set(False) for q in D.objects]; o.select_set(True); nt=sum(len(p.vertices)-2 for p in me.polygons)
    if o.name.split(".")[0] in("Lamiera",): continue
    if me.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=2e-6); bpy.ops.object.mode_set(mode="OBJECT")
    L_=lim(o.name)
    if L_ and nt>L_: m=o.modifiers.new("d","DECIMATE"); m.ratio=L_/nt; m.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier="d")
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32))
# materiali semplici, compatibili con glTF e USD
def simple(m,col,r,me=0):
    m.node_tree.nodes.clear(); N=m.node_tree.nodes; b=N.new("ShaderNodeBsdfPrincipled"); u=N.new("ShaderNodeOutputMaterial"); m.node_tree.links.new(b.outputs[0],u.inputs[0]); b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=r; b.inputs["Metallic"].default_value=me; return b
for m,c,r,k in((PNT,(.016,)*3,.65,0),(ORA,(.55,.085,.01),.5,0),(MET,(.018,.018,.020),.68,0),(RUB,(.018,)*3,.8,0),(STE,(.16,.16,.17),.35,1),(CON,(.024,)*3,.85,0),(TEL,(.02,)*3,.7,0),(HOR,(.018,)*3,.3,0),(GUA,(.04,)*3,.95,0),(ALU,(.02,)*3,.42,0),(BLU,(.02,.09,.40),.35,0)): simple(m,c,r,k)
for n_,o_ in ALT.items():
    m_=o_.data.materials[0]; I_=m_.node_tree.nodes["Principled BSDF"].inputs; c_=[min(1,v*1.4+.006) for v in I_["Base Color"].default_value[:3]]; simple(m_,tuple(c_),max(.3,I_["Roughness"].default_value),I_["Metallic"].default_value)
b=simple(CAR,(.02,)*3,.96); N=CAR.node_tree.nodes; L=CAR.node_tree.links; HERE="LAVORO/ar/"
b.inputs["Specular IOR Level"].default_value=.5
ic=N.new("ShaderNodeTexImage"); ic.image=D.images.load(HERE+"moq_c.jpg"); L.new(ic.outputs[0],b.inputs["Base Color"]); im=N.new("ShaderNodeTexImage"); im.image=D.images.load(HERE+"moq_n.jpg"); im.image.colorspace_settings.name="Non-Color"; nm=N.new("ShaderNodeNormalMap"); L.new(im.outputs[0],nm.inputs["Color"]); L.new(nm.outputs[0],b.inputs["Normal"])
# interno: nero assorbente, perche' in AR manca l'ombra dentro il condotto
INT=mat("Interno",(.003,)*3); b2=simple(INT,(.02,)*3 if MODO in("vuota","taglio") else (.0025,)*3,1.); simple(FEL,(.5,.49,.46),.95); simple(BET,(.55,.38,.21),.7); b2.inputs["Specular IOR Level"].default_value=.05
if "Guscio" in D.objects: D.objects["Guscio"].data.materials[0]=INT
# UV a proiezione (12 cm per ripetizione) solo dove serve la moquette
for o in D.objects:
    if o.name in("Guscio","Schienale"):
        me=o.data; uv=me.uv_layers.new(name="UVMap"); co=np.array([v.co[:] for v in me.vertices]); 
        for p in me.polygons:
            n_=np.array(p.normal); ax=int(abs(n_).argmax()); ij=[(1,2),(0,2),(0,1)][ax]
            if ax!=1 and abs(n_[0])>.3 and abs(n_[2])>.3: t=(co[list(p.vertices)][:,2]*np.sign(-n_[0]*n_[2]) if False else np.hypot(1,0)*(co[list(p.vertices)][:,0]*n_[2]-co[list(p.vertices)][:,2]*n_[0])); c_=np.c_[co[list(p.vertices)][:,1],t]
            else: c_=co[list(p.vertices)][:,ij]
            for li,q in zip(p.loop_indices,c_): uv.data[li].uv=(q/.12).tolist()
if MODO=="altoparlante": [D.objects.remove(o) for o in list(D.objects) if o not in ALT.values()]
if MODO=="taglio":
    TINTA={}
    for o in list(D.objects):
        bpy.context.view_layer.objects.active=o; [q.select_set(False) for q in D.objects]; o.select_set(True); n=o.name.split(".")[0]; me=o.data; bas=me.materials[0]
        cm=BET if n in("Guscio","Schienale","Frontale") else bas
        if n in("Guscio","Schienale","Frontale"): me.materials.append(BET)
        ix=len(me.materials)-1; na=len(me.polygons)
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.bisect(plane_co=(.0002,0,0),plane_no=(1,0,0),use_fill=n!="Lamiera",clear_outer=True)
        bpy.ops.object.mode_set(mode="OBJECT")
        if not len(me.polygons): D.objects.remove(o); continue
        if cm is BET:
            for p in me.polygons:
                if abs(p.normal.x)>.999 and abs(p.center.x-.0002)<1e-5: p.material_index=ix
# un oggetto per materiale, appoggiato a terra e centrato
bpy.ops.object.select_all(action="SELECT"); bpy.context.view_layer.objects.active=D.objects.get("Guscio") or D.objects["Cestello"]; bpy.ops.object.convert(target="MESH"); bpy.ops.object.join(); o=bpy.context.object; o.name="Cassa_CSX15"

if MODO=="altoparlante": o.data.transform(__import__("mathutils").Matrix.Rotation(math.radians(9),4,"X"))
co=np.array([v.co[:] for v in o.data.vertices]); lo,hi=co.min(0),co.max(0); print("misure mm",((hi-lo)*1000).round(1)); o.data.transform(__import__("mathutils").Matrix.Translation((-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2]))); print("triangoli",sum(len(p.vertices)-2 for p in o.data.polygons))
print("slot",[m.name for m in o.data.materials])
bpy.ops.export_scene.gltf(filepath=HERE+"v3/"+MODO+"-v3.glb",export_format="GLB",export_yup=True,export_image_format="AUTO",export_jpeg_quality=85,export_animations=False,export_materials="EXPORT")
bpy.ops.wm.usd_export(filepath=HERE+"v3/"+MODO+"-v3.usdz",export_materials=True,generate_preview_surface=True,export_textures_mode="NEW",convert_orientation=True,export_global_forward_selection="NEGATIVE_Z",export_global_up_selection="Y",triangulate_meshes=True,export_animation=False,root_prim_path="/Cassa",convert_scene_units="METERS",convert_world_material=False,export_lights=False,export_cameras=False)
