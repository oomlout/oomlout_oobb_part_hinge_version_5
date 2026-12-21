const pt = p => p.map(x=>round(x)).join(',');
const line = points => 'M'+points.map(pt).join(' L');
const path = (d,style) => `<path d="${d}" ${style}/>`;
const rect = (x,y,w,h,style) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" ${style}/>`;
const circle = (x,y,r,style) => `<circle cx="${x}" cy="${y}" r="${r}" ${style}/>`;
const label = (x,y,text,size,style='') => `<text x="${x}" y="${y}" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif" font-weight="650" font-size="${size}" ${style}>${text}</text>`;
const wrap = (body,view,attrs='') => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${view.join(' ')}" ${attrs}>${body}</svg>`;

function scene(cfg,m,s,animated=false) {
  const {teal,black,yellow}=cfg.colors;
  const profiles=contours(cfg,m);
  const {w}=plateLayout(m);
  const frames=animated ? Array.from({length:121},(_,i)=>
    s.get(s.lo+(s.hi-s.lo)*(1-Math.cos(Math.PI*i/60))/2)) : [s.get(clamp(cfg.initial_angle,s.lo,s.hi))];
  const transforms=[];
  function move(body,position,rotation,attr=''){
    function group(inner,type,fn) {
      const id='part'+transforms.length;
      transforms.push([id,type,fn]);
      const values=frames.map(fn);
      const motion=animated ? `<animateTransform attributeName="transform" type="${type}" dur="7s" repeatCount="indefinite" values="${values.join(';')}"/>` : '';
      return `<g id="${id}" transform="${type}(${values[0]})">${motion}${inner}</g>`;
    }
    if(rotation) {
      const a0=rotation(frames[0]);
      body=group(body,'rotate',p=>round(a0+((rotation(p)-a0+540)%360-180)));
    }
    return `<g ${attr}>${group(body,'translate',p=>pt(position(p)))}</g>`;
  }
  const first=s.samples[0], last=s.samples[s.samples.length-1];
  const height=first.G[1]+m.door+m.panel;
  const panelLength=Math.max(w+16,m.FG+m.edge+27);
  const panelX=m.FG+m.edge-panelLength;
  const all=s.samples.flatMap(p=>[p.A,p.B,p.C,p.D,p.E,p.F,p.G,p.corner,
    at(p.F,-p.deg,panelX,m.door+m.panel),at(p.F,-p.deg,panelX,m.door)]);
  const left=Math.min(...all.map(p=>p[0]))-7;
  const top=Math.min(m.AB+m.inset-w-2,...all.map(p=>p[1]))-6;
  const bottom=Math.max(...all.map(p=>p[1]))+6;
  const right=Math.max(m.frame+24,...all.map(p=>p[0]+5));
  const view=[left,top,right-left,bottom-top];
  const defs=`<defs>
    <pattern id="hatch" width="2.1" height="2.1" patternUnits="userSpaceOnUse" patternTransform="rotate(38)">
      <rect width="2.1" height="2.1" fill="#e7ebe9"/><path d="M0 0V2.1" stroke="#bbc6c4" stroke-width=".32"/>
    </pattern>
    <linearGradient id="plate" x2="0" y2="1"><stop stop-color="#596666"/><stop offset="1" stop-color="${black}"/></linearGradient>
    <linearGradient id="steel" x2=".35" y2="1"><stop stop-color="white"/><stop offset="1" stop-color="#d4dedf"/></linearGradient>
    <linearGradient id="aqua" x2="0.3" y2="1"><stop stop-color="#12c8c9"/><stop offset=".48" stop-color="${teal}"/><stop offset="1" stop-color="#009399"/></linearGradient>
  </defs>`;
  let body=defs;
  const outline='stroke="#7d8e8d" stroke-width=".23"';
  const ink='fill="#415655" letter-spacing=".35"';
  const frameH=Math.max(height,m.AB/2+w/2+2);
  const frameY=Math.min(-5,m.AB+m.inset-w-1);
  body+=rect(m.frame,frameY,19,frameH-frameY,`fill="url(#hatch)" ${outline} rx=".45"`);
  body+=`<g transform="translate(${m.frame+9.5} ${(frameY+frameH)/2}) rotate(90)">`+
    rect(-7,-1.95,14,3.9,'rx=".55" fill="#e7ebe9"')+label(0,.72,'FRAME',2,ink)+'</g>';
  if(!animated){
    body+='<g class="trail">';
    for(const p of [first,last]) {
      body+=`<g transform="translate(${pt(p.F)}) rotate(${-p.deg})">`+
        rect(panelX,m.door,panelLength,m.panel,'rx=".5" fill="#819795" fill-opacity=".055" stroke="#91a5a3" stroke-width=".24" stroke-dasharray="1.2 1"')+'</g>';
    }
    body+=path(line(s.samples.map(p=>p.corner)),'stroke="#00848a" stroke-width=".37" fill="none" stroke-dasharray=".8 .8"');
    for(const p of [first,last]) body+=circle(...p.corner,.55,'fill="#00848a"');
    body+='</g>';
  }
  function mount(span,offset,fixed=false){
    const metal='fill="url(#plate)" stroke="#172929" stroke-width=".26"';
    const start=fixed?-m.inset:span+m.inset-w;
    let plate=rect(start,offset-m.plate,w,m.plate,metal+' rx=".48"');
    const r=fixed?m.pegRadius:m.innerR;
    for(const x of [0,span]) {
      plate+=path(`M${x-r} ${offset-m.plate} V0 a${r} ${r} 0 0 1 ${2*r} 0 V${offset-m.plate}Z`,metal);
    }
    plate+=path(`M${start+.65} ${offset-.55}h${w-1.3}`,'stroke="#859190" stroke-width=".18"');
    return plate;
  }
  body+=`<g data-link="AB" transform="translate(0 ${m.AB}) rotate(-90)">${mount(m.AB,m.frame,true)}</g>`;
  const door=rect(panelX,m.door,panelLength,m.panel,`fill="#d3e5e3" stroke="#709593" stroke-width=".25" rx=".5"`)+
    rect(panelX,m.door+m.panel-1,panelLength,1,'fill="#789d9c" rx=".25"')+
    label(panelX+9,m.door+m.panel/2+.65,'DOOR',2,ink)+mount(m.FG,m.door);
  body+=move(door,p=>p.F,p=>-p.deg,'data-link="FG"');
  for(const name of ['AC','BDE','EF','CDG']){
    const dark=name==='AC'||name==='BDE';
    if(!m.sourceProfile){
      const {pins,route,r,clamps}=armModel(cfg,m,name);
      pins.push(...clamps);
      const layer=(color,pad)=>path(line(route),`fill="none" stroke="${color}" stroke-linejoin="round" stroke-linecap="round" stroke-width="${2*(m.neckR+pad)}"`)+pins.map(q=>circle(...q,r+pad,`fill="${color}"`)).join('');
      const arm=layer(dark?'#142224':'#00676b',.18)+layer(dark?'#344243':teal,0)+
        clamps.map((q,i)=>circle(...q,m.headMetal/2,`class="clamp" data-end="${(name==='EF'?'ef':'cg')[i]}" fill="url(#steel)" stroke="#37484a" stroke-width=".18"`)+
          path(line(Array.from({length:6},(_,i)=>at(q,60*i,m.socketAF/Math.sqrt(3),0)))+'Z','fill="#37484a"')).join('');
      body+=move(arm,p=>p[name[0]],p=>angle(sub(p[name[1]],p[name[0]])),`data-link="${name}"`);
      continue;
    }
    const d=line(profiles[name])+'Z';
    const solid=path(d,`fill="url(#${dark?'plate':'aqua'})" stroke="${dark?'#142224':'#00676b'}" stroke-linejoin="round" stroke-width=".25"`);
    const seam=path(d,'fill="none" stroke="white" stroke-opacity=".36" stroke-width=".11"');
    body+=move(solid+seam,p=>p[name[0]],p=>angle(sub(p[name[1]],p[name[0]])),`data-link="${name}"`);
  }
  for(const key of 'ABCDEFG') {
    const r=m.sourceProfile?m.pin/2:m.head/2-.89;
    let fastener=circle(0,0,r+.89,'fill="#132a2b" stroke="#ffffff" stroke-opacity=".65" stroke-width=".12"')+
      circle(0,0,r+.54,'fill="url(#steel)" stroke="#70817e" stroke-width=".17"')+
      circle(0,0,r,'fill="none" stroke="#839795" stroke-width=".11"');
    fastener+=label(0,m.sourceProfile ? .76 : 1,key,m.sourceProfile?2.15:2.85,'class="letters" fill="#152626"');
    body+=move(fastener,p=>p[key]);
  }
  body+=move(circle(0,0,.98,`fill="${yellow}" stroke="#413911" stroke-width=".22"`),p=>p.corner,null,'class="trail"');
  const update=(root,p)=>{
    for(const [id,type,fn] of transforms) root.querySelector('#'+id).setAttribute('transform',`${type}(${fn(p)})`);
  };
  return {body,view,update};
}

