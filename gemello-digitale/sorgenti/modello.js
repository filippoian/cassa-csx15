"use strict";
const RHO=1.204,C0=343.4,S0=.0303,CORR=[[20.0, 40.0, 45.0, 50.0, 55.0, 60.0, 70.0, 80.0, 90.0, 100.0, 115.0, 130.0, 145.0, 160.0, 180.0, 200.0, 225.0, 250.0, 275.0, 300.0], [0.72, 0.72, 0.72, 0.77, 0.85, 0.92, 1.11, 1.17, 1.23, 1.24, 1.39, 1.6, 1.84, 2.1, 2.28, 2.39, 2.42, 2.43, 2.6, 2.36]];
const BASE={vol:73,mens:233,Fs:57,Re:6.2,Mms:87,Bl:18,Qms:5.8,Sd:876,Le:.95,Xmax:3.5,Vamp:28,hp:42,g1:1.5,g2:-6,g3:-3.5,tc:0};
const cx=(r,i=0)=>[r,i],add=(a,b)=>[a[0]+b[0],a[1]+b[1]],mul=(a,b)=>[a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0]],inv=a=>{const n=a[0]*a[0]+a[1]*a[1];return[a[0]/n,-a[1]/n]},div=(a,b)=>mul(a,inv(b)),abs=a=>Math.hypot(a[0],a[1]),sc=(a,k)=>[a[0]*k,a[1]*k];
const interp=(x,X,Y)=>{if(x<=X[0])return Y[0];const n=X.length;if(x>=X[n-1])return Y[n-1];let i=1;while(X[i]<x)i++;const t=(x-X[i-1])/(X[i]-X[i-1]);return Y[i-1]+t*(Y[i]-Y[i-1])};
const VEQ=.0784/73; // litri netti -> volume equivalente visto dall'altoparlante (m3)
const leff=m=>.030300*C0*C0/(.0784*(2*Math.PI*50)**2)+1.145*(m/233*230-230)/1000;
const accordo=(vol,mens,k=1)=>Math.sqrt(k*S0*C0*C0/(vol*VEQ*Math.max(leff(mens),.05)))/2/Math.PI;
const mensPer=(vol,fb,k=1)=>((k*S0*C0*C0/(vol*VEQ*(2*Math.PI*fb)**2)-leff(233))/1.145*1000+230)*233/230;
function driver(p){const w=2*Math.PI*p.Fs,Mms=p.Mms/1000,Sd=p.Sd/1e4,Cms=1/(w*w*Mms),Rms=w*Mms/p.Qms,Qes=w*Mms*p.Re/p.Bl**2,Vas=RHO*C0*C0*Sd*Sd*Cms;return{Mms,Sd,Cms,Rms,Qes,Qts:Qes*p.Qms/(Qes+p.Qms),Vas,Bl:p.Bl,Re:p.Re,Le:p.Le/1000,Xmax:p.Xmax/1000}}
function Ze(d,w,tc=0){const r=12*Math.sqrt(w/6283),y=add(inv([0,w*d.Le]),[1/r,0]);return add([d.Re*(1+.0039*tc),0],inv(y))}
function punto(d,f,Vb,Fb,V,tc=0,iters=25){ // un tono alla frequenza f, V efficaci ai morsetti
  const w=2*Math.PI*f,s=[0,w],Cab=Vb/(RHO*C0*C0),wb=2*Math.PI*Fb,Map=1/(wb*wb*Cab),ze=Ze(d,w,tc),QL=12;let up=0,v,P,Up,Zm;
  for(let i=0;i<iters;i++){const R=.5*RHO*1.2*up*.85/S0,Zp=[R,w*Map],Y=add(add([wb*Cab/QL,w*Cab],inv(Zp)),[0,0]),Zab=inv(Y);
    Zm=add([d.Rms,w*d.Mms-1/(w*d.Cms)],sc(Zab,d.Sd*d.Sd));v=div([V*d.Bl,0],add(mul(ze,Zm),[d.Bl**2,0]));P=mul(sc(v,d.Sd),Zab);Up=div(P,Zp);up=.5*up+.5*abs(Up)*Math.SQRT2/S0}
  const Q=add(sc(v,d.Sd),add(sc(Up,-1),sc(P,-wb*Cab/QL)));
  return{vc:v,Up,spl:20*Math.log10(RHO*w*abs(Q)/2/Math.PI/2e-5+1e-9),x:abs(v)/w*Math.SQRT2,u:up,Z:abs(add(ze,div([d.Bl**2,0],Zm)))}}
