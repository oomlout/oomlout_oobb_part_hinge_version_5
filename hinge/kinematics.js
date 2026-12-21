// Plan view in millimetres. +x points into the frame and +y towards the room.
const rad = Math.PI / 180;
const add = ([x,y],[a,b]) => [x+a,y+b];
const sub = ([x,y],[a,b]) => [x-a,y-b];
const mul = ([x,y],s) => [x*s,y*s];
const norm = v => Math.hypot(...v);
const angle = ([x,y]) => Math.atan2(y,x)/rad;
const rot = ([x,y],a) => [x*Math.cos(a*rad)-y*Math.sin(a*rad),x*Math.sin(a*rad)+y*Math.cos(a*rad)];
const clamp = (x,a,b) => Math.max(a,Math.min(b,x));
const round = (x,n=3) => Number(x.toFixed(n));
const at = (p,a,x,y) => add(p,rot([x,y],a));

function pose(m,u) {
  // u is the clockwise deflection from DB to CD. BC follows by cosine rule.
  const A = [0,0], B = [0,m.AB];
  const diagonal = add([m.BD,0], rot([m.CD,0],u));
  const y = (m.AC**2 + m.AB**2 - norm(diagonal)**2)/(2*m.AB);
  if (Math.abs(y) >= m.AC) return null;
  const C = [-Math.sqrt(m.AC**2-y*y),y];
  const a = angle(sub(C,B))-angle(diagonal);
  const D = at(B,a,m.BD,0);
  const E = at(D,a-m.turn4,m.DE,0);
  const G = at(D,a+u+180+m.turn5,m.DG,0);
  // F is the intersection of the door and return-link circles on the guide's branch.
  const dist = norm(sub(E,G));
  if (dist >= m.FG+m.EF || dist <= Math.abs(m.FG-m.EF)) return null;
  const x = (dist**2+m.FG**2-m.EF**2)/(2*dist);
  const F = at(G,angle(sub(E,G)),x,-Math.sqrt(m.FG**2-x*x));
  const deg = -angle(sub(G,F));
  const corner = at(G,-deg,m.edge,m.door+m.panel);
  return {A,B,C,D,E,F,G,deg,u,corner,gap:m.frame-corner[0]};
}

function sweep(m) {
  // Isolate increasing, connected portions before inversion. Never jump a toggle.
  let best = null, start = null, prev = null;
  for (let i=0; i<=1800; ++i) {
    const p = pose(m,i/10);
    if (!p || !prev || p.deg <= prev.deg || p.deg-prev.deg>180) start=p;
    if (p && start) {
      const lo = Math.max(0,start.deg), hi = Math.min(90,p.deg);
      if (hi>lo && (!best || hi-lo>best.hi-best.lo)) best={lo,hi,left:start.u,right:p.u};
    }
    prev=p;
  }
  if (!best) return null;
  const {lo,hi,left,right}=best;
  function get(deg) {
    let a=left, b=right;
    deg=clamp(deg,lo,hi);
    for(let i=0;i<32;i++) {
      const mid=(a+b)/2;
      if(pose(m,mid).deg<deg) a=mid;
      else b=mid;
    }
    return pose(m,(a+b)/2);
  }
  const samples=Array.from({length:181},(_,i)=>get(lo+(hi-lo)*i/180));
  const worst=samples.reduce((a,b)=>a.gap<b.gap?a:b);
  return {lo,hi,get,samples,worst,full:lo===0 && hi===90};
}

