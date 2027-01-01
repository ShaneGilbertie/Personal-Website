// Independent, testable idealized models. Use GeV, metres, c=1 for collider kinematics.
export const PROTON_MASS = 0.9382720813;
export const PION_MASS = 0.13957039;
export const K = 0.299792458;
export const MU0 = 4 * Math.PI * 1e-7;
export function randomGenerator(seed) {
  let s=seed>>>0;
  return () => { s=(s+0x6d2b79f5)|0; let t=Math.imul(s^(s>>>15),1|s); t^=t+Math.imul(t^(t>>>7),61|t); return ((t^(t>>>14))>>>0)/4294967296; };
}
const norm = v => Math.hypot(...v);
const unit = v => {const n=norm(v)||1;return v.map(x=>x/n)};
export function collisionEvent({seed=1,pionPairs=24,energy=56}={}) {
  const r=randomGenerator(seed);
  const normal=()=>Math.sqrt(-2*Math.log(Math.max(1e-12,r())))*Math.cos(2*Math.PI*r());
  const masses=[PROTON_MASS,PROTON_MASS,...Array(2*pionPairs).fill(PION_MASS)];
  const charge=[1,1,...Array.from({length:2*pionPairs},(_,i)=>i%2? -1:1)];
  for(let i=charge.length-1;i>2;i--){const j=2+Math.floor(r()*(i-1));[charge[i],charge[j]]=[charge[j],charge[i]]}
  const raw=[];
  for(const sign of [-1,1]) raw.push(unit([sign,.12*normal(),.12*normal()]).map(x=>x*(2+2.2*r())));
  const jet=unit([1,.18*normal(),.25*normal()]);
  for(let i=0;i<2*pionPairs;i++){
    const sign=r()>.5?1:-1;
    const direction=unit(i%3?jet.map(x=>sign*x+.30*normal()):[normal(),normal(),normal()]);
    const size=Math.max(.09,Math.min(4.6,Math.exp(-.25+.88*normal())));
    raw.push(direction.map(x=>x*size));
  }
  const mean=[0,1,2].map(j=>raw.reduce((sum,p)=>sum+p[j],0)/raw.length);
  const centered=raw.map(p=>p.map((x,j)=>x-mean[j]));
  const eAt=s=>centered.reduce((total,p,j)=>total+Math.hypot(masses[j],s*norm(p)),0);
  if(energy<=masses.reduce((a,b)=>a+b,0))throw new RangeError("Insufficient collision energy");
  let lo=0,hi=1;while(eAt(hi)<energy)hi*=2;
  for(let k=0;k<80;k++){const m=(lo+hi)/2;if(eAt(m)<energy)lo=m;else hi=m;}
  const scale=(lo+hi)/2;
  return {incomingMomentum:Math.sqrt((energy/2)**2-PROTON_MASS**2),energy, particles:centered.map((p,j)=>{
    const momentum=p.map(x=>x*scale);return {p:momentum,E:Math.hypot(masses[j],norm(momentum)),charge:charge[j],mass:masses[j]};
  })};
}
export function trackPosition(particle,ct,field) {
  const {p,E,charge}=particle;
  const [vx,vy,vz]=p.map(x=>x/E);
  const omega=-K*charge*field/E;
  if(Math.abs(omega)<1e-10)return [vx*ct,vy*ct,vz*ct];
  const a=omega*ct,s=Math.sin(a),c=Math.cos(a);
  return [vx*ct,(vy*s+vz*(c-1))/omega,(vy*(1-c)+vz*s)/omega];
}
// Point magnetic dipole and an ideal coaxial coil of thin circular turns.
export const COIL_RADIUS=.86;
export const COIL_HALF_LENGTH=1.65;
export const TRAVEL=3.85;
export const R=2.2,L=.12;
export function linkedFlux(x,turns,moment,radius=COIL_RADIUS) {
  let flux=0;
  for(let j=0;j<turns;j++){
    const d=-COIL_HALF_LENGTH+2*COIL_HALF_LENGTH*j/(turns-1)-x;
    flux+=MU0*moment*radius*radius/(2*(radius*radius+d*d)**1.5);
  }return flux;
}
export function inducedEMF(x,v,turns,moment,radius=COIL_RADIUS) {
  let derivative=0;
  for(let j=0;j<turns;j++){
    const d=-COIL_HALF_LENGTH+2*COIL_HALF_LENGTH*j/(turns-1)-x;
    derivative+=3*MU0*moment*radius*radius*d/(2*(radius*radius+d*d)**2.5);
  }return -derivative*v;
}
export function stepRL(current,emf,dt) {
  const a=Math.exp(-R*dt/L);
  return a*current+(1-a)*emf/R;
}
