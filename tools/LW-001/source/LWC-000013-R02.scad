// SPDX-License-Identifier: CERN-OHL-S-2.0
// LWC-000013 R02 | LW-001 F1C | mm | local coordinates
module part(){difference(){union(){
translate([0,-15,-11.5])cube([40,26,23.0]);
}
translate([-1,-3.5,-3.5])cube([38,7.0,7.0]);
translate([5.6,-13.2,-6.3])cube([8.4,25.2,12.6]);
translate([6.9,-14,-3.1])cube([6.2,1,6.2]);
}}
part();
