import bpy,json,math,sys,time,numpy as np
from mathutils import Vector
t0=time.time(); shots=sys.argv[1].split(","); RES=float(sys.argv[2]); SPP=int(sys.argv[3]); NF=int(float(sys.argv[4]))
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
nogr=shots[0] in("nogr","muso"); intr=shots[0]=="interno"
if intr: M.update(json.load(open(V3+"mesh6i.json")))
BET=mat("Betulla",(.42,.27,.14),.6,bump=[(300,.25,.0004)])
FUR=[]
for k,d in M.items():
    if k=="CSX15_ingombro" or (nogr or intr) and k[:4] in("Grig","Dist"): continue
    if k[:3]=="Ass" and not intr: continue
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
    ce=np.array(ce); th=np.arange(24)*2*np.pi/24+np.pi/6; hx=p/2/np.cos((th%(np.pi/3)+np.pi/6)%(np.pi/3)-np.pi/6); hx=p/2/np.cos(((th+np.pi/6)%(np.pi/3))-np.pi/6); o_=np.c_[np.cos(th)*hx,np.sin(th)*hx]; i_=np.c_[np.cos(th),np.sin(th)]*.25
    one=np.vstack([np.c_[o_[:,0],np.full(24,.17),o_[:,1]],np.c_[i_[:,0],np.full(24,.17),i_[:,1]],np.c_[i_[:,0],np.full(24,.28),i_[:,1]]]); f1=np.array([(i,(i+1)%24,24+(i+1)%24,24+i) for i in range(24)]+[(24+i,24+(i+1)%24,48+(i+1)%24,48+i) for i in range(24)])
    X=(one[None]+np.c_[ce[:,0],0*ce[:,0],ce[:,1]][:,None]).reshape(-1,3); F=(f1[None]+72*np.arange(len(ce))[:,None,None]).reshape(-1,4); obj("Lamiera",rot(X),F,MET); print("fori griglia",len(ce))
    for x,z in((20.4,zc-20.0),(-20.4,zc-20.0),(17.2,zc+19.4),(-17.2,zc+19.4),(0,zc+22.6),(0,zc-20.6)): lathe("vite",[(0,-.12),(.25,-.11),(.42,-.02),(.47,.1),(.47,.2)],STE,x,z,40); lathe("rond",[(.3,.10),(.75,.10),(.78,.16)],MET,x,z,40)
# altoparlante: modello CAD fedele (alt/cad.py), viti a 22,5 gradi, morsettiera in alto
sys.path.insert(0,V3+"../alt"); import rmat
def monta(X):
    b=math.radians(22.5); x,z=-X[:,0],X[:,1]; return rot(np.c_[x*math.cos(b)+z*math.sin(b),8.8+X[:,2],-x*math.sin(b)+z*math.cos(b)+zc*10])
ALT=rmat.carica(monta)
if "--urti" in sys.argv:
    from mathutils.bvhtree import BVHTree as B; W=lambda o:B.FromPolygons([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]); alt={n:W(o) for n,o in ALT.items()}
    for k,d in M.items():
        if k=="CSX15_ingombro": continue
        X=np.array(d["v"]).reshape(-1,3)*.01; bv=B.FromPolygons(X.tolist(),np.array(d["t"]).reshape(-1,3).tolist()); us=[n for n,b in alt.items() if b.overlap(bv)]
        mi=min((bv.find_nearest(v.co)[3] or 9) for n in("Cestello","Ferrite","Piastra_posteriore","Calotta_acuti") for v in list(ALT[n].data.vertices)[::7]); print("urti",k,us,"distanza minima mm",round(mi*1000,1),flush=True)
    sys.exit()
for i in range(8): t=math.radians(22.5+45*i); x,z=18.75*math.cos(t),zc+18.75*math.sin(t); lathe("v",[(.01,1.12),(.22,1.12),(.25,.9),(.44,.88),(.48,.94),(.48,1.3)],STE,x,z,32); lathe("r",[(.4,1.28),(.56,1.27),(.58,1.4)],MET,x,z,32)
z0=J["zb"]*100+11; Y=49.3
def back(n,pr,m,x=0,z=z0,s=64): lathe(n,[(r,Y+y) for r,y in pr],m,x,z,s)
back("sp1",[(1.5,0),(1.5,.25),(1.42,.32),(1.22,.32),(1.18,.25),(1.18,-1.5),(.01,-1.5)],RUB); back("sp2",[(.85,-1.4),(.85,.1),(.78,.16),(.62,.16),(.6,.1),(.6,-1.4)],BLU)
for x in(-4.1,4.1):
    for z in(-4.1,4.1): back("pv",[(.01,.2),(.2,.19),(.36,.1),(.38,0)],STE,x,z0+z,32)
