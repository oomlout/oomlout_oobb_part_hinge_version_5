const $ = id=>document.getElementById(id);
const icons={
  upload:'M12 16V3m-5 5 5-5 5 5M4 15v5h16v-5',
  save:'M12 3v13m-5-5 5 5 5-5M4 15v5h16v-5',
  down:'m6 9 6 6 6-6', minus:'M5 12h14', plus:'M5 12h14M12 5v14',
  fit:'M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5',
  motion:'M3 19 11 5l10 13M6 19h12M8 5a3 3 0 1 0 6 0 3 3 0 1 0-6 0',
  plate:'M4 3h16v18H4ZM8 7h1m6 0h1M8 17h1m6 0h1',
  reset:'M4 10a8 8 0 1 1 1.6 7M4 4v6h6',
  ok:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M8 12l3 3 5-6',
  alert:'M12 3 2 20h20ZM12 9v4m0 3v.2',
  play:'M7 4v16l13-8Z',pause:'M6 5h3v14H6ZM15 5h3v14h-3Z'
};
const icon=k=>wrap(path(icons[k],`fill="${['play','pause'].includes(k)?'currentColor':'none'}" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"`),[0,0,24,24],'class="icon" aria-hidden="true"');
document.querySelectorAll('[data-icon]').forEach(el=>el.innerHTML=icon(el.dataset.icon));
const presets={...cfg.presets};
for(const [id,set] of Object.entries(cfg.mesh_sets)){
  const layer=set.extents_xyz['4'][1];
  presets[id]={name:`ClearSwing · ${id[0].toUpperCase()+id.slice(1)} (${layer} mm)`,
    values:{...cfg.reference_core,...cfg.reference_mount,layer,rows:cfg.proposed_rows[id],sourceProfile:true}};
}
for(const [id,preset] of Object.entries(presets)) $('preset').add(new Option(preset.name,id));
$('reference').href=cfg.credit.page;
$('creator').textContent=cfg.credit.creator;
$('buildNote').textContent='First preset. '+cfg.fabrication.fasteners+' '+cfg.fabrication.joints;
$('notes').textContent=`The print set follows the first OOBB preset. Both OOBB presets use widened bosses. The ClearSwing options compare original mesh outlines and spans (${round(cfg.reference_core.AB,2)} and ${round(cfg.reference_core.FG,2)} mm) on OOBB plates. Their layer thicknesses are reference values. Dashes on the plates mark stack limits. Letters identify lugs. Neighbouring M3 and M6 holes can be alternative mounting choices.`;
const groups=[
  [
    ['Pivot spacing · mm',['AB','FG']],
    ['Link lengths · mm',['AC','EF','BD','DE','CD','DG']],
    ['Bend angles · degrees',['turn4','turn5']]
  ],[
    ['Grid size · units',['columns','rows']],
    ['Mounting plates · mm',['pitch','bore','plate','trim']],
    ['Lugs and bores · mm',['small','inset']]
  ],[
    ['Pivot to mounting surface · mm',['frame','door']],
    ['Door & clearance · mm',['panel','edge','margin']]
  ],[
    ['Moving link · mm',['layer','forkGap']],
    ['Frame fork · mm',['pegBossDepth','guideDepth']],
    ['Split arms · mm',['upper','lower']],
    ['Printed spacers · mm',['spacerRadius','spacerHeight']],
    ['Screw and nut · mm',['head','small','trapAF','trapHeight']]
  ],[
    ['EF clamps · mm',['eSetback','eOffset','fSetback','fOffset']],
    ['CDG clamps · mm',['cSetback','cOffset','gSetback','gOffset']]
  ]
];
const labels={turn4:'BDE',turn5:'CDG',columns:'Columns',rows:'Rows',pitch:'Pitch',bore:'Bore Ø',plate:'Plate',trim:'Trim',pin:'Pin Ø',layer:'Layer',frame:'Frame',door:'Door',panel:'Thickness',edge:'G to edge',margin:'Margin'};
Object.assign(labels,{pegBossDepth:'Upper ear',guideDepth:'Peg guide',upper:'Top half',lower:'Nut half',small:'M3 Ø',bore:'M6 Ø',inset:'End inset',spacerRadius:'Radius',spacerHeight:'Gap',forkGap:'Fork gap',head:'Seat Ø',trapAF:'Nut flats',trapHeight:'Pocket'});
const limits={columns:[1,6,1],rows:[2,9,1],pitch:[10,25],bore:[2,9],plate:[1,10],trim:[0,2],
  pegBossDepth:[4,14],guideDepth:[2,10],upper:[3,10],lower:[3,10],small:[3,4.5],inset:[4,22],spacerRadius:[2,5],spacerHeight:[2,8],forkGap:[4,9],head:[6,8],trapAF:[5.5,7],trapHeight:[2.4,4],
  layer:[1,10],pin:[1,6],frame:[3,40],door:[3,30],panel:[1,50],edge:[0,40],margin:[0,5],turn4:[-35,45],turn5:[-35,45]};