function plateLayout(m,name='AB') {
  const w=m.columns*m.pitch-m.trim, h=m.rows*m.pitch-m.trim;
  const band=m.lower+m.upper+m.spacerHeight;
  const holes=[],small=[],corners=[];
  // Locate the end nearest the hinge edge first. Keep the unused row uninterrupted.
  const end=w/2-m.inset, pins=[end-m[name],end];
  const radius=name==="AB"?m.pegRadius:m.innerR,mid=(m.lower-m.upper)/2;
  const low=name==='AB'?mid-m.forkGap/2-m.guideDepth:mid-m.layer/2;
  const high=name==='AB'?mid+m.forkGap/2+m.pegBossDepth:low+m.layer;
  for(let j=0;j<=2*m.rows-2;j++)for(let i=0;i<=2*m.columns-2;i++){
    const x=(i-m.columns+1)*m.pitch/2,y=(j-m.rows+1)*m.pitch/2;
    const major=i%2===0&&j%2===0;
    const r=(major?m.bore:(j===0||j===2*m.rows-2)?m.head:m.small)/2;
    if(pins.some(u=>Math.hypot(Math.max(0,Math.abs(x-u)-radius),Math.max(0,y-high,low-y))<r+m.web-1e-6))continue;
    (major?holes:small).push([x,y]);
    if(major&&Math.abs(x)===(m.columns-1)*m.pitch/2&&Math.abs(y)===(m.rows-1)*m.pitch/2)corners.push([x,y]);
  }
  const mounting=small.filter(([x,y])=>Math.abs(y)===(m.rows-1)*m.pitch/2);
  return {w,h,holes,small,corners,mounting,band,pins,radius,low,high};
}

function armModel(cfg,m,name) {
  const pins=[[0,0],[m[name.slice(0,2)],0]];
  if(name.length===3)pins.push(at(pins[1],name==='BDE'?-m.turn4:m.turn5,m[name.slice(1)],0));
  const route=[pins[0]], clamps=[];
  for(let i=1;i<pins.length;i++){
    const a=pins[i-1],b=pins[i];
    const span=name.slice(i-1,i+1);
    const bend=cfg.fabrication.bend_offsets[span];
    const direction=angle(sub(b,a));
    if(bend)route.push(at(mul(add(a,b),.5),direction,0,bend));
    // Measure each fastener from its nearest pivot so edits retain the setbacks.
    if(span==='EF')clamps.push(at(a,direction,m.eSetback,m.eOffset),at(b,direction,-m.fSetback,m.fOffset));
    if(span==='CD')clamps.push(at(a,direction,m.cSetback,m.cOffset));
    if(span==='DG')clamps.push(at(b,direction,-m.gSetback,m.gOffset));
    route.push(b);
  }
  // Branch from the end pivots so the fasteners never dictate the web path.
  if(clamps.length){
    route.unshift(clamps[0]);
    route.push(clamps[1]);
  }
  return {pins,clamps,route,r:['AC','BDE'].includes(name)?m.innerR:m.outerR};
}

function fabrication(cfg,m,s){
  const arms={};
  for(const k of ['AC','BDE','EF','CDG'])arms[k]=armModel(cfg,m,k);
  return {m,arms,AB:plateLayout(m,'AB'),FG:plateLayout(m,'FG'),samples:s.samples};
}

// Bounding rectangle of the closed hinge, in the frame coordinate system.
function closedPlan(cfg,m,s) {
  if(m.sourceProfile || s.lo>0)return null;
  const p=s.samples[0], {w}=plateLayout(m);
  const xs=[],ys=[];
  function include([x,y],r=0) {
    xs.push(x-r,x+r); ys.push(y-r,y+r);
  }
  include([m.frame,m.AB+m.inset-w]);
  include([m.frame-m.plate,m.AB+m.inset]);
  include(add(p.F,[m.FG+m.inset-w,m.door]));
  include(add(p.F,[m.FG+m.inset,m.door-m.plate]));
  for(const id of 'ABFG')include(p[id],'AB'.includes(id)?m.pegRadius:m.innerR);
  for(const id of ['AC','BDE','EF','CDG']){
    const a=angle(sub(p[id[1]],p[id[0]]));
    const link=armModel(cfg,m,id);
    for(const q of link.route)include(add(p[id[0]],rot(q,a)),m.neckR);
    for(const q of [...link.pins,...link.clamps])include(add(p[id[0]],rot(q,a)),link.r);
  }
  return [Math.max(...xs)-Math.min(...xs),Math.max(...ys)-Math.min(...ys)];
}

