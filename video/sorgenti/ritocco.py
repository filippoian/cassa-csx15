# ricalcola la scena del taglio con i pezzi dell'altoparlante appena staccati, per eliminare le facce coincidenti
import sys,os,time
sys.argv=["film.py","niente","0","0"] if 0 else sys.argv
src=open("LAVORO/film/film.py").read().split('if __name__=="__main__":')[0]
exec(compile(src,"film.py","exec"))
import bpy
n=0
for o in G["alto"]+G["conn"]:
    if o.type!="MESH" or o.name.split(".")[0] not in("Ferrite","Colla","Piastra_anteriore","Piastra_posteriore","Calotta_acuti"): continue
    if o.data.users>1: pass
    w=o.modifiers.new("salda","WELD"); w.merge_threshold=2e-5
    d=o.modifiers.new("stacco","DISPLACE"); d.direction="NORMAL"; d.mid_level=0; d.strength=-.00018; n+=1
print("pezzi",n,[o.name for o in G["alto"]][:40],flush=True)
motore(1920,1080,20); A=sys.argv
if A[1]=="prova":
    sc.render.use_border=True; sc.render.use_crop_to_border=True; b=sc.render; b.border_min_x,b.border_max_x=.36,.56; b.border_min_y,b.border_max_y=.25,.75
    for i in map(int,A[2].split(",")): t0_=time.time(); scatta(i/FPS,f"{SC}film/r/p{i}.jpg"); print("T",i,round(time.time()-t0_,1),flush=True)
else:
    for i in range(int(A[1]),int(A[2])):
        f=f"{SC}film/r/{i:05d}.jpg"
        if os.path.exists(f): continue
        scatta(i/FPS,SC+"film/tmpr.jpg"); os.rename(SC+"film/tmpr.jpg",f)
        if i%30==0: print("R",i,time.strftime("%H:%M:%S"),flush=True)
