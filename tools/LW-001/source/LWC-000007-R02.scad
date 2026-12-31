// SPDX-License-Identifier: CERN-OHL-S-2.0
// LWC-000007 R02 | LW-001 F1 | mm | local coordinates
module p7(){difference(){union(){
translate([0,-6,-6])cube([8,24,12]);
}
translate([-1,1,-3.6])cube([10,9,7.2]);
}}
p7();
