import json,math,subprocess,sys
sys.path.insert(0,"..")
import numpy as np, matplotlib; matplotlib.use("svg"); import matplotlib.pyplot as plt
R="LAVORO/"
plt.rcParams.update({"font.family":"Helvetica Neue","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"svg.fonttype":"none"})
d=json.load(open(R+"curves.json")); f=np.array(d["f"])
def ax_(h=2.75):
    fig,a=plt.subplots(figsize=(4.9,h)); a.set_xscale("log"); a.set_xlim(25,300); a.set_xticks([30,40,50,60,80,100,150,200,300]); a.set_xticklabels([30,40,50,60,80,100,150,200,300]); a.minorticks_off(); a.grid(alpha=.25); a.set_xlabel("Frequenza (Hz)"); return fig,a
fig,a=ax_(); a.plot(f,d["eq"],color="#d9541e",lw=2,label="con equalizzazione e passa-alto 45 Hz"); a.plot(f,d["raw"],color="#444",lw=1.4,ls="--",label="senza elettronica"); a.set_ylim(75,104); a.set_ylabel("dB (2,83 V, 1 m)"); a.legend(frameon=False,loc="lower right",fontsize=8); fig.tight_layout(); fig.savefig(R+"pdf/g1.svg"); 
fig,a=ax_(); a.plot(f,d["z"],color="#444",lw=1.8); a.set_ylim(0,55); a.set_ylabel("Impedenza (ohm)"); a.annotate("minimo = accordo\n(circa 51 Hz)",(50.7,7),(47,26),ha="center",fontsize=8,arrowprops=dict(arrowstyle="->",color="#d9541e"),color="#d9541e"); fig.tight_layout(); fig.savefig(R+"pdf/g2.svg")
svg=lambda n:open(R+f"pdf/{n}.svg").read().split("?>",1)[1].split(">",1)[1] if "<!DOCTYPE" in open(R+f"pdf/{n}.svg").read() else open(R+f"pdf/{n}.svg").read()
# ---- disegno quotato
INK,DIM="#222","#c2410c"
def ln(x1,y1,x2,y2,c=INK,w=1.4,da=""): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" {"stroke-dasharray="+chr(34)+da+chr(34) if da else ""}/>'
def pg(p,fill="none",c=INK,w=1.6,da=""): return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in p)}" fill="{fill}" stroke="{c}" stroke-width="{w}" {"stroke-dasharray="+chr(34)+da+chr(34) if da else ""}/>'
def rc(x,y,w,h,fill="none",da="",sw=1.6): return pg([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],fill,INK,sw,da)
def ci(x,y,r,fill="none",da="",w=1.4): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{INK}" stroke-width="{w}" {"stroke-dasharray="+chr(34)+da+chr(34) if da else ""}/>'
def tx(x,y,t,s=15,c=INK,an="middle",rot=0,b=0): return f'<text x="{x}" y="{y}" font-size="{s}" fill="{c}" text-anchor="{an}" {"font-weight=600" if 0 else ""} {f"transform={chr(34)}rotate({rot} {x} {y}){chr(34)}" if rot else ""}>{t}</text>'
def ar(x,y,dx,dy): # punta
    n=7; return f'<path d="M{x} {y} L{x+dx*n-dy*2.5} {y+dy*n+dx*2.5} L{x+dx*n+dy*2.5} {y+dy*n-dx*2.5} Z" fill="{DIM}"/>'
def dh(x1,x2,y,t,y0=None,s=15,out=False):
    o=ln(x1,y,x2,y,DIM,1)
    if y0 is not None:
        e=5 if y>y0 else -5; o+=ln(x1,y0+e,x1,y+e,DIM,.7)+ln(x2,y0+e,x2,y+e,DIM,.7)
    o+=(ar(x1,y,-1,0)+ar(x2,y,1,0)) if out else (ar(x1,y,1,0)+ar(x2,y,-1,0))
    return o+(tx(x2+12,y+5,t,s,DIM,"start") if out else tx((x1+x2)/2,y-5,t,s,DIM))
def dv(y1,y2,x,t,x0=None,s=15,out=False):
    o=ln(x,y1,x,y2,DIM,1)
    if x0 is not None:
        e=5 if x>x0 else -5; o+=ln(x0+e,y1,x+e,y1,DIM,.7)+ln(x0+e,y2,x+e,y2,DIM,.7)
    o+=(ar(x,y1,0,-1)+ar(x,y2,0,1)) if out else (ar(x,y1,0,1)+ar(x,y2,0,-1))
    return o+(tx(x+8,(y1+y2)/2+5,t,s,DIM,"start") if out else tx(x-5,(y1+y2)/2,t,s,DIM,"middle",-90))
