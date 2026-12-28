# titoli, grafico e montaggio finale
import sys,json,glob,subprocess,numpy as np,imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont
S="LAVORO/film/"; FF=imageio_ffmpeg.get_ffmpeg_exe(); H="/System/Library/Fonts/HelveticaNeue.ttc"
def font(sz,nome):
    for i in range(14):
        f=ImageFont.truetype(H,sz,index=i)
        if f.getname()[1]==nome: return f
    raise SystemExit("font "+nome)
W_,H_=1920,1080; INK=(20,20,21); SOFT=(62,62,64); ARA=(196,72,26)
FT,FS,FN,FB,FG=font(62,"Bold"),font(32,"Regular"),font(26,"Medium"),font(128,"Bold"),font(26,"Regular")
CAP=[(3.3,6.9,"Taglio","Un foglio di betulla da 18 mm,\ndieci pezzi"),(7.2,11.0,"In fila","Otto facce, nastrate\nuna accanto all'altra"),(11.3,17.9,"Il guscio si chiude","Colla nei giunti, poi si piega\nsu se stesso"),(18.2,23.8,"Schienale","Entra solo da davanti.\nLe cinghie stringono tutto"),(24.2,29.6,"Interno","Fogli smorzanti e 40 mm\ndi fonoassorbente"),(30.0,33.4,"Condotto\ne frontale","La mensola arancione accorda\ni bassi a 50 Hz"),(33.8,41.2,"Prova","Si misura prima\ndi incollare"),(41.8,44.7,"Spigoli","Raggio 80 mm sui lati lunghi,\n10 sui bordi"),(45.0,50.3,"Finitura","Vernice sul frontale,\npoi la moquette"),(50.9,55.2,"Accessori","Piedini, presa\ne maniglie incassate"),(56.4,59.8,"Altoparlante","9,3 kg, otto viti\nstrette in croce"),(60.0,63.2,"Griglia","Lamiera forata\nsu sei distanziali"),(63.8,70.2,"Dentro","Il cono si muove, l'aria esce\ndal condotto.\nMovimento ingrandito")]
Z=json.load(open(S+"zeta.json")); ZF,ZZ=np.array(Z["F"]),np.array(Z["r"])
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def al(t,a,b,d=.45): return ease((t-a)/d)*ease((b-t)/d)
def testo(L,x,y,s,f,c,a):
    if a<=0: return
    ImageDraw.Draw(L).multiline_text((x,y),s,font=f,fill=(*c,int(255*a)),spacing=9)
def livello(t):
    L=Image.new("RGBA",(W_,H_),(0,0,0,0)); d=ImageDraw.Draw(L)
    a=al(t,.5,3.2); testo(L,96,96-int(14*(1-ease((t-.5)/.6))),"Cassa CSX15",FB,INK,a); testo(L,102,250,"Dal foglio di legno al suono",font(44,"Regular"),SOFT,al(t,.9,3.2))
    for i,(t0,t1,A,B) in enumerate(CAP):
        a=al(t,t0,t1)
        if a>0: dy=int(12*(1-ease((t-t0)/.5))); testo(L,96,84+dy,f"{i+1:02d}",FN,ARA,a); testo(L,96,118+dy,A,FT,INK,a); testo(L,98,198+72*A.count('\n')+dy,B,FS,SOFT,al(t,t0+.15,t1))
    a=al(t,36.2,40.0)
    if a>0: # impedenza
        q=Image.new("RGBA",(W_,H_),(0,0,0,0)); e=ImageDraw.Draw(q); x0,y0,x1,y1=1190,330,1830,790; e.rounded_rectangle((x0-60,y0-90,x1+40,y1+90),18,fill=(252,252,252,242)); e.text((x0-30,y0-66),"Impedenza della cassa",font=font(30,"Bold"),fill=INK); e.text((x0-30,y1+38),"Curva calcolata dal progetto",font=font(22,"Regular"),fill=(100,100,102))
        X=lambda f:x0+(x1-x0)*np.log(f/20)/np.log(10); Y=lambda z:y1-(y1-y0-95)*z/ZZ.max()
        for f in(20,50,100,200): e.line((X(f),y0,X(f),y1),fill=(222,222,222),width=2); e.text((X(f),y1+8),f"{f}"+(" Hz" if f==200 else ""),font=font(22,"Regular"),fill=(90,90,92),anchor="ma")
        e.line((x0,y1,x1,y1),fill=(150,150,150),width=2); e.rectangle((X(48),y0,X(52),y1),fill=(247,224,214)); k=ease((t-36.6)/1.7); n=max(2,int(len(ZF)*k)); P=[(X(f),Y(z)) for f,z in zip(ZF[:n],ZZ[:n])]; e.line(P,fill=INK,width=5,joint="curve"); u,v=P[-1]; e.ellipse((u-8,v-8,u+8,v+8),fill=INK)
        b=ease((t-38.4)/.4)
        if b>0: i=int(np.argmin(np.where((ZF>35)&(ZF<70),ZZ,99))); u,v=X(ZF[i]),Y(ZZ[i]); r=12*b; e.ellipse((u-r,v-r,u+r,v+r),fill=ARA); e.multiline_text((X(50),y0+8),"Minimo\na 50 Hz",font=font(26,"Bold"),fill=ARA,anchor="ma",align="center")
        q.putalpha(q.getchannel("A").point(lambda p:int(p*a))); L.alpha_composite(q)
    a=al(t,73.3,99,.7); testo(L,96,96,"Cassa CSX15",font(100,"Bold"),INK,a); testo(L,100,226,"490 × 613 × 577 mm\n73 litri netti\ncirca 30 kg",font(40,"Regular"),SOFT,al(t,73.7,99,.7)); testo(L,102,930,"Progetto, versione 4.2",FG,SOFT,al(t,74.1,99,.7))
    return L
yy,xx=np.mgrid[0:H_,0:W_]; VIG=(1-.20*np.clip(((xx/W_-.5)**2*1.5+(yy/H_-.5)**2*1.5)*1.5,0,1))[...,None].astype(np.float32)
def quadro(im,t):
    A=np.asarray(im.convert("RGB").resize((W_,H_)) if im.size!=(W_,H_) else im.convert("RGB"),np.float32)*VIG; f=ease(t/.8)*ease((78-t)/.9); L=np.asarray(livello(t),np.float32); a=L[...,3:]/255; return np.clip((A*(1-a)+L[...,:3]*a)*f,0,255).astype(np.uint8)
if __name__=="__main__":
    if sys.argv[1]=="prova":
        for t in [float(q) for q in sys.argv[2].split(",")]:
            i=int(round(t*30)); d="m" if len(sys.argv)<4 else "f"; i=i//3*3 if d=="m" else i; Image.fromarray(quadro(Image.open(f"{S}{d}/{i:05d}.jpg"),t)).save(f"{S}q_{t:05.1f}.jpg",quality=90)
    elif sys.argv[1]=="blocco": # blocco a b file: solo immagini
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; p=subprocess.Popen([FF,"-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r","30","-i","-","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-vf","scale=out_color_matrix=bt709","-video_track_timescale","15360",out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(quadro(Image.open(f"{S}f/{i:05d}.jpg"),i/30).tobytes())
        p.stdin.close(); print("esito",p.wait())
    else:
        N=2340; out=sys.argv[2]; p=subprocess.Popen([FF,"-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r","30","-i","-","-i",S+"audio.wav","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-vf","scale=out_color_matrix=bt709","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
        for i in range(N): p.stdin.write(quadro(Image.open(f"{S}f/{i:05d}.jpg"),i/30).tobytes())
        p.stdin.close(); print("esito",p.wait())