const corr=f=>interp(f,CORR[0],CORR[1]);
function passaalto(f,f0){if(!f0)return 1;const x=f/f0,a=1-x*x;return x**4/(Math.hypot(a,.7654*x)*Math.hypot(a,1.8478*x))}
function peq(f,f0,g,Q){const A=10**(g/40),x=f/f0,a=1-x*x;return Math.hypot(a,x*A/Q)/Math.hypot(a,x/A/Q)}
const filtri=(f,p)=>passaalto(f,p.hp)*peq(f,51,p.g1,2)*peq(f,130,p.g2,.5)*peq(f,350,p.g3,1.5);
const griglia=(a,b,n)=>Array.from({length:n},(_,i)=>a*(b/a)**(i/(n-1)));
const FQ=griglia(25,300,150);
function massimo(d,f,Vb,Fb,Vmax,tc,it=12){let V=Vmax,r;for(let i=0;i<it;i++){r=punto(d,f,Vb,Fb,V,tc,i<it-1?8:25);V=Math.min(Vmax,V*Math.min(1.5,d.Xmax/r.x))}r=punto(d,f,Vb,Fb,V,tc);return{spl:r.spl+corr(f),V,u:r.u}}
function calcola(p,F=FQ,k=1){const d=driver(p),Vb=p.vol*VEQ,Fb=p.fb||accordo(p.vol,p.mens,k),o={F,Fb,d,nudo:[],filt:[],max:[],x:[],u:[],Z:[]};
  for(const f of F){const r=punto(d,f,Vb,Fb,2.83,p.tc),h=filtri(f,p),hp=passaalto(f,p.hp),q=punto(d,f,Vb,Fb,Math.max(p.Vamp*hp,1e-3),p.tc),m=massimo(d,f,Vb,Fb,p.Vamp,p.tc);
    o.nudo.push(r.spl+corr(f));o.filt.push(r.spl+corr(f)+20*Math.log10(h));o.Z.push(r.Z);o.x.push(q.x*1000);o.u.push(q.u);o.max.push(m.spl)}
  return o}
function sotto(F,Y,rif,dB){for(let i=F.length-1;i>0;i--)if(F[i]<90&&Y[i-1]<rif-dB&&Y[i]>=rif-dB)return F[i-1]*(F[i]/F[i-1])**((rif-dB-Y[i-1])/(Y[i]-Y[i-1]));return NaN}
function media(F,Y,a,b){let s=0,n=0;F.forEach((f,i)=>{if(f>=a&&f<=b){s+=Y[i];n++}});return s/n}
function sintesi(o,p){const liv=media(o.F,o.filt,70,280)-1.05,at=(f,Y)=>interp(f,o.F,Y);let Vl=1e9,fl=0;const Vb=p.vol*VEQ;
  for(const f of griglia(45,200,60)){const hp=passaalto(f,p.hp);let V=30;for(let i=0;i<8;i++){const r=punto(o.d,f,Vb,o.Fb,V*hp,p.tc,12);V*=o.d.Xmax/r.x}if(V<Vl){Vl=V;fl=f}}
  let xm=0,um=0,Zm=1e9;o.F.forEach((f,i)=>{if(f>=45){xm=Math.max(xm,o.x[i]);Zm=Math.min(Zm,o.Z[i])}});for(const f of griglia(35,80,30))um=Math.max(um,punto(o.d,f,Vb,o.Fb,p.Vamp,p.tc).u);
  return{fb:o.Fb,liv,f3:sotto(o.F,o.filt,liv,3),f6:sotto(o.F,o.filt,liv,6),m50:at(50,o.max),m60:at(60,o.max),m100:at(100,o.max),xm,um,Zm,Vl,fl,Qts:o.d.Qts,Vas:o.d.Vas*1000}}
