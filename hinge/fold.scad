// Local coordinates: rear face at Y=0, front face at Y=faceGap, axes parallel to Z.
eps=.02;
seat_lift=min(headDepth*(head-headMetal)/(head-small),
              headDepth-headMetalDepth*(headMetal-small)/(headMetal-pin));
function turn(v,a)=[v.x*cos(a)-v.y*sin(a),v.x*sin(a)+v.y*cos(a)];
function direction(v)=atan2(v.y,v.x);
function xyz(p,z=0)=[p.x,p.y,z];
function pose(a)=let(u=turn(G-F,-a),q=B-A-u,x=(AF*AF-BG*BG+q*q)/(2*norm(q)),
    h=sqrt(AF*AF-x*x),f=A+(q*x+[-q.y,q.x]*h)/norm(q))
    [A,B,f,f+u,f-turn(F,-a)];
function origin(i,p)=i==0?[0,0]:i==1?p[4]:p[i-2];
function rotation(i,p,a)=i==0?0:i==1?-a:direction(p[i]-p[i-2]);
module disc(r,h){ scale([r,r,h]) unit_disc(); }
module bore3(h){ translate([0,0,-eps]) scale([1,1,h+2*eps]) pin_clearance(); }
module face(fixed){
    translate([fixed?AB_centre:FG_centre,0,0]) rotate([fixed?-90:90,0,0]) children();
}
module channel(sign){
    translate([0,0,sign*lane]) scale([1,1,sign]) children();
}
module tab(q,z,h,fixed){
    start=(fixed?1:-1)*(plate-edgeRadius);
    translate([0,0,z]){
        translate(q) disc(lugR,h);
        translate([q.x,(start+q.y)/2,0]) scale([2*lugR,abs(q.y-start),h]) unit_block();
    }
}
module fork(q,fixed){
    difference(){
        union(){
            tab(q,slot/2,ear,fixed);
            tab(q,-slot/2-guide,guide,fixed);
        }
        translate(xyz(q,-slot/2-guide)) bore3(guide+slot+ear);
        translate(xyz(q,slot/2+ear+seat_lift)) seat();
        translate(xyz(q,slot/2)) rotate([0,0,nutAngle]) trap();
    }
}
// AF bears against a different tangent face at each end of the stroke.
module stop_land(fixed){
    q=fixed?A:F;
    slope=fixed?(F.y+faceGap-A.y)/(F.x-A.x):endSlope;
    ends=fixed?closedStop:openStop;
    root=(fixed?1:-1)*(plate-eps);
    offset=(fixed?-1:1)*armR*sqrt(1+slope*slope);
    translate([0,0,-lane-slot/2-stopOverlap]) linear_extrude(height=slot+2*stopOverlap)
        polygon(concat([[ends[1],root],[ends[0],root]],
          [for(x=ends)[x,q.y+(x-q.x)*slope+offset]]));
}
module mount(fixed){
    face(fixed) difference(){
        if(fixed) plate_blank(); else door_blank();
        if(fixed) grid_AB(); else grid_FG();
        for(q=fixed?AB_small:FG_small) translate(xyz(q,plate+seat_lift)) seat();
    }
    intersection(){
        union(){
            channel(-1) fork(fixed?A:F,fixed);
            channel(1) fork(fixed?B:G,fixed);
        }
        w=fixed?fixedWidth:slideWidth;
        translate([fixed?AB_centre:FG_centre,0,-plateHeight/2])
            scale([w,faceGap*2,plateHeight]) unit_block();
    }
    stop_land(fixed);
}
module link(length){
    difference(){
        hull() for(x=[0,length]) translate([x,0,0]) disc(armR,layer);
        for(x=[0,length]) translate([x,0,0]) bore3(layer);
    }
}
module printable(i){
    if(i<2) rotate([i==0?90:-90,0,0]) translate([-(i==0?AB_centre:FG_centre),0,0]) mount(i==0);
    else link(i==2?AF:BG);
}
module locate(i,a,lift=0){
    p=pose(a);
    z=i<2?0:(i==2?-1:1)*(lane+lift)-layer/2;
    translate(xyz(origin(i,p),z)) rotate([0,0,rotation(i,p,a)]) children();
}
module installed(i,a,lift=0){
    locate(i,a,lift) color(i<2?teal:black)
        if(i<2) mount(i==0); else printable(i);
}
module screw(){
    difference(){
        screw_body();
        translate([0,0,-socketDepth]) cylinder(r=socketAF/sqrt(3),h=socketDepth+eps,$fn=6);
    }
}
module captive(){
    difference(){
        nut_m3();
        translate([0,0,-eps]) disc((pin+eps)/2,nutHeight+2*eps);
    }
}
module corner(){
    difference(){
        nut_m6();
        translate([0,0,-eps]) disc(cornerBore/2,cornerDepth+2*eps);
    }
}
module access(a){
    for(i=[0,1]) locate(i,a) face(i==0)
        for(q=i==0?AB_corners:FG_corners)
            translate(xyz(q,plate+eps)) disc(cornerCylinder/2/cos(180/$fn),toolDepth-eps);
}
module hardware(i,a,lift=0,relief=0,hexes=false){
    color(steel) locate(i,a){
        for(j=[0,1]) channel(j==0?-1:1)
            translate(i==0?[A,B][j]:[F,G][j]){
                translate([0,0,slot/2+ear+lift*2+relief]) screw();
                translate([0,0,slot/2+trapHeight-nutHeight-lift-relief]) rotate([0,0,nutAngle]) captive();
            }
        face(i==0) if(hexes){
            for(q=i==0?AB_corners:FG_corners) translate(xyz(q,plate+relief)) corner();
        } else for(q=mounting) translate(xyz(q,plate+relief)) screw();
    }
}
module assembly(a,lift=0,hexes=false){
    for(i=[0:3]) installed(i,a,lift);
    for(i=[0:1]) hardware(i,a,lift,0,hexes);
}
module check_fit(a,relief=0){
    p=pose(a);
    echo(angle=a,points=p);
    assert(a>=0 && a<=limit);
    assert(abs(norm(p[2]-A)-AF)<.00001 && abs(norm(p[3]-B)-BG)<.00001);
    assert(layer<slot && pin<small && lane>slot/2+guide);
    assert(ear+slot<screwLength && screwLength<ear+slot+guide);
    assert(lane+slot/2+ear<((rows-1)*pitch-cornerCylinder)/2);
    %assembly(a);
    color("red"){
        intersection(){ access(a); union() for(i=[0:3]) installed(i,a); }
        for(i=[0:2],j=[i+1:3]) intersection(){ installed(i,a); installed(j,a); }
        intersection(){
            union() for(i=[0:3]) installed(i,a);
            union() for(i=[0:1]) hardware(i,a,0,relief);
        }
    }
}
