// Local XY geometry shared by the portable lab and standalone animation.
const rad=Math.PI/180;
const add=([x,y],[u,v])=>[x+u,y+v];
const sub=([x,y],[u,v])=>[x-u,y-v];
const turn=([x,y],a)=>[x*Math.cos(a*rad)-y*Math.sin(a*rad),y*Math.cos(a*rad)+x*Math.sin(a*rad)];
const lengthOf=v=>Math.hypot(...v);
const direction=v=>Math.atan2(v[1],v[0])/rad;
const fmt=x=>Number(x.toFixed(5));
const xy=q=>q.map(fmt).join(' ');
function pose(m,a){
  const delta=turn(sub(m.G,m.F),-a),q=sub(sub(m.B,m.A),delta);
  const d=lengthOf(q),x=(m.AF**2-m.BG**2+d*d)/(2*d);
  if(!(Math.abs(x)<m.AF))throw Error('Linkage reaches a toggle before full opening.');
  const F=add(m.A,turn([x,Math.sqrt(m.AF**2-x*x)],direction(q)));
  const O=sub(F,turn(m.F,-a)),G=add(F,delta);
  const edge=m.fixedWidth+m.overhang;
  const corner=add(O,turn([edge,m.doorDepth],-a));
  const far=add(O,turn([edge-m.doorWidth,0],-a));
  const gap=Math.min(edge+m.reveal-corner[0],far[0]-edge+m.doorWidth+m.reveal);
  return {a,O,F,G,gap,corner};
}
const box=(x,y,w,h,fill,extra='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}" ${extra}/>`;
const dot=(x,y,r,c,extra='')=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" ${extra}/>`;
const txt=(x,y,s,size=1.9,c='#173941')=>`<text x="${x}" y="${y}" text-anchor="middle" font-size="${size}" font-weight="600" fill="${c}">${s}</text>`;
const svg=(body,view,extra='')=>`<svg xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI,Arial,sans-serif" viewBox="${view}" ${extra}>${body}</svg>`;
const teal='#008981',amber='#DF902B',blue='#386B94',ink='#203E4A';
function scene(m,animated=false){
  const edge=m.fixedWidth+m.overhang,W=m.fixedWidth,Y=m.faceGap;
  const samples=Array.from({length:181},(_,i)=>pose(m,i*m.limit/180));
  const frames=animated?Array.from({length:181},(_,i)=>pose(m,m.limit*(1-Math.cos(i*Math.PI/90))/2)):[samples[0]];
  const transforms=[];
  function motion(type,fn,body){
    const key='move'+transforms.length;
    transforms.push([key,type,fn]);
    const v=frames.map(fn);
    return `<g id="${key}" transform="${type}(${v[0]})">${animated?`<animateTransform attributeName="transform" type="${type}" dur="8s" repeatCount="indefinite" values="${v.join(';')}"/>`:''}${body}</g>`;
  }
  function screw(x,y,sign){
    return `<g transform="translate(${x} ${y}) scale(1 ${sign})"><path d="M-2.9 0H2.9L1.5 1.7V${m.screwLength}H-1.5V1.7Z" fill="#536676" stroke="white" stroke-width=".15"/></g>`;
  }
  function mount(fixed){
    const c=fixed?amber:teal,sign=fixed?1:-1,layout=fixed?model.AB:model.FG;
    const y=sign*m.plate, q=fixed?m.A:m.F, slope=fixed?(m.F[1]+Y-m.A[1])/(m.F[0]-m.A[0]):m.endSlope;
    const [l,r]=fixed?m.closedStop:m.openStop;
    const stop=x=>q[1]+(x-q[0])*slope-sign*m.armR*Math.hypot(1,slope);
    let body=box(layout.centre-layout.w/2,Math.min(0,y),layout.w,m.plate,c);
    for(const [u,v] of m.mounting)if(v>0)body+=screw(layout.centre+u,y,-sign);
    body+=`<polygon points="${l},${y} ${r},${y} ${r},${stop(r)} ${l},${stop(l)}" fill="${c}" opacity=".72"/>`;
    for(const [x,h] of (fixed?[m.A,m.B]:[m.F,m.G])){
      body+=box(x-m.lugR,Math.min(h,y),Math.min(2*m.lugR,layout.centre+layout.w/2-x+m.lugR),Math.abs(h-y),c)+dot(x,h,m.lugR,c);
    }
    return body;
  }
  let body=box(0,-12,W,92,'#eef7f5')+box(-40,-12,edge+m.reveal+40,12,'#dce7e9')+txt(22,-5.1,'BACKING');
  body+=box(-55,Y,edge+55,m.doorDepth,'none','stroke="#89aaa9" stroke-width=".23" stroke-dasharray="1 .8"');
  body+=`<path d="M0 -13V79M${W} -13V79" stroke="#6c8990" stroke-dasharray="1 1" stroke-width=".2"/>
    <path d="M${edge+m.reveal} 0V79" stroke="#ad6549" stroke-dasharray=".7 .7" stroke-width=".25"/>`;
  body+=mount(true);
  const door=box(edge-m.doorWidth,0,m.doorWidth,m.doorDepth,'#a8e7db')+txt(22,m.doorDepth/2+.7,'DOOR')+mount(false);
  body+=motion('translate',p=>xy(p.O),motion('rotate',p=>-fmt(p.a),door));
  for(const [k,j,c] of [['A','F',ink],['B','G',blue]]){
    const L=m[k+j];
    let link=box(0,-m.armR,L,m.armR*2,c);
    for(const [x,name] of [[0,k],[L,j]])link+=dot(x,0,m.armR,c)+dot(x,0,2.25,'#fff')+txt(x,.72,name,2);
    body+=`<g transform="translate(${xy(m[k])})">`+motion('rotate',p=>fmt(direction(sub(p[j],m[k]))),link)+'</g>';
  }
  body+=`<polyline points="${samples.map(p=>xy(p.corner)).join(' ')}" fill="none" stroke="#C66544" stroke-width=".25"/>`;
  body+=motion('translate',p=>xy(p.corner),dot(0,0,.66,'#b75532'));
  return {source:svg(body,'-29 -14 106 94'),update(root,a){
    const p=pose(m,a);
    for(const [id,type,fn] of transforms)root.querySelector('#'+id).setAttribute('transform',type+'('+fn(p)+')');
    return p;
  }};
}
function plates(m,cut=false){
  let body='';
  const gap=8,height=model.AB.h,w=model.AB.w+model.FG.w+gap;
  for(const [k,c,x] of [['AB',amber,model.AB.w/2],['FG',teal,w-model.FG.w/2]]){
    const d=model[k];
    body+=`<g transform="translate(${x} ${height/2}) scale(1 -1)" stroke="${cut?'black':c}" stroke-width="${cut?.1:.3}">`;
    body+=box(-d.w/2,-height/2,d.w,height,'none',`rx="${m.plateRadius}"`);
    if(!cut)for(const q of d.corners)body+=dot(...q,m.cornerCylinder/2,'#ffeac1','stroke-dasharray="1 .6"');
    for(const q of d.holes)body+=dot(...q,m.bore/2,cut?'none':'#e3edec');
    for(const q of d.small)body+=dot(...q,m.small/2,!cut&&m.mounting.some(v=>xy(v)===xy(q))?c:'none');
    body+='</g>';
    if(!cut)body+=txt(x,-3,k==='AB'?`BACK · ${d.w} mm`:`DOOR · ${d.w} mm`,3)+txt(x,height+5,d.holes.length+' × M6  /  '+d.small.length+' × M3',2.8);
  }
  return svg(body,cut?`0 0 ${w} ${height}`:`-3 -9 ${w+6} ${height+19}`,cut?`width="${w}mm" height="${height}mm"`:'');
}
