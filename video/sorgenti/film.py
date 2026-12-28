exec(open("LAVORO/film/scena.py").read())
FPS=30; FINE=78.
def s5(x): x=min(1,max(0,x)); return x*x*x*(x*(6*x-15)+10)
def P(t,a,b): return s5((t-a)/(b-a))
def out(t,a,b): x=min(1,max(0,(t-a)/(b-a))); return 1-(1-x)**4
I4=Matrix.Identity(4); Tr=lambda v:Matrix.Translation(Vector([float(q) for q in v]))
def lerpM(A,B,k):
    a,qa,_=A.decompose(); b,qb,_=B.decompose(); return Matrix.Translation(a.lerp(b,k))@qa.slerp(qb,k).to_matrix().to_4x4()
# oggetti per i cambi di finitura
GUT=GUL; GUT.data.materials[0]=GUT.data.materials[1]=GUT.data.materials[2]=WT
GUW=doppione(GU,"GuscioW"); materia(GUW,[WV,WM,WM]); SHW=doppione(SH,"SchienaleW"); nS=len(SH.data.materials); materia(SHW,[WVF,WMF,WMF][:nS]); FRW=doppione(FR,"FrontaleW"); materia(FRW,[WVF])
G.pop("guscioL"); G.update(gut=[GUT],guw=[GUW],shw=[SHW],frw=[FRW])
VIVO=[G["P_"+n][0] for n in NOMI]
G.update({f"tag{i}":[o] for i,o in enumerate(TAG)}); G.update({"colla_"+k:[o] for k,o in COLLA.items()})
_vis={}
def vis(o,v):
    if _vis.get(o.name)!=v: o.hide_render=not v; o.hide_viewport=not v; _vis[o.name]=v
nX={s:W(PL["Guscio_fianco_"+s][0,:3]) for s in("DX","SX")}
fase=[None]
def finitura(k):
    if fase[0]==k: return
    fase[0]=k
    if k=="vivo": [o.data.materials.__setitem__(0,WOOD) for o in VIVO]
    if k=="tondo": [o.data.materials.__setitem__(0,WP) for o in VIVO]
    if k=="riveste": materia(GU,[PM,CM,CM]); materia(SH,[PM,CM,CM][:nS]); materia(FR,[PM])
    if k=="finito": materia(GU,[PNT,CAR,BET]); materia(SH,[PNT,CAR,BET][:nS]); materia(FR,[PNT])
_x={}
def raggi(on):
    if bool(_x.get("on"))==on: return
    _x["on"]=on
    if on:
        _x["m"]=[]; _x["t"]=[]; C={}
        for g in("guscio","schienale","frontale","mensola","alto","man_DX","man_SX","griglia","dist","conn","pv")+("B_sch","B_DX","B_SX","B_cielo")+tuple("N_"+f for f in FOAM)+tuple(f"piede{i}" for i in range(1,5))+tuple(f"v{i}" for i in range(8))+tuple(f"gv{i}" for i in range(6)):
            for o in G[g]:
                for i,m in enumerate(o.data.materials):
                    if m.name not in C:
                        b=m.node_tree.nodes.get("Principled BSDF"); c=tuple(b.inputs["Base Color"].default_value[:3]) if b else (.1,)*3
                        col=(.62,.43,.25) if g in("guscio","schienale","frontale") else (.80,.20,.04) if g=="mensola" else (.52,.51,.48) if g[:2]=="N_" else (.10,.22,.62) if "Blu" in m.name else (.30,.31,.33) if m.name in("Ferrite","AcciaioNero") else (.42,.43,.45) if m.name=="AluNero" else (.8,.36,.12) if m.name=="Rame" else tuple(min(.5,q*1.5+.09) for q in c)
                        aperto=o.name.split(".")[0] in("Lamiera","Bordo","vite","rond","v","r","sp1","sp2","pv"); C[m.name]=clippa(m,(1,0,0),tappo=None if aperto else col)
                    _x["m"].append((o,i,m)); o.data.materials[i]=C[m.name][0]
        _x["t"]=[c[1] for c in C.values()]
    else:
        for o,i,m in _x["m"]: o.data.materials[i]=m