for(const id of 'efcg'){
  labels[id+'Setback']=id.toUpperCase()+' inset';
  labels[id+'Offset']=id.toUpperCase()+' offset';
  limits[id+'Setback']=[-20,30];
  limits[id+'Offset']=[-12,12];
}
const range=k=>limits[k]||[4,65];
const hints=[
  'Lengths are pin centre to centre. BDE and CDG are the turns away from a straight link. Focus a field to highlight its link.',
  'The outer rows show flush M3 screws and alternative M6 corner nuts. Orange rings mark Ø15 tool access. End inset locates B and G from the plate edge.',
  'Offsets run from pivot axes to mounting faces. Changing Closed gap adjusts G to edge. Margin sets the minimum gap for the whole swing.',
  'Yellow shows the nut. Each clamp bears on a printed spacer. Gap sets the spacer height and the separation between the two arm halves.',
  'Gold marks the four joining screws on the OOBB designs. Negative insets extend beyond E and C. Positive insets run inward from the pivot. Positive offsets point left looking along EF, CD or DG.'
];
let m,s,diagram,deg=cfg.lab_start_angle,tab=0,plateView=false,zoom=1,playing=false,direction=1,previous=0;
let changed=false, hardware=false;
const keys=groups.flat().flatMap(g=>g[1]);
const base=()=>({...cfg.grid,...cfg.defaults,...cfg.fabrication.dimensions,...presets[$('preset').value].values});
function selectTab(i) {
  tab=i;
  [...$('tabs').children].forEach((b,j)=>b.setAttribute('aria-pressed',i===j));
  $('fields').innerHTML=groups[i].map(([title,items])=>
    `<div class="group">${title}</div><div class="pair">${items.map(k=>{
      const [min,max,step]=range(k);
      const marker=i===0?`<span class="chip ${['CD','DG','EF','turn5'].includes(k)?'teal':''}"></span>`:'';
      return `<div class="field"><label for="${k}">${marker}${labels[k]||k}</label><input type="number" id="${k}" value="${m[k]}" required min="${min}" max="${max}" step="${step||'any'}"></div>`;
    }).join('')}</div>`).join('')+`<div class="hint">${hints[i]}</div>`;
  $('fields').querySelectorAll('input').forEach(el=>{
    const k=el.id;
    function highlight(on){
      const name=labels[k]||k;
      $('picture').querySelectorAll('[data-link]').forEach(g=>g.classList.toggle('lit',on && g.dataset.link.includes(name)));
      if(i===4)$('picture').querySelectorAll('.clamp').forEach(g=>g.classList.toggle('lit',on && g.dataset.end===k[0]));
    }
    el.onfocus=()=>highlight(true);
    el.onblur=()=>{
      highlight(false);
      const invalid=!el.validity.valid;
      el.value=m[k];
      if(invalid)rebuild();
    };
    el.onkeydown=e=>{
      if(!range(k)[2] && ['ArrowUp','ArrowDown'].includes(e.key)){
        e.preventDefault();
        el.value=round(clamp(m[k]+(e.key==='ArrowUp'?1:-1)*(e.shiftKey?1:.1),...range(k)),4);
        el.dispatchEvent(new Event('input'));
      }
      if(e.key==='Enter')el.blur();
    };
    el.oninput=()=>{
      if(!el.validity.valid) {
        $('status').classList.add('warn');
        $('status').innerHTML=icon('alert')+`<div>Enter ${el.min}–${el.max} for ${labels[k]||k}. The drawing uses the last valid value.</div>`;
        return;
      }
      m[k]=el.valueAsNumber;
      changed=true;
      rebuild();highlight(true);
    };
  });
  if(i===2){
    $('margin').closest('.pair').insertAdjacentHTML('beforeend',
      '<div class="field"><label for="reveal">Closed gap</label><input type="number" id="reveal" step="any" required></div>');
    const input=$('reveal');
    input.oninput=()=>{
      if(!s || s.lo>0)return;
      if(!input.validity.valid){
        $('status').classList.add('warn');
        $('status').textContent='Closed gap must keep G to edge within '+range('edge').join('–')+' mm.';
        return;
      }
      m.edge=round(m.frame-s.samples[0].G[0]-input.valueAsNumber,5);
      $('edge').value=m.edge;
      changed=true;
      rebuild();
    };
    input.onblur=()=>{
      const invalid=!input.validity.valid;
      input.value=s?.lo===0?round(s.samples[0].gap,3):'';
      if(invalid)rebuild();
    };
  }
}
function setView(i){
  hardware=i===3;plateView=i===1||hardware;zoom=1;
  $('picture').classList.toggle('show-clamps',i===4);
  $('motion').setAttribute('aria-pressed',!plateView);
  $('plates').setAttribute('aria-pressed',i===1);
  $('pivots').setAttribute('aria-pressed',hardware);
  $('playbar').hidden=$('layers').hidden=plateView;
  $('plateNote').hidden=!plateView;
  $('plateNote').textContent=hardware?'Section along the screw':'Orange rings · Ø'+m.cornerCylinder+' corner clearance';
  $('picture').setAttribute('aria-label',hardware?'Frame pivot, moving pivot and integral clamp spacer':plateView?'Mounting faces and drilling pattern':'Top view of the six-bar hinge');
  selectTab(i);rebuild();
}
[...$('tabs').children].forEach((b,i)=>b.onclick=()=>setView(i));
$('motion').onclick=()=>setView(0);
$('plates').onclick=()=>setView(1);
$('pivots').onclick=()=>setView(3);
function scaleView(){
  const root=$('picture'), svg=root.firstElementChild;
  if(!svg)return;
  const [x,y,w,h]=diagram.view;
  svg.setAttribute('viewBox',[x+w*(1-1/zoom)/2,y+h*(1-1/zoom)/2,w/zoom,h/zoom].join(' '));
  const px=Math.min(root.clientWidth/w,root.clientHeight/h)*zoom;
  $('scale').textContent=m.pitch+' mm';$('scale').style.width=m.pitch*px+'px';
  $('grid').style.backgroundSize=`${m.pitch*px/5}px ${m.pitch*px/5}px`;
}
if(window.ResizeObserver) new ResizeObserver(scaleView).observe($('picture'));
else window.addEventListener('resize',scaleView);
$('in').onclick=()=>{zoom=Math.min(zoom*1.2,2.5);scaleView()};
$('out').onclick=()=>{zoom=Math.max(zoom/1.2,.6);scaleView()};
$('fit').onclick=()=>{zoom=1;scaleView()};
$('labels').onchange=()=>$('picture').classList.toggle('no-labels',!$('labels').checked);
$('trail').onchange=()=>$('picture').classList.toggle('no-path',!$('trail').checked);
$('dots').onchange=()=>$('grid').hidden=!$('dots').checked;
function draw(a){
  if(!s||plateView)return;
  deg=clamp(a,s.lo,s.hi);
  const p=s.get(deg);
  diagram.update($('picture'),p);
  $('scrub').value=deg;
  $('scrub').style.setProperty('--fill',100*(deg-s.lo)/(s.hi-s.lo)+'%');
  $('angle').textContent=round(deg,1).toFixed(1)+'°';
  $('gap').textContent=p.gap.toFixed(2);
}
function pause(){
  playing=false; $('play').innerHTML=icon('play');$('play').setAttribute('aria-label','Play');
}
function tick(t){
  if(!playing)return;
  const next=deg+direction*(s.hi-s.lo)*Math.min(80,t-previous)/3500;
  previous=t;
  if(next>=s.hi||next<=s.lo)direction=next>=s.hi?-1:1;
  draw(next);requestAnimationFrame(tick);
}
$('play').onclick=()=>{
  if(playing)return pause();
  playing=true;previous=performance.now();
  $('play').innerHTML=icon('pause');$('play').setAttribute('aria-label','Pause');
  requestAnimationFrame(tick);
};
$('scrub').oninput=()=>{pause();draw(+$('scrub').value)};
function rebuild(){
  pause();
  s=sweep(m);
  const input=$('reveal');
  if(input){
    input.disabled=s?.lo!==0;
    if(!input.disabled){
      const zero=m.frame-s.samples[0].G[0];
      input.min=round(zero-range('edge')[1],5);
      input.max=round(zero-range('edge')[0],5);
    }
    if(document.activeElement!==input)input.value=input.disabled?'':round(s.samples[0].gap,3);
  }
  const {w,h,holes,band}=plateLayout(m);
  const issues=checks(m,s);
  const closest=s && linkClearance(cfg,m,s);
  if(closest && !closest.gap) issues.push(`${closest.pair} outlines touch or overlap near ${round(closest.deg,1)}°.`);
  const preset=cfg.mesh_sets[$('preset').value];
  $('sourceInfo').textContent=changed?'Edited design. Export JSON to keep these settings. Reset restores the selected preset.':
    preset?`Measured linkage with OOBB plates. Original mounting pitches were ${preset.mounts[1].pitch} / ${round(preset.mounts[2].pitch,2)} mm.`:
    `ClearSwing pivot spacing with ${m.pitch} mm mounting grids and M${m.pin} screw axles. Open Clearance to set the closed gap.`;
  $('status').classList.toggle('warn',!!issues.length);
  $('status').innerHTML=issues.length?icon('alert')+'<div><b>Check geometry</b>'+issues.join('<br>')+'</div>':
    icon('ok')+`<div><b>Full 90° travel</b>Closest links · ${closest.pair}, ${closest.gap.toFixed(2)} mm at ${round(closest.deg,1)}°. Check fit in 3D.</div>`;
  $('movie').disabled=$('csv').disabled=$('play').disabled=$('scrub').disabled=!s;
  $('pattern').disabled=!holes.length||m.pitch-m.trim<=m.bore;
  const stat=(title,n,unit='')=>`<div><small>${title}</small><b>${n}</b> <em>${unit}</em></div>`;
  $('empty').hidden=!!s||plateView;
  $('empty').textContent=issues[0]||'';
  $('scale').hidden=!s&&!plateView;
  $('ticks').textContent='';
  if(plateView){
    $('picture').innerHTML=hardware?pivotSections(m):plates(m);
    const v=$('picture').firstChild.viewBox.baseVal;
    diagram={view:[v.x,v.y,v.width,v.height]};
    $('stats').innerHTML=hardware?
      stat('Total stack',round(band),'mm')+stat('C–G axial play',round(m.spacerHeight-m.layer),'mm')+stat('Radial play',round((m.small-m.pin)/2),'mm'):
      stat('Each plate',`${round(w)} × ${round(h)}`,'mm')+stat('Corner cylinder','Ø'+m.cornerCylinder,'mm')+stat('Stack clearance',round(cornerGap(m),2),'mm');
  }else if(s){
    diagram=scene(cfg,m,s);
    $('picture').innerHTML=wrap(diagram.body,diagram.view);
    const plan=closedPlan(cfg,m,s);
    const size=plan?stat('Closed footprint',plan.map(v=>round(v,1)).join(' × '),'mm'):stat('Travel',`${round(s.lo,1)}° – ${round(s.hi,1)}°`);
    $('stats').innerHTML=size+stat('Closed gap',s.lo===0?s.samples[0].gap.toFixed(2):'—','mm')+
      stat('Live gap','<span id="gap"></span>','mm')+stat('Min. at '+round(s.worst.deg,1)+'°',s.worst.gap.toFixed(2),'mm');
    $('scrub').min=s.lo;$('scrub').max=s.hi;
    for(let i=0;i<=4;i++){
      const a=s.lo+(s.hi-s.lo)*i/4;
      const btn=document.createElement('button');btn.className='plain';
      btn.textContent=round(a,1)+'°';btn.onclick=()=>{pause();draw(a)};
      $('ticks').append(btn);
    }
    draw(deg);
  }else{
    $('picture').textContent='';$('angle').textContent='—';
    $('stats').innerHTML=stat('Travel','—')+stat('Door gap','—')+stat('Minimum gap','—');
  }
  scaleView();
}
function reset(){
  m=base();changed=false;zoom=1;deg=cfg.lab_start_angle;direction=1;
  selectTab(tab);rebuild();
}
$('preset').onchange=$('reset').onclick=reset;
function menu(open){$('menu').hidden=!open;$('export').setAttribute('aria-expanded',open)}
$('export').onclick=()=>menu($('menu').hidden);
document.addEventListener('click',e=>{if(!e.target.closest('#export'))menu(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape')menu(false)});
function download(name,type,data){
  const url=URL.createObjectURL(new Blob([data],{type}));
  const a=document.createElement('a');a.href=url;a.download='hinge-'+name;a.click();
  setTimeout(()=>URL.revokeObjectURL(url),5000);
}
$('movie').onclick=()=>download('motion.svg','image/svg+xml',animation(cfg,m,s));
$('pattern').onclick=()=>download('plates.svg','image/svg+xml',plates(m,true));
$('save').onclick=()=>download('design.json','application/json',JSON.stringify({version:1,preset:$('preset').value,angle:deg,values:m},null,2));
$('csv').onclick=()=>{
  const cols=[...'ABCDEFG'];
  const rows=[['angle_deg',...cols.flatMap(k=>[k+'_x_mm',k+'_y_mm']),'gap_mm']];
  for(const p of s.samples)rows.push([p.deg,...cols.flatMap(k=>p[k]),p.gap].map(v=>round(v,5)));
  download('pivots.csv','text/csv',rows.map(row=>row.join(',')).join('\n'));
};
$('load').onclick=()=>$('file').click();
$('file').onchange=async e=>{
  try{
    const d=JSON.parse(await e.target.files[0].text());
    if(d.version!==1||!Object.prototype.hasOwnProperty.call(presets,d.preset)||!Number.isFinite(d.angle))throw Error();
    const values={};
    for(const k of keys){
      const [min,max,step]=range(k), v=d.values[k]??cfg.grid[k]??cfg.fabrication.dimensions[k];
      if(!Number.isFinite(v)||v<min||v>max||(step&&!Number.isInteger(v)))throw Error();
      values[k]=v;
    }
    $('preset').value=d.preset;m={...base(),...values};deg=clamp(d.angle,0,90);changed=true;
    selectTab(tab);rebuild();
  }catch{alert('Choose a valid Hinge lab design JSON.')}
  e.target.value='';
};
reset();
$('preview').remove();
document.querySelector('nav').hidden=false;
document.querySelector('main').hidden=false;
scaleView();
