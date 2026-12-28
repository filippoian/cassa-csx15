# materiali e mesh dell'altoparlante, condivisi tra confronto, render e gemello
import bpy,pickle,numpy as np,math
def M_(n,col,r=.5,me=0,bump=(),sheen=0,coat=0,spec=.5,var=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N["Principled BSDF"]; I=b.inputs
    I["Base Color"].default_value=(*col,1); I["Roughness"].default_value=r; I["Metallic"].default_value=me; I["Specular IOR Level"].default_value=spec; I["Sheen Weight"].default_value=sheen; I["Coat Weight"].default_value=coat; I["Coat Roughness"].default_value=.2
    tc=N.new("ShaderNodeTexCoord"); pv=None
    for kind,sc,st,ds in bump:
        if kind=="tela": # trama: due onde incrociate
            t=N.new("ShaderNodeMath"); t.operation="ADD"
            for i,ax in enumerate("XY"): w=N.new("ShaderNodeTexWave"); w.bands_direction=ax; w.inputs["Scale"].default_value=sc; w.inputs["Distortion"].default_value=.6; w.inputs["Detail Scale"].default_value=3; L.new(tc.outputs["Object"],w.inputs["Vector"]); L.new(w.outputs["Fac"],t.inputs[i])
            o=t.outputs[0]
        else:
            t=N.new("ShaderNodeTexNoise" if kind=="noise" else "ShaderNodeTexVoronoi"); t.inputs["Scale"].default_value=sc; L.new(tc.outputs["Object"],t.inputs["Vector"]); o=t.outputs["Fac" if kind=="noise" else "Distance"]
            if kind=="noise": t.inputs["Detail"].default_value=5
        q=N.new("ShaderNodeBump"); q.inputs["Strength"].default_value=st; q.inputs["Distance"].default_value=ds; L.new(o,q.inputs["Height"])
        if pv: L.new(pv.outputs[0],q.inputs["Normal"])
        pv=q
    if pv: L.new(pv.outputs[0],I["Normal"])
    return m
def materiali():
    ner=M_("AluNero",(.012,.012,.013),.30,0,[("noise",900,.06,.0002)],coat=.35)
    tela=M_("TelaOnde",(.020,.021,.024),.92,0,[("tela",380,.5,.0003),("noise",700,.6,.0005)],sheen=.1,spec=.3)
    return {"Cestello":ner,"Guarnizione":M_("Schiuma",(.022,.022,.023),.9,0,[("vor",260,.8,.0008),("noise",500,.4,.0004)],spec=.35),"Sospensione":tela,
     "Cono":M_("ConoTela",(.021,.022,.0245),.78,0,[("tela",300,.35,.00025),("noise",60,.25,.0006)],sheen=.03,spec=.3),"Centratore":M_("Nomex",(.42,.27,.085),.8,0,[("tela",420,.6,.0003)]),
     "Supporto_bobina":M_("Former",(.05,.04,.03),.6),"Bobina":M_("Rame",(.7,.3,.12),.3,1),"Tromba":M_("TrombaNera",(.011,.011,.012),.36,0,[("noise",1400,.05,.0001)],spec=.5),
     "Retina_gola":M_("Retina",(.02,.02,.02),.7,0,[("tela",900,.9,.0004)]),"Fondo_gola":M_("FondoGola",(.004,.004,.004),.7,spec=.2),"Viti_gola":M_("ViteNera",(.03,.03,.03),.35,.7),"Piastra_anteriore":ner,"Ferrite":M_("Ferrite",(.050,.054,.060),.55,0,[("noise",120,.12,.0004)]),
     "Colla":M_("Colla",(.45,.38,.40),.5),"Piastra_posteriore":M_("AcciaioNero",(.018,.018,.019),.42,.1,[("noise",300,.05,.0002)]),"Calotta_acuti":M_("PlasticaBlu",(.026,.046,.115),.55,0,[("noise",1300,.12,.0002)]),
     "Scritta":M_("Scritta",(.7,.7,.72),.5),"Etichetta":M_("Etichetta",(.05,.07,.12),.4),"Morsetti_acuti":M_("Oro",(.83,.55,.16),.22,1),"Tappi_morsetti":M_("Rosso",(.55,.03,.02),.45),"Tappo_nero":M_("Nero",(.01,.01,.01),.45),"Morsettiera":M_("PlasticaNera",(.012,.012,.013),.5),
     "Linguette":M_("Stagnato",(.75,.75,.74),.28,1),"Vite_morsettiera":M_("Zinco",(.6,.6,.62),.25,1),"Trecce":M_("Treccia",(.55,.53,.48),.45,.8,[("vor",900,1.,.0006)]),"Colla_trecce":M_("CollaNera",(.012,.012,.012),.6,0,[("noise",300,.8,.002)])}
def carica(T=lambda X:X,smooth=35,nomi=None,pk="LAVORO/alt/mesh.pkl"):
    D=pickle.load(open(pk,"rb")); mt=materiali(); O={}
    for n,(v,t) in D.items():
        if nomi and n not in nomi: continue
        me=bpy.data.meshes.new(n); me.from_pydata((T(np.array(v,float))*.001).tolist(),[],t); me.materials.append(mt[n]); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); O[n]=o
        bpy.context.view_layer.objects.active=o; [q.select_set(False) for q in bpy.data.objects]; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=1e-6); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(24 if n=="Sospensione" else smooth))
        if n=="Cestello": q=o.modifiers.new("b","BEVEL"); q.width=.0009; q.segments=3; q.limit_method="ANGLE"; q.angle_limit=math.radians(40); q.harden_normals=True
    return O
