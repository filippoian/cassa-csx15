import * as T from 'three';
import {Visore} from './visore.js';
const LEGNO=/^(Guscio|Schienale|Frontale|Assorb|Griglia|Maniglia|Piedini|Presa)/;
export class Online extends Visore{
  mappa(){this.mp={visible:false}} aria(){this.ap={visible:false};this.s.mov=false}
  prepara(){this.modo='completa';this.asse='x';this.q=0;this.vetro=false;this.gr=true;this.s.mov=false;
    this.pav=this.S.children.find(c=>c.material&&c.material.isShadowMaterial);
    for(const n in this.parti)for(const m of this.parti[n]){if(!m.userData.b&&!m.isInstancedMesh){const b=new T.Mesh(m.geometry,new T.MeshBasicMaterial({color:/Maniglia/.test(n)?0x4a4a4e:0x3a3a3e,side:T.BackSide}));m.userData.b=b;m.add(b)}
      if(m.userData.b)m.userData.b.material.clippingPlanes=[this.piano];if(/^Assorb/.test(n))for(const M of [m.material,m.userData.b&&m.userData.b.material])if(M){M.polygonOffset=true;M.polygonOffsetFactor=-2;M.polygonOffsetUnits=-8}m.userData.op=m.material.opacity}
    this.agg()}
  // q: 0 = intera, 1 = tutta tagliata
  agg(){if(!this.modo)return;const solo=this.modo==='altoparlante',E=solo?{x:[.199,-.199],y:[.004,.2],z:[.5205,.1245]}:{x:[.246,-.246],y:[-.004,.497],z:[.612,-.006]},[a,b]=E[this.asse],c=a+(b-a)*this.q,on=this.q>0;
    const P=this.asse==='x'?new T.Plane(new T.Vector3(-1,0,0),c):this.asse==='y'?new T.Plane(new T.Vector3(0,1,0),-c):new T.Plane(new T.Vector3(0,0,-1),c);this.G.updateWorldMatrix(true,false);this.piano.copy(P).applyMatrix4(this.G.matrixWorld);
    for(const n in this.parti)for(const m of this.parti[n]){const A=/^A_/.test(n),v=this.vetro&&!solo&&LEGNO.test(n);m.visible=solo?A:!(A&&this.modo==='vuota')&&!(n==='Griglia'&&(!this.gr||this.modo==='vuota'));
      const M=m.material,cp=on?[this.piano]:null;if(!!M.clippingPlanes!==on||M.transparent!==v)M.needsUpdate=true;M.clippingPlanes=cp;M.transparent=v;M.opacity=v?(n==='Griglia'?.1:/Assorb/.test(n)?.1:.17):1;M.depthWrite=!v;m.renderOrder=v?2:0;m.castShadow=!v&&!on;if(m.userData.b)m.userData.b.visible=on&&!v}
    if(this.pav)this.pav.position.y=solo?.118:0;this.sporco=true}
  tocca(e){const b=this.r.domElement.getBoundingClientRect(),R=this.rc||(this.rc=new T.Raycaster());R.setFromCamera(new T.Vector2((e.clientX-b.left)/b.width*2-1,1-(e.clientY-b.top)/b.height*2),this.cam);const L=[];for(const n in this.parti)for(const m of this.parti[n])if(m.visible&&!m.material.transparent)L.push(m);
    const h=R.intersectObjects(L,false).find(h=>!this.q||this.piano.distanceToPoint(h.point)>=-.0005);this.scegli(h?h.object.name:null)}
  guarda(v){this.misura();const solo=this.modo==='altoparlante',t=solo?[0,.32,-.1]:[0,.3,-.25],d=(solo?{fronte:[.3,.2,.95],retro:[.45,.3,-.95],fianco:[1,.12,.12],alto:[.05,1,.3]}:{fronte:[.84,.34,1.36],retro:[-.85,.38,-1.3],fianco:[1.55,.3,.35],alto:[.3,1.6,.45]})[v],k=(solo?.58:.86)/(2*Math.tan(this.cam.fov*Math.PI/360)*Math.min(this.cam.aspect,1))/Math.hypot(...d);this.va=new T.Vector3(t[0]+d[0]*k,t[1]+d[1]*k,t[2]+d[2]*k);this.vt=new T.Vector3(...t)}
}