# camere
C={"hero":((1.55,-2.35,.95),(.0,.25,.298),112),"nogr":((-1.35,-2.5,.80),(0,.25,.298),112),"retro":((-1.55,2.75,1.15),(0,.27,.29),118),"muso":((-.62,-1.25,.72),(0,.03,.325),88),"dett":((.95,-1.05,.80),(.135,.03,.43),85),"man":((1.25,-.55,.72),(.235,.165,.335),105),"interno":((2.45,-.62,1.0),(0,.28,.295),108),"lato":((2.9,-.55,.55),(0,.28,.30),112)}
key=shots[0]; eye,tg,ln=C[key]
cam=bpy.data.cameras.new("c"); cam.lens=ln; co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); co.location=eye; co.rotation_euler=(Vector(tg)-Vector(eye)).to_track_quat("-Z","Y").to_euler(); sc.camera=co
if key in("dett","man","muso"): cam.dof.use_dof=True; cam.dof.focus_distance=(Vector(tg)-Vector(eye)).length; cam.dof.aperture_fstop=8
# fibre di moquette
S,D_,nn=[],[],[]; tot=sum(a.sum() for _,_,a,_ in FUR); e0=np.array(eye)*100
for U,T,Ar,nU in FUR:
    k=int(NF*Ar.sum()/tot); i=rng.choice(len(T),k,p=Ar/Ar.sum()); q=rng.random((k,2)); q=np.where(q.sum(1)[:,None]>1,1-q,q); p=U[T[i,0]]+(U[T[i,1]]-U[T[i,0]])*q[:,:1]+(U[T[i,2]]-U[T[i,0]])*q[:,1:]; S.append(rot(p)); nn.append(rot(nU[i]))
S=np.vstack(S); nn=np.vstack(nn); vis=((e0-S)*nn).sum(1)>-8; S,nn=S[vis],nn[vis]; k=len(S)
d=rng.normal(size=(k,3)); d-=(d*nn).sum(1)[:,None]*nn; d/=np.linalg.norm(d,axis=1)[:,None]; l=rng.uniform(.18,.5,k)[:,None]; hgt=rng.uniform(.03,.13,k)[:,None]; e=np.cross(nn,d); cu=rng.normal(0,.35,k)[:,None]
pts=np.stack([S-.02*nn,S+d*l*.33+nn*hgt*.8+e*cu*l*.3,S+d*l*.7+nn*hgt+e*cu*l*.8,S+d*l+nn*hgt*rng.uniform(.2,1.3,k)[:,None]+e*cu*l*1.3],1)*.01
hc=bpy.data.hair_curves.new("fibre"); hc.add_curves([4]*k); hc.attributes["position"].data.foreach_set("vector",pts.astype(np.float32).ravel()); ra=hc.attributes.get("radius") or hc.attributes.new("radius","FLOAT","POINT"); ra.data.foreach_set("value",np.tile(np.array([.00006,.00006,.00005,.00002],np.float32),k)); hc.materials.append(FIB); sc.collection.objects.link(bpy.data.objects.new("fibre",hc))
# studio
s=-1 if eye[1]>0 else 1; fz=-.0101; yb=1.6*s; pr=[(-6*s,fz)]+[(yb+.9*math.sin(t)*s*1.,fz+.9*(1-math.cos(t))) for t in np.linspace(0,math.pi/2,24)]+[(yb+.9*s,5)]
X=np.array([[x,y,z] for y,z in pr for x in(-7,7)])*100; o=obj("fondale",X,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pr)-1)],mat("Fondale",(.50,.50,.51),.55)); [setattr(p,"use_smooth",True) for p in o.data.polygons]; vd=np.array([tg[0]-eye[0],tg[1]-eye[1]]); o.rotation_euler=(0,0,math.atan2(vd[1],vd[0])-math.pi/2*s)
def area(loc,tgt,sx,sy,pw,col=(1,1,1)):
    L=bpy.data.lights.new("a","AREA"); L.shape="RECTANGLE"; L.size=sx; L.size_y=sy; L.energy=pw; L.color=col; o=bpy.data.objects.new("a",L); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
g=1 if eye[0]>0 else -1; T_=(0,.27,.3)
area((-1.9*g,-1.7*s,1.9),T_,1.3,1.6,95,(1,.97,.93)); area((2.3*g,.1*s,1.3),T_,.5,1.9,85,(.93,.96,1)); area((0,.5*s,2.5),T_,1.9,1.1,75); area((.6*g,-2.9*s,.7),T_,1.6,.9,26)
if intr: area((1.8,-.2,1.1),T_,.8,.8,30)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.8,.85,.9,1); w.node_tree.nodes["Background"].inputs[1].default_value=.16
sc.render.engine="CYCLES"; pf=bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type="METAL"; pf.get_devices(); [setattr(d,"use",d.type=="METAL") for d in pf.devices]; sc.cycles.device="GPU"; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.adaptive_threshold=.02; sc.cycles.max_bounces=8
sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=.35
sc.render.resolution_x=int(1800*RES); sc.render.resolution_y=int((1500 if key not in("dett","man") else 1350)*RES); sc.render.filepath=f"LAVORO/img/r_{key}.png"; print(key,"scena",round(time.time()-t0,1),"fibre",k,flush=True); bpy.ops.render.render(write_still=True); print("fatto",round(time.time()-t0,1),"s")
