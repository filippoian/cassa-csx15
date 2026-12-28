# texture ripetibili della moquette (colore + normali)
import numpy as np; from PIL import Image
n=1024; rng=np.random.default_rng(5); H=np.zeros((n,n),np.float32)
k=52000; x,y=rng.random(k)*n,rng.random(k)*n; a=rng.random(k)*2*np.pi; L=rng.uniform(18,48,k); cu=rng.normal(0,.03,k); h=rng.uniform(.3,1,k)
for t in np.linspace(0,1,64):
    b=a+cu*L*t; px=(x+np.cos(b)*L*t).astype(int)%n; py=(y+np.sin(b)*L*t).astype(int)%n; np.maximum.at(H,(py,px),(h*(1-(2*t-1)**4)).astype(np.float32))
f=np.fft.fft2(H); w=np.fft.fftfreq(n); g=np.exp(-2*(np.pi*1.1)**2*(w[:,None]**2+w[None]**2)); H=np.fft.ifft2(f*g).real; H=(H-H.min())/np.ptp(H)
dx=(np.roll(H,-1,1)-np.roll(H,1,1))*3; dy=(np.roll(H,-1,0)-np.roll(H,1,0))*3; N=np.dstack([-dx,dy,np.ones_like(H)]); N/=np.linalg.norm(N,axis=2)[...,None]; Image.fromarray(((N*.5+.5)*255).round().astype(np.uint8)).save("moq_n.png")
c=30+34*np.clip((H-H.mean())/H.std()*.35+.5,0,1); Image.fromarray(np.dstack([c,c,c*1.03]).clip(0,255).astype(np.uint8)).save("moq_c.png")
