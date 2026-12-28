import sys,math; sys.path.insert(0,"LAVORO/alt"); import bpy,numpy as np,json; bpy.ops.wm.read_factory_settings(use_empty=True); import rmat
zc=json.load(open("../v3/parts4.json"))["zc"]*1000; b=math.radians(22.5); solo=len(sys.argv)>1
def T(X):
    x,z=-X[:,0],X[:,1]
    if solo: return np.c_[x,X[:,2],z]
    return np.c_[x*math.cos(b)+z*math.sin(b),8.8+X[:,2],-x*math.sin(b)+z*math.cos(b)+zc]
O=rmat.carica(T,pk="mesh2.pkl",smooth=40)
for n,o in O.items():
    o.modifiers.clear(); m=o.data.materials[0]; I=m.node_tree.nodes["Principled BSDF"].inputs
    for l in list(I["Normal"].links): m.node_tree.links.remove(l)
    c=I["Base Color"].default_value; I["Base Color"].default_value=(*[min(1,v*1.5+.012) for v in c[:3]],1); I["Sheen Weight"].default_value=0; I["Coat Weight"].default_value=0; I["Specular IOR Level"].default_value=.5
    o.name="A_"+n; o.data.name=o.name
bpy.ops.export_scene.gltf(filepath="CSX15.glb" if solo else "../gem2/altop.glb",export_format="GLB",export_yup=True,export_animations=False,export_texcoords=False)