def cen(L): X=np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in L]); return (X.min(0)+X.max(0))/2
CEN={g:cen(L) for g,L in G.items() if L[0].type=="MESH"}
NASCE=dict(schienaleL=(18.1,),mensola=(29.9,),frontaleL=(31.5,),man_DX=(33.6,53.9),man_SX=(33.6,53.9),alto=(34.4,55.4),conn=(52.,),pv=(52.7,),dist=(59.5,),griglia=(60.2,)); MUORE=dict(man_DX=(41.4,),man_SX=(41.4,),alto=(41.4,))
NASCE.update({b:(24.2+.25*i,) for i,b in enumerate(("B_sch","B_DX","B_SX","B_cielo"))}); NASCE.update({"N_"+f:(25.8+.75*i,) for f,i in (("schienale",0),("fianco_DX",1),("fianco_SX",1),("spigolo_alto_DX",2),("spigolo_alto_SX",2),("cielo",3))}); NASCE.update({f"piede{i}":(50.9+.1*i,) for i in range(1,5)}); NASCE.update({f"cin{k}":(20.3+.22*(2-k),) for k in range(3)}); MUORE.update({f"cin{k}":(24.6+.1*k,) for k in range(3)})
NASCE.update({f"v{i}":(57.5+.17*j,) for j,i in enumerate([0,4,2,6,1,5,3,7])}); NASCE.update({f"gv{j}":(61.7+.14*[0,3,4,1,2,5][j],) for j in range(6)})
# ---------- stato della scena al tempo t
PRES=["fondo","spigolo_basso_DX","spigolo_basso_SX","fianco_DX","fianco_SX","spigolo_alto_DX","spigolo_alto_SX","cielo"]
ORD=[0,4,2,6,1,5,3,7]; FASC=(("schienale",0),("fianco_DX",1),("fianco_SX",1),("spigolo_alto_DX",2),("spigolo_alto_SX",2),("cielo",3))
def stato(t):
    S={}  # gruppo -> matrice
    lift=.10*(P(t,50.5,51.3)-P(t,52.3,53.1)); base=FLZ*(1-P(t,50.5,51.3)); g0=Tr((0,0,base+lift)); y=lambda d:Tr(AX*d)
    finitura("vivo" if t<41.6 else "tondo" if t<44.7 else "riveste" if t<50.45 else "finito"); raggi(63.4<t<70.5)
    # foglio e taglio
    via=Tr((0,4.5*P(t,8.6,11.2)**1.5,0))
    if t<6.6: S["lastra0"]=I4
    elif t<11.2: S["lastra1"]=via
    for i,o in enumerate(TAG):
        a=3.1+.16*i; k=P(t,a,a+1.9); f=1-P(t,6.7,7.3)
        if 0<k and f>0: S[f"tag{i}"]=I4; o.data.bevel_factor_end=k; o.data.bevel_depth=.0022*f+1e-5
    if 6.6<=t<11.2: S["frontaleL"]=via@POSA["Frontale"]; S["schienaleL"]=via@POSA["Schienale"]
    op=1-P(t,13.2,18.); F=piega(lambda b:op)
    if 6.6<=t<44.7:
        for i,n in enumerate(PRES):
            a=7.2+.16*i; k=P(t,a,a+2.1); m=lerpM(POSA[n],Tr((0,0,FLZ))@F[n],k); S["P_"+n]=Tr((0,0,(.34+.03*i)*math.sin(math.pi*k)))@m
        for i,b in enumerate(COLLA):
            k=P(t,11.3+.12*i,12.2+.12*i)
            if k>0 and t<17.6: S["colla_"+b]=Tr((0,0,FLZ))@F[b]; COLLA[b].data.bevel_factor_end=k
    # schienale
    if 18.1<t<44.7: S["schienaleL"]=g0@y(-1.25*(1-out(t,18.1,20.4)))@Tr((0,0,.05*(1-P(t,18.1,19.4))))
    for k in range(3):
        e=out(t,20.3+.22*(2-k),21.9+.22*(2-k)); u=P(t,23.0+.1*k,24.6+.1*k)
        if t>20.3+.22*(2-k) and u<1: d=2.6*(1-e)+3.2*u; c=1+.10*(1-P(t,21.5+.1*(2-k),22.2+.1*(2-k)))+.1*P(t,22.8,23.1); C=W([0,(.07,.245,.42)[k],.3]); S[f"cin{k}"]=g0@y(d)@Tr(C)@Matrix.Scale(c,4)@Tr(-C)
    # interno
    for i,b in enumerate(("B_sch","B_DX","B_SX","B_cielo")):
        a=24.2+.25*i
        if t>a: k=out(t,a,a+1.1); S[b]=g0@y(-1.0*(1-k))
    for f,i in FASC:
        a=25.8+.75*i
        if t>a:
            k=out(t,a,a+1.2); q=P(t,a+.7,a+1.4); c=np.array([0,0,.32]); v={"schienale":AX,"cielo":np.array([0,0,1.])}.get(f); v=v if v is not None else W(PL["Guscio_"+f][0,:3]); S["N_"+f]=g0@y(-1.1*(1-k))@Tr(-v*.055*(1-q))@Tr((0,.28,.3))@Matrix.Scale(.9965,4)@Tr((0,-.28,-.3))
    if t>29.9: S["mensola"]=g0@y(-1.0*(1-out(t,29.9,31.5)))
    if t>31.5:
        m=g0@y(-1.1*(1-out(t,31.5,33.3)))
        if t<44.7: S["frontaleL"]=m
    # finitura
    if 41.6<t<44.7: S["gut"]=g0; TH["tondo"].default_value=TH["vivo"].default_value=-.03+.66*P(t,41.7,44.6)
    if t>=44.7: S["guscio"]=S["schienale"]=S["frontale"]=g0
    if 44.7<=t<50.45:
        S["guw"]=S["shw"]=S["frw"]=g0@Tr((0,.28,.3))@Matrix.Scale(.9988,4)@Tr((0,-.28,-.3)); TH["ver"].default_value=TH["legno_ver"].default_value=TH["legno_verF"].default_value=-.05+.75*P(t,44.8,46.6); TH["moq"].default_value=TH["legno_su"].default_value=TH["legno_suF"].default_value=-.05+.72*P(t,46.6,50.3)
    # maniglie: prova, poi definitive
    for s in("DX","SX"):
        if 33.6<t<41.5: d=1.0*(1-out(t,33.6,34.9)+P(t,40.0,41.3)**2)
        elif t>53.9: d=1.0*(1-out(t,53.9,55.3))
        else: continue
        S["man_"+s]=g0@Tr(nX[s]*d)
    if 34.4<t<41.5 or t>55.4:
        d=1.2*(1-out(t,34.4,36.1)+P(t,40.0,41.4)**2) if t<41.5 else 1.0*(1-out(t,55.4,57.7)); r=0 if t<41.5 else 1.1*(1-P(t,55.4,57.4)); c=W([0,0,Zc]); S["alto"]=g0@y(-d)@Tr(c)@Matrix.Rotation(r,4,Vector(AX))@Tr(-c)
        u=0
        if 36.2<t<39.9: u=1.6*math.sin((t-36.2)*2*math.pi*1.6)*P(t,36.2,36.8)*(1-P(t,39.3,39.9))
        if t>64.6: u=(5 if t<70.4 else 2.2)*math.sin((t-64.6)*2*math.pi*1.25)*P(t,64.6,65.6)*(1-P(t,75.5,77))
        for q in MOB.values(): 
            if hasattr(q,"value"): q.value=u
    # completamento
    for i in range(1,5):
        a=50.9+.1*i
        if t>a: k=out(t,a,a+1.1); v=(-.5 if i in(1,3) else .5); S[f"piede{i}"]=g0@Tr((v*(1-k),0,-.075*(1-P(t,a+.7,a+1.3))))
    if t>52.0: S["conn"]=g0@y(.8*(1-out(t,52.,53.3)))
    if t>52.7: S["pv"]=g0@y(.5*(1-out(t,52.7,53.9)))
    def vite(n,cx,cz,a,d0):
        if t>a: k=out(t,a,a+.85); c=W([cx,0,cz]); S[n]=g0@y(-d0*(1-k))@Tr(c)@Matrix.Rotation(-9*(1-k),4,Vector(AX))@Tr(-c)
    for j,i in enumerate(ORD): th=math.radians(22.5+45*i); vite(f"v{i}",.1875*math.cos(th),Zc+.1875*math.sin(th),57.5+.17*j,.5)
    if t>59.5: S["dist"]=g0@y(-.7*(1-out(t,59.5,60.5)))
    if t>60.2: S["griglia"]=g0@y(-1.1*(1-out(t,60.2,61.9)))
    for j,(x,z) in enumerate(((20.4,-20.),(-20.4,-20.),(17.2,19.4),(-17.2,19.4),(0,22.6),(0,-20.6))): vite(f"gv{j}",x*.01,Zc+z*.01,61.7+.14*[0,3,4,1,2,5][j],.5)
    if _x.get("on"):
        for q in _x["t"]: q.default_value=.27-.2695*(P(t,63.5,66.)-P(t,69.0,70.4))
    INTL.data.energy=16*(P(t,18,20)-P(t,31.5,33))
    for g,L in G.items():
        m=S.get(g)
        if m is not None:
            k=1.
            for a in NASCE.get(g,()):
                if a<=t<a+.45: k=max(1e-3,out(t,a,a+.45))
            for a in MUORE.get(g,()):
                if a-.3<t<=a: k=max(1e-3,1-P(t,a-.3,a))
            if k<1: c=CEN[g]; m=m@Tr(c)@Matrix.Scale(k,4)@Tr(-c)
        for o in L:
            vis(o,m is not None)
            if m is not None: o.matrix_world=m
