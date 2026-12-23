// === DESCRIPTION ===
// Screw-closed case for the Rev 033A portable DAC PCB. All dimensions in mm.
// PCB datum is its USB-side left corner. Positive Y points toward the ESP32 antenna.
// Print parts are base, lid and plunger (print two). The assembly view includes the PCB
// and battery envelopes. The lid prints upside down, with its outside face on the bed.
//
// === PRINT SETTINGS ===
// Bambu Lab 0.4 mm nozzle, PETG, 0.20 mm layers, four walls, 20% gyroid, no supports.
// Use three M3 x 4 mm board screws and four M3 x 16 mm low-head case bolts.
// Use four conventional M3 hex nuts in the internal side-loading traps.
part = "assembly"; // "assembly", "base", "lid", "plunger", "clash_base_pcb", "clash_base_battery", "clash_lid_pcb", "clash_battery_pcb", "clash_lid_plungers", "clash_case_halves"
battery = [22,34,9]; // Rotate the 34 mm pouch length toward the antenna edge.
$fn = 64;

eps = 0.02;
left = -4;
right = 71;
front = -6.5;
back = 44.6;
wall = 2.2;
floor = 1.4;
board_size = [65,35,1.6];
board_bottom = 13.0;
board_top = board_bottom + board_size.z;
split = board_top;
roof_inside = 20.6;
roof_top = 22;
battery_origin = [9,0.5,floor+1];
board_mounts = [[4,4],[61,4],[3.65,28.45]];
case_mounts = [[0.3,-2.3],[66.7,-2.3],[0.3,40.3],[66.7,40.3]];
// KiCad positions are pad 1. Rotate each footprint's (3.25, 2.25) actuator offset.
power_pair = [[46.5+3.25,15.6+2.25],[57.5+2.25,17.75-3.25]];
usb_x = 39;
usb_slot = [14,9];
jack_y = 27.5;
jack_z = board_top + 2.5;
jack_throat = 4.4;
jack_face = 67.2; // Collar stays fixed to the PCB jack datum.
jack_recess_width = 12;
antenna = [8.4,35,18,6.56];
// Four rounded slots above the WROOM body. Keep these in the PCB compartment.
esp_vent_rows = [22,25.6,29.2,32.8];
esp_vent_ends = [12.2,23.0];
esp_vent_width = 1.8;
assert(esp_vent_rows[1]-esp_vent_rows[0]-esp_vent_width >= 1.6);
switch_height = 5;
flange_height = 0.8;
flange_d = 8;
stem_d = 5.6;
stem_h = roof_top-roof_inside+1.1;
case_boss_d = 8.4;
case_bolt_length = 16;
bolt_head_d = 6.3;
bolt_head_depth = 3.1;
nut_low_z = split+0.60;
nut_trap_height = 2.75;
nut_trap_flats = 5.85;
thread_relief_top = 19.6;
assert(bolt_head_depth+case_bolt_length > nut_low_z+2.4);
assert(bolt_head_depth+case_bolt_length < thread_relief_top);
assert(thread_relief_top < roof_inside);
plunger_drop = roof_inside-flange_height-board_top-switch_height;
pcb_mount_pilot_depth = 2.9;
assert(board_bottom-floor >= pcb_mount_pilot_depth);

assert(board_bottom-battery_origin.z-battery.z >= 1.6-1e-6,
       "Battery clearance to the underside of the PCB must cover solder and components");
// Keep the pouch clear in plan of the U7 comparator body at x = 37 mm.
assert(battery_origin.x+battery.x < 35);
assert(battery_origin.x >= 0 && battery_origin.y >= 0 &&
       battery_origin.x+battery.x <= board_size.x &&
       battery_origin.y+battery.y <= board_size.y,
       "Battery must remain directly under the PCB");
for (p=board_mounts)
    assert(p.x+2.9 < battery_origin.x || p.x-2.9 > battery_origin.x+battery.x ||
           p.y+2.9 < battery_origin.y || p.y-2.9 > battery_origin.y+battery.y);
assert(antenna.y+antenna[3] < back-wall, "ESP32 antenna overhang hits the wall");
assert(plunger_drop >= 0.15-1e-6 && plunger_drop <= 1.5, "Check the physical POWER/PAIR actuator height");
assert(abs((right-left)-75)<0.001 && abs((back-front)-51.1)<0.001);