function animation(cfg,m,s) {
  const {body,view}=scene(cfg,m,s,true);
  const [x,y,w,h]=view;
  const bg=rect(x,y,w,h,'fill="#fafaf7"');
  return wrap('<title>Concealed hinge · six-bar motion study</title>'+bg+body,view,`width="680" height="${Math.round(680*h/w)}"`);
}

function plates(m,cut=false){
  const {w,h}=plateLayout(m);
  const gap=cut?5:14, pad=cut?0:11;
  let body='';
  const stroke='fill="none" stroke="black" stroke-width=".1"';
  for(const [i,name] of ['AB','FG'].entries()){
    const {holes,small,corners,mounting,pins,radius,high,low,band}=plateLayout(m,name);
    body+=`<g transform="translate(${w/2+i*(w+gap)} 0)">`;
    const style=cut?stroke:'fill="#d8efee" stroke="#056769" stroke-width=".3"';
    body+=rect(-w/2,-h/2,w,h,style+` rx="${m.plateRadius}"`);
    if(!cut){
      const e=m.edgeRadius;
      body+=rect(-w/2+e,-h/2+e,w-2*e,h-2*e,`rx="${m.plateRadius-e}" fill="none" stroke="#60a7a4" stroke-width=".16"`);
      body+=label(0,-h/2-4,i?'DOOR · FG':'FRAME · AB',2.6,'fill="#183839" letter-spacing=".25"');
      body+=rect(-w/2,-band/2,w,band,'fill="#00969c" opacity=".08"');
      for(const y of [-band/2,band/2])body+=path(`M${-w/2} ${y}h${w}`,'stroke="#368788" stroke-dasharray=".9 .8" stroke-width=".2"');
      for(const [j,x] of pins.entries()){
        const pad=(a,b)=>rect(x-radius,a,radius*2,b-a,'fill="#00878b" rx=".6"');
        const mid=(m.lower-m.upper)/2;
        body+=i?pad(low,high):pad(low,mid-m.forkGap/2)+pad(mid+m.forkGap/2,high);
        body+=label(x,i?mid+1:1,name[j],3,i?'fill="white"':'fill="#173132"');
      }
      body+=label(0,h/2+4,`${holes.length} × M6   ·   ${small.length} × M3`,2.55,'fill="#183839"');
      body+=label(0,h/2+8,`R${m.plateRadius} corners · R${e} front · square back`,1.95,'fill="#405b59"');
      for(const [x,y] of corners) {
        body+=circle(x,y,m.cornerCylinder/2,'class="access" fill="#f6b93b" fill-opacity=".11" stroke="#bd7418" stroke-width=".23" stroke-dasharray=".9 .5"');
        const hex=Array.from({length:6},(_,j)=>at([x,y],j*60,m.hexAF/Math.sqrt(3),0));
        body+=path(line(hex)+'Z','class="hex" stroke="#455756" stroke-width=".26" fill="#a5b2b5"');
      }
    }
    for(const [group,d] of [[holes,m.bore],[small,m.small]]){
      for(const [x,y] of group){
        if(!cut && group===small && mounting.some(([u,v])=>u===x && v===y)){
          const socket=Array.from({length:6},(_,j)=>at([x,y],j*60,m.socketAF/Math.sqrt(3),0));
          body+=circle(x,y,m.headMetal/2,'class="mount-screw" fill="#dfe8e9" stroke="#37484a" stroke-width=".22"');
          body+=path(line(socket)+'Z','fill="#37484a"');
          continue;
        }
        body+=circle(x,y,d/2,cut?stroke:'fill="#fff" stroke="#176566" stroke-width=".25"');
        if(!cut)body+=path(`M${x-.85} ${y}h1.7M${x} ${y-.85}v1.7`,'stroke="#88a09e" stroke-width=".15"');
      }
    }
    body+='</g>';
  }
  const view=[-pad,-h/2-pad,2*w+gap+2*pad,h+2*pad];
  return wrap(body,view,cut?`width="${view[2]}mm" height="${view[3]}mm"`:'');
}

