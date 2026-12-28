# colonna sonora originale, sintetizzata: battito 75 al minuto, accordi, colpi di legno sui contatti
import numpy as np; from scipy.signal import butter,sosfilt,fftconvolve; from scipy.io import wavfile
R=48000; T=78; N=R*T; rng=np.random.default_rng(5); L=np.zeros((N+R*4,2))
def put(x,t,g=1,pan=0):
    i=int(t*R); x=np.asarray(x)[:max(0,len(L)-i)]; L[i:i+len(x),0]+=x*g*np.cos((pan+1)*np.pi/4)*1.2; L[i:i+len(x),1]+=x*g*np.sin((pan+1)*np.pi/4)*1.2
tt=lambda d:np.arange(int(d*R))/R
def fil(x,a,b=None,k=2): return sosfilt(butter(k,[a,b] if b else a,"bandpass" if b else "lowpass",fs=R,output="sos"),x)
B=.8; hz=lambda m:440*2**((m-69)/12)
ACC=[(38,57,62,65,69),(34,58,62,65,70),(41,57,60,65,72),(36,55,60,64,67)]
def pad(ns,d,br):
    t=tt(d+1.6); x=np.zeros((len(t),2)); e=np.clip(t/1.4,0,1)*np.clip((d+1.6-t)/1.6,0,1)
    for m in ns:
        for det,c in((-.05,0),(.06,1)):
            f=hz(m+det); s=sum(np.sin(2*np.pi*f*k*t+rng.random()*6)/k**1.7 for k in range(1,7)); x[:,c]+=s
    return np.c_[fil(x[:,0],br),fil(x[:,1],br)]*e[:,None]
for i in range(13):
    t0=i*6.4-.4; ns=ACC[i%4]; g=.020+.012*min(1,max(0,(t0-10)/30)); br=500+1500*min(1,max(0,t0/60)); x=pad(ns[1:],6.4,br); a=max(0,int(t0*R)); x=x[max(0,-int(t0*R)):][:len(L)-a]; L[a:a+len(x)]+=x*g
    if t0>12: # basso
        for q in(0,3,4,6): 
            tb=t0+.4+q*B; f=hz(ns[0]); t=tt(.75); 
            if tb<76 and not 33.6<tb<41: put(fil(np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)+.2*np.sin(6*np.pi*f*t),420)*np.exp(-t*3)*np.clip(t*150,0,1),tb,.21 if tb<44 else .27)
def cassa(): t=tt(.42); return np.sin(2*np.pi*(46*t+34*(1-np.exp(-t*32))/32*2.2))*np.exp(-t*8.5)
def piatto(): t=tt(.07); return fil(rng.normal(size=len(t)),6500,12000)*np.exp(-t*70)
def corda(m): t=tt(1.5); f=hz(m); return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)*np.exp(-t*6)+.2*np.sin(2*np.pi*f*3.01*t)*np.exp(-t*9))*np.exp(-t*3.6)*np.clip(t*400,0,1)
k=0; t=13.6
while t<75.6:
    pieno=t>=44.8; pausa=33.6<t<41.6
    if not pausa: put(cassa(),t,.42 if pieno else .28)
    if t>=24 and not pausa: put(piatto(),t+B/2,.10,.3); 
    if pieno: put(piatto(),t+B/4,.05,-.4); put(piatto(),t+3*B/4,.05,.5)
    t+=B; k+=1
i=0; t=4.0
while t<75.2:
    ns=ACC[int(max(0,t)/6.4)%4]; put(corda(ns[1:][[0,2,1,3,2,1,3,0][i%8]]+12),t,.050 if t<44.8 else .065,[-.5,.5,-.2,.3][i%4]); t+=B/2; i+=1
# effetti
def legno_(f=150,d=.35): t=tt(d); return (np.sin(2*np.pi*f*t)*np.exp(-t*24)+.6*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*42)+.5*fil(rng.normal(size=len(t)),500,2600)*np.exp(-t*75))
def soffio(d,a=400,b=3000): t=tt(d); return fil(rng.normal(size=len(t)),a,b)*np.sin(np.pi*np.clip(t/d,0,1))**2
def sega(d): t=tt(d); return fil(rng.normal(size=len(t))*(.6+.4*np.sin(2*np.pi*95*t)),1800,6500)*np.sin(np.pi*t/d)**.5
def scatto(): t=tt(.06); return fil(rng.normal(size=len(t)),2500,9000)*np.exp(-t*110)
for j in range(10): put(sega(1.6),3.2+.16*j,.028,-.8+.17*j)
for j in range(8): put(soffio(1.3),7.5+.16*j,.05,-.6+.17*j); put(legno_(170+9*j),9.05+.16*j,.24,-.6+.17*j)
put(soffio(4.2,200,1500),13.6,.10); put(legno_(95,.5),17.65,.60); put(legno_(140),17.72,.35)
for a,f,g in((19.3,110,.5),(32.4,105,.55),(30.9,150,.38)): put(soffio(.9),a-.9,.08); put(legno_(f,.45),a,g)
for j in range(3): put(scatto(),22.0+.1*j,.35); put(scatto(),22.35+.1*j,.35)
for j in range(4): put(soffio(.5,300,1200),24.4+.25*j,.07); put(legno_(120),24.95+.25*j,.16); put(soffio(.8,200,900),26.0+.75*j,.12)
for a in(34.5,35.6,54.9): put(legno_(130),a,.35); put(scatto(),a,.2)
put(soffio(1.2),40.0,.10); put(sega(2.8),41.8,.045); put(soffio(1.8,900,5000),44.8,.06); put(soffio(3.7,250,1400),46.6,.11)
t=tt(3.2); put(np.sin(2*np.pi*np.cumsum(20*10**(np.clip(t/1.9,0,1)*.9))/R*2)*np.clip(t*3,0,1)*np.clip((1.95-t)*6,0,1),36.55,.07); t=tt(.9); put((np.sin(2*np.pi*880*t)+.5*np.sin(2*np.pi*1320*t))*np.exp(-t*5),38.45,.08)
for j in range(4): put(legno_(210,.2),52.0+.1*j,.16)
put(legno_(150),52.9,.28); put(soffio(1.6),55.5,.09); put(legno_(72,.6),57.05,.75)
for j in range(8): put(scatto(),57.95+.17*j,.30,(-1)**j*.4)
put(legno_(230),61.2,.30); [put(scatto(),62.1+.14*j,.26,(-1)**j*.4) for j in range(6)]
put(soffio(2.6,300,4000),63.4,.14); put(soffio(1.5,300,3000),69.1,.10)
n=int(1.9*R); ir=rng.normal(size=(n,2))*np.exp(-np.arange(n)/R*3.6)[:,None]; ir=np.c_[fil(ir[:,0],4500),fil(ir[:,1],4500)]; ir/=np.sqrt((ir**2).sum(0)); hp=lambda x:x-fil(x,180,k=1)
wet=np.c_[[fftconvolve(hp(L[:,c]),ir[:,c])[:len(L)] for c in(0,1)]].T; X=(L+.22*wet)[:N]; X=np.tanh(X/np.percentile(abs(X),99.93)*.95)*.84; tm=np.arange(N)/R; X*=(np.clip(tm/.5,0,1)*np.clip((T-tm)/2.2,0,1))[:,None]
wavfile.write("LAVORO/film/audio.wav",R,(X*32767).astype(np.int16)); print("picco",abs(X).max().round(3)); print("rms per 6 s (dB)",[round(20*np.log10(np.sqrt((X[i*R:(i+6)*R]**2).mean())+1e-9),1) for i in range(0,78,6)])
