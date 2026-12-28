// ---- stanza: somma dei modi di una stanza rettangolare ----
function modi(R,fmax=420){const L=[];const nx=Math.ceil(2*fmax*R.L/C0),ny=Math.ceil(2*fmax*R.W/C0),nz=Math.ceil(2*fmax*R.H/C0);for(let a=0;a<=nx;a++)for(let b=0;b<=ny;b++)for(let c=0;c<=nz;c++){const f=C0/2*Math.hypot(a/R.L,b/R.W,c/R.H);if(f<=fmax)L.push([a,b,c,f,(a?2:1)*(b?2:1)*(c?2:1)])}return L.sort((p,q)=>p[3]-q[3])}
const psi=(R,m,p)=>Math.cos(m[0]*Math.PI*p[0]/R.L)*Math.cos(m[1]*Math.PI*p[1]/R.W)*Math.cos(m[2]*Math.PI*p[2]/R.H);
// guadagno in dB rispetto alla stessa cassa a 1 m all'aperto, appoggiata a terra
function guadagno(R,M,s,r,F){const V=R.L*R.W*R.H,dl=6.91/R.T,A=M.map(m=>m[4]*psi(R,m,s)*psi(R,m,r));return F.map(f=>{const k=2*Math.PI*f/C0;let x=0,y=0;for(let i=0;i<M.length;i++){const kn=2*Math.PI*M[i][3]/C0,a=kn*kn-k*k,b=2*k*dl/C0,n=a*a+b*b;x+=A[i]*a/n;y-=A[i]*b/n}return 20*Math.log10(Math.hypot(x,y)/V*2*Math.PI+1e-6)})}
const irreg=(F,G)=>{const g=F.map((f,i)=>{let s=0,w=0;F.forEach((q,j)=>{const d=Math.log2(q/f)*4;if(Math.abs(d)<1){s+=G[j]*(1-Math.abs(d));w+=1-Math.abs(d)}});return s/w}),m=g.reduce((a,b)=>a+b)/g.length;return Math.sqrt(g.reduce((a,b)=>a+(b-m)**2,0)/g.length)};
// ---- ottimizzazioni ----
const vlim=(d,f,Vb,Fb,V,tc)=>massimo(d,f,Vb,Fb,V,tc,8).spl;
function tensioneSicura(p,k=1){const d=driver(p),Vb=p.vol*VEQ,Fb=accordo(p.vol,p.mens,k);let Vl=60;for(const f of griglia(45,200,40)){const hp=passaalto(f,p.hp);let V=30;for(let i=0;i<8;i++)V*=d.Xmax/punto(d,f,Vb,Fb,V*hp,p.tc,10).x;Vl=Math.min(Vl,V)}return Math.floor(Vl*2)/2}
function filtriAuto(p,k=1){ // guadagni che rendono piu' piatta la risposta 48-280 Hz, livello di riferimento libero
  const d=driver(p),Vb=p.vol*VEQ,Fb=accordo(p.vol,p.mens,k),F=griglia(46,280,46),N=F.map(f=>punto(d,f,Vb,Fb,2.83,p.tc,3).spl+corr(f)+20*Math.log10(passaalto(f,p.hp)));let b=[p.g1,p.g2,p.g3],best=1e9;
  const costo=g=>{const Y=F.map((f,i)=>N[i]+20*Math.log10(peq(f,51,g[0],2)*peq(f,130,g[1],.5)*peq(f,350,g[2],1.5))),m=Y.reduce((a,c)=>a+c)/Y.length;return Y.reduce((a,c)=>a+(c-m)**2,0)/Y.length+.02*Math.max(0,g[0]-2)**2+.004*(g[0]**2+g[1]**2+g[2]**2)/3};best=costo(b);
  for(let s=2;s>=.5;s/=2)for(let gira=true,n=0;gira&&n<40;n++){gira=false;for(let i=0;i<3;i++)for(const e of[-s,s]){const q=b.slice();q[i]=Math.min([6,3,3][i],Math.max([-3,-10,-8][i],q[i]+e));const c=costo(q);if(c<best-1e-6){best=c;b=q;gira=true}}}
  return{...p,g1:b[0],g2:b[1],g3:b[2]}}
const ferma=(p,k)=>{const q=filtriAuto(p,k);q.Vamp=Math.min(p.Vamp,tensioneSicura(q,k));return q};
function versoBassi(p,k=1){const fb=Math.max(40,accordo(p.vol,p.mens,k)-4);let vol=Math.min(105,Math.round(p.vol*1.18)),mens=Math.min(320,Math.round(mensPer(vol,fb,k)));return ferma({...p,vol,mens,hp:Math.max(32,Math.round(accordo(vol,mens,k)*.84))},k)}
function versoVolume(p,k=1){const vol=Math.min(100,Math.max(p.vol,80)),mens=Math.round(Math.min(320,Math.max(150,mensPer(vol,50,k)))),q={...p,vol,mens,hp:43,Vamp:60};const r=filtriAuto(q,k);r.Vamp=tensioneSicura(r,k);return r}
function versoCompatta(p,k=1){const vol=Math.max(55,Math.round(p.vol*.85)),mens=Math.round(Math.min(320,Math.max(150,mensPer(vol,50,k))));return ferma({...p,vol,mens,hp:42},k)}
// ---- ascolto ----
function dftReale(H,N){ // risposta FIR a fase lineare da modulo H(k), k=0..N/2
  const re=new Float64Array(N),im=new Float64Array(N);for(let k=0;k<=N/2;k++){const v=H[k]*(k%2?-1:1);re[k]=v;if(k&&k<N/2)re[N-k]=v}
  for(let i=1,j=0;i<N;i++){let b=N>>1;for(;j&b;b>>=1)j^=b;j^=b;if(i<j){[re[i],re[j]]=[re[j],re[i]]}}
  for(let l=2;l<=N;l<<=1){const a=2*Math.PI/l;for(let i=0;i<N;i+=l)for(let k=0;k<l/2;k++){const c=Math.cos(a*k),s=Math.sin(a*k),q=i+k+l/2,x=re[q]*c-im[q]*s,y=re[q]*s+im[q]*c;re[q]=re[i+k]-x;im[q]=im[i+k]-y;re[i+k]+=x;im[i+k]+=y}}
  return Float32Array.from({length:N},(_,i)=>re[i]/N*(.5-.5*Math.cos(2*Math.PI*i/N)))}
const fir=(f2h,sr,N=8192)=>dftReale(Array.from({length:N/2+1},(_,k)=>f2h(Math.max(k*sr/N,5))),N);
