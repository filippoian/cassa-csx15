import json,numpy as np,ezdxf,os,shutil
from ezdxf.enums import TextEntityAlignment as TA
from shapely.geometry import Polygon,MultiPoint,box
P=json.load(open("pezzi.json")); old=json.load(open("../v3/poly4.json"))
OUT=os.path.expanduser("~/Documents/Cassa-CSX15/pacchetto-falegname"); os.makedirs(OUT+"/dxf",exist_ok=True)
NM={"A":"Fondo","B":"Cielo","C-dx":"Spigolo basso destro","C-sx":"Spigolo basso sinistro","D-dx":"Fianco destro","D-sx":"Fianco sinistro","E-dx":"Spigolo alto destro","E-sx":"Spigolo alto sinistro","F":"Frontale","G":"Schienale","H":"Mensola","H-lunga":"Mensola lunga"}
Q={d["id"]:d for d in P.values()}
r=np.array(old["Mensola_reflex"]["fuori"]); s=np.array(old["Mensola_reflex"]["dentro"]); d9=float(np.degrees(np.arctan2(s[0,1]-r[0,1],12)))
def H(L):
    # faccia di sopra (verso l'interno cassa) = riferimento
    k=25.8/232.9; X=lambda y0:np.array([[0,y0],[444.8,y0],[444.8-k*L,y0+L],[k*L,y0+L]]); return dict(spess=12.,rif=X(1.9).tolist(),opp=X(0).tolist(),ang=[9.,0.,-9.,0.],fori=[],tasche=[])
Q["H"]={"id":"H",**H(232.9)}; Q["H-lunga"]={"id":"H-lunga",**H(270)}
for k,d in Q.items():
    d["hull"]=np.array(MultiPoint(d["rif"]+d["opp"]).convex_hull.simplify(.02).exterior.coords)[:-1]; d["dim"]=np.ptp(d["hull"],0)
c=lambda v,n=1:f"{v:.{n}f}".replace(".",",")
FRONTE={**{k:"L" for k in("A","B","C-dx","D-dx","E-dx")},**{k:"R" for k in("C-sx","D-sx","E-sx")},"H":"B","H-lunga":"B"}
def doc():
    D=ezdxf.new("R2010",setup=True); D.units=4; D.header["$MEASUREMENT"]=1
    for n,col,lt in(("INGOMBRO_GREZZO",1,"CONTINUOUS"),("FACCIA_RIFERIMENTO",7,"CONTINUOUS"),("FACCIA_OPPOSTA",5,"DASHED"),("FORI_DA_CONFERMARE",3,"CONTINUOUS"),("RIFERIMENTI",8,"DASHED"),("TESTI",2,"CONTINUOUS")): D.layers.add(n,color=col,linetype=lt)
    return D
def put(m,k,x=0,y=0,full=True):
    d=Q[k]; T=lambda X:[(a+x,b+y) for a,b in X]; pl=lambda X,l:m.add_lwpolyline(T(X),close=True,dxfattribs={"layer":l})
    pl(d["hull"],"INGOMBRO_GREZZO"); pl(d["rif"],"FACCIA_RIFERIMENTO"); pl(d["opp"],"FACCIA_OPPOSTA")
    for a,b,D_ in d["fori"]: m.add_circle((a+x,b+y),D_/2,dxfattribs={"layer":"FORI_DA_CONFERMARE"})
    for a,b in d.get("dist",[]): m.add_circle((a+x,b+y),2.5,dxfattribs={"layer":"FORI_DA_CONFERMARE"})
    for t in d["tasche"]:
        pl(t,"FORI_DA_CONFERMARE"); u=np.array(t).mean(0); pl([(u[0]+i*110,u[1]+j*81) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],"RIFERIMENTI")
    if k=="G": a,b,_=d["fori"][0]; pl([(a+i*50,b+j*50) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],"RIFERIMENTI")
    w,h=d["dim"]; t=[f"{k} {NM[k]}"]+([f"sp. {d['spess']:.0f} mm, 1 pezzo"] if full else [])
    py=h*.5 if k[0] in"ABCEH" else h*.72 if k=="G" else h*.17 if k[0]=="D" else h*.62
    for i,z in enumerate(t): m.add_text(z,height=12 if full else 14,dxfattribs={"layer":"TESTI"}).set_placement((x+w/2,y+py-18*i),align=TA.MIDDLE_CENTER)
