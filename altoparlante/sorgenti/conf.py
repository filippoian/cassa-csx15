import sys; sys.path.insert(0,"."); import bpy,numpy as np,math
bpy.ops.wm.read_factory_settings(use_empty=True); from rmat import *; from mathutils import Matrix,Vector
ph=int(sys.argv[1]); p=np.load("cam.npy")[:8].reshape(2,4)
sc=bpy.context.scene
# foto1: alto=-z ; foto2: alto=+z ; foto3: frontale. y verso chi guarda
if ph==1: T=lambda X:np.c_[X[:,0],-X[:,1],-X[:,2]]
elif ph==2: T=lambda X:np.c_[-X[:,0],-X[:,1],X[:,2]]
else: # frontale: guardo verso +z, morsettiera ruotata come nella foto
    a=math.radians(16.2); T=lambda X:np.c_[-X[:,0]*math.cos(a)+X[:,1]*math.sin(a),X[:,2],X[:,0]*math.sin(a)+X[:,1]*math.cos(a)]
carica(T); cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); sc.camera=co; cam.sensor_width=36; cam.clip_end=50
if ph<3:
    D,e,f,cy=p[ph-1]; co.location=(0,-D*math.cos(e)/1000,D*math.sin(e)/1000); co.rotation_euler=(math.pi/2-e,0,0); cam.lens=f/1500*36; cam.shift_y=(cy-750)/1500
else: co.location=(0,-3,0); co.rotation_euler=(math.pi/2,0,0); cam.lens=36*3000*3.51/1500
def ar(l,s,pw,t=(0,0,0)): L=bpy.data.lights.new("a","AREA"); L.size=s; L.energy=pw; o=bpy.data.objects.new("a",L); sc.collection.objects.link(o); o.location=l; o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat("-Z","Y").to_euler()
ar((-1.6,-1.0,1.0),1.2,32); ar((1.6,-1.2,.7),1.2,24); ar((0,.2,1.9),1.6,34); ar((0,-2.2,.3),1.2,14)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes["Background"].inputs[1].default_value=.22
sc.render.engine="CYCLES"; pf=bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type="METAL"; pf.get_devices(); [setattr(d,"use",d.type=="METAL") for d in pf.devices]; sc.cycles.device="GPU"; sc.cycles.samples=40; sc.cycles.use_denoising=True; sc.render.film_transparent=True
sc.view_settings.view_transform="Standard"; sc.view_settings.exposure=0; R=900; sc.render.resolution_x=sc.render.resolution_y=R; sc.render.filepath=f"LAVORO/alt/c{ph}.png"; bpy.ops.render.render(write_still=True)
