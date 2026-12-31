// SPDX-License-Identifier: CERN-OHL-S-2.0
// LWC-000014 R01 | LW-001 E | mm | local coordinates
module part(){difference(){union(){
translate([-40,-4,-4])cube([12,8,8]);
translate([-28,-6,-11.5])cube([37,12,23.0]);
translate([9,-11,-11.5])cube([6,22,23.0]);
}
translate([2,-4.45,-12])cube([4.45,8.9,24]);
translate([6.45,-2.45,-12])cube([9.55,4.9,24]);
}}
part();
