import sys,math; sys.path.insert(0,"LAVORO/alt"); import bpy,numpy as np
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); import rmat; sc=bpy.context.scene; v=sys.argv[1]
# davanti: in piedi, inclinato; dietro: appoggiato sulla faccia
if v=="davanti": 
    t=math.radians(20); T0=lambda X:np.c_[-X[:,0],X[:,2],X[:,1]]; R=np.array([[1,0,0],[0,math.cos(t),math.sin(t)],[0,-math.sin(t),math.cos(t)]]); T=lambda X:T0(X)@R.T
    eye,tg,ln=(-.62,-1.45,.42),(0,.03,-.012),95
else: T=lambda X:np.c_[-X[:,0],-X[:,1],X[:,2]]; eye,tg,ln=(.50,-1.25,.66),(0,0,.085),92
O=rmat.carica(T); mz=min(v_.co.z for o in O.values() for v_ in o.data.vertices)
c=bpy.data.cameras.new("c"); c.lens=ln; co=bpy.data.objects.new("c",c); sc.collection.objects.link(co); co.location=eye; co.rotation_euler=(Vector(tg)-Vector(eye)).to_track_quat("-Z","Y").to_euler(); sc.camera=co
bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,mz-.0003)); p=bpy.context.object; p.data.materials.append(rmat.M_("piano",(.50,.50,.51),.5))
def ar(l,sx,sy,pw,t=(0,0,.05)): L=bpy.data.lights.new("a","AREA"); L.shape="RECTANGLE"; L.size=sx; L.size_y=sy; L.energy=pw; o=bpy.data.objects.new("a",L); sc.collection.objects.link(o); o.location=l; o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat("-Z","Y").to_euler()
ar((-1.4,-.7,1.1),.5,1.5,42); ar((1.5,-.3,.9),.35,1.4,40); ar((0,1.0,1.6),1.6,.6,40); ar((.3,-1.9,.9),1.2,.4,14)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.8,.85,.9,1); w.node_tree.nodes["Background"].inputs[1].default_value=.22
sc.render.engine="CYCLES"; pf=bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type="METAL"; pf.get_devices(); [setattr(d,"use",d.type=="METAL") for d in pf.devices]; sc.cycles.device="GPU"; sc.cycles.samples=90; sc.cycles.use_denoising=True
sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=-.15
sc.render.resolution_x=1600; sc.render.resolution_y=1200; sc.render.filepath=f"LAVORO/img/alt_{v}.png"; bpy.ops.render.render(write_still=True); print("fatto",v)
