// A and B stay on the cabinet. Solve both linkage loops on the measured branch.
function direction(v) = atan2(v.y,v.x);
function ray(r,a) = [r*cos(a),r*sin(a)];
function turn(v,a) = ray(v.x,a)+ray(v.y,a+90);
function solve(u) =
    let(A=[0,0], B=[0,AB], diagonal=[BD,0]+ray(CD,u),
        y=(AC*AC+AB*AB-diagonal*diagonal)/(2*AB),
        C=[-sqrt(AC*AC-y*y),y], a=direction(C-B)-direction(diagonal),
        D=B+ray(BD,a), E=D+ray(DE,a-turn4), G=D+ray(DG,a+u+180+turn5),
        dist=norm(E-G), x=(dist*dist+FG*FG-EF*EF)/(2*dist),
        F=G+turn([x,-sqrt(FG*FG-x*x)],direction(E-G)))
    [A,B,C,D,E,F,G];

function pose(deg,lo=u0,hi=u1,n=30) =
    let(u=(lo+hi)/2, p=solve(u))
    n==0 ? p : -direction(p[6]-p[5])<deg ? pose(deg,u,hi,n-1) : pose(deg,lo,u,n-1);

eps = 0.02;
half = (lower+upper+spacerHeight)/2;
mid = (lower-upper)/2;
fork_top = mid+forkGap/2;
fork_bottom = mid-forkGap/2;
peg_z = fork_top+pegBossDepth;
screw_z = half;
// Slide the unmodified printed cutter out until the nominal OOBB head seats flush.
// Limit both ends of the cone so this also works when the two tapers differ.
seat_lift = min(headDepth*(head-headMetal)/(head-small),
                headDepth-headMetalDepth*(headMetal-small)/(headMetal-pin));
function xyz(v,z=0) = [v.x,v.y,z];

module disc(r,h) { scale([r,r,h]) unit_disc(); }
module drill(d,h) {
    translate([0,0,-eps])
        if (d==small) scale([1,1,h+2*eps]) pin_clearance();
        else disc(d/2,h+2*eps);
}

// The local Z=0 face lies flush with the wood. Only the exposed rim rolls over.
module face(fixed) {
    if (fixed) translate([frame,origin_AB,0])
        multmatrix([[0,0,-1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]]) children();
    else translate([origin_FG,door,0]) rotate([90,0,0]) children();
}

module tab(r,reach,z,h) {
    translate([0,0,z]) {
        disc(r,h);
        translate([0,(reach+eps)/2,0]) scale([2*r,reach+eps,h]) unit_block();
    }
}

module mount(fixed) {
    face(fixed) difference() {
        plate_blank();
        if (fixed) grid_AB(); else grid_FG();
        for (q=mounting) translate(xyz(q,plate+seat_lift)) seat();
    }
    if (fixed)
        mirror([1,-1,0]) for (x=[0,AB]) translate([x,0,0]) difference() {
            union() {
                tab(pegRadius,frame-plate,fork_bottom-guideDepth,guideDepth);
                tab(pegRadius,frame-plate,fork_top,pegBossDepth);
            }
            translate([0,0,fork_bottom-guideDepth]) drill(small,pegBossDepth+forkGap+guideDepth);
            translate([0,0,peg_z+seat_lift]) seat();
            translate([0,0,fork_top]) trap();
        }
    else for (x=[0,FG]) translate([x,0,mid-layer/2]) difference() {
        tab(innerR,door-plate,0,layer);
        drill(small,layer);
    }
}

module arm(link,side) {
    pins=link[0]; route=link[1]; r=link[2];
    h=side==0 ? layer : side==1 ? upper : lower;
    difference() {
        union() {
            for (p=pins) translate(p) disc(r,h);
            // The lower cheek prints flat. These two annular lands bear on the upper cheek.
            if (side==-1) for (q=link[3])
                translate(xyz(q,h-eps)) disc(spacerRadius,spacerHeight+eps);
            for (i=[1:len(route)-1]) hull()
                for (j=[i-1,i]) translate(route[j]) disc(neckR,h);
        }
        for (p=pins) translate(p) {
            drill(small,h+(side==-1 ? spacerHeight : 0));
            if (side==1) translate([0,0,h+seat_lift]) seat();
            if (side==-1) translate([0,0,trapFloor]) trap();
        }
    }
}