// parametri dall'impedenza in aria libera, piu' la risonanza con massa aggiunta
function daImpedenza({Re,Fs,Zmax,f1,f2,M,FsM}){const r0=Zmax/Re,Qms=Fs*Math.sqrt(r0)/(f2-f1),Qes=Qms/(r0-1),Mms=M/((Fs/FsM)**2-1),Bl=Math.sqrt(2*Math.PI*Fs*Mms/1000*Re/Qes);return{Re,Fs,Qms,Qes,Qts:Qes*Qms/(Qes+Qms),Mms,Bl}}
function leggiFile(t){const o=[];for(let l of t.split(/\r?\n/)){l=l.trim();if(!l||/^[*#;"A-Za-z]/.test(l))continue;let c=/[;\t]/.test(l)?l.split(/[;\t]+/):/\s/.test(l)?l.split(/\s+/):l.split(",");c=c.map(q=>+q.trim().replace(/,$/,"").replace(",","."));if(c.length>1&&isFinite(c[0])&&isFinite(c[1])&&c[0]>0&&c[1]>0)o.push([c[0],c[1]])}return o.sort((a,b)=>a[0]-b[0])}
function picco(c,a,b){let m=null;c.forEach((q,i)=>{if(q[0]>=a&&q[0]<=b&&(!m||q[1]>c[m][1]))m=i});return m}
function vertice(c,i){if(i<=0||i>=c.length-1)return c[i];const[x0,y0]=[Math.log(c[i-1][0]),c[i-1][1]],[x1,y1]=[Math.log(c[i][0]),c[i][1]],[x2,y2]=[Math.log(c[i+1][0]),c[i+1][1]],D=(x0-x1)*(x0-x2)*(x1-x2),A=(x2*(y1-y0)+x1*(y0-y2)+x0*(y2-y1))/D,B=(x2*x2*(y0-y1)+x1*x1*(y2-y0)+x0*x0*(y1-y2))/D;if(!A)return c[i];const x=-B/2/A;return[Math.exp(x),A*x*x+B*x+(x1*x2*(x1-x2)*y0+x2*x0*(x2-x0)*y1+x0*x1*(x0-x1)*y2)/D]}
function ariaLibera(c,Re){const i=picco(c,20,150);if(i===null)return null;const[Fs,Zmax]=vertice(c,i),z=Math.sqrt(Re*Zmax);let f1,f2;for(let j=i;j>0;j--)if(c[j-1][1]<z){const[a,b]=[c[j-1],c[j]];f1=a[0]+(b[0]-a[0])*(z-a[1])/(b[1]-a[1]);break}for(let j=i;j<c.length-1;j++)if(c[j+1][1]<z){const[a,b]=[c[j],c[j+1]];f2=a[0]+(b[0]-a[0])*(z-a[1])/(b[1]-a[1]);break}return f1&&f2?{Fs,Zmax,f1,f2}:null}
function minimoReflex(c){ // minimo tra i due picchi
  const pk=[];for(let i=2;i<c.length-2;i++)if(c[i][0]>15&&c[i][0]<160&&c[i][1]>=c[i-1][1]&&c[i][1]>c[i+1][1]&&c[i][1]>=c[i-2][1]&&c[i][1]>c[i+2][1])pk.push(i);if(pk.length<2)return null;pk.sort((a,b)=>c[b][1]-c[a][1]);const[a,b]=[Math.min(pk[0],pk[1]),Math.max(pk[0],pk[1])];let m=a;for(let i=a;i<=b;i++)if(c[i][1]<c[m][1])m=i;return m>a&&m<b?vertice(c.map(q=>[q[0],-q[1]]),m)[0]:null}
