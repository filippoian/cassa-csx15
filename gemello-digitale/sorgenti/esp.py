s=open("../ar/ar.py").read()
# coordinate della cassa non inclinate: l'inclinazione la mette il visore
s=s.replace("obj(k,X,T,[PNT,CAR,BET],n,mi)","obj(k,U,T,[PNT,CAR,BET],n@Rm,mi)").replace("def rot(X): return np.asarray(X)@Rm.T","def rot(X): return np.asarray(X)")
s=s.replace("    obj(k,X,T,m,n)\n# griglia forata","    obj(k,U,T,m,n@Rm)\n# griglia forata").replace('q=abs(nU[:,1])<.98; obj(k,X,T[q],MET,n); continue','q=abs(nU[:,1])<.98; obj(k,U,T[q],MET,n@Rm); continue')
s=s.replace("if k[:3]==\"Ass\" and not intr: continue","")
i=s.index("    X=(one[None]"); j=s.index('for x,z in((20.4',i); s=s[:i]+'    json.dump(dict(H=H.tolist(),n=len(ce),c=ce[:2].tolist()),open("griglia.json","w"))\n    '+s[j:]
s=s.replace("LIM={","LIM={\"Assorbente_schienale\":400,"); i=s.index("# un oggetto per materiale"); s=s[:i]+'''
FEL2=simple(FEL,(.62,.61,.58),.95)
G={}
for o in list(D.objects):
    n=o.name.split(".")[0]; g={"cest":"Cestello","gua":"Cestello","v":"Cestello","r":"Cestello","sosp":"Sospensione","cono":"Cono","tromba":"Tromba","cupola":"Tromba","Bordo":"Griglia","vite":"Griglia","rond":"Griglia","Griglia_lamiera_forata":"Griglia","sp1":"Presa","sp2":"Presa","pv":"Presa","Piastra_connettori":"Presa"}.get(n)
    if not g: g="Griglia" if n[:4]=="Dist" else "Piedini" if n[:4]=="Pied" else "Maniglia_"+n[-2:] if n[:4] in("Mani","Barr","Impu") else n
    G.setdefault(g,[]).append(o)
for g,L in G.items():
    if g in("Mensola_reflex","Cestello","Cono","Tromba","Sospensione"): [D.objects.remove(o) for o in L]; continue
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]
    if len(L)>1: bpy.ops.object.join()
    o=bpy.context.object; o.name=g; o.data.name=g; print(g,sum(len(p.vertices)-2 for p in o.data.polygons),[round(v,3) for v in o.bound_box[0]],[round(v,3) for v in o.bound_box[6]])
bpy.ops.export_scene.gltf(filepath="gemello.glb",export_format="GLB",export_yup=True,export_image_format="AUTO",export_animations=False)
'''
open("esp_run.py","w").write(s)