// Order follows the eight entries in populate. The outer links print in two halves each.
function side(i) = sides[i];
function level(i) = side(i)==1 ? half-upper : side(i)==-1 ? -half : mid-layer/2;
module printable(i) {
    if (i==0) rotate([0,90,0]) translate([-frame,-origin_AB,0]) mount(true);
    else if (i==1) rotate([-90,0,0]) translate([-origin_FG,-door,0]) mount(false);
    else arm(links[i],side(i));
}
function clocking(p,i) = direction(p[axes[i][1]]-p[axes[i][0]]);
module locate(p,i) {
    if (i==0) children();
    else translate(p[axes[i][0]]) rotate(clocking(p,i)) children();
}
module installed(p,i,lift=0) {
    locate(p,i) color(i==2 || i==3 ? black : teal)
        if (i<2) mount(i==0);
        else translate([0,0,level(i)+side(i)*lift]) printable(i);
}

module mount_screw() { screw(true); }
module screw(mounting_screw=false) {
    difference() {
        if (mounting_screw) mount_body(); else screw_body();
        translate([0,0,-socketDepth]) cylinder(r=socketAF/sqrt(3),h=socketDepth+eps,$fn=6);
    }
}
module captive() { difference() { nut_m3(); drill(pin+eps,nutHeight); } }
module corner() { difference() { nut_m6(); drill(cornerBore,cornerDepth); } }

module access(p,length,start=0) {
    for (i=[0,1]) locate(p,i) face(i==0)
        for (q=corner_points) translate(xyz(q,plate+start))
            disc(cornerCylinder/2/cos(180/$fn),length);
}

module fittings(p,lift=0,relief=0,hexes=false) {
    color(steel) {
        stations=concat(p,[for (q=clamp_EF) p[4]+turn(q,clocking(p,4))],
                          [for (q=clamp_CDG) p[2]+turn(q,clocking(p,6))]);
        for (k=[0:len(stations)-1]) translate(stations[k])
            rotate(k<2 ? 90 : clocking(p,k==4 || k==5 || (k>=7 && k<7+len(clamp_EF)) ? 4 : 6)) {
            translate([0,0,(k<2 ? peg_z : screw_z)+lift*2+relief]) screw();
            ceiling=(k<2 ? fork_top : -half+trapFloor)+trapHeight;
            translate([0,0,ceiling-nutHeight-(k<2 ? 0 : lift)-relief]) captive();
        }
        for (i=[0,1]) locate(p,i) face(i==0) {
            if (hexes) {
                for (q=corner_points) translate(xyz(q,plate+relief)) corner();
            } else {
                for (q=mounting) translate(xyz(q,plate+relief)) mount_screw();
            }
        }
    }
}

module assembly(deg,lift=0,hexes=false) {
    p=pose(deg);
    for (i=[0:7]) installed(p,i,lift);
    fittings(p,lift,0,hexes);
}

module check_fit(deg,relief=0) {
    p=pose(deg);
    gap=frame-(p[6]+turn([edge,door+panel],-deg)).x;
    echo(angle=deg, gap_mm=gap, points=p);
    assert(deg>=0 && deg<=90 && gap>0);
    assert(abs(direction(p[6]-p[5])+deg)<0.00001);
    assert(layer<min(spacerHeight,forkGap) && small>pin && spacerRadius>=small/2+web);
    assert(pegLength==screwLength && pegLength>pegBossDepth+forkGap && pegLength<pegBossDepth+forkGap+guideDepth);
    assert(screw_z-screwLength > -half && screw_z-screwLength < -half+trapFloor+trapHeight-nutHeight);
    assert((rows-1)*pitch/2-max(half,peg_z,guideDepth-fork_bottom) > cornerCylinder/2);
    %assembly(deg);
    color("red") {
        intersection() {
            access(p,frame+door+AC+BD+CD+DE+DG+EF+FG+columns*pitch,relief);
            union() for (i=[0:7]) installed(p,i);
        }
        for (i=[0:6],j=[i+1:7]) intersection() {
            installed(p,i);
            installed(p,j);
        }
        intersection() {
            union() for (i=[0:7]) installed(p,i);
            // Release intentional head and nut contacts in the display test only.
            fittings(p,0,relief);
        }
    }
}