def S(b,vb,h): return f'<svg viewBox="{vb}" style="height:{h}mm;max-width:100%" font-family="Helvetica Neue,Helvetica,Arial">{b}</svg>'
W,BK,OR="#b9b9bc","#d6d6d8","#f0a57e"
def octo(a=215,c=110): return [(a,a-c),(a-c,a),(c-a,a),(-a,a-c),(-a,c-a),(c-a,-a),(a-c,-a),(a,c-a)]
bev=lambda o,k:[(o,o-k),(o-k,o),(k-o,o),(-o,o-k),(-o,k-o),(k-o,-o),(o-k,-o),(o,k-o)]
# fronte
b=pg(bev(233,12),W)+rc(-215,-215,430,430,"#fbe3d3")+pg(octo(),BK)+ci(0,0,197,"#eee")+ci(0,0,172)+ci(0,0,92,"#ddd")+rc(-188,233,376,20,"#555")
b+=dh(-233,233,-262,"466",-233)+dv(-233,233,-262,"466",-233)+dv(-233,253,-296,"486 con zoccolo",-233)+dh(-188,188,285,"376",253)+dv(-215,-105,262,"110",233)+dh(105,215,-242,"",None)
b+=tx(0,5,"asse cono",12)+tx(-185,-180,"reflex",13)+tx(185,-180,"reflex",13)+tx(-185,190,"reflex",13)+tx(185,190,"reflex",13)
FR=S(b.replace(dh(105,215,-242,"",None),""),"-325 -290 620 590",128)
# sezione laterale: x=profondita, y=-z
prof=[(0,205),(67,205),(67,175),(97,175),(97,130),(175,43),(175,25),(197,25),(197,12),(172,12),(172,20),(163,20),(75,85),(45,85),(92,28),(89,28),(26,95),(0,95)]
P=[(y,-r) for r,y in prof]+[(y,r) for r,y in prof[::-1]]
b=rc(0,-233,500,18,W)+rc(0,215,500,18,W)+rc(43,-215,299,110,OR,"6 4",1)+rc(43,105,299,110,OR,"6 4",1)
b+=rc(25,-215,18,39.5,BK)+rc(25,175.5,18,39.5,BK)+rc(482,-215,18,430,BK)+rc(45,233,410,20,"#555")+pg(P,"#ddd")
b+=dh(0,500,-300,"500",-233)+dh(25,342,-268,"317 condotto",-233)+dh(0,25,300,"",233)+tx(-8,305,"25",15,DIM,"end")+dh(25,205,335,"180 dietro il frontale",215)+dh(45,455,372,"410",253)+dv(-215,215,535,"430",500)+dh(342,482,160,"140 liberi")
b+=tx(193,-155,"diagonale (in proiezione)",13)+tx(395,-60,"64,6 L netti",15)
SE=S(b,"-45 -325 600 710",146)
# guscio
b=rc(0,0,466,500,W)+rc(18,0,430,500,"none","7 5",1)+dh(0,466,-22,"466 punta esterna",0)+dh(18,448,530,"430 lato interno",500)+dv(0,500,-22,"500 profondità",0)
b+=ln(130,250,336,250,"#444",1.5)+tx(233,240,"venatura",15,"#444")+tx(233,28,"bordo frontale",13)
b+='<g transform="translate(0,590)">'+pg([(0,0),(466,0),(448,18),(18,18)],W)+tx(233,42,"sezione: bordi lunghi tagliati a 45°, spessore 18",14)+'</g>'
G=S(b,"-45 -50 525 695",146)
# dettaglio angolo x8
k=6; b=pg([(k*x,k*y) for x,y in [(-60,0),(-12,0),(-6,6),(-18,18),(-60,18)]],W)+pg([(k*x,k*y) for x,y in [(0,60),(0,12),(-6,6),(-18,18),(-18,60)]],W)
b+=ln(-12*k,0,0,0,"#999",1,"4 3")+ln(0,0,0,12*k,"#999",1,"4 3")+dh(-72,0,-20,"12",0,20)+dv(0,72,34,"12",0,20)+dv(0,108,-380,"18",-360,20)+tx(-200,60,"cielo",20)+tx(-54,300,"fianco",20,INK,"middle",-90)
DT=S(b,"-430 -60 500 440",78)
# frontale
b=pg(octo(),BK)+ci(0,0,175.5,"#fff")+ci(0,0,187.5,"none","6 4",.9)
for i in range(8):
    t=math.radians(22.5+45*i); b+=ci(round(187.5*math.cos(t),1),round(187.5*math.sin(t),1),3.25,"#fff")
