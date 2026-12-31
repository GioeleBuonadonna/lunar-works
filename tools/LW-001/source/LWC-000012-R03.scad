// SPDX-License-Identifier: CERN-OHL-S-2.0
// LWC-000012 R03 | LW-001 F1B | mm | local coordinates
module p12(){difference(){union(){
translate([2,-4,-4])cube([4,8,8]);
translate([6,-2,-4])cube([10,4,8]);
translate([16,-4.5,-4.5])cube([43,9.0,9.0]);
translate([59,-10,-11.5])cube([9.5,20,23.0]);
translate([68.5,-3,-2.9])cube([27,6,5.8]);
}
}}
p12();
