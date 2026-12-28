import json,math,base64,subprocess,sys,numpy as np
from shapely.geometry import Polygon,LineString,MultiLineString
from shapely.ops import unary_union
S="LAVORO/"; B=S+"blu/"; L=lambda n:json.load(open(B+n+".json"))
W,H=2400,1350; MM=W/841. # tavola stampata larga 841 mm
CSS=dict(contorno=("#ffffff",3.4),viva=("#ffffff",1.7),fine=("#a9cdf4",1.1),velo=("#6f9fd4",.85),nasc=("#4c80bd",1.15),quota=("#a9cbf0",1.15),taglio=("#ffffff",2.6),campo=("#7fb0e6",.75),asse=("#86b4e8",1.))
DOC=json.load(open(S+"v3/parts4.json")); a9=math.radians(-9)
class T:
    def __init__(s,nome,titolo): s.n,s.t,s.o,s.box=nome,titolo,[],[]
    def path(s,P,st,fill="none",dash="",op=1,chiuso=False,w=None):
        c,sw=CSS[st]; d="".join("M"+"L".join(f"{x:.2f} {y:.2f}" for x,y in q)+("Z" if chiuso else "") for q in P if len(q)>1)
        if d: s.o.append(f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{w or sw}"'+(f' stroke-dasharray="{dash}"' if dash else "")+(f' opacity="{op}"' if op<1 else "")+' stroke-linecap="round" stroke-linejoin="round"/>')
    def vista(s,D,ox,oy,k,stili={},base=("viva","nasc"),solo=None,nasc=True,fuori=()):
        f=lambda P:[(ox+x*k,oy-y*k) for x,y in P]
        if nasc:
            for n,g in D.items():
                if n in fuori or (solo and n not in solo): continue
                h=stili.get(n,base)[1]
                if h: s.path([f(p) for p in g["h"]],h,dash="6 4.5")
        for n,g in D.items():
            if n in fuori or (solo and n not in solo): continue
            v=stili.get(n,base)[0]
            if v: s.path([f(p) for p in g["v"]],v)
    def testo(s,x,y,t,sz=15,anc="start",col="#a9cbf0",w=400,rot=0,ls=.6): s.o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{sz}" font-weight="{w}" text-anchor="{anc}" fill="{col}" letter-spacing="{ls}"'+(f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else "")+f'>{t}</text>')
    def frecce(s,a,b):
        u=np.subtract(b,a)/math.dist(a,b); n=np.array([-u[1],u[0]])
        for p,q in((np.array(a),u),(np.array(b),-u)): s.o.append('<path d="M%.1f %.1fL%.1f %.1fL%.1f %.1fZ" fill="#a9cbf0"/>'%(*p,*(p+q*10+n*3.4),*(p+q*10-n*3.4)))
    def qo(s,x0,x1,y,t,ya=None,yb=None,sotto=False):
        ya=y if ya is None else ya; yb=ya if yb is None else yb; g=6 if y>ya else -6
        for x,q in((x0,ya),(x1,yb)): s.path([[(x,q+g),(x,y+g*1.4)]],"quota",op=.8)
        s.path([[(x0,y),(x1,y)]],"quota"); s.frecce((x0,y),(x1,y)); s.testo((x0+x1)/2,y+(21 if sotto else -9),t,16,"middle")
    def qv(s,y0,y1,x,t,xa=None,xb=None):
        xa=x if xa is None else xa; xb=xa if xb is None else xb; g=6 if x>xa else -6
        for y,q in((y0,xa),(y1,xb)): s.path([[(q+g,y),(x+g*1.4,y)]],"quota",op=.8)
        s.path([[(x,y0),(x,y1)]],"quota"); s.frecce((x,y0),(x,y1)); s.testo(x-9,(y0+y1)/2,t,16,"middle",rot=-90)
    def nota(s,x,y,x1,y1,t,sub="",anc=None):
        anc=anc or ("start" if x1>=x else "end"); e=26 if anc=="start" else -26; s.path([[(x,y),(x1,y1),(x1+e,y1)]],"quota"); s.o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="#a9cbf0"/>'); s.testo(x1+e*1.35,y1+5,t,15,anc,"#e6f1ff",500)
        if sub: s.testo(x1+e*1.35,y1+24,sub,13,anc,"#86b0df")
    def croce(s,x,y,r): s.path([[(x-r,y),(x+r,y)],[(x,y-r),(x,y+r)]],"asse",dash="22 5 4 5")
    def cerchi(s,C,r,st,op=1,fill="none"): 
        c,sw=CSS[st]; d="".join(f"M{x-r:.2f} {y:.2f}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0" for x,y in C); s.o.append(f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{sw}" opacity="{op}"/>')
    def tratteggio(s,G,passo,ang,st="fine",op=.9):
        """G: poligoni shapely in coordinate tavola"""
        for g in(G if isinstance(G,list) else [G]):
            x0,y0,x1,y1=g.bounds; c=((x0+x1)/2,(y0+y1)/2); R=math.dist((x0,y0),(x1,y1))/2+passo; u=(math.cos(math.radians(ang)),math.sin(math.radians(ang))); n=(-u[1],u[0]); m=int(R/passo)+1; base=(c[0]*n[0]+c[1]*n[1])%passo
            Q=MultiLineString([[(c[0]+n[0]*(i*passo-base)-u[0]*R*1.1,c[1]+n[1]*(i*passo-base)-u[1]*R*1.1),(c[0]+n[0]*(i*passo-base)+u[0]*R*1.1,c[1]+n[1]*(i*passo-base)+u[1]*R*1.1)] for i in range(-m,m+1)]).intersection(g)
            s.path([list(q.coords) for q in getattr(Q,"geoms",[Q]) if q.geom_type=="LineString"],st,op=op)
    def legenda(s,V,riga,x=130,y=1171):
        for st,t,d in V: s.path([[(x,y),(x+50,y)]],st,dash=d); s.testo(x+63,y+5.5,t,15); x+=63+len(t)*9.7+46
        s.testo(130,y+36,riga,13.5,col="#5f92cb",ls=.9)
    def cartiglio(s,C,rev="V4.2"):
        x,y,w,h=1690,1130,580,132; s.o.append(f'<g fill="none" stroke="#e9f3ff"><rect x="{x}" y="{y}" width="{w}" height="{h}" stroke-width="1.8" fill="#123963"/><path d="M{x} {y+56}h{w}M{x} {y+94}h{w}M{x+189} {y+56}v76M{x+385} {y+56}v76" stroke-width="1.1"/></g>')
        s.testo(x+17,y+38,"CASSA&#160;&#160;"+s.t,28,col="#ffffff",w=700,ls=.2); s.testo(x+w-17,y+38,rev,28,"end","#ffffff",700,ls=.2)
        for i,(a,b) in enumerate(C): px=x+(0,189,385)[i%3]+10; py=y+(56,94)[i//3]; s.testo(px,py+13,a,8.6,col="#86b4e8",ls=.3); s.testo(px,py+30,b,14.5,col="#ffffff",ls=.1)
    def svg(s):
        g="".join(f'<path d="M{i*6.2:.2f} 0V{H}" stroke="#ffffff" stroke-width=".55" opacity=".035"/>' for i in range(1,int(W/6.2)))+"".join(f'<path d="M0 {i*6.2:.2f}H{W}" stroke="#ffffff" stroke-width=".55" opacity=".035"/>' for i in range(1,int(H/6.2)))
        g+="".join(f'<path d="M{24.5+i*62:.1f} 0V{H}" stroke="#8fc0f0" stroke-width="1" opacity=".17"/>' for i in range(39))+"".join(f'<path d="M0 {4+i*62}H{W}" stroke="#8fc0f0" stroke-width="1" opacity=".17"/>' for i in range(22))
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" font-family="JB"><rect width="{W}" height="{H}" fill="#123963"/>{g}{"".join(s.o)}</svg>'
def dirada(D,passo=3.4):
    g=D.get("Sospensione")
    if g:
        o=[];u=-99
        for r,p in sorted((min(math.hypot(*q) for q in p),p) for p in g["v"]):
            if r-u>=passo or any(abs(r-v)<.05 for v in o and [min(math.hypot(*q) for q in o[-1])]): o.append(p); u=r
        g["v"]=o
    return D
TAV=[]; NT=8
def base(C,n): return C+[("DATA","28.12.2026"),("TAVOLA",f"{n} / {NT}")]
rot=lambda x,y,z:(x,y*math.cos(a9)-z*math.sin(a9),y*math.sin(a9)+z*math.cos(a9)); ZC=DOC["zc"]*1000
gg=json.load(open(S+"gem2/griglia.json")); GH=np.array(gg["H"]); G=[]
for r_ in range(int(56/(.62*.866))):
    for x in np.arange(-24,24,.62)+(r_%2)*.31:
        q=np.array([x,5+r_*.62*.866]); e_=[(lambda u,v:u[0]*v[1]-u[1]*v[0])(GH[(i+1)%len(GH)]-GH[i],q-GH[i]) for i in range(len(GH))]
        if all(a>0 for a in e_) or all(a<0 for a in e_): G.append(q)
assert len(G)==gg["n"]==5643
# 1 ---------------------------------------------------------------- FRONTE
t=T("1-fronte","FRONTE"); k=1.427; oy=1010; X1,X2=655,1645; D1,D2=L("fronte1"),L("fronte2"); D1["griglia"]["v"]=[p for p in D1["griglia"]["v"] if not 3<max(np.ptp(np.array(p),0))<7]; cc=np.array(rot(0,8.8,ZC))[2]
D2["Sospensione"]["v"]=[[(x,y+cc) for x,y in p] for p in dirada({"Sospensione":{"v":[[(x,(y-cc)/math.cos(a9)) for x,y in p] for p in D2["Sospensione"]["v"]]}},4.2)["Sospensione"]["v"]]; st={"guscio":("contorno","nasc"),"griglia":("viva",None),"piede":("viva","nasc"),"dist":(None,None),"man_DX":(None,"nasc"),"man_SX":(None,"nasc")}
t.vista(D1,X1,oy,k,{**st,"frontale":("fine",None)},fuori=("schienale","mensola"))
t.cerchi([(X1+x*10*k,oy-rot(0,2.2,z*10)[2]*k) for x,z in G],2.72*k,"campo",.95)
al={n:("fine",None) for n in("Cestello","Guarnizione","Viti_gola","Retina_gola")}; t.vista(D2,X2,oy,k,{**st,**al,"Cono":("viva",None),"Tromba":("viva",None),"Sospensione":("fine",None),"Fondo_gola":("fine",None),**{n:(None,None) for n in("Centratore","Supporto_bobina","Bobina","Piastra_anteriore","Ferrite","Colla","Piastra_posteriore","Calotta_acuti","Etichetta","Scritta","Morsetti_acuti","Morsettiera","Linguette","Trecce")}})
yc=oy-rot(0,8.8,ZC)[2]*k; top=oy-602*k; yb=oy+10*k
for x in(X1,X2): t.path([[(x,top-34),(x,yb+22)]],"asse",dash="22 5 4 5"); t.path([[(x-245*k-34,yc),(x+245*k+34,yc)]],"asse",dash="22 5 4 5")
t.qo(X1-245*k,X1+245*k,top-46,"490",yc-200*k); t.qv(top,yb,X1-245*k-62,"613",X1-155*k,X1-155*k); t.qo(X1-219*k,X1+219*k,yb+44,"438",yb-120*k,sotto=True)
t.qo(X2-197*k,X2+197*k,top-46,"ø 394",yc); t.qv(yc,yb,X2+245*k+66,"%.0f"%((yb-yc)/k),X2+245*k,X2+130*k); t.qo(X2-155*k,X2+155*k,yb+44,"310",yb-12,sotto=True)
t.nota(X1+120*k,yc+120*k,X1+245*k+70,yc+190*k,"GRIGLIA","PASSO 6,2 mm"); t.nota(X2-60*k,oy-55*k,X2-245*k-52,oy-14*k,"BOCCA REFLEX","303 cm²"); t.nota(X2-75*k,yc-28*k,X2-245*k-52,yc-250*k,"TROMBA","COASSIALE")
t.legenda([("viva","IN VISTA",""),("nasc","NASCOSTO","6 4.5"),("asse","ASSE","22 5 4 5")],"5643 FORI&#160;&#160;8 VITI&#160;&#160;6 DISTANZIALI&#160;&#160;4 PIEDINI&#160;&#160;QUOTE CON MOQUETTE"); t.cartiglio(base([("FORMATO","490 x 613 x 577 mm"),("VOLUME","73 L netti"),("SCALA","1:2"),("ALTOPARLANTE","CSX15 / 15 in")],1)); TAV.append(t)
# 2 ---------------------------------------------------------------- SEZIONE
t=T("2-sezione","SEZIONE"); oy=1005; k=1.427; X1,X2=205,1245; D1,D2,C=L("lato"),L("sezl"),L("sez_c")
t.vista(D1,X1,oy,k,{"guscio":("contorno","nasc"),"man_DX":("viva","velo"),"Cestello":(None,"nasc"),"Calotta_acuti":(None,"nasc"),"griglia":("fine","nasc"),"dist":(None,None)})
fini={n:("fine",None) for n in D2}; fini.update({"guscio":("viva",None),"man_SX":("fine",None),"piede":("viva",None),"mensola":("viva",None),"Tromba":("fine",None),"Sospensione":(None,None),"Centratore":(None,None)}); t.vista(D2,X2,oy,k,fini,nasc=False)
SP={}
for n,FF in C.items():
    for w in FF:
        R=[[(X2+y*k,oy-z*k) for y,z in q] for q in w if len(q)>2]
        if not R: continue
        p=Polygon(R[0],R[1:]).buffer(0)
        if p.area<2: continue
        SP.setdefault(n,[]).append(p); kind="taglio" if n in("guscio","frontale","schienale","mensola") else "viva"
        for q in R: t.path([q],kind,chiuso=True)
pol=lambda ns:[g for n in ns for p in SP.get(n,[]) for g in getattr(p,"geoms",[p])]
t.tratteggio(pol(["guscio","frontale","schienale"]),5.2,45,"fine"); t.tratteggio(pol(["mensola"]),4,-45,"viva",.9); t.tratteggio(pol(["Ferrite"]),4.4,45,"fine"); t.tratteggio(pol(["Ferrite"]),4.4,-45,"fine"); t.tratteggio(pol(["Piastra_anteriore","Piastra_posteriore"]),3.4,-45,"viva",.8); t.tratteggio(pol(["Calotta_acuti","Cestello"]),3.2,45,"fine",.8)
f=pol(["N_schienale","N_cielo"]); t.tratteggio(f,13,20,"velo"); t.tratteggio(f,13,-52,"velo"); t.tratteggio(f,13,78,"velo",.7)
ym=(oy+10*k,oy-601*k)
t.qo(X1+2*k,X1+576*k,oy-601*k-48,"577",oy-590*k,oy-520*k); t.qv(oy-601*k,oy+10*k,X1-64,"613",X1+95*k,X1+40*k); t.qo(X1+61*k,X1+435*k,oy+10*k+44,"374",oy+10*k,sotto=True)
p0=np.array(rot(0,40,80)); 
P=lambda y,z:(X2+rot(0,y,z)[1]*k,oy-rot(0,y,z)[2]*k)
a,b=P(0,ZC),P(290,ZC); c=P(-60,ZC); t.path([[c,P(620,ZC)]],"asse",dash="22 5 4 5")
hz=P(620,ZC)
t.path([[(hz[0]-150*k,hz[1]),(hz[0]+36,hz[1])]],"quota",op=.7) if 0 else None
t.nota(X2+215*k,oy-104*k,X2+606*k,oy-52*k,"MENSOLA","230 mm"); t.nota(*P(452,420),X2+606*k,oy-330*k,"FONOASSORBENTE","POLIESTERE 40 mm"); t.nota(*P(481,520),X2+606*k,oy-455*k,"BETULLA","18 mm"); t.nota(*P(178,ZC+45),X2+640*k,oy-205*k,"UNITA' ACUTI","ø 75 BOBINA BASSI") if 0 else None
t.qo(X2+2*k,X2+576*k,oy-601*k-48,"577",oy-590*k,oy-520*k); t.nota(*P(20,46),X2-62,oy-22*k,"CONDOTTO","h 80 mm",anc="end")
t.legenda([("taglio","TAGLIATO",""),("fine","OLTRE IL PIANO",""),("nasc","NASCOSTO","6 4.5")],"PIANO DI SEZIONE SULLA MEZZERIA&#160;&#160;CORPO INCLINATO DI 9 GRADI&#160;&#160;QUOTE CON MOQUETTE"); t.cartiglio(base([("INCLINAZIONE","9 gradi"),("VOLUME","73 L netti"),("SCALA","1:2"),("ACCORDO","50 Hz")],2)); TAV.append(t)
# 3 ---------------------------------------------------------------- SVILUPPO
t=T("3-sviluppo","SVILUPPO"); k=.9513; D=L("sviluppo"); F=L("profilo"); xs=[x for g in D.values() for p in g["v"] for x,_ in p]; ox=1200-(min(xs)+max(xs))/2*k; oy=875
Ltt=dict(fondo="A",cielo="B",spigolo_basso_DX="C",spigolo_basso_SX="C",fianco_DX="D",fianco_SX="D",spigolo_alto_DX="E",spigolo_alto_SX="E"); PO={}
from shapely.ops import polygonize
for n,g in D.items():
    pts=[(ox+x*k,oy-y*k) for p in g["v"] for x,y in p]; hull=unary_union([LineString([(ox+x*k,oy-y*k) for x,y in p]) for p in g["v"] if len(p)>1]).convex_hull; PO[n]=hull; bu=[]
    if "fianco" in n: q=[p for p in polygonize(unary_union([LineString([(ox+x*k,oy-y*k) for x,y in p]) for p in g["v"] if len(p)>1])) if 100<p.area/k/k**1<171.5*112*1.25 and p.distance(hull.exterior)>8]; bu=q
    r=np.array(hull.minimum_rotated_rectangle.exterior.coords); e=[(math.dist(r[i],r[i+1]),r[i+1]-r[i]) for i in range(2)]
    q=hull.difference(unary_union(bu)) if bu else hull; c=np.array(hull.centroid.coords[0]); d=np.array([0,-1.]); 
    # venatura nel verso della profondita'
    lat=[p for p in g["v"] if len(p)==2]; best=max(lat,key=lambda p:abs(p[1][1]-p[0][1])); v=np.array(best[1])-np.array(best[0]); an=math.degrees(math.atan2(-v[1],v[0])); t.tratteggio(q,9,an,"velo",.38)
t.vista(D,ox,oy,k,{},base=("viva","nasc"))
U=unary_union([h.buffer(.6) for h in PO.values()]); 
for g in getattr(U,"geoms",[U]): t.path([list(g.exterior.coords)],"contorno",chiuso=True)
for n,h in PO.items(): x,y=h.centroid.coords[0]; y+=(-115*k if "fianco" in n else 0); t.o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="19" fill="#123963" stroke="#fff" stroke-width="1.5"/>'); t.testo(x,y+7,Ltt[n],20,"middle","#ffffff",700,ls=0)
x0,y0,x1,y1=U.bounds; t.qo(x0,x1,y0-52,"%.0f"%((x1-x0)/k),y0+(505/636)*(y1-y0)-8,y0+(419/636)*(y1-y0)-8); t.qv(y0,y1,x1+60,"%.0f"%((y1-y0)/k),x1-(148/1758)*(x1-x0)+6,x1-(872/1758)*(x1-x0)+6)
oy2=1052; t.vista(F,ox,oy2,k*1.,{},base=("viva",None),nasc=False); t.testo(x0,oy2+30,"PROFILO DAVANTI: LE GOLE A V SI CHIUDONO A 45 GRADI",13,col="#86b0df")
PF=[p for n in F for p in polygonize(unary_union([LineString([(ox+x*k,oy2-y*k) for x,y in q]) for q in F[n]["v"] if len(q)>1]))]; t.tratteggio(PF,4.4,45,"fine",.8)
t.legenda([("contorno","CONTORNO",""),("viva","SPIGOLI",""),("velo","VENATURA","")],"8 FACCE&#160;&#160;7 CERNIERE&#160;&#160;FACCIA INTERNA IN ALTO"); t.cartiglio(base([("MATERIALE","betulla 18 mm"),("GIUNTI","lama 22,5 gradi"),("SCALA","1:3"),("PEZZI","8")],3)); TAV.append(t)
# 4 ---------------------------------------------------------------- TAGLIO
t=T("4-taglio","TAGLIO"); k=.7134; ox,oy=1200-1250*k,1010; D=L("taglio"); t.path([[(ox,oy),(ox+2500*k,oy),(ox+2500*k,oy-1250*k),(ox,oy-1250*k)]],"contorno",chiuso=True); LETT={**Ltt,"frontale":"F","schienale":"G"}; occ=[]; 
def pezzi(R,y0,x=12):
    for n in R:
        g=D[n]; pt=np.array([q for p in g["v"] for q in p]); lo,hi=pt.min(0),pt.max(0); px,py=ox+(x-lo[0])*k,oy-(y0-lo[1])*k; t.vista({"p":g},px,py,k,base=("viva","nasc")); h=unary_union([LineString([(px+a*k,py-b*k) for a,b in p]) for p in g["v"]]).convex_hull; occ.append(h); t.path([list(h.exterior.coords)],"taglio",chiuso=True); cx,cy=h.centroid.coords[0]
        if n=="frontale": cy=h.bounds[1]+34
        if "fianco" in n: cy-=95*k
        t.o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="17" fill="#123963" stroke="#fff" stroke-width="1.4"/>'); t.testo(cx,cy+6.5,LETT[n],18,"middle","#ffffff",700,ls=0); t.qo(h.bounds[0],h.bounds[2],h.bounds[1]-20,"%.0f"%(hi[0]-lo[0]),h.bounds[1]) if y0>400 else None; x+=hi[0]-lo[0]+12
    return x
xa=pezzi(["fianco_DX","fianco_SX","frontale","schienale","fondo","cielo"],12); xb=pezzi(["spigolo_basso_DX","spigolo_basso_SX","spigolo_alto_DX","spigolo_alto_SX"],530)
lam=Polygon([(ox,oy),(ox+2500*k,oy),(ox+2500*k,oy-1250*k),(ox,oy-1250*k)]); av=lam.buffer(-3).difference(unary_union([o.buffer(4) for o in occ]+[o.minimum_rotated_rectangle.buffer(1) for o in []])); 
for g in getattr(av,"geoms",[av]):
    if g.area>300: t.tratteggio(g.difference(Polygon([(ox+1560*k,oy-915*k),(ox+1840*k,oy-915*k),(ox+1840*k,oy-990*k),(ox+1560*k,oy-990*k)])).difference(unary_union([Polygon([(o.bounds[0]-6,o.bounds[1]-44),(o.bounds[2]+6,o.bounds[1]-44),(o.bounds[2]+6,o.bounds[1]),(o.bounds[0]-6,o.bounds[1])]) for o in occ[6:]])),8.2,45,"velo",.42)
t.testo(ox+1700*k,oy-945*k,"AVANZO",22,"middle","#cfe3fb",500,ls=6)
t.qo(ox,ox+2500*k,oy-1250*k-44,"2500",oy-1250*k); t.qv(oy-1250*k,oy,ox-52,"1250",ox); t.qo(ox+12*k,ox+(xa-12)*k,oy+44,"%.0f"%(xa-24),oy,sotto=True)
t.legenda([("taglio","TAGLIO",""),("viva","BISELLO",""),("velo","AVANZO","")],"10 PEZZI&#160;&#160;12 mm TRA I PEZZI&#160;&#160;VENATURA NEL VERSO DELLA PROFONDITA'"); t.cartiglio(base([("PANNELLO","2500 x 1250 x 18"),("MATERIALE","betulla"),("SCALA","1:4"),("PEZZI","10")],4)); TAV.append(t)
# 5 ---------------------------------------------------------------- ALTOPARLANTE
t=T("5-altoparlante","ALTOPARLANTE"); k=1.7836; oy=545; Xf,Xl,Xr=520,1010,1860; A,R_,Ls,C=dirada(L("alt_f"),4.2),dirada(L("alt_r"),4.2),L("alt_l"),L("salt_c"); R_={n:{"v":[[(-x,-y) for x,y in p] for p in g["v"]],"h":[]} for n,g in R_.items()}
base_={n:("fine",None) for n in A}; st={**base_,"Cestello":("viva",None),"Tromba":("viva",None),"Cono":("viva",None),"Calotta_acuti":("viva",None),"Ferrite":("viva",None),"Piastra_posteriore":("viva",None),"Sospensione":("fine",None),"Viti_gola":("fine",None),"Morsetti_acuti":("viva",None)}
t.vista(A,Xf,oy,k,st,nasc=False); t.vista(R_,Xr,oy,k,{**st,"Calotta_acuti":("fine",None),"Sospensione":("fine",None)},nasc=False)
s0=0 
d0=[p for g in Ls.values() for p in g["v"]]; sg=1 if np.mean([x for p in d0 for x,_ in p])>0 else -1
D={n:{"v":[[(x*sg,y) for x,y in p] for p in g["v"]],"h":[]} for n,g in Ls.items()}; C_ok=C
t.vista(D,Xl,oy,k,{n:("fine",None) for n in D},nasc=False,fuori=("Sospensione","Centratore")); SP={}
Y0=L("alt_s"); 
for n,FF in C.items():
    for w in FF:
        # la sezione sta nel piano (y,z): z=asse, y=verticale
        R=[[(Xl+z*k,oy-y*k) for y,z in q] for q in w if len(q)>2]
        if not R: continue
        p=Polygon(R[0],R[1:]).buffer(0)
        if p.area<1: continue
        SP.setdefault(n,[]).append(p); [t.path([q],"viva",chiuso=True) for q in R]
t.tratteggio(pol(["Ferrite"]),6,45,"fine"); t.tratteggio(pol(["Ferrite"]),6,-45,"fine"); t.tratteggio(pol(["Piastra_anteriore","Piastra_posteriore"]),4.2,-45,"viva",.85); t.tratteggio(pol(["Calotta_acuti"]),4,45,"fine"); t.tratteggio(pol(["Cestello"]),3.4,45,"viva",.75); t.tratteggio(pol(["Bobina"]),2.2,0,"viva")
for x,r in((Xf,215*k),(Xr,215*k)): t.croce(x,oy,r); 
t.path([[(Xl-30,oy),(Xl+215*k,oy)]],"asse",dash="22 5 4 5"); t.o.append(f'<circle cx="{Xf}" cy="{oy}" r="{187.5*k}" fill="none" stroke="#86b4e8" stroke-width="1" stroke-dasharray="22 5 4 5"/><circle cx="{Xr}" cy="{oy}" r="{187.5*k}" fill="none" stroke="#86b4e8" stroke-width="1" stroke-dasharray="22 5 4 5"/>')
bt=oy+197*k; t.qo(Xf-197*k,Xf+197*k,bt+76,"ø 394",oy,sotto=True); t.qo(Xf-187.5*k,Xf+187.5*k,bt+34,"ø 375",oy,sotto=True); t.qo(Xl-3*k,Xl+190*k,bt+34,"193",bt,oy+25*k,sotto=True); t.qo(Xr-94*k,Xr+94*k,bt+34,"ø 188",oy+10*k,sotto=True); t.qv(oy-175.5*k,oy+175.5*k,Xl+232*k,"ø 351",Xl+20*k,Xl+20*k)
t.legenda([("viva","IN VISTA E TAGLIATO",""),("fine","DETTAGLIO",""),("asse","ASSE","22 5 4 5")],"26 COMPONENTI&#160;&#160;5 COPPIE DI RAZZE&#160;&#160;QUOTE DA SCHEDA E DA FOTO"); t.cartiglio(base([("MODELLO","CSX15 coassiale"),("PESO","9,3 kg"),("SCALA","1:1,6"),("BOBINA","75 mm")],5)); TAV.append(t)
# 6 ---------------------------------------------------------------- ESPLOSO
t=T("6-esploso","ESPLOSO"); D=L("esploso"); P=np.array([q for g in D.values() for p in g["v"] for q in p]); lo,hi=P.min(0),P.max(0); k=min(2130/(hi[0]-lo[0]),1010/(hi[1]-lo[1])); ox=1200-(lo[0]+hi[0])/2*k; oy=575+(lo[1]+hi[1])/2*k; print("esploso k",round(k,3),(hi-lo).round())
fin={n:("fine",None) for n in D}; [fin.update({n:("viva",None)}) for n in("fondo","cielo","spigolo_basso_DX","spigolo_basso_SX","fianco_DX","fianco_SX","spigolo_alto_DX","spigolo_alto_SX","frontale","schienale","mensola","griglia","Cestello","Calotta_acuti","Tromba","Cono")]
a,e=math.radians(58),math.radians(20); z=np.array([-math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)]); xx=np.cross((0,0,1),z); xx/=np.linalg.norm(xx); yy=np.cross(z,xx); pr=lambda p:(ox+np.dot(p,xx)*k,oy-np.dot(p,yy)*k); AX=np.array(rot(0,1,0))
as_=lambda y0,y1,z_:[pr(np.array(rot(0,y0,z_))),pr(np.array(rot(0,y1,z_)))]
t.path([as_(-900,1180,ZC)],"asse",dash="22 5 4 5"); t.vista(D,ox,oy,k,fin,nasc=False)
for r in(156.5,161,165.5,170,175): t.path([[pr(np.array(rot(r*math.sin(u),8.8+8-430,ZC+r*math.cos(u)))) for u in np.linspace(0,2*math.pi,180)]],"fine")
g3=[pr(np.array(rot(x*10,2.2-760,z_*10))) for x,z_ in G]; 
M=np.array([[np.dot((1,0,0),xx),np.dot(rot(0,0,1),xx)],[-np.dot((1,0,0),yy),-np.dot(rot(0,0,1),yy)]])*k*2.72; c12=[tuple(M@(math.cos(u),math.sin(u))) for u in np.arange(12)*math.pi/6]; t.path([[(x+u,y+v) for u,v in c12] for x,y in g3],"campo",chiuso=True,op=.9,w=.6)
t.legenda([("viva","PEZZI",""),("fine","DETTAGLIO",""),("asse","ASSE","22 5 4 5")],"17 PANNELLI E ASSORBENTI&#160;&#160;2 MANIGLIE&#160;&#160;1 ALTOPARLANTE&#160;&#160;1 GRIGLIA"); t.cartiglio(base([("VISTA","assonometria"),("PESO","circa 30 kg"),("SCALA","fuori scala"),("ORDINE","dal fronte al retro")],6)); TAV.append(t)
# 7 ---------------------------------------------------------------- PIEGA
t=T("7-chiusura","CHIUSURA"); q=[L(f"piega{i}") for i in range(6)]; k=.40; 
for i,D in enumerate(q):
    P=np.array([v for g in D.values() for p in g["v"] for v in p]); lo,hi=P.min(0),P.max(0); cx=(440,1190,1945)[i%3]; by=(480,1015)[i//3]; ox=cx-(lo[0]+hi[0])/2*k; oy=by+lo[1]*k; st={n:("viva",None) for n in D}
    if i: # traccia della fase precedente
        E_=q[i-1]; f0=np.array([v for p in E_["fondo"]["v"] for v in p]).mean(0); f1=np.array([v for p in D["fondo"]["v"] for v in p]).mean(0); t.vista({n:{"v":[],"h":g["v"]} for n,g in E_.items()},ox+(f1[0]-f0[0])*k,oy-(f1[1]-f0[1])*k,k)
    t.vista(D,ox,oy,k,st,nasc=False); t.testo(cx,by+38,f"FASE {i}&#160;&#160;{i*20}%",15,"middle"); 
t.legenda([("viva","FASE",""),("nasc","FASE PRECEDENTE","6 4.5")],"8 FACCE NASTRATE&#160;&#160;7 CERNIERE&#160;&#160;ROTAZIONE FINO A 45 GRADI PER GIUNTO"); t.cartiglio(base([("GIUNTI","colla e nastro"),("ANGOLO","45 gradi"),("SCALA","1:7"),("FASI","6")],7)); TAV.append(t)
# 8 ---------------------------------------------------------------- PRESSIONE
import contourpy; from scipy.ndimage import gaussian_filter,zoom
t=T("8-pressione","PRESSIONE"); Pz=json.load(open(S+"gem2/press.json")); Fq=np.array(Pz["F"]); ny,nz=Pz["ny"],Pz["nz"]; Q=np.frombuffer(base64.b64decode(Pz["d"]),np.int8).astype(float).reshape(len(Fq),ny,nz,2); VAL=(abs(Q).sum((0,3))>0).astype(float); C=L("sez_c"); k=.7713; scelte=[50,150,250,350,450,550,650,800]; uso=[]; nl=0; m,n_=ny*6,nz*6
def posto(m,n_):
    u=np.linspace(22,472,m)[:,None]; v=(.1584*u+18.2)+np.linspace(0,1,n_)*((592-.025*u)-(.1584*u+18.2)); return u*math.cos(a9)-v*math.sin(a9),u*math.sin(a9)+v*math.cos(a9)
yg,zg=posto(ny,nz); Yg,Zg=posto(m,n_); Zz=lambda a,o=1:zoom(a,6,order=o,mode="nearest",grid_mode=False)
def liscia(p,w): return gaussian_filter(Zz(p*w),4.5,mode="nearest")/np.maximum(gaussian_filter(Zz(w),4.5,mode="nearest"),1e-3)
oltre=yg>292; su_,giu=VAL*((zg>104)|oltre),VAL*((zg<=104)|oltre)
pg=lambda ns:unary_union([Polygon(w[0]).buffer(0) for n in ns for w in C.get(n,[]) if len(w[0])>2])
tr=[(-60,-180),(13,-180),(17,-154),(92,-58),(92,-93),(154,-93),(154,-62),(182,-62),(182,62),(154,62),(154,93),(92,93),(92,58),(17,154),(13,180),(-60,180)]; davanti=Polygon([rot(0,8.8+a,ZC+b)[1:] for a,b in tr])
interno=Polygon([(float(a[0]),float(a[1])) for a in [(rot(0,20,z)[1],rot(0,20,z)[2]) for z in(21,592)]+[(rot(0,472,z)[1],rot(0,472,z)[2]) for z in(580,93)]])
aria=interno.difference(davanti).difference(pg(["mensola","guscio","frontale","schienale"]).buffer(.5)).difference(pg(["Cestello","Ferrite","Piastra_posteriore","Piastra_anteriore","Calotta_acuti","Bobina"]).buffer(5).buffer(-4))
for i,f0 in enumerate(scelte):
    j=int(abs(Fq-f0).argmin()); uso.append(int(Fq[j])); ox=150+(i%4)*545; oy=(560,1070)[i//4]; z=Q[j,...,0]+1j*Q[j,...,1]; ph=np.angle((z**2).sum())/2; p0=(z*np.exp(-1j*ph)).real; p0/=abs(p0).max(); p0*=np.sign(p0[-6:].mean()); pa,pb,pt=liscia(p0,su_),liscia(p0,giu),liscia(p0,VAL); w=np.clip((Yg-290)/45,0,1); p=np.where(Zg>104,pa,pb)*(1-w)+pt*w
    ok=gaussian_filter(Zz(VAL),3,mode="nearest")>.02; v_=p[ok]; passo=(v_.max()-v_.min())/24; suoi=0
    for parte,q_ in((Zg>104,pa),(Zg<=104,pb)):
        campo=q_*(1-w)+pt*w; lim=aria.intersection(Polygon([(-50,104),(290,104),(290,104),(900,104),(900,900),(-50,900)]) if parte[0,-1] else Polygon([(-50,-50),(900,-50),(900,104),(-50,104)])); cg=contourpy.contour_generator(Yg,Zg,campo)
        for lv in np.arange(math.ceil(v_.min()/passo)*passo,v_.max(),passo):
            ln=[LineString(q) for q in cg.lines(lv) if len(q)>1]
            if not ln: continue
            dd=unary_union(ln).intersection(lim); seg=[[(ox+a*k,oy-b*k) for a,b in g.coords] for g in getattr(dd,"geoms",[dd]) if g.geom_type=="LineString" and g.length>8]; nl+=len(seg); z0=abs(lv)<passo*.5; t.path(seg,"viva" if z0 else "fine",op=1 if z0 else .95,dash="" if lv>-passo*.5 else "5 3.5")
    for n in("guscio","frontale","schienale","mensola"):
        for w in C[n]: [t.path([[(ox+y*k,oy-z_*k) for y,z_ in q]],"viva",chiuso=True) for q in w if len(q)>2]
    for n in("Cestello","Tromba","Cono","Ferrite","Piastra_posteriore","Piastra_anteriore","Calotta_acuti","Bobina"):
        for w in C.get(n,[]): [t.path([[(ox+y*k,oy-z_*k) for y,z_ in q]],"velo",chiuso=True) for q in w if len(q)>2]
    t.testo(ox+4,oy-601*k-1,"%.0f Hz"%Fq[j],17,col="#ffffff",w=500)
t.legenda([("fine","PRESSIONE +",""),("fine","PRESSIONE -","5 3.5"),("viva","ZERO","")],f"{nl} ISOBARE&#160;&#160;SIMULAZIONE A ELEMENTI FINITI&#160;&#160;PIANO DI MEZZERIA",y=1190); t.cartiglio(base([("GRANDEZZA","pressione dell'aria"),("CAMPO","30 - 800 Hz"),("SCALA","1:3,7"),("ACCORDO","50 Hz")],8)); TAV.append(t); print("frequenze",uso)
# ---------------------------------------------------------------- uscita
f64=lambda w:base64.b64encode(open(f"{B}npm/node_modules/@fontsource/jetbrains-mono/files/jetbrains-mono-latin-{w}-normal.woff2","rb").read()).decode()
FACE="".join(f"@font-face{{font-family:JB;font-weight:{w};src:url(data:font/woff2;base64,{f64(w)})}}" for w in(400,500,700))
for t in TAV: open(f"{B}{t.n}.svg","w").write(t.svg().replace('font-family="JB">',f'font-family="JB"><style>{FACE}</style>',1))
open(B+"tutte.html","w").write(f"<!DOCTYPE html><html lang='it'><meta charset='utf-8'><title>Cassa CSX15, tavole</title><style>{FACE}@page{{size:841mm 473mm;margin:0}}html,body{{margin:0;background:#123963;-webkit-print-color-adjust:exact}}svg{{display:block;width:842mm;height:473mm;overflow:hidden;break-after:page}}svg:last-child{{break-after:auto}}</style>"+"".join(t.svg() for t in TAV))
for t in TAV: open(f"{B}{t.n}.html","w").write(f"<!DOCTYPE html><meta charset='utf-8'><style>{FACE}body{{margin:0}}svg{{display:block;width:2400px;height:1350px}}</style>{t.svg()}")