function pivotSections(m){
  const overall=Math.max(m.upper+m.spacerHeight+m.lower,m.pegBossDepth+m.forkGap+m.guideDepth);
  const top=0, csk=seatDepth(m);
  const text='fill="#203c3c"';
  let svg='';
  for(const [i,title] of ['A · B   /   Frame','C – G   /   Pivot','Beam clamp'].entries()){
    const upper=i?m.upper:m.pegBossDepth;
    const lower=upper+(i?m.spacerHeight:m.forkGap);
    const height=lower+(i?m.lower:m.guideDepth),face=(upper+lower)/2;
    const pocket=i?height-m.trapFloor-m.trapHeight:upper-m.trapHeight;
    svg+=`<g transform="translate(${(i-1)*22} 0)">`+label(0,-3.4,title,1.7,text);
    const metal='fill="#a7b4b6" stroke="#384a4b" stroke-width=".09"';
    const plastic='fill="#00b1b7" stroke="#006568" stroke-width=".09"';
    for(const sign of [-1,1]){
      svg+=`<g transform="scale(${sign} 1)">`;
      const b=m.small/2,r=i?m.outerR:m.pegRadius,t=m.trapAF/2;
      const topLoop=[[b+csk*(m.head-m.small)/(2*m.headDepth),0],[r,0],[r,upper],...(i?[[b,upper]]:[[t,upper],[t,pocket],[b,pocket]]),[b,csk]];
      svg+=path(line(topLoop)+'Z',plastic);
      const end=pocket+m.trapHeight;
      const bottomLoop=[[b,lower],[r,lower],[r,height],[b,height],...(i?[[b,end],[t,end],[t,pocket],[b,pocket]]:[])];
      svg+=path(line(bottomLoop)+'Z',plastic);
      svg+=rect(m.pin/2,pocket,(m.nutAF-m.pin)/2,m.nutHeight,'fill="#fec601" stroke="#886410" stroke-width=".09"');
      if(i===2)svg+=rect(b,upper,m.spacerRadius-b,m.spacerHeight,plastic);
      else svg+=rect(b,face-m.layer/2,6-b,m.layer,'fill="#2c4243"');
      svg+='</g>';
    }
    const s=m.pin/2,h=m.headMetal/2,bottom=top+m.screwLength;
    svg+=path(line([[-h,top],[h,top],[s,m.headMetalDepth],[s,bottom],[-s,bottom],[-s,m.headMetalDepth]])+'Z',metal);
    svg+=rect(-m.socketAF/2,top,m.socketAF,m.socketDepth,'fill="#445658"');
    svg+=label(0,height+3,['Nut under upper ear','Free to rotate','Printed spacer'][i],1.45,text);
    svg+=label(0,height+5.3,[`${upper} mm ear · ${m.guideDepth} mm guide`,`Ø${m.small} mm clearance hole`,`Ø${2*m.spacerRadius} × ${m.spacerHeight} mm`][i],1.3,'fill="#536867"');
    svg+='</g>';
  }
  svg+=label(0,overall+9,`M3 × ${m.screwLength}   ·   Pause before covering nuts at Z ${round(m.trapFloor+m.trapHeight)} mm`,1.5,text);
  return wrap(svg,[-34,-6.5,68,overall+18]);
}