for k in Q:
    D=doc(); put(D.modelspace(),k); assert not D.audit().errors; D.saveas(f"{OUT}/dxf/{k}_{NM[k].replace(' ','-')}.dxf")
# piano di taglio: ingombri, 12 mm tra i pezzi e 10 dal bordo
N=doc(); m=N.modelspace(); m.add_lwpolyline([(0,0),(2500,0),(2500,1250),(0,1250)],close=True,dxfattribs={"layer":"RIFERIMENTI"}); PL=[]
rot=lambda X:np.array([(-b,a) for a,b in X])
def place(k,x,y,r):
    d=Q[k]; keys=("rif","opp","hull"); R=rot if r else np.array; mn=R(d["hull"]).min(0); g={a:R(d[a])-mn+[x,y] for a in keys}; g["fori"]=[(*(R([q[:2]])[0]-mn+[x,y]),q[2]) for q in d["fori"]]+[(*(R([q])[0]-mn+[x,y]),5) for q in d.get("dist",[])]; g["tasche"]=[R(t)-mn+[x,y] for t in d["tasche"]]; PL.append((k,g)); return x+np.ptp(g["hull"],0)[0]+12
x=12
for k,r in(("D-dx",1),("D-sx",1),("F",0),("G",0),("A",1),("B",1)): x=place(k,x,12,r)
fila=x; x=12
for k in("C-dx","C-sx","E-dx","E-sx"): x=place(k,x,530,1)
G=[Polygon(g["hull"]) for _,g in PL]; md=min(a.distance(b) for i,a in enumerate(G) for b in G[:i]); assert md>=11.99 and all(box(9.9,9.9,2490.1,1240.1).contains(a) for a in G); print("piano ok, distanza minima",round(md,2),"fila 1",round(fila),"altezza usata",round(max(a.bounds[3] for a in G)))
for k,g in PL:
    for a,l in(("hull","INGOMBRO_GREZZO"),("rif","FACCIA_RIFERIMENTO"),("opp","FACCIA_OPPOSTA")): m.add_lwpolyline(g[a].tolist(),close=True,dxfattribs={"layer":l})
    for a,b,D_ in g["fori"]: m.add_circle((a,b),D_/2,dxfattribs={"layer":"FORI_DA_CONFERMARE"})
    for t in g["tasche"]: m.add_lwpolyline(t.tolist(),close=True,dxfattribs={"layer":"FORI_DA_CONFERMARE"})
    u=g["hull"].mean(0) if k[0] not in"DF" else g["hull"].min(0)+[90,60]; m.add_text(k,height=22,dxfattribs={"layer":"TESTI"}).set_placement(tuple(u),align=TA.MIDDLE_CENTER)