module rounded_outline(x0,y0,x1,y1,r) {
    hull() for (x=[x0+r,x1-r],y=[y0+r,y1-r]) translate([x,y]) circle(r=r);
}
module outer(z,h) {
    translate([0,0,z]) linear_extrude(height=h)
        rounded_outline(left,front,right,back,4);
}
module cavity(z,h) {
    translate([0,0,z]) linear_extrude(height=h)
        rounded_outline(left+wall,front+wall,right-wall,back-wall,1.8);
}
module holes(positions,z,h,d) {
    for (p=positions) translate([p.x,p.y,z]) cylinder(h=h,d=d);
}
module connector_openings() {
    // Open through each wall with room for the molded plug body.
    translate([usb_x-usb_slot.x/2,front-eps,board_top-3.2])
        cube([usb_slot.x,wall+2,min(usb_slot.y,roof_inside-(board_top-3.2))]);
    // 4.4 mm straight throat for a nominal 4 mm opening at the jack face, with exterior overmold relief.
    translate([jack_face-1.6,jack_y,jack_z]) rotate([0,90,0])
        cylinder(d=jack_throat,h=right-jack_face+2);
    translate([jack_face+0.8,jack_y-jack_recess_width/2,jack_z-4.8])
        cube([right-jack_face,jack_recess_width,min(8.6,roof_inside-(jack_z-4.8))]);
}
module battery_stop_rails() {
    // Low guides leave the battery lead end open. Use a thin pull-tab adhesive strip.
    for (x=[battery_origin.x-1.75,battery_origin.x+battery.x+0.55])
        translate([x,battery_origin.y+1,floor-eps]) cube([1.2,battery.y-2,2.0]);
}
module base() {
    difference() {
        union() {
            difference() {
                outer(0,split);
                cavity(floor,split-floor+eps);
            }
            for (p=board_mounts) {
                translate([p.x,p.y,floor-eps])
                    cylinder(h=board_bottom-floor+eps,d=5.8);
            }
            for (p=case_mounts) {
                difference() {
                    translate([p.x,p.y,floor-eps])
                        cylinder(h=split-floor+eps,d=case_boss_d);
                    // Clear the PCB edge where the end of a boss extends beneath it.
                    translate([-0.20,-0.20,board_bottom-0.25])
                        cube([board_size.x+0.40,board_size.y+0.40,split-board_bottom+0.27]);
                }
            }
            battery_stop_rails();
            jack_collar(split-2,2);

        }
        holes(board_mounts,board_bottom-pcb_mount_pilot_depth,pcb_mount_pilot_depth+eps,2.6);
        holes(case_mounts,-eps,split+2*eps,3.4);
        holes(case_mounts,-eps,bolt_head_depth+eps,bolt_head_d);
        // A short 45 degree transition closes the head recess around the shaft.
        for (p=case_mounts) translate([p.x,p.y,bolt_head_depth-eps])
            cylinder(h=(bolt_head_d-3.4)/2+eps,d1=bolt_head_d,d2=3.4);
        connector_openings();
    }
}
module nut_traps() {
    for (p=case_mounts) {
        translate([p.x,p.y,nut_low_z])
            cylinder(h=nut_trap_height, d=nut_trap_flats/cos(30), $fn=6);
        // Slide each nut into its hex seat from the inside of the lid.
        slot_x = p.x < board_size.x/2 ? p.x+0.55 : p.x-5.2;
        translate([slot_x,p.y-nut_trap_flats/2,nut_low_z])
            cube([4.65,nut_trap_flats,nut_trap_height]);
    }
}
module jack_collar(z,h) {
    translate([jack_face-0.25,jack_y-7,z])
        cube([right-jack_face+0.25,14,h]);
}
module lid_installed() {
    difference() {
        union() {
            difference() {
                outer(split,roof_top-split);
                cavity(split-eps,roof_inside-split+eps);
            }
            holes(case_mounts,split,roof_top-split,case_boss_d);
            jack_collar(split,roof_inside-split+eps);
        }
        holes(case_mounts,split-eps,thread_relief_top-split+eps,3.4);
        nut_traps();
        // Keep the underside of the front lid bosses clear of the PCB edge.
        translate([-0.20,-0.20,split-eps])
            cube([board_size.x+0.40,board_size.y+0.40,0.35+eps]);
        holes(power_pair,roof_inside-eps,roof_top-roof_inside+2*eps,stem_d+0.65);
        for (y=esp_vent_rows) hull()
            for (x=esp_vent_ends)
                translate([x,y,roof_inside-eps])
                    cylinder(h=roof_top-roof_inside+2*eps,d=esp_vent_width);
        connector_openings();
    }
}
module lid() {
    translate([0,0,roof_top]) mirror([0,0,1]) lid_installed();
}
module plunger() {
    cylinder(h=flange_height,d=flange_d);
    translate([0,0,flange_height-eps]) cylinder(h=stem_h+eps,d=stem_d);
}
module pcb_envelope() {
    difference() {
        translate([0,0,board_bottom+eps])
            cube([board_size.x,board_size.y,board_size.z-eps]);
        holes(board_mounts,board_bottom,board_size.z+eps,3.2);
    }
    translate([antenna.x,antenna.y-eps,board_top-eps]) cube([antenna[2],antenna[3]+eps,3.1+eps]);
}
module battery_envelope() { translate(battery_origin) cube(battery); }
module plungers_installed() {
    for (p=power_pair) translate([p.x,p.y,roof_inside-flange_height-eps]) plunger();
}
module assembly() {
    color("#333944") base();
    color("#576273",0.42) translate([0,0,0.1]) lid_installed();
    color("#218065") pcb_envelope();
    color("#a9bbc7") battery_envelope();
    color("#f6a841") plungers_installed();
}

if (part == "base") base();
else if (part == "lid") lid();
else if (part == "plunger") plunger();
else if (part == "assembly") assembly();
else if (part == "clash_base_pcb") intersection() { base(); pcb_envelope(); }
else if (part == "clash_base_battery") intersection() { base(); battery_envelope(); }
else if (part == "clash_lid_pcb") intersection() { lid_installed(); pcb_envelope(); }
else if (part == "clash_battery_pcb") intersection() { pcb_envelope(); battery_envelope(); }
else if (part == "clash_lid_plungers") intersection() { lid_installed(); plungers_installed(); }
else if (part == "clash_case_halves") intersection() { base(); translate([0,0,eps]) lid_installed(); }
else assert(false, "Unknown part");
