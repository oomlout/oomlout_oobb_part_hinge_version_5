// oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth  |  test  |  mm
// F5 shows transparent context. F6 leaves only collisions. Empty means clear.
// Separate touching hardware faces by this many mm for display only.
contact_relief = 0.01;
open_angle = 45; // [0:0.5:90]
/* [Hidden] */
$fn=72;
A=[5, 15.5];
B=[20, 8];
F=[32.5, -8];
G=[39.5, -14];
closedStop=[9, 14];
doorDepth=12;
doorWidth=360;
edgeRadius=1.5;
faceGap=25;
limit=90;
mounting=[[-7.5, -22.5], [7.5, -22.5], [-7.5, 22.5], [7.5, 22.5]];
openStop=[35, 39];
overhang=4;
pitch=15;
plateRadius=7;
reveal=1.25;
slideInset=2.5;
slideWidth=41;
stopOverlap=0.3;
trim=1;
armR=3.5;
bore=6.5;
cornerAF=10;
cornerBore=6;
cornerCylinder=15;
cornerDepth=5;
ear=5.8;
guide=3;
head=7.2;
headDepth=1.9;
headMetal=5.8;
headMetalDepth=1.7;
lane=6;
layer=4.2;
lugR=4.3;
nutAF=5.5;
nutAngle=30;
nutHeight=2.4;
pin=3;
screwLength=12;
slot=4.6;
small=3.6;
socketAF=2;
socketDepth=1.2;
toolDepth=15;
trapAF=6;
trapHeight=2.8;
web=0.8;
plate=3;
columns=3;
rows=4;
fixedWidth=44;
plateHeight=59;
AF=27.54087870784082;
BG=19.72941965694886;
endSlope=-1.0294140197226844;
steel="#919496";
teal="#00b1b7";
black="#202020";
yellow="#fec601";
bed=[[28.0, 35.5], [76.5, 35.5], [9.5, 74.5], [50.04087870784082, 74.5]];
explode=18;
AB_centre=22.0;
AB_small=[[-15.0, -15.0], [-7.5, -22.5], [-7.5, 15.0], [-7.5, 22.5], [0.0, 15.0], [7.5, -22.5], [7.5, -15.0], [7.5, -7.5], [7.5, 0.0], [7.5, 7.5], [7.5, 15.0], [7.5, 22.5], [15.0, -15.0], [15.0, 0.0], [15.0, 15.0]];
AB_corners=[[-15.0, -22.5], [-15.0, 22.5], [15.0, -22.5], [15.0, 22.5]];
FG_centre=23.0;
FG_small=[[-15.0, -15.0], [-15.0, 0.0], [-15.0, 15.0], [-7.5, -22.5], [-7.5, -15.0], [-7.5, -7.5], [-7.5, 0.0], [-7.5, 7.5], [-7.5, 15.0], [-7.5, 22.5], [0.0, -15.0], [0.0, 0.0], [0.0, 15.0], [7.5, -22.5], [7.5, 7.5], [7.5, 15.0], [7.5, 22.5]];
FG_corners=[[-15.0, -22.5], [-15.0, 22.5], [15.0, -22.5], [15.0, 22.5]];
module oobb_rounded_rectangle_edges(size, radius, radius_top, radius_bottom) {
      rt=radius_top; rb=radius_bottom; depth=size[2]; n=16;
      lower=rb==0 ? [[radius,0]] :
        [for(i=[0:n]) let(a=-90+90*i/n) [radius-rb+rb*cos(a),rb+rb*sin(a)]];
      upper=rt==0 ? [[radius,depth]] :
        [for(i=[0:n]) let(a=90*i/n) [radius-rt+rt*cos(a),depth-rt+rt*sin(a)]];
      hull() for(x=[-size[0]/2+radius,size[0]/2-radius])
        for(y=[-size[1]/2+radius,size[1]/2-radius])
          translate([x,y,0]) rotate_extrude()
            polygon(concat([[0,0]],lower,upper,[[0,depth]]));
    }
