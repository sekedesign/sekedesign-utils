/*
 * snap_fit.scad — parametric cantilever snap-fit joint.
 *
 * Snap fits replace screws: fewer parts, faster assembly, and
 * design-for-disassembly (pry the tab, don't drill it out).
 * Tuned here for FDM printing with recycled PLA/PETG — keep the
 * tab length >= 5x its thickness and stay under ~4% strain for
 * recycled rPETG.
 *
 * Render a single joint, or call snap_fit() in an assembly.
 */

/* [Tab] */
tab_length    = 30;   // mm — cantilever length from root
tab_thickness = 4;    // mm — keep L/t >= 5 for sane strain
tab_width     = 10;   // mm

/* [Hook] */
hook_height   = 4;    // mm — engagement depth
lead_angle    = 30;   // deg — insertion ramp
return_angle  = 45;   // deg — release ramp (< ~60° stays demountable)

/* [Base] */
base_width    = 14;   // mm
base_height   = 8;    // mm — wall the tab springs from

$fn = 48;

lead_run   = hook_height / tan(lead_angle);
return_run = hook_height / tan(return_angle);
hook_base  = lead_run + return_run;

module snap_fit() {
  // root block
  cube([tab_thickness * 2, tab_width, base_height]);

  // cantilever beam
  translate([0, 0, base_height])
    cube([tab_length, tab_width, tab_thickness]);

  // hook: wedge on the free end — steep return face toward the
  // root, shallow lead ramp toward the tip
  translate([tab_length - hook_base, tab_width, base_height + tab_thickness])
    rotate([90, 0, 0])
      linear_extrude(height = tab_width)
        polygon([[0, 0], [return_run, hook_height], [hook_base, 0]]);
}

// demo: one joint
snap_fit();