function checks(m,s) {
  const {w,holes,band,corners}=plateLayout(m);
  const issues=[];
  if (!s) issues.push('No motion on this branch. Undo the edit or choose a preset.');
  else {
    if(!s.full) issues.push(`Travel limited to ${round(s.lo,1)}°–${round(s.hi,1)}° on this branch.`);
    if(s.worst.gap<m.margin) issues.push(`Door gap below ${m.margin} mm near ${round(s.worst.deg,1)}°.`);
  }
  if(corners.length<4||plateLayout(m,'FG').corners.length<4||cornerGap(m)<=0)issues.push('Check Ø'+m.cornerCylinder+' corner clearance.');
  if((m.pitch-m.trim-m.bore)/2<m.web||m.pitch-m.bore-m.small<2*m.web)issues.push('Mounting hole spacing or edge web too small.');
  if(w-m.inset-Math.max(m.AB,m.FG)<m.outerR+m.web||m.inset<m.outerR+m.web)issues.push('Plate too short for lug roots.');
  if(m.inset>m.edge)issues.push('Door plate extends beyond panel edge.');
  if(Math.min(m.frame,m.door)<m.plate+m.outerR+m.margin)issues.push('Move the pivot away from the plate.');
  if(!m.sourceProfile && (m.layer>=m.spacerHeight||m.layer>=m.forkGap))issues.push('Moving link must clear the printed spacers and fork.');
  if(m.small<=m.pin || m.spacerRadius-m.small/2<m.web || m.spacerRadius>m.outerR)issues.push('Check screw fit and printed spacer wall.');
  if(m.trapAF<=m.nutAF || m.trapHeight<=m.nutHeight || m.trapAF/Math.sqrt(3)-m.outerR>-m.web)issues.push('Check nut fit and outer wall.');
  if(m.pegBossDepth-m.trapHeight-seatDepth(m)<m.web)issues.push('Too little material between the seat and nut.');
  if(m.pegLength<=m.pegBossDepth+m.forkGap || m.pegLength>=m.pegBossDepth+m.forkGap+m.guideDepth)issues.push('Check peg engagement in the lower guide.');
  if(band<=m.screwLength||band-m.screwLength>m.trapFloor+m.trapHeight-m.nutHeight)issues.push('Check screw length against stack.');
  if((m.rows-1)*m.pitch-band<=2*m.hexAF/Math.sqrt(3))issues.push('M6 nuts may bind when turned.');
  return issues;
}

function seatDepth(m) {
  return Math.max(m.headDepth*(m.headMetal-m.small)/(m.head-m.small),m.headMetalDepth*(m.headMetal-m.small)/(m.headMetal-m.pin));
}
function cornerGap(m){
  const {pins,low,high,band}=plateLayout(m);
  const x=Math.max(0,(m.columns-1)*m.pitch/2-Math.max(...pins.map(Math.abs))-m.pegRadius);
  const y=(m.rows-1)*m.pitch/2;
  return Math.min(y-band/2,Math.hypot(x,Math.max(0,y-Math.max(high,-low))))-m.cornerCylinder/2;
}

// Express each source contour relative to its first two bores. Adapt it once
// per design, keeping the shape rigid during the whole stroke.
function contours(cfg,m) {
  const out={};
  for(const key of ['3','4','5','6']){
    const names=cfg.topology[key], raw=cfg.centres_xz[names];
    const local=p=>{
      const [x,y]=rot(sub(p,raw[0]),-angle(sub(raw[1],raw[0])));
      return [x,(key==='3'||key==='4')?-y:y];
    };
    const second=local(raw[1]), len=m[names.slice(0,2)];
    const third=raw[2] && local(raw[2]);
    const target=third && rot([m[names.slice(1)],0],key==='4'?-m.turn4:m.turn5);
    out[names]=cfg.profiles_xz[key].map(p=>{
      let [x,y]=local(p);
      if(third && x>second[0]){
        const t=clamp((x-second[0])/(third[0]-second[0]),0,1);
        return add([x+len-second[0],y],mul(sub(target,sub(third,second)),t));
      }
      return [x+(len-second[0])*clamp(x/second[0],0,1),y];
    });
  }
  return out;
}