N.saveas(OUT+"/dxf/00_piano-di-taglio_2500x1250x18.dxf")
json.dump({"Q":{k:{a:(b.tolist() if hasattr(b,"tolist") else b) for a,b in d.items()} for k,d in Q.items()},"PL":[(k,{a:[list(map(float,q)) for q in b] if a!="tasche" else [t.tolist() for t in b] for a,b in g.items()}) for k,g in PL]},open("q.json","w"))
# sagome 1:1 su A1
from reportlab.pdfgen import canvas; from reportlab.lib.units import mm
C=canvas.Canvas(OUT+"/Sagome-scala-1-1-A1.pdf",pagesize=(594*mm,841*mm)); C.setTitle("Cassa CSX15: sagome in scala 1:1")
SH=[["D-dx"],["D-sx"],["F"],["G"],["H-lunga"],["A","B"],["C-dx","C-sx","E-dx","E-sx"]]
for i,sh in enumerate(SH):
    C.saveState(); C.scale(mm,mm); C.setFont("Helvetica-Bold",9); C.drawString(20,818,f"Cassa CSX15, versione 4.2: sagome 1:1, foglio {i+1} di {len(SH)}")
    C.setFont("Helvetica",5.5); C.drawString(20,808,"Rosso: contorno da tagliare a squadra. Nero: faccia di riferimento. Blu tratteggiato: faccia opposta. Verde: fori da confermare sui componenti reali.")
    C.setLineWidth(.3); C.rect(20,782,100,20-0); C.setFont("Helvetica",5); C.drawString(24,790,"CONTROLLO: 100 x 20 mm"); C.drawString(126,790,"Stampa al 100%, senza adattare alla pagina. Se il rettangolo non misura 100 x 20 mm, non usare il foglio.")
    y=770
    for k in sh:
        d=Q[k]; w,h=d["dim"]; x=(594-w)/2; y-=h+(18 if len(sh)>1 else 60)
        def pl(X,col,lw,dash=None):
            C.setStrokeColorRGB(*col); C.setLineWidth(lw); C.setDash(*(dash or ([],0))); p=C.beginPath(); p.moveTo(x+X[0][0],y+X[0][1]); [p.lineTo(x+a,y+b) for a,b in X[1:]]; p.close(); C.drawPath(p); C.setDash([],0)
        pl(d["rif"],(0,0,0),.25); pl(d["opp"],(.1,.2,.8),.2,([4,2],0)); pl(d["hull"],(.85,.1,.1),.3)
        gr=(0,.5,.15)
        for t in d["tasche"]: pl(t,gr,.3)
        C.setStrokeColorRGB(*gr); C.setLineWidth(.3)
        for a,b,D_ in d["fori"]+[[*q,5] for q in d.get("dist",[])]: C.circle(x+a,y+b,D_/2); C.line(x+a-4,y+b,x+a+4,y+b); C.line(x+a,y+b-4,x+a,y+b+4)
        C.setFillColorRGB(0,0,0); C.setFont("Helvetica-Bold",10); ty=y+h*(.5 if k[0] in"ABCEGH" else .15 if k[0]=="D" else .62); C.drawCentredString(x+w/2,ty,f"{k}  {NM[k]}"); C.setFont("Helvetica",6); C.drawCentredString(x+w/2,ty-9,f"spessore {d['spess']:.0f} mm; "+("vista da fuori" if k[0] in"ABCDE" else "vista dal davanti" if k in"FG" else "vista da sopra"))
        f=FRONTE.get(k); C.setFont("Helvetica",6)
        if f in("L","R"): C.saveState(); C.translate(x+(12 if f=="L" else w-8),y+h*.3); C.rotate(90); C.drawString(0,0,"FRONTE"); C.restoreState()
        elif f=="B": C.drawCentredString(x+w/2,y+6,"FRONTE: lato contro il frontale")
        if k=="H-lunga": C.setLineWidth(.2); C.setStrokeColorRGB(.4,.4,.4); C.line(x+24,y+234.8,x+421,y+234.8); C.drawString(x+60,y+236.5,"misura di progetto della mensola H: 233 (ingombro 235)")
        if k=="G": C.drawCentredString(x+w/2,ty-18,"ALTO: lato con l'angolo di 1,4 gradi")
    assert y>10,(sh,y); C.restoreState(); C.showPage()
C.save()
shutil.copy(os.path.expanduser("~/Documents/Cassa-CSX15/Cassa-CSX15-v4.2-pannelli-da-tagliare.step"),OUT+"/Cassa-CSX15-v4.2-pannelli.step")
for k,d in Q.items(): print(k,d["dim"].round(1),np.round(d["ang"],1))
