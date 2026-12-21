// oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth  |  test  |  mm
// F5 shows transparent context. F6 leaves only collisions. Empty means clear.
// Separate touching hardware faces by this many mm for display only.
contact_relief = 0.01;
open_angle = 45; // [0:0.5:90]
/* [Hidden] */
$fn=72;
bore = 6.5;
edgeRadius = 1.5;
inset = 7.5;
pitch = 15;
plateRadius = 7;
small = 3.6;
trim = 1;
door = 10.5;
edge = 16.17;
frame = 17.5;
layer = 6.8;
margin = 0.5;
panel = 12;
pin = 3;
columns = 3;
rows = 4;
plate = 3;
cOffset = 1.02;
cSetback = -8.34;
clearancePreviewLength = 15;
cornerAF = 10;
cornerBore = 6;
cornerCylinder = 15;
cornerDepth = 5;
eOffset = 0;
eSetback = -8.4;
fOffset = 5.5;
fSetback = 6.34;
forkGap = 7.6;
gOffset = 4.45;
gSetback = 7.12;
guideDepth = 5.4;
head = 7.2;
headDepth = 1.9;
headMetal = 5.8;
headMetalDepth = 1.7;
hexAF = 10.25;
hexDepth = 5.5;
innerR = 3.5;
lower = 6.8;
mountLength = 12;
neckR = 3;
nutAF = 5.5;
nutHeight = 2.4;
outerR = 4.5;
pegBossDepth = 8;
pegLength = 20;
pegRadius = 4.3;
screwLength = 20;
socketAF = 2;
socketDepth = 1.2;
spacerHeight = 7.2;
spacerRadius = 3.2;
trapAF = 6;
trapFloor = 1.6;
trapHeight = 2.8;
upper = 6.8;
web = 0.8;
AB = 18.7842;
AC = 18.3;
BD = 15.3;
CD = 11.65;
DE = 20.65;
DG = 23.7;
EF = 31.3;
FG = 17.6696;
turn4 = 20.4;
turn5 = 8.2;
mounting = [[-7.5, -22.5], [7.5, -22.5], [-7.5, 22.5], [7.5, 22.5]];
u0 = 10.692725986707956;
u1 = 107.97869862942025;
bed = [[35.5, 28.0, 0], [93.0, 35.5, 0], [9.5, 74.5, 0], [40.8, 81.69801277719549, 0], [18.9, 95.69801277719549, 0], [73.60000000000001, 95.69801277719549, 0], [18.84, 116.19801277719549, 0], [77.2876966725146, 116.19801277719549, 0]];
corner_points = [[-15, -22.5], [15, -22.5], [-15, 22.5], [15, 22.5]];
explode = 14;
teal = "#00b1b7";
black = "#202020";
steel = "#919496";
origin_AB = 4.2841999999999985;
origin_FG = 3.169599999999999;
link_AC = [[[0, 0], [18.3, 0]], [[0, 0], [18.3, 0]], 3.5, []];
link_BDE = [[[0, 0], [15.3, 0], [34.65487308300756, -7.198012777195483]], [[0, 0], [15.3, 0], [24.33257825395842, -5.3329780691577415], [34.65487308300756, -7.198012777195483]], 3.5, []];
link_EF = [[[0, 0], [31.3, 0], [-8.4, 0], [24.96, 5.5]], [[-8.4, 0], [0, 0], [15.65, 4.5], [31.3, 0], [24.96, 5.5]], 4.5, [[-8.4, 0], [24.96, 5.5]]];
clamp_EF = [[-8.4, 0], [24.96, 5.5]];
link_CDG = [[[0, 0], [11.65, 0], [35.1076966725146, 3.3803057288206255], [-8.34, 1.02], [27.425791153461617, 6.7692919483770435]], [[-8.34, 1.02], [0, 0], [11.65, 0], [22.55160052076533, 7.430855003675489], [35.1076966725146, 3.3803057288206255], [27.425791153461617, 6.7692919483770435]], 4.5, [[-8.34, 1.02], [27.425791153461617, 6.7692919483770435]]];
clamp_CDG = [[-8.34, 1.02], [27.425791153461617, 6.7692919483770435]];
axes = [[0, 1], [5, 6], [0, 2], [1, 3], [4, 5], [4, 5], [2, 3], [2, 3]];
sides = [0, 0, 0, 0, 1, -1, 1, -1];
links = [undef, undef, link_AC, link_BDE, link_EF, link_EF, link_CDG, link_CDG];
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
		translate(v = [15.0, 15.0, 0]) {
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
						translate(v = [0, 0, -20.0]) {
							cylinder(h = 20, r = 1.8);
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
						translate(v = [0, 0, -20.0]) {
							cylinder(h = 20, r = 1.5);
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

module mount_body() {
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

check_fit(open_angle,contact_relief);
