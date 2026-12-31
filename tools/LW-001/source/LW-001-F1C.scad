// SPDX-License-Identifier: CERN-OHL-S-2.0
// LW-001 F1C. Nominal motion in mm. Five illustrative states.
// LWC-000010 R02 | LW-001 F1C | mm | local coordinates
module p10(){difference(){union(){
translate([0,-27.5,-12.0])cube([216,55.0,24.0]);
}
translate([9.6,-25.15,-14])cube([4.800000000000001,4.799999999999997,28]);
translate([71.6,-25.15,-14])cube([4.800000000000011,4.799999999999997,28]);
translate([139.6,-25.15,-14])cube([4.800000000000011,4.799999999999997,28]);
translate([201.6,-25.15,-14])cube([4.800000000000011,4.799999999999997,28]);
translate([9.6,20.35,-14])cube([4.800000000000001,4.799999999999997,28]);
translate([71.6,20.35,-14])cube([4.800000000000011,4.799999999999997,28]);
translate([139.6,20.35,-14])cube([4.800000000000011,4.799999999999997,28]);
translate([201.6,20.35,-14])cube([4.800000000000011,4.799999999999997,28]);
translate([0,0,-13])linear_extrude(26)polygon([[-1,-6.5],[9,-6.5],[9,-13],[49,-13],[49,-5],[59,-5],[59,-15.5],[86,-15.5],[86,-10.8],[91,-10.8],[91,-15.5],[202,-15.5],[202,13],[130,13],[120,18],[59,18],[59,5],[49,5],[49,13],[9,13],[9,6.5],[-1,6.5]]);
}}

// LWC-000011 R01 | LW-001 F1C | mm | local coordinates
module p11(){difference(){union(){
translate([0,-27.5,0])cube([216,55.0,4]);
translate([72,11.5,-5])cube([72,1.3000000000000007,5]);
}
translate([9.6,-25.15,-14])cube([4.800000000000001,4.799999999999997,28]);
translate([71.6,-25.15,-14])cube([4.800000000000011,4.799999999999997,28]);
translate([139.6,-25.15,-14])cube([4.800000000000011,4.799999999999997,28]);
translate([201.6,-25.15,-14])cube([4.800000000000011,4.799999999999997,28]);
translate([9.6,20.35,-14])cube([4.800000000000001,4.799999999999997,28]);
translate([71.6,20.35,-14])cube([4.800000000000011,4.799999999999997,28]);
translate([139.6,20.35,-14])cube([4.800000000000011,4.799999999999997,28]);
translate([201.6,20.35,-14])cube([4.800000000000011,4.799999999999997,28]);
}}

// LWC-000012 R03 | LW-001 F1C | mm | local coordinates
module p12(){difference(){union(){
translate([2,-4,-4])cube([4,8,8]);
translate([6,-2,-4])cube([10,4,8]);
translate([16,-4.5,-4.5])cube([43,9.0,9.0]);
translate([59,-10,-11.5])cube([9.5,20,23.0]);
translate([68.5,-3,-2.9])cube([27,6,5.8]);
}
}}

// LWC-000013 R02 | LW-001 F1C | mm | local coordinates
module p13(){difference(){union(){
translate([0,-15,-11.5])cube([40,26,23.0]);
}
translate([-1,-3.5,-3.5])cube([38,7.0,7.0]);
translate([5.6,-13.2,-6.3])cube([8.4,25.2,12.6]);
translate([6.9,-14,-3.1])cube([6.2,1,6.2]);
}}

// LWC-000007 R02 | LW-001 F1C | mm | local coordinates
module p7(){difference(){union(){
translate([0,-6,-6])cube([8,24,12]);
}
translate([-1,1,-3.6])cube([10,9,7.2]);
}}

// LWC-000014 R01 | LW-001 F1C | mm | local coordinates
module p14(){difference(){union(){
translate([-40,-4,-4])cube([12,8,8]);
translate([-28,-6,-11.5])cube([37,12,23.0]);
translate([9,-11,-11.5])cube([6,22,23.0]);
}
translate([2,-4.45,-12])cube([4.45,8.9,24]);
translate([6.45,-2.45,-12])cube([9.55,4.9,24]);
}}

// phase 0 ready, 1 ramp midpoint, 2 release, 3 contact, 4 withdrawn before gate return
phase=1;section=true;
q=[0,20.5,24.5,24.5,0][phase]; h=[0,19,23,2,0][phase]; d=[0,2,4,4,4][phase];
module coil(l,r,w,n){
N=24*n;
function v(i)=[w+(l-2*w)*i/N,r*cos(360*n*i/N),r*sin(360*n*i/N)];
for(i=[0:N-1])hull(){translate(v(i))sphere(w,$fn=10);translate(v(i+1))sphere(w,$fn=10);}}
difference(){union(){
color("SlateGray")p10();
color("Silver")translate([0,0,12])p11();
color("Silver")translate([216,0,-12])rotate([0,180,0])p11();
color("Ivory")translate([q,0,0])p12();
color("Orange")translate([q,0,0])p14();
color("SteelBlue")translate([91+h,0,0])p13();
color("Crimson")translate([97+h,-d,0])p7();
}if(section)translate([-60,-40,0])cube([300,80,40]);}
color("SeaGreen")translate([15+q,0,0])coil(34-q,9,.525,7);
color("Violet")translate([101+h,-14,0])rotate([0,0,90])coil(8-d,2.45,.18,7);
color("Gold")translate([131+h,0,0])coil(71-h,9.5,.8,12);
module washer(){difference(){cylinder(d=9,h=.8,$fn=40);translate([0,0,-.1])cylinder(d=4.3,h=1,$fn=40);}}
if(!section)for(x=[12,74,142,204], y=[-22.75,22.75])translate([x,y,0]){
translate([0,0,-20.8])cylinder(d=7,h=4,$fn=32);
translate([0,0,-16.8])cylinder(d=4,h=40,$fn=32);
translate([0,0,-16.8])washer();translate([0,0,16])washer();
translate([0,0,16.8])difference(){cylinder(d=7/cos(30),h=3.2,$fn=6);translate([0,0,-.1])cylinder(d=4,h=4,$fn=32);}}