// Exact edge distances on the simplified section polygons, sampled over travel.
// Test crossings as well as vertex projections so shallow overlaps count as zero.
function polygonGap(a,b) {
  let best=Infinity;
  for(const [points,edges] of [[a,b],[b,a]]){
    for(let i=0;i<points.length;i++){
      const [x,y]=points[i], next=points[(i+1)%points.length];
      const dx=next[0]-x,dy=next[1]-y;
      let inside=false;
      for(let j=0;j<edges.length;j++){
        const v=edges[j],w=edges[(j+1)%edges.length];
        const ex=w[0]-v[0],ey=w[1]-v[1],px=x-v[0],py=y-v[1];
        if(i===0 && (v[1]>y)!==(w[1]>y) && px<ex*py/ey) inside=!inside;
        const area=ex*dy-ey*dx;
        if(points===a && area!==0){
          const t=(ey*px-ex*py)/area, u=(dy*px-dx*py)/area;
          if(t>=0 && t<=1 && u>=0 && u<=1)return 0;
        }
        const fraction=clamp((px*ex+py*ey)/(ex*ex+ey*ey||1),0,1);
        best=Math.min(best,(px-ex*fraction)**2+(py-ey*fraction)**2);
      }
      if(inside)return 0;
    }
  }
  return Math.sqrt(best);
}

function linkClearance(cfg,m,s) {
  if(!m.sourceProfile)return armClearance(cfg,m,s);
  const shapes=contours(cfg,m);
  let closest={gap:Infinity};
  for(const p of s.samples){
    const world={};
    for(const [k,poly] of Object.entries(shapes)){
      const a=angle(sub(p[k[1]],p[k[0]]));
      world[k]=poly.map(q=>add(p[k[0]],rot(q,a)));
    }
    for(const [a,b] of [['AC','BDE'],['EF','CDG']]){
      const gap=polygonGap(world[a],world[b]);
      if(gap<closest.gap)closest={gap,deg:p.deg,pair:a+' / '+b};
      if(!gap)return closest;
    }
  }
  return closest;
}


// Each rod is a line segment with round ends. A zero-length rod is a boss.
function rodGap([a,b,r],[c,d,t]){
  const cross=([x,y],[u,v])=>x*v-y*u;
  const ab=sub(b,a),cd=sub(d,c);
  function distance(p,q,v){
    const w=sub(p,q);
    const f=clamp((w[0]*v[0]+w[1]*v[1])/(v[0]**2+v[1]**2||1),0,1);
    return norm(sub(w,mul(v,f)));
  }
  if(cross(ab,sub(c,a))*cross(ab,sub(d,a))<0 && cross(cd,sub(a,c))*cross(cd,sub(b,c))<0)return -r-t;
  return Math.min(distance(a,c,cd),distance(b,c,cd),distance(c,a,ab),distance(d,a,ab))-r-t;
}
function armClearance(cfg,m,s){
  const arms=fabrication(cfg,m,s).arms;
  let closest={gap:Infinity};
  for (const [name,link] of Object.entries(arms))for(const q of link.clamps){
    if([...link.pins,...link.clamps].some(p=>p!==q && norm(sub(q,p))<2*m.trapAF/Math.sqrt(3)+m.web))
      return {gap:0,deg:0,pair:name+' clamp and nut pockets'};
  }
  for(const p of s.samples){
    const rods={};
    for(const [k,model] of Object.entries(arms)){
      const a=angle(sub(p[k[1]],p[k[0]]));
      const route=model.route.map(q=>add(p[k[0]],rot(q,a)));
      rods[k]=[...k].map(id=>[p[id],p[id],model.r]);
      for(const v of model.clamps){
        const q=add(p[k[0]],rot(v,a));
        rods[k].push([q,q,model.r]);
        (rods[k+' clamp']??=[]).push([q,q,m.spacerRadius]);
      }
      route.slice(1).forEach((q,i)=>rods[k].push([route[i],q,m.neckR]));
    }
    rods.AB=[p.A,p.B].map(q=>[q,add(q,[m.frame-m.plate,0]),m.pegRadius]);
    rods.FG=[p.F,p.G].map(q=>[q,at(q,-p.deg,0,m.door-m.plate),m.innerR]);
    const middle=['AC','BDE','FG',...Object.keys(rods).filter(k=>k.endsWith(' clamp'))];
    const pairs=[['EF','CDG'],['EF','AB'],['CDG','AB']];
    middle.forEach((a,i)=>middle.slice(i+1).forEach(b=>pairs.push([a,b])));
    for(const [a,b] of pairs){
      for(const x of rods[a])for(const y of rods[b]){
        const gap=rodGap(x,y);
        if(gap<closest.gap)closest={gap:Math.max(0,gap),deg:p.deg,pair:a+' / '+b};
        if(gap<=0)return closest;
      }
    }
  }
  return closest;
}