# ---------- camera: (t, occhio, bersaglio, focale)
K=[(0,(-1.9,-2.0,1.05),(-.05,.2,0),34),(3.2,(-1.2,-2.2,1.65),(0,.22,0),32),(6.8,(-.2,-2.1,2.15),(0,.24,0),33),(10.6,(.7,-2.15,1.75),(0,.32,.02),34),(12.9,(1.2,-1.75,1.05),(.02,.3,.03),34),(18.0,(1.05,-2.25,1.0),(-.17,.25,.24),38),(20.4,(.75,-2.2,.95),(-.06,.22,.28),42),(23.2,(-1.45,-1.9,1.05),(0,.26,.29),42),(25.4,(-.35,-1.75,.72),(0,.22,.29),42),(29.6,(.30,-1.70,.68),(0,.2,.29),42),(33.3,(1.05,-1.95,.80),(0,.15,.29),41),(36.2,(1.35,-1.95,.70),(.27,.16,.29),40),(39.9,(1.2,-2.05,.72),(.27,.16,.29),40),(41.6,(1.5,-1.75,.95),(0,.24,.29),42),(44.7,(1.75,-1.45,.95),(0,.26,.29),43),(50.4,(2.0,1.2,.95),(0,.26,.30),43),(53.0,(.9,2.25,.75),(0,.28,.29),43),(55.3,(2.05,.2,.62),(0,.22,.3),42),(57.7,(1.15,-1.95,.62),(0,.1,.31),42),(59.6,(.45,-1.75,.50),(0,.1,.32),48),(62.8,(-1.1,-1.95,.62),(0,.15,.30),43),(63.6,(-.6,-2.15,.65),(0,.18,.30),42),(66.2,(1.75,-1.35,.72),(0,.25,.295),42),(69.2,(2.15,-.75,.68),(0,.26,.295),43),(72.0,(1.75,-1.75,.55),(0,.22,.29),43),(78.0,(.62,-2.5,.42),(-.30,.2,.30),42)]
K=[(k[0],k[1],k[2],k[3]*(1.0 if k[0]==12.9 else 1.12 if k[0]<14 else 1.22 if k[0]<17.9 else 1.14 if 50<k[0]<54 else 1.08 if k[0]==59.6 else 1.18 if k[0]==57.7 else 1.24 if k[0] in(25.4,29.6,55.3) else 1.32)) for k in K]
KT=np.array([k[0] for k in K]); KV=np.array([[*k[1],*k[2],k[3]] for k in K],float)
# l'occhio si interpola in coordinate cilindriche attorno alla cassa
A_=np.unwrap(np.arctan2(KV[:,0],-(KV[:,1]-.25))); R_=np.hypot(KV[:,0],KV[:,1]-.25); KC=np.c_[A_,R_,KV[:,2:]]
SL=np.zeros_like(KC)
for i in range(1,len(KT)-1):
    d0=(KC[i]-KC[i-1])/(KT[i]-KT[i-1]); d1=(KC[i+1]-KC[i])/(KT[i+1]-KT[i]); h0,h1=KT[i]-KT[i-1],KT[i+1]-KT[i]; ok=d0*d1>0; w1,w2=2*h1+h0,h1+2*h0
    with np.errstate(all="ignore"): SL[i]=np.where(ok,(w1+w2)/(w1/np.where(ok,d0,1)+w2/np.where(ok,d1,1)),0)
