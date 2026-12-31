/* Browser adaptations of Shane Gilbertie's original Python models.
 * N-body: nbody_core.py + bodies_velocity_verlet.py, G=1 and epsilon=1.
 * Pendulum: pendulum/model.py, mass matrix solved directly; browser RK4 instead of DOP853.
 */
  const G = 1, EPS = 1;
  function acceleration(bodies) {
    const a = bodies.map(() => [0,0,0]);
    for (let i=0;i<bodies.length;i++) for (let j=i+1;j<bodies.length;j++) {
      const d = bodies[j].r.map((v,k)=>v-bodies[i].r[k]);
      const f = G / Math.pow(d.reduce((s,v)=>s+v*v, EPS*EPS),1.5);
      for(let k=0;k<3;k++) {a[i][k]+=f*bodies[j].m*d[k];a[j][k]-=f*bodies[i].m*d[k];}
    }
    return a;
  }
  function verlet(b,h) {
    let a=acceleration(b);
    b.forEach((q,i)=>{for(let k=0;k<3;k++){q.v[k]+=h*a[i][k]/2;q.r[k]+=h*q.v[k];}});
    a=acceleration(b);
    b.forEach((q,i)=>{for(let k=0;k<3;k++)q.v[k]+=h*a[i][k]/2;});
    return b;
  }
  function nbodyEnergy(b) {
    let e=0;
    b.forEach((q,i)=>{ e+=q.m*q.v.reduce((s,v)=>s+v*v,0)/2;
      for(let j=i+1;j<b.length;j++)e-=G*q.m*b[j].m/Math.sqrt(q.r.reduce((s,v,k)=>s+(v-b[j].r[k])**2,EPS*EPS));});
    return e;
  }
  function pendulumTerms(theta,omega,m,l,g=9.81) {
    const n=m.length, M=Array(n);let total=0;
    for(let i=n-1;i>=0;i--)M[i]=total+=m[i];
    const A=Array.from({length:n},()=>Array(n)), V=Array(n).fill(0), grav=Array(n);
    for(let i=0;i<n;i++){
      grav[i]=M[i]*g*l[i]*Math.sin(theta[i]);
      for(let j=0;j<n;j++){
        const c=M[Math.max(i,j)]*l[i]*l[j], d=theta[i]-theta[j];
        A[i][j]=c*Math.cos(d);V[i]+=c*omega[j]**2*Math.sin(d);
      }
    }
    return {A,V,grav,M};
  }
  // Gaussian elimination with partial pivoting, rather than explicitly inverting A.
  function solve(A,b) {
    const n=b.length, a=A.map((r,i)=>[...r,b[i]]);
    for(let k=0;k<n;k++){
      let p=k;for(let i=k+1;i<n;i++)if(Math.abs(a[i][k])>Math.abs(a[p][k]))p=i;
      [a[k],a[p]]=[a[p],a[k]];
      if(Math.abs(a[k][k])<1e-14)throw Error('Singular mass matrix');
      for(let i=k+1;i<n;i++){const f=a[i][k]/a[k][k];for(let j=k;j<=n;j++)a[i][j]-=f*a[k][j];}
    }
    const x=Array(n);
    for(let i=n-1;i>=0;i--){let s=a[i][n];for(let j=i+1;j<n;j++)s-=a[i][j]*x[j];x[i]=s/a[i][i];}
    return x;
  }
  function pendulumRhs(y,m,l,g=9.81) {
    const n=m.length, theta=y.slice(0,n), omega=y.slice(n), {A,V,grav}=pendulumTerms(theta,omega,m,l,g);
    return omega.concat(solve(A,V.map((v,i)=>-v-grav[i])));
  }
  function rk4(y,h,f) {
    const k1=f(y), k2=f(y.map((v,i)=>v+h*k1[i]/2)), k3=f(y.map((v,i)=>v+h*k2[i]/2)), k4=f(y.map((v,i)=>v+h*k3[i]));
    return y.map((v,i)=>v+h*(k1[i]+2*k2[i]+2*k3[i]+k4[i])/6);
  }
  function pendulumEnergy(y,m,l,g=9.81) {
    const n=m.length,t=y.slice(0,n),w=y.slice(n),{A,M}=pendulumTerms(t,w,m,l,g);
    let e=0;for(let i=0;i<n;i++){e-=M[i]*g*l[i]*Math.cos(t[i]);for(let j=0;j<n;j++)e+=w[i]*A[i][j]*w[j]/2;}return e;
  }
  function pendulumPositions(theta,l) {
    const p=[[0,0]];for(let i=0;i<l.length;i++)p.push([p[i][0]+l[i]*Math.sin(theta[i]),p[i][1]+l[i]*Math.cos(theta[i])]);return p;
  }

export {acceleration,verlet,nbodyEnergy,pendulumTerms,pendulumRhs,rk4,pendulumEnergy,pendulumPositions};