module plate_blank() { oobb_rounded_rectangle_edges(size=[44, 59, 3], radius=7, radius_top=1.5, radius_bottom=0); }
module door_blank() { oobb_rounded_rectangle_edges(size=[41, 59, 3], radius=7, radius_top=1.5, radius_bottom=0); }
module grid_AB() {
difference() {
	union() {
		translate(v = [-15.0, -22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [-15.0, -7.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [-15.0, 22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [0.0, -22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [0.0, 7.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [0.0, 22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [15.0, -22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [15.0, -7.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [15.0, 7.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [15.0, 22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [-15.0, -15.0, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [-7.5, -22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [-7.5, 15.0, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [-7.5, 22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [0.0, 15.0, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [7.5, -22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [7.5, -15.0, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [7.5, -7.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [7.5, 0.0, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [7.5, 7.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [7.5, 15.0, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [7.5, 22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [15.0, -15.0, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [15.0, 0.0, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [15.0, 15.0, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
	}
	union();
}
}

module grid_FG() {
difference() {
	union() {
		translate(v = [-15.0, -22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [-15.0, -7.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [-15.0, 7.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [-15.0, 22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [0.0, -22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [0.0, -7.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [0.0, 7.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [0.0, 22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [15.0, -22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [15.0, 22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 3.25);
			}
		}
		translate(v = [-15.0, -15.0, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [-15.0, 0.0, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [-15.0, 15.0, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [-7.5, -22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [-7.5, -15.0, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [-7.5, -7.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [-7.5, 0.0, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [-7.5, 7.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [-7.5, 15.0, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [-7.5, 22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [0.0, -15.0, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [0, 0, -100]) {
			cylinder(h = 200, r = 1.8);
		}
		translate(v = [0.0, 15.0, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [7.5, -22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [7.5, 7.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [7.5, 15.0, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
		translate(v = [7.5, 22.5, 0]) {
			translate(v = [0, 0, -100]) {
				cylinder(h = 200, r = 1.8);
			}
		}
	}
	union();
}
}

module unit_disc() {
difference() {
	union() {
		cylinder(h = 1, r = 1);
	}
	union();
}
}

module unit_block() {
difference() {
	union() {
		translate(v = [-0.5, -0.5, 0]) {
			cube(size = [1, 1, 1]);
		}
	}
	union();
}
}

module pin_clearance() {
difference() {
	union() {
		cylinder(h = 1, r = 1.8);
	}
	union();
}
}

module trap() {
difference() {
	union() {
		translate(v = [0, 0, 0]) {
			rotate(a = [0, 0, 0]) {
				difference() {
					union() {
						linear_extrude(height = 2.8) {
							polygon(points = [[3.464101615137755, 0.0], [1.7320508075688779, 3.0], [-1.7320508075688767, 3.0000000000000004], [-3.464101615137755, 4.2423009548996277e-16], [-1.732050807568879, -2.9999999999999996], [1.7320508075688752, -3.0000000000000018]]);
						}
						translate(v = [-1.75, -3.25, -0.3]) {
							cube(size = [3.5, 6.5, 0.3]);
						}
						translate(v = [-1.75, -1.75, -0.6]) {
							cube(size = [3.5, 3.5, 0.3]);
						}
						translate(v = [-1.75, -3.25, 2.8]) {
							cube(size = [3.5, 6.5, 0.3]);
						}
						translate(v = [-1.75, -1.75, 3.0999999999999996]) {
							cube(size = [3.5, 3.5, 0.3]);
						}
					}
					union();
				}
			}
		}
	}
	union();
}
}

module nut_m3() {
difference() {
	union() {
		translate(v = [0, 0, 0]) {
			rotate(a = [0, 0, 0]) {
				difference() {
					union() {
						linear_extrude(height = 2.4) {
							polygon(points = [[3.1754264805429417, 0.0], [1.5877132402714713, 2.75], [-1.5877132402714702, 2.7500000000000004], [-3.1754264805429417, 3.888775875324659e-16], [-1.5877132402714722, -2.7499999999999996], [1.5877132402714687, -2.7500000000000013]]);
						}
					}
					union();
				}
			}
		}
	}
	union();
}
}

module nut_m6() {
difference() {
	union() {
		translate(v = [0, 0, 0]) {
			rotate(a = [0, 0, 0]) {
				difference() {
					union() {
						linear_extrude(height = 5) {
							polygon(points = [[5.773502691896258, 0.0], [2.8867513459481295, 5.0], [-2.8867513459481278, 5.000000000000001], [-5.773502691896258, 7.07050159149938e-16], [-2.8867513459481318, -4.999999999999999], [2.886751345948125, -5.000000000000003]]);
						}
					}
					union();
				}
			}
		}
	}
	union();
}
}

module seat() {
difference() {
	union() {
		translate(v = [0, 0, 0]) {
			rotate(a = [0, 0, 0]) {
				difference() {
					union() {
						translate(v = [0, 0, -1.9]) {
							cylinder(h = 1.9, r1 = 1.8, r2 = 3.6);
						}
						translate(v = [0, 0, -12.0]) {
							cylinder(h = 12, r = 1.8);
						}
					}
					union();
				}
			}
		}
	}
	union();
}
}

module screw_body() {
difference() {
	union() {
		translate(v = [0, 0, 0]) {
			rotate(a = [0, 0, 0]) {
				difference() {
					union() {
						translate(v = [0, 0, -1.7]) {
							cylinder(h = 1.7, r1 = 1.5, r2 = 2.9);
						}
						translate(v = [0, 0, -12.0]) {
							cylinder(h = 12, r = 1.5);
						}
					}
					union();
				}
			}
		}
	}
	union();
}
}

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

check_fit(open_angle,contact_relief);