def camera(t):
    i=min(len(KT)-2,max(0,int(np.searchsorted(KT,t,"right"))-1)); h=KT[i+1]-KT[i]; u=min(1,(t-KT[i])/h); v=(2*u**3-3*u*u+1)*KC[i]+(u**3-2*u*u+u)*h*SL[i]+(-2*u**3+3*u*u)*KC[i+1]+(u**3-u*u)*h*SL[i+1]
    e=Vector((v[1]*math.sin(v[0]),.25-v[1]*math.cos(v[0]),v[2])); tg=Vector(v[3:6]); CO.location=e; CO.rotation_euler=(tg-e).to_track_quat("-Z","Y").to_euler(); cam.lens=v[6]
def motore(rx,ry,spp):
    sc.render.engine="BLENDER_EEVEE"; e=sc.eevee; e.taa_render_samples=spp; e.use_raytracing=True; e.use_shadows=True
    try: e.ray_tracing_options.resolution_scale="2"; e.fast_gi_method="GLOBAL_ILLUMINATION"
    except Exception as x: print(x)
    sc.render.resolution_x=rx; sc.render.resolution_y=ry; sc.render.resolution_percentage=100; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=.30
    sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=95; sc.render.fps=FPS
def scatta(t,f): stato(t); camera(t); sc.render.filepath=f; bpy.ops.render.render(write_still=True)
if __name__=="__main__":
    a=sys.argv
    if a[1]=="prova":
        motore(640,360,12)
        for t in [float(q) for q in a[2].split(",")]: t0=time.time(); scatta(t,f"{SC}film/p/{t:05.1f}.jpg"); print("T",t,round(time.time()-t0,2),flush=True)
    elif a[1]=="mossa":
        motore(480,270,4); sc.eevee.use_raytracing=False
        import os; os.makedirs(SC+"film/m",exist_ok=True)
        for i in range(int(a[2]),int(a[3]),3): scatta(i/FPS,f"{SC}film/m/{i:05d}.jpg")
        print("FATTO")
    else: # intervallo di fotogrammi
        i0,i1=int(a[1]),int(a[2]); motore(1920,1080,int(a[3]) if len(a)>3 else 24)
        import os; os.makedirs(SC+"film/f",exist_ok=True)
        for i in range(i0,i1):
            f=f"{SC}film/f/{i:05d}.jpg"
            if os.path.exists(f): continue
            scatta(i/FPS,SC+f"film/tmp{i0}.jpg"); os.rename(SC+f"film/tmp{i0}.jpg",f)
            if i%30==0: print("F",i,time.strftime("%H:%M:%S"),flush=True)