b+=dh(-215,215,-245,"430",-105)+dv(-215,215,-245,"430",-105)+dh(-105,105,245,"210",215)+dh(105,215,245,"110",215)+dv(105,215,245,"110",215)+dh(-175.5,175.5,0,"foro ø 351")+tx(0,42,"cerchio viti ø 375",15)+tx(0,64,"8 fori ø 6,5 ogni 45°",15)+tx(0,86,"(primo a 22,5°)",13)
FO=S(b,"-280 -275 560 545",146)
b=rc(0,0,430,430,BK)+dh(0,430,-22,"430",0)+dv(0,430,-22,"430",0)+tx(215,150,"spessore 18",16)+ci(215,335,30,"#fff")+rc(165,285,100,100,"none","5 4",1)+tx(215,275,"foro ø 60",14)+dv(335,430,300,"95",245)+dh(0,215,408,"215",335)
SC=S(b,"-45 -50 485 490",88)
b=rc(0,0,179.6,299,OR)+rc(12,0,155.6,299,"none","5 4",1)+dh(0,179.6,-20,"179,6 lato interno",0,13)+dh(12,167.6,322,"155,6 lato condotto",299,13)+dv(0,299,-20,"299",0,14)
b+='<g transform="translate(0,360)">'+pg([(0,12),(179.6,12),(167.6,0),(12,0)],OR)+tx(90,34,"sezione: bordi lunghi a 45°, spessore 12",12)+'</g>'
DI=S(b,"-50 -45 280 445",128)
b=rc(0,0,376,410,"#999")+dh(0,376,-22,"376",0)+dv(0,410,-22,"410",0)+tx(188,200,"spessore finito 20",16)+tx(188,222,"(18 + feltro 2)",14)
ZO=S(b,"-45 -50 430 470",88)
# piano di taglio
b=rc(0,0,2500,1250,"#f4f4f4",sw=4)
T=lambda x,y,t,s=46:tx(x,y,t,s)
for i in range(4): x=10+i*476; b+=rc(x,10,466,500,W,sw=4)+T(x+233,250,f"A{i+1}",60)+T(x+233,310,"466 × 500",40)
for i,(n,w,h) in enumerate([("B",430,430),("C",430,430),("E",410,376)]): x=10+i*440; b+=rc(x,520,w,h,BK,sw=4)+T(x+w/2,520+h/2-10,n,60)+T(x+w/2,520+h/2+48,f"{w} × {h}",40)
b+=T(2200,640,"avanzo",46)+T(1250,1130,"avanzo 2500 × 290",46)+T(1250,1310,"2500 (venatura →)",46)
PT=S(b,"-20 -20 2540 1360",92)
b=rc(0,0,800,400,"#f4f4f4",sw=2)
for i in range(4): x=10+i*190; b+=rc(x,10,179.6,299,OR,sw=2)+tx(x+90,150,f"D{i+1}",30)+tx(x+90,182,"179,6 × 299",20)
b+=tx(400,435,"800 × 400, spessore 12",24)
PT2=S(b,"-10 -10 820 460",60)
pins=[("A",40.5,8.75),("A",41.5,77.5),("A",22.3,63.8),("A",61.8,28.8),("B",62.6,56),("C",11.1,25),("D",36.5,36.9),("D",51.1,30.6),("D",49.6,51.9),("D",38.5,59.4),("E",40.5,93),("F",88,77.5),("G",13.2,54.2),("H",0.9,34.4)]
PIN="".join(f'<span class="pin" style="left:{x}%;top:{y}%">{n}</span>' for n,x,y in pins)
def tab(h,rows,cl=""): return f'<table class="{cl}"><thead><tr>'+"".join(f"<th>{x}</th>" for x in h)+"</tr></thead><tbody>"+"".join("<tr>"+"".join(f"<td>{x}</td>" for x in r)+"</tr>" for r in rows)+"</tbody></table>"
I=lambda n,st="":f'<img src="{R}{n}" style="{st}">'
def bx(x,y,w,h,t,u=""): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#f4f4f4" stroke="#222" stroke-width="1.4"/>'+tx(x+w/2,y+h/2+(0 if u else 5),t,15)+(tx(x+w/2,y+h/2+18,u,12,"#555") if u else "")
def ax2(x1,y1,x2,y2,c=INK,w=1.8): 
    import math as m
    a=m.atan2(y2-y1,x2-x1); q=[(x2,y2)]+[(x2-9*m.cos(a+k),y2-9*m.sin(a+k)) for k in(.4,-.4)]
    return ln(x1,y1,x2,y2,c,w)+pg(q,c,c,.5)
