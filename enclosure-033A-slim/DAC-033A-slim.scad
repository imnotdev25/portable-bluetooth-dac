// === DESCRIPTION ===
// Screw-closed case for the Rev 033A portable DAC PCB. All dimensions in mm.
// PCB datum is its USB-side left corner. Positive Y points toward the ESP32 antenna.
// Print parts are base, lid and plunger (print two). The assembly view includes the PCB
// and battery envelopes. The lid prints upside down, with its outside face on the bed.
//
// === PRINT SETTINGS ===
// Bambu Lab 0.4 mm nozzle, PETG, 0.20 mm layers, four walls, 20% gyroid, no supports.
// Use three M3 x 4 mm board screws and four M2.5 x 12 mm case screws.
// The 2.2 mm case pilots are intended for plastic screws or to be tapped M2.5.
part = "assembly"; // "assembly", "base", "lid", "plunger", "clash_base_pcb", "clash_base_battery", "clash_lid_pcb", "clash_lid_plungers", "clash_case_halves"
battery = [34,22,9];
$fn = 64;

eps = 0.02;
left = -46.5;
right = 71.5;
front = -3.4;
back = 44.6;
wall = 2.2;
floor = 1.6;
board_size = [65,35,1.6];
board_bottom = 4.8;
board_top = board_bottom + board_size.z;
split = board_top;
roof_inside = 12.4;
roof_top = 14;
battery_origin = [-43,7,floor+1];
board_mounts = [[4,4],[61,4],[3.65,28.45]];
case_mounts = [[-43.45,3.2],[68.45,3.2],[-43.45,38.8],[68.45,38.8]];
// KiCad positions are pad 1. Rotate each footprint's (3.25, 2.25) actuator offset.
power_pair = [[46.5+3.25,15.6+2.25],[57.5+2.25,17.75-3.25]];
boot_reset = [[3.8,12],[3.8,20.4]];
leds = [[16.8,2],[46,2],[50,2]];
usb_x = 39;
jack_y = 27.5;
// J4 F.Fab in case coordinates is X 8.10–13.85, Y 1.10–11.00.
uart_opening = [7.35,0.35,7.25,11.40];
assert(leds[0].x - 1.25 - uart_opening.x - uart_opening[2] >= 0.9);
usb_slot = [14,9];
jack_slot = [12,12];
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
lid_screw_length = 12;
lid_pilot_depth = 4.65;
lid_screw_engagement = lid_screw_length - (roof_top - split);
assert(lid_screw_engagement >= 4 && lid_screw_engagement < lid_pilot_depth);
plunger_drop = roof_inside-flange_height-board_top-switch_height;
pcb_mount_pilot_depth = 2.9;
assert(board_bottom-floor >= pcb_mount_pilot_depth);

assert(battery_origin.z + battery.z + 0.5 <= roof_inside,
       "Battery and tape need at least 0.5 mm roof clearance");
assert(battery_origin.x+battery.x < -4 && battery_origin.y+battery.y < 36,
       "Battery must stay in its side compartment");
assert(antenna.y+antenna[3] < back-wall, "ESP32 antenna overhang hits the wall");
assert(plunger_drop >= 0.15-1e-6 && plunger_drop <= 1.5, "Check the physical POWER/PAIR actuator height");
assert(abs((right-left)-118)<0.001 && abs((back-front)-48)<0.001);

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
    translate([right-wall-2,jack_y-jack_slot.x/2,board_top-3.3])
        cube([wall+2+eps,jack_slot.x,min(jack_slot.y-2.2,roof_inside-(board_top-3.3))]);
}
module battery_stop_rails() {
    // Low guides leave the battery lead end open. Use a thin pull-tab adhesive strip.
    for (y=[battery_origin.y-1.75,battery_origin.y+battery.y+0.55])
        translate([battery_origin.x+1,y,floor-eps]) cube([battery.x-2,1.2,1.15]);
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
                translate([p.x,p.y,floor-eps])
                    cylinder(h=split-floor+eps,d=5.8);
            }
            battery_stop_rails();
            // Shallow divider keeps the pouch away from the populated PCB.
            translate([-5,front+wall-eps,floor-eps])
                cube([1.7,back-front-2*wall+2*eps,2.4]);
        }
        holes(board_mounts,board_bottom-pcb_mount_pilot_depth,pcb_mount_pilot_depth+eps,2.6);
        holes(case_mounts,split-lid_pilot_depth,lid_pilot_depth+eps,2.2);
        connector_openings();
    }
}
module lid_installed() {
    difference() {
        union() {
            difference() {
                outer(split,roof_top-split);
                cavity(split-eps,roof_inside-split+eps);
            }
            holes(case_mounts,split,roof_top-split,5.8);
        }
        holes(case_mounts,split-eps,roof_top-split+2*eps,2.8);
        holes(power_pair,roof_inside-eps,roof_top-roof_inside+2*eps,stem_d+0.65);
        holes(boot_reset,roof_inside-eps,roof_top-roof_inside+2*eps,3.1);
        holes(leds,roof_inside-eps,roof_top-roof_inside+2*eps,2.5);
        for (y=esp_vent_rows) hull()
            for (x=esp_vent_ends)
                translate([x,y,roof_inside-eps])
                    cylinder(h=roof_top-roof_inside+2*eps,d=esp_vent_width);
        // Open top access to the 3.3 V UART header and its mating plug.
        translate([uart_opening.x,uart_opening.y,roof_inside-eps])
            cube([uart_opening[2],uart_opening[3],roof_top-roof_inside+2*eps]);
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
else if (part == "clash_lid_plungers") intersection() { lid_installed(); plungers_installed(); }
else if (part == "clash_case_halves") intersection() { base(); translate([0,0,eps]) lid_installed(); }
else assert(false, "Unknown part");