b=bx(0,60,120,60,"Sorgente","mixer, telefono")+ax2(120,90,170,90)+bx(170,60,140,60,"DSP","1 ingresso, 2 uscite")
b+=ax2(310,78,370,78)+ax2(310,102,370,102)+tx(340,70,"bassi",12)+tx(340,119,"acuti",12)+bx(370,50,150,80,"Amplificatore","2 canali, classe D")
b+=bx(370,185,150,56,"Alimentatore","48 V, almeno 5 A")+ax2(445,185,445,130,DIM)+ln(370,213,240,213,DIM)+ax2(240,213,240,120,DIM)+tx(302,205,"tensione del DSP",12,DIM)
b+=ax2(520,90,600,90)+tx(560,80,"cavo 4 poli",12)+f'<rect x="600" y="0" width="330" height="245" rx="4" fill="none" stroke="#222" stroke-width="1.4" stroke-dasharray="7 5"/>'+tx(765,20,"dentro la cassa",13,"#555")
b+=bx(610,62,90,56,"Speakon","4 poli")+ax2(700,76,800,76)+tx(750,68,"1+ / 1−",12)+bx(800,46,120,56,"Woofer","8 ohm")
b+=ln(655,118,655,190)+ax2(655,190,695,190)+tx(668,150,"2+ / 2−",12,INK,"start")+bx(695,165,80,50,"47 µF","in serie")+ax2(775,190,800,190)+bx(800,162,120,56,"Acuti","da verificare")
ELE=f'''<figure>{S(b,"-6 -6 945 262",72)}</figure><div class="row"><div style="flex:1.05">{tab(["Alimentazione","Al woofer (stima)","Volume"],[["24 V","circa 30 W","−6 dB"],["36 V","circa 65-70 W","−3 dB"],["48 V, almeno 5 A","circa 125-130 W","pieno"]])}<p><b>Il tuo alimentatore è ancora da identificare:</b> leggi tensione e corrente di uscita sull'etichetta. Se è più basso di 48 V la cassa funziona, con meno volume. Se supera la tensione massima della scheda non va collegato.</p></div><div style="flex:1.2"><ul><li><b>Amplificatore:</b> scheda stereo a ponte su 8 ohm, per esempio con chip TPA3255 (alimentazione 18-53,5 V).</li><li><b>DSP:</b> un ingresso e due uscite, con filtri a 24 dB/ott, equalizzatore parametrico, ritardo e limitatore. Spesso richiede una tensione più bassa: serve un convertitore.</li><li><b>Condensatore da 47 µF, 100 V, a film:</b> protegge gli acuti da errori e colpi di accensione. Il valore vale per un driver da 8 ohm.</li><li><b>Non unire mai i poli negativi</b> di woofer e acuti: con un amplificatore a ponte lo danneggeresti.</li><li><b>Tensione di rete:</b> alimentatore in contenitore chiuso, con terra e fusibile.</li></ul></div></div>'''
pages=[]
def page(t,b): pages.append((t,b))
page(None,f'''<div class="cover"><div><h1>Cassa compatta<br>per Master Audio CSX15</h1><p class="lead">Cassa a gamma intera, usata da sola senza subwoofer. Bass-reflex con quattro condotti triangolari negli angoli, finitura nero opaco.</p>
{tab(["",""],[["Dimensioni (L × A × P)","466 × 466 × 500 mm, altezza 486 con zoccolo"],["Volume netto","64,6 L"],["Accordo calcolato","circa 51 Hz"],["Peso stimato","circa 28 kg con altoparlante"],["Altoparlante","coassiale 15\", 8 ohm, 400 W RMS"],["Amplificazione","esterna, a due vie con DSP"],["Finitura","nero opaco, condotti arancioni"]],"kv")}<p class="small">27 dicembre 2026. Tutte le misure sono in millimetri.</p></div>{I("img/montata_c.png","width:128mm")}</div>''')
page("Viste",f'<div class="g3">'+"".join(f'<figure>{I("img/"+n+"_c.png","height:72mm")}<figcaption>{c}</figcaption></figure>' for n,c in [("fronte","Fronte: gli angoli aperti sono le bocche reflex. Il nero è schiarito per far vedere i dettagli"),("retro","Retro: piastra connettori in basso"),("interno","Interno, senza fianco sinistro"),("interno_retro","Interno dal retro, senza schienale")])+'</div>')
page("Misure generali",f'<div class="row"><figure>{FR}<figcaption>Fronte</figcaption></figure><figure>{SE}<figcaption>Sezione laterale</figcaption></figure></div>')
page("Componenti",f'''<div class="row"><div class="exp">{I("img/esplosa_c.png","width:100%")}{PIN}</div><div style="flex:1">{tab(["","Pezzo","N.","Misura","Spess."],[["A","Guscio (cielo, fondo, fianchi)","4","466 × 500","18"],["B","Frontale ottagonale","1","430 × 430","18"],["C","Schienale","1","430 × 430","18"],["D","Diagonale condotto","4","179,6 × 299","12"],["E","Zoccolo","1","376 × 410","18"],["F","Altoparlante CSX15","1","ø 394 × 193",""],["G","Maniglia a ponte","2","interasse 150",""],["H","Piastra connettori","1","100 × 100","3"]])}
<p>I pezzi A e D hanno i due bordi lunghi tagliati a 45°: la misura indicata è quella massima. I quattro gusci si tagliano uguali; i due fianchi hanno poi i fori per le maniglie. Le quattro diagonali sono identiche.</p><p>Lo zoccolo è alto 20 mm: tavola da 18 più feltro da 2.</p></div></div>''')
page("Guscio (A) e dettaglio dell'angolo",f'''<div class="row"><figure>{G}<figcaption>A, quattro pezzi</figcaption></figure><div style="flex:1"><figure>{DT}<figcaption>Angolo, visto di fronte</figcaption></figure><ul><li>Unisci i quattro pezzi a 45°, poi smussa gli spigoli esterni di 12 mm.</li><li>Sul bordo frontale, lato interno, fai uno smusso di 8 mm. Non superarlo: con 12 mm gli angoli diventano taglienti e fragili.</li><li>Con la finitura nera la venatura non conta per l'aspetto: il verso indicato è solo un consiglio.</li></ul></div></div>''')
page("Frontale (B)",f'''<div class="row"><figure>{FO}<figcaption>B, un pezzo, spessore 18</figcaption></figure><div style="flex:1"><h3>Prima di forare</h3><ul><li>Controlla sull'altoparlante diametro del foro, cerchio viti e numero di fori. Il numero (8) è ricavato dalle foto, non è scritto nella scheda.</li><li>I fori da 6,5 mm lasciano passare viti M6. Se usi dadi a griffe, allarga dal retro alla misura del loro collare.</li><li>Tra foro viti e foro centrale restano circa 9 mm di legno: fora con una punta affilata e un martire dietro.</li></ul><h3>Posizione</h3><p>Il frontale va arretrato di 25 mm dal bordo del guscio. La flangia dell'altoparlante sporge di 13 mm, quindi restano 12 mm per una griglia.</p></div></div>''')
b=rc(0,0,500,466,W)+ci(130,173,4,"#fff")+ci(280,173,4,"#fff")+rc(118,161,174,24,"none","5 4",1)
b+=dh(0,500,-22,"500",0)+dv(0,466,-22,"466",0)+dh(0,130,225,"130",173)+dh(130,280,225,"150",173)+dv(0,173,330,"173",280)+tx(205,150,"maniglia",14)+tx(14,350,"bordo frontale",14,INK,"middle",-90)+tx(300,350,"faccia esterna del fianco destro",15)+tx(300,372,"(il sinistro è speculare)",13)
FI=S(b,"-45 -50 560 530",120)
b=rc(0,0,100,100,BK)+ci(50,50,12,"#fff")+dh(0,100,-8,"100",0,5)+dv(0,100,-8,"100",0,5)+tx(50,80,"foro ø 24",5)
for x,y in((8,8),(92,8),(8,92),(92,92)): b+=ci(x,y,2.2,"#fff",w=.6)
b+=dh(0,8,108,"",100)+tx(13,110,"8",5,DIM,"start")
b=b.replace('stroke-width="1.6"','stroke-width=".6"').replace('stroke-width="1.4"','stroke-width=".6"')
PIA=S(b,"-18 -18 128 132",62)
page("Fianchi: maniglie (G) e piastra (H)",f'''<div class="row"><figure>{FI}<figcaption>Due dei quattro pezzi A, dopo il taglio</figcaption></figure><div style="flex:1"><figure>{PIA}<figcaption>H, alluminio da 3 mm</figcaption></figure><ul><li>Maniglie a ponte in metallo, avvitate con viti M6 passanti e rondelle larghe all'interno. Non servono scassi, quindi non si perde volume.</li><li>I due fori ø 6,5 cadono tra le diagonali. Se compri maniglie con interasse diverso da 150, tienile centrate a 205 dal bordo frontale.</li><li>Il foro ø 24 della piastra è per una presa a flangia D. Usa la presa acquistata come dima per le sue viti.</li><li>Metti guarnizione sotto la piastra e sigillante sulle viti delle maniglie.</li></ul></div></div>''')
page("Schienale (C), diagonali (D), zoccolo (E)",f'<div class="row even"><figure>{SC}<figcaption>C, un pezzo</figcaption></figure><figure>{DI}<figcaption>D, quattro pezzi</figcaption></figure><figure>{ZO}<figcaption>E, un pezzo</figcaption></figure></div>')
page("Piano di taglio",f'''<div class="row"><figure>{PT}<figcaption>Multistrato da 18 mm, pannello 2500 × 1250. Tra i pezzi ci sono 10 mm per la lama.</figcaption></figure><div style="flex:1"><figure>{PT2}<figcaption>Multistrato da 12 mm</figcaption></figure><p>Sul pannello da 18 mm avanza circa metà della superficie. Verifica con il fornitore formato, verso della venatura e spessore reale: se il pannello da 18 misura 17,5 mm, aggiorna il parametro <b>Spessore</b> in Fusion prima di tagliare.</p></div></div>''')
page("Materiali",f'''<div class="row"><div style="flex:1.15">{tab(["Materiale","Quantità","Note"],[["Multistrato di betulla 18 mm","1 pannello 2500 × 1250","pezzi A, B, C, E"],["Multistrato di betulla 12 mm","800 × 400","pezzi D"],["Altoparlante CSX15","1","9,3 kg"],["Viti M6 × 40, rondelle, dadi a griffe M6","8","lunghezza da verificare sulla flangia"],["Guarnizione adesiva in neoprene, 10 × 3 mm","1,3 m","sotto la flangia"],["Colla vinilica D3","250 ml",""],["Sigillante acrilico","1 cartuccia","giunti interni"],["Fonoassorbente in poliestere, 30-40 mm","0,6 m²","schienale e pareti tra le diagonali"]])}</div><div style="flex:1">{tab(["Materiale","Quantità","Note"],[["Piastra in alluminio 100 × 100 × 3","1","con guarnizione e 4 viti"],["Presa Speakon a 4 poli, flangia D","1","es. Neutrik NL4MPXX"],["Maniglia a ponte, interasse 150","2","con viti M6 passanti"],["Cavo 2 × 2,5 mm²","1 m","woofer"],["Cavo 2 × 1,5 mm²","1 m","driver acuti"],["Faston","2","terminali woofer, misura da verificare"],["Feltro 2 mm o piedini in gomma","1 set","sotto lo zoccolo"],["Fondo turapori","0,75 L","tutti i pezzi, prima del nero"],["Vernice nera opaca resistente ai graffi","0,75 L","A, B, C, E"],["Smalto arancione opaco","0,25 L","D, lato condotto"]])}<p>Le quantità di vernice prevedono due o tre mani. La griglia non è inclusa. L'elettronica è nella pagina dedicata.</p></div></div>''')
page("Montaggio","<ol class='steps'>"+"".join(f"<li><b>{a}</b> {b}</li>" for a,b in [
("Taglia e prova a secco.","Verifica che i quattro gusci chiudano a 45° e che l'interno sia 430 × 430."),
("Prepara il frontale.","Fai il foro da 351 e gli otto fori, monta i dadi a griffe e vernicia di nero."),
("Prepara lo schienale.","Fai il foro da 60 mm e prepara la piastra con la presa."),
("Vernicia le diagonali.","Arancione solo sulla faccia larga 155,6, quella verso il condotto. Lascia nudi i bordi da incollare."),
("Fora i fianchi e incolla il guscio.","Fai i fori delle maniglie. Stendi i quattro pezzi in fila, nastra i giunti dall'esterno, metti la colla e chiudi ad anello. Controlla le diagonali."),
("Incolla il frontale","a 25 mm dal bordo anteriore."),
("Fissa le diagonali senza colla.","Appoggiale al retro del frontale, con viti provvisorie. Serviranno per la prova di accordo."),
("Chiudi provvisoriamente e misura.","Monta altoparlante e schienale con viti e guarnizione, poi misura l'impedenza (vedi «Prestazioni simulate»)."),
("Correggi, poi incolla tutto.","Se l'accordo è basso accorcia le diagonali; se è alto servono diagonali più lunghe. Poi incolla e sigilla ogni giunto."),
("Metti il fonoassorbente","su schienale e pareti, lontano dalle bocche interne dei condotti."),
("Rifinisci.","Smussa gli spigoli, dai il fondo, carteggia e vernicia di nero opaco. Poi monta maniglie e zoccolo, arretrato di 45 mm."),
("Monta l'altoparlante","con la guarnizione. Stringi le viti in croce e controlla che non ci siano soffi d'aria.")])+"</ol>")
page("Prestazioni simulate",f'''<div class="row"><figure>{svg("g1")}<figcaption>Risposta in basso</figcaption></figure><figure>{svg("g2")}<figcaption>Impedenza: serve a verificare l'accordo</figcaption></figure></div>
{tab(["Frequenza (Hz)","45","50","55","60","70","80","100","125"],[["SPL massimo continuo a 1 m (dB)","115,0","116,6","118,1","119,4","119,6","120,0","122,0","124,9"]])}
<p>Il massimo è limitato dall'escursione (3,5 mm) o dai 400 W, a seconda della frequenza. Sono calcoli Thiele-Small su semispazio, non misure: valgono per le basse frequenze e non descrivono medi e acuti. L'accordo reale può cadere tra 50 e 54 Hz.</p>''')
page("Elettronica e collegamenti",ELE)
page("Impostazioni DSP di partenza",f'''<div class="row"><div style="flex:1.3">{tab(["Funzione","Questa cassa, da sola"],[["Passa-alto","45 Hz, Butterworth 24 dB/ott"],["Equalizzazione bassi","+3,9 dB a 53 Hz, Q 1,7"],["Limitatore woofer","32 V RMS (circa 130 W su 8 ohm)"],["Incrocio woofer / acuti","1,2 kHz, Linkwitz-Riley 24 dB/ott"],["Livello, ritardo ed equalizzazione acuti","da misurare"],["Limitatore acuti","da impostare con i dati del produttore"]])}
<p>I 32 V sono il limite per restare entro l'escursione dichiarata anche nel caso peggiore, circa 86 Hz. I 400 W continui non sono quindi sfruttabili a gamma intera.</p><h3>Se in futuro aggiungi un subwoofer</h3><p>Sposta il passa-alto a 100 Hz (Linkwitz-Riley 24 dB/ott), togli l'equalizzazione dei bassi e porta il limitatore fino a 56 V RMS, se l'amplificatore ci arriva.</p></div><div style="flex:1"><h3>Cosa aspettarsi</h3><p>Bassi utili fino a circa 50-55 Hz: cassa e basso si sentono bene, manca la parte più profonda. Il volume massimo calcolato è circa 120 dB a 1 m da 70 Hz in su.</p><h3>Come tarare gli acuti</h3><ul><li>Parti con il livello degli acuti basso.</li><li>Misura a 1 m con microfono e REW, e pareggia i livelli intorno a 1,2 kHz.</li><li>Inverti la polarità degli acuti e regola il ritardo finché il buco a 1,2 kHz è più profondo. Poi rimetti la polarità normale.</li></ul></div></div>''')
page("Altoparlante Master Audio CSX15",f'''<div class="row"><div style="flex:1">{tab(["Caratteristiche",""],[["Tipo","coassiale 15\""],["Impedenza nominale","8 ohm"],["Potenza RMS / massima","400 W / 800 W"],["Sensibilità (1 W, 1 m)","98 dB"],["Risposta in frequenza","57-18000 Hz"],["Taglio raccomandato","1,2 kHz"],["Bobina woofer","75 mm (3\")"],["Bobina acuti","51 mm (2\"), titanio"],["Densità di flusso","1,4 T"],["Magnete","ferrite"],["Avvolgimento / supporto bobina","rame / fibra di vetro"],["Cono / sospensione","cellulosa / tela"],["Cestello","alluminio"]],"kv")}</div>
<div style="flex:1">{tab(["Parametri Thiele-Small",""],[["Fs","57 Hz"],["Re","6,2 ohm"],["Qes","0,52"],["Qms","5,8"],["Qts","0,5"],["Vas","122 L"],["Sd","1007 cm² *"],["Xmax","3,5 mm"],["Mms","87 g"],["Bl","18 T·m"],["Le","29 mH *"],["EBP","109 Hz"]],"kv")}</div>
<div style="flex:1">{tab(["Montaggio",""],[["Diametro esterno","394 mm"],["Cerchio viti","375 mm"],["Foro frontale","351 mm"],["Profondità totale","193 mm"],["Profondità d'incasso","180 mm"],["Peso netto","9,3 kg"]],"kv")}<div class="ph">{I("web/CSX15-FOTO-1.jpg","width:39mm")}{I("web/CSX15-FOTO-2.jpg","width:39mm")}</div></div></div>
<p class="note"><b>* Valori dubbi nella scheda del produttore.</b> Sd = 1007 cm² equivale a un cono da 358 mm, più grande del foro di montaggio. Le = 29 mH darebbe oltre 180 ohm a 1 kHz. La sensibilità vi è indicata in «Hz»: si intende dB. Per sicurezza misura i parametri dell'esemplare prima di tagliare. Fonte: masteraudionline.com, foto Master Audio. La scheda originale è nell'ultima pagina.</p>''')
page("Da verificare prima di tagliare","<div class='row'><div style='flex:1'><h3>Sull'altoparlante</h3><ul><li>Parametri Thiele-Small reali. Con errori plausibili di targa la frequenza di taglio si sposta sensibilmente.</li><li>Foro, cerchio viti, numero e diametro dei fori.</li><li>Impedenza e potenza del driver acuti.</li></ul><h3>Sul legno</h3><ul><li>Spessore reale dei pannelli.</li><li>Precisione dei tagli a 45° su un pezzo di prova.</li></ul></div><div style='flex:1'><h3>A cassa montata</h3><ul><li>Minimo di impedenza tra i due picchi: deve cadere tra 48 e 55 Hz.</li><li>Tenuta d'aria di tutti i giunti.</li><li>Possibile risonanza dei condotti intorno a 350-400 Hz: misura vicino alle bocche e, se serve, aggiungi fonoassorbente sulle pareti.</li></ul><h3>Ancora da decidere</h3><ul><li>Tensione e corrente dell'alimentatore che hai già.</li><li>Modello di DSP e amplificatore, da scegliere dopo quel dato.</li><li>Griglia frontale, se la vuoi: ci sono 12 mm di spazio.</li></ul></div></div>")
N=len(pages)+1
H='''<meta charset="utf-8"><title>Cassa compatta CSX15</title><style>
@page{size:297mm 210mm;margin:0}*{box-sizing:border-box}body{margin:0;font:10.5pt/1.45 "Helvetica Neue",Helvetica,Arial;color:#222}
section{width:297mm;height:210mm;padding:15mm 17mm 14mm;page-break-after:always;position:relative;overflow:hidden}section:last-child{page-break-after:auto}
h1{font-size:29pt;line-height:1.12;margin:0 0 5mm;font-weight:700;letter-spacing:-.3pt}h2{font-size:19pt;margin:0 0 7mm;font-weight:700}h3{font-size:11.5pt;margin:4mm 0 1.5mm}h3:first-child{margin-top:0}
.lead{font-size:13pt;color:#444;margin:0 0 7mm}.small{font-size:9pt;color:#666}.row{display:flex;gap:10mm;align-items:flex-start}.even{justify-content:space-between}
.cover{display:flex;gap:9mm;align-items:center;height:100%}.g3{display:grid;grid-template-columns:1fr 1fr;gap:3mm 10mm;text-align:center}
figure{margin:0 0 4mm;text-align:center}figcaption{font-size:9pt;color:#555;margin-top:1mm}table{border-collapse:collapse;width:100%;font-size:9.6pt;margin-bottom:4mm}th{text-align:left;border-bottom:1.2pt solid #222;padding:1.4mm 2mm 1.4mm 0;font-weight:600}td{border-bottom:.4pt solid #ccc;padding:1.4mm 2mm 1.4mm 0;vertical-align:top;font-variant-numeric:tabular-nums}
.cover thead{display:none}ul{margin:0 0 3mm;padding-left:5mm}li{margin-bottom:1.6mm}.steps{columns:2;column-gap:12mm;padding-left:6mm;font-size:10.8pt}.steps li{break-inside:avoid;margin-bottom:4mm}
.exp{position:relative;width:150mm;flex:none}.exp img{display:block}.pin{position:absolute;transform:translate(-50%,-50%);width:6.4mm;height:6.4mm;border-radius:50%;background:#fff;border:1pt solid #222;font-size:9pt;font-weight:700;display:flex;align-items:center;justify-content:center}
.ph{display:flex;gap:2mm}.note{font-size:9.2pt;color:#444}.foot{position:absolute;bottom:7mm;left:17mm;right:17mm;font-size:8pt;color:#777;display:flex;justify-content:space-between}</style>'''
for i,(t,b) in enumerate(pages): H+=f'<section>{f"<h2>{t}</h2>" if t else ""}{b}'+(f'<div class="foot"><span>Cassa compatta CSX15, versione 2.1</span><span>{i+1} / {N}</span></div>' if t else '')+'</section>'
open(R+"pdf/doc.html","w").write(H)
