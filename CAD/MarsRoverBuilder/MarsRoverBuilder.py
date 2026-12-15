# MarsRoverBuilder.py — Fusion 360 Parametric CAD Generator (Rev 2 — 1:1 Verified)
# Exact 1:1 implementation of rover_design.md + BOM Google Sheet verification:
# - Imports real 1:1 STEP models (Adafruit #3777 TT Motor, FreeCAD TowerPro SG90)
# - Models every 623ZZ bearing, M3/M2 screw, washer, and nyloc nut in 98_Fasteners
# - Fixes all 7 fit/clearance issues caught during 1:1 STEP + datasheet audit:
#   1. TT Motor Ø4.6 mm alignment nub clearance hole (11.25 mm behind shaft) + 3 mm plate
#   2. TT Motor M3 holes at 20.5 mm behind shaft, 17.6 mm pitch (Ø3.6 mm)
#   3. Steering Knuckle SG90 bracket riser moved inboard + rounded Top Cap (zero ±45° collision)
#   4. Mastcam-Z Pan SG90 shelf lowered to Z = 182.0 mm (exact +14.0 mm spline-to-turntable fit)
#   5. Mastcam-Z Tilt SG90 raised to Z = 223.0 mm (2.7 mm clear above Z = 199 turntable)
#   6. Omron V-156-1C25 recessed to M3 holes at Z = 68.0 mm (OP = 20.7 mm -> clicks at Z = 88.7 mm)
#      + bridge terminal pass-through slot
#   7. Both bare LM2596 bucks moved cleanly inside Rear Half with universal snap cradles;
#      L298N shifted 5 mm inboard for wire clearance from Left Rocker Pivot Boss.
#
# Global Origin (0,0,0): Center of bottom exterior face of Main Chassis Tub.
#   +X = Right | +Y = Forward | +Z = Up
#   Floor plane: Z = -45.5 mm (for Ø66 mm TT wheels)

import adsk.core
import adsk.fusion
import traceback
import math
import os


REF_PARTS_DIR = r"d:\College-Files\5th-term\IoT\Finpro\CAD\ReferenceParts"


def mm(v):
    """Convert millimeters to Fusion 360 internal centimeters."""
    return float(v) * 0.1


# =============================================================================
# LOW-LEVEL GEOMETRY HELPERS (Axis-safe via modelToSketchSpace)
# =============================================================================

def new_comp(root, name):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = name
    return comp


def offset_plane(comp, base_plane, offset_mm, axis='z'):
    """Offset a construction plane to exact world coordinate `offset_mm` along axis."""
    n = base_plane.geometry.normal
    sign = {'x': n.x, 'y': n.y, 'z': n.z}[axis]
    signed_off = offset_mm if sign >= 0 else -offset_mm
    planes = comp.constructionPlanes
    inp = planes.createInput()
    inp.setByOffset(base_plane, adsk.core.ValueInput.createByReal(mm(signed_off)))
    return planes.add(inp)


def all_profiles(sk):
    col = adsk.core.ObjectCollection.create()
    for i in range(sk.profiles.count):
        col.add(sk.profiles.item(i))
    return col


def extrude_profiles(comp, profs, dist_mm, op, flip=False):
    extrudes = comp.features.extrudeFeatures
    inp = extrudes.createInput(profs, op)
    # CRITICAL: Restrict Cut operations strictly to this component's own bodies so
    # rebuilding any part NEVER slices screws or bearings in other components!
    if op == adsk.fusion.FeatureOperations.CutFeatureOperation and comp.bRepBodies.count > 0:
        inp.participantBodies = [comp.bRepBodies.item(i) for i in range(comp.bRepBodies.count)]
    d = mm(abs(dist_mm))
    if flip or dist_mm < 0:
        inp.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-d))
    else:
        inp.setDistanceExtent(False, adsk.core.ValueInput.createByReal(d))
    return extrudes.add(inp)


def add_box(comp, x1, x2, y1, y2, z1, z2,
            op=adsk.fusion.FeatureOperations.JoinFeatureOperation):
    """Create or cut an axis-aligned box [x1..x2, y1..y2, z1..z2] in mm."""
    if x1 > x2: x1, x2 = x2, x1
    if y1 > y2: y1, y2 = y2, y1
    if z1 > z2: z1, z2 = z2, z1
    pl = offset_plane(comp, comp.xYConstructionPlane, z1)
    sk = comp.sketches.add(pl)
    p1 = sk.modelToSketchSpace(adsk.core.Point3D.create(mm(x1), mm(y1), mm(z1)))
    p2 = sk.modelToSketchSpace(adsk.core.Point3D.create(mm(x2), mm(y2), mm(z1)))
    sk.sketchCurves.sketchLines.addTwoPointRectangle(p1, p2)
    return extrude_profiles(comp, sk.profiles.item(0), z2 - z1, op)


def add_cyl_z(comp, cx, cy, z1, z2, dia,
              op=adsk.fusion.FeatureOperations.JoinFeatureOperation):
    """Create or cut a Z-axis cylinder centered at (cx, cy) from z1 to z2."""
    if z1 > z2: z1, z2 = z2, z1
    pl = offset_plane(comp, comp.xYConstructionPlane, z1)
    sk = comp.sketches.add(pl)
    c = sk.modelToSketchSpace(adsk.core.Point3D.create(mm(cx), mm(cy), mm(z1)))
    sk.sketchCurves.sketchCircles.addByCenterRadius(c, mm(dia / 2.0))
    return extrude_profiles(comp, sk.profiles.item(0), z2 - z1, op)


def add_cyl_x(comp, x1, x2, cy, cz, dia,
              op=adsk.fusion.FeatureOperations.JoinFeatureOperation):
    """Create or cut an X-axis cylinder centered at (cy, cz) from x1 to x2."""
    if x1 > x2: x1, x2 = x2, x1
    pl = offset_plane(comp, comp.yZConstructionPlane, x1, 'x')
    sk = comp.sketches.add(pl)
    c = sk.modelToSketchSpace(adsk.core.Point3D.create(mm(x1), mm(cy), mm(cz)))
    sk.sketchCurves.sketchCircles.addByCenterRadius(c, mm(dia / 2.0))
    flip = (pl.geometry.normal.x < 0)
    return extrude_profiles(comp, sk.profiles.item(0), x2 - x1, op, flip=flip)


def add_cyl_y(comp, cx, y1, y2, cz, dia,
              op=adsk.fusion.FeatureOperations.JoinFeatureOperation):
    """Create or cut a Y-axis cylinder centered at (cx, cz) from y1 to y2."""
    if y1 > y2: y1, y2 = y2, y1
    pl = offset_plane(comp, comp.xZConstructionPlane, y1, 'y')
    sk = comp.sketches.add(pl)
    c = sk.modelToSketchSpace(adsk.core.Point3D.create(mm(cx), mm(y1), mm(cz)))
    sk.sketchCurves.sketchCircles.addByCenterRadius(c, mm(dia / 2.0))
    flip = (pl.geometry.normal.y < 0)
    return extrude_profiles(comp, sk.profiles.item(0), y2 - y1, op, flip=flip)


def add_bar_yz(comp, x1, x2, y1, z1, y2, z2, width,
               op=adsk.fusion.FeatureOperations.JoinFeatureOperation):
    """Create a solid straight link in the YZ plane between (y1,z1) and (y2,z2),
    extruded from x1 to x2, with rounded end bosses of diameter = width."""
    if x1 > x2: x1, x2 = x2, x1
    dy = y2 - y1
    dz = z2 - z1
    length = math.hypot(dy, dz)
    if length < 1e-4:
        return add_cyl_x(comp, x1, x2, y1, z1, width, op)
    ny = -dz / length * (width / 2.0)
    nz = dy / length * (width / 2.0)

    pl = offset_plane(comp, comp.yZConstructionPlane, x1, 'x')
    sk = comp.sketches.add(pl)
    pts_w = [
        (y1 + ny, z1 + nz),
        (y2 + ny, z2 + nz),
        (y2 - ny, z2 - nz),
        (y1 - ny, z1 - nz),
    ]
    pts_s = [sk.modelToSketchSpace(adsk.core.Point3D.create(mm(x1), mm(py), mm(pz)))
             for py, pz in pts_w]
    lines = sk.sketchCurves.sketchLines
    for i in range(4):
        lines.addByTwoPoints(pts_s[i], pts_s[(i + 1) % 4])
    normal_x = pl.geometry.normal.x
    flip = (normal_x < 0)
    extrude_profiles(comp, sk.profiles.item(0), x2 - x1, op, flip=flip)
    end_op = adsk.fusion.FeatureOperations.JoinFeatureOperation if op == adsk.fusion.FeatureOperations.NewBodyFeatureOperation else op
    for py, pz in ((y1, z1), (y2, z2)):
        try:
            add_cyl_x(comp, x1, x2, py, pz, width, end_op)
        except RuntimeError:
            pass


def cut_holes_z(comp, points_xy, z1, z2, dia):
    """Batch-cut vertical Z holes at a list of (x, y) coordinates."""
    if z1 > z2: z1, z2 = z2, z1
    pl = offset_plane(comp, comp.xYConstructionPlane, z1)
    sk = comp.sketches.add(pl)
    circles = sk.sketchCurves.sketchCircles
    for cx, cy in points_xy:
        c = sk.modelToSketchSpace(adsk.core.Point3D.create(mm(cx), mm(cy), mm(z1)))
        circles.addByCenterRadius(c, mm(dia / 2.0))
    return extrude_profiles(comp, all_profiles(sk), z2 - z1,
                            adsk.fusion.FeatureOperations.CutFeatureOperation)


def cut_sg90_horn_pocket_z(comp, cx, cy, z1, z2, arm_dir_y=1.0):
    """Cut the EXACT 1:1 tapered teardrop pocket for a real TowerPro SG90 1-arm white horn
    (SG90_Horn_FreeCAD.step: Ø8.0 hub -> Ø3.0 tip at 17.0 mm, with +0.35 mm PLA clearance):
      - Hub circle: Ø8.7 mm (R = 4.35 mm) at (cx, cy)
      - Tip circle: Ø3.7 mm (R = 1.85 mm) at (cx, cy + arm_dir_y * 17.0 mm)
      - Smooth tangent trapezoid connecting hub to tip!
    """
    if z1 > z2: z1, z2 = z2, z1
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
    r1, r2, L = 4.35, 1.85, 17.0
    pl = offset_plane(comp, comp.xYConstructionPlane, z1, 'z')
    sk = comp.sketches.add(pl)
    circles = sk.sketchCurves.sketchCircles
    lines = sk.sketchCurves.sketchLines
    c1 = sk.modelToSketchSpace(adsk.core.Point3D.create(mm(cx), mm(cy), mm(z1)))
    c2 = sk.modelToSketchSpace(adsk.core.Point3D.create(mm(cx), mm(cy + arm_dir_y * L), mm(z1)))
    circles.addByCenterRadius(c1, mm(r1))
    circles.addByCenterRadius(c2, mm(r2))
    # Exact outer tangent lines between circle (0,0,r1) and (0,L,r2)
    sin_a = (r1 - r2) / L
    cos_a = math.sqrt(max(0.0, 1.0 - sin_a * sin_a))
    pts = [
        (cx + r1 * cos_a, cy + arm_dir_y * (r1 * sin_a)),
        (cx + r2 * cos_a, cy + arm_dir_y * (L + r2 * sin_a)),
        (cx - r2 * cos_a, cy + arm_dir_y * (L + r2 * sin_a)),
        (cx - r1 * cos_a, cy + arm_dir_y * (r1 * sin_a)),
    ]
    ps = [sk.modelToSketchSpace(adsk.core.Point3D.create(mm(px), mm(py), mm(z1))) for px, py in pts]
    for i in range(4):
        lines.addByTwoPoints(ps[i], ps[(i + 1) % 4])
    extrude_profiles(comp, all_profiles(sk), z2 - z1, CUT)


def cut_sg90_horn_pocket_x(comp, x1, x2, cy, cz, arm_dir_z=1.0):
    """Cut the EXACT 1:1 tapered teardrop SG90 horn pocket along X (for Mastcam-Z Tilt cheek)."""
    if x1 > x2: x1, x2 = x2, x1
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
    r1, r2, L = 4.35, 1.85, 17.0
    pl = offset_plane(comp, comp.yZConstructionPlane, x1, 'x')
    sk = comp.sketches.add(pl)
    circles = sk.sketchCurves.sketchCircles
    lines = sk.sketchCurves.sketchLines
    c1 = sk.modelToSketchSpace(adsk.core.Point3D.create(mm(x1), mm(cy), mm(cz)))
    c2 = sk.modelToSketchSpace(adsk.core.Point3D.create(mm(x1), mm(cy), mm(cz + arm_dir_z * L)))
    circles.addByCenterRadius(c1, mm(r1))
    circles.addByCenterRadius(c2, mm(r2))
    sin_a = (r1 - r2) / L
    cos_a = math.sqrt(max(0.0, 1.0 - sin_a * sin_a))
    pts = [
        (cy + r1 * cos_a, cz + arm_dir_z * (r1 * sin_a)),
        (cy + r2 * cos_a, cz + arm_dir_z * (L + r2 * sin_a)),
        (cy - r2 * cos_a, cz + arm_dir_z * (L + r2 * sin_a)),
        (cy - r1 * cos_a, cz + arm_dir_z * (r1 * sin_a)),
    ]
    ps = [sk.modelToSketchSpace(adsk.core.Point3D.create(mm(x1), mm(py), mm(pz))) for py, pz in pts]
    for i in range(4):
        lines.addByTwoPoints(ps[i], ps[(i + 1) % 4])
    flip = (pl.geometry.normal.x < 0)
    extrude_profiles(comp, all_profiles(sk), x2 - x1, CUT, flip=flip)


def add_sg90_bracket_z(comp, cx, cy, z_top_arm, side_sign):
    """Build a screw-down SG90 servo L-bracket above a steering pivot (cx, cy).
    Verified against FreeCAD SG90 1:1 STEP:
    - Body: 22.5 x 11.82 mm -> cutout 23.2 x 12.6 mm
    - Spline offset: 5.9 mm from near end -> cutout Y: cy-6.0 .. cy+17.2
    - M2 holes: -8.25 mm & +19.25 mm from spline (27.5 mm pitch, Ø2.2 mm)
    - Top of plate Z = 59.5 mm -> inverted SG90 spline tip reaches Z = 48.0 mm
      (2.0 mm clear of Z = 46.0 Top Cap; horn sits dead-center in Z = 48.5..50.5 slot!)
    - Vertical riser sits 19.0 mm inboard of (cx, cy) -> zero ±45° collision with Top Cap!
    """
    riser_x1 = cx - side_sign * 24.5
    riser_x2 = cx - side_sign * 19.0
    # Raised +2 mm (Z = 57.5..61.5) so Trim Disc sits at Z = 48.5..52.5,
    # leaving 1.1 mm clean clearance above the static M3 pivot bolt head (Z = 45.0..47.4)!
    z_plate1 = z_top_arm + 16.5   # Z = 57.5 mm
    z_plate2 = z_top_arm + 20.5   # Z = 61.5 mm

    # Vertical support pillar (19 mm inboard of pivot -> full ±45° steering clearance!)
    add_box(comp, riser_x1, riser_x2, cy - 7.5, cy + 7.5, z_top_arm, z_plate2)
    # Horizontal SG90 screw-down mounting plate
    plate_y1 = cy - 11.5
    plate_y2 = cy + 23.5
    plate_x1 = cx - 9.5
    plate_x2 = cx + 9.5
    add_box(comp, min(plate_x1, riser_x1, riser_x2), max(plate_x2, riser_x1, riser_x2),
            plate_y1, plate_y2, z_plate1, z_plate2)
    # SG90 body cutout: 23.2 mm (Y) x 12.6 mm (X), spline at cy
    add_box(comp, cx - 6.3, cx + 6.3, cy - 6.0, cy + 17.2, z_plate1 - 1.0, z_plate2 + 1.0,
            adsk.fusion.FeatureOperations.CutFeatureOperation)
    # 2x SG90 flange screw holes (Ø2.2 mm, 27.5 mm pitch: -8.25 & +19.25 from spline)
    cut_holes_z(comp, [(cx, cy - 8.25), (cx, cy + 19.25)],
                z_plate1 - 1.0, z_plate2 + 1.0, 2.2)


# =============================================================================
# 1. CHASSIS FRONT HALF (160 x 120 x 70 mm, Y: 0..+120)
# =============================================================================

def build_chassis_front(root):
    c = new_comp(root, "01_Chassis_Front_Half")
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation

    # Outer shell 160 x 120 x 70 mm
    add_box(c, -80, 80, 0, 120, 0, 70, NEW)
    # Hollow interior (3 mm walls, 4 mm floor, open at Y=0 join face & top Z=70)
    add_box(c, -77, 77, -1, 117, 4, 71, CUT)

    # Internal joining flange at Y = 0..8 mm (bolts to Rear Half with 4x M3x20; Z=60 clears Z=32..56 rocker boss!)
    add_box(c, -77, -67, 0, 8, 4, 66, JOIN)
    add_box(c, 67, 77, 0, 8, 4, 66, JOIN)
    add_cyl_y(c, -72, -1, 9, 20, 3.3, CUT)
    add_cyl_y(c, -72, -1, 9, 60, 3.3, CUT)
    add_cyl_y(c, 72, -1, 9, 20, 3.3, CUT)
    add_cyl_y(c, 72, -1, 9, 60, 3.3, CUT)

    # Front-Right Mastcam-Z reinforced deck (X: +20..+80, Y: +65..+120, Z: 66..70) [Matches Perseverance!]
    add_box(c, 20, 80, 65, 120, 66, 70, JOIN)
    # Mastcam-Z base flange 4x M3 holes around (+55, +95), 24x24 mm bolt pattern
    cut_holes_z(c, [(43, 83), (67, 83), (43, 107), (67, 107)], 65, 71, 3.3)
    # Center cable pass-through hole Ø12 mm under Mastcam-Z
    add_cyl_z(c, 55, 95, 65, 71, 12.0, CUT)

    # Front-Left battery hatch support lip (3 mm ledge at Z = 67..70, clear of Y=25 hinge column)
    add_box(c, -77, 20, 110, 117, 67, 70, JOIN)
    add_box(c, -77, -68, 25.5, 117, 67, 70, JOIN)
    add_box(c, -77, 20, 25.5, 31.5, 67, 70, JOIN)
    cut_holes_z(c, [(-71, 28.5), (-71, 113.5)], 66, 71, 2.8)  # M3 self-tap for hatch

    # Cross-bridge at Y = +10..+26, Z = 66..70 for Front Helipad Hinge Standoffs
    add_box(c, -77, 77, 10, 26, 66, 70, JOIN)
    # Helipad front hinge standoff mounting holes OUTSIDE clevis at (±60 ± 14, +18)
    cut_holes_z(c, [(-74, 18), (-46, 18), (46, 18), (74, 18)], 65, 71, 3.3)

    # Internal 2S 18650 Battery Cradle (78.5 x 42.0 mm pocket for 77x41x20.5 mm holder)
    add_box(c, -24.0, -21.0, 34, 113, 4, 18, JOIN)
    add_box(c, 21.0, 24.0, 34, 113, 4, 18, JOIN)
    add_box(c, -24.0, 24.0, 31, 34, 4, 18, JOIN)

    # Left Front Wall KCD1-101 Rocker Power Switch cutout (19.2 x 13.0 mm at X=-80, Y=85, Z=45)
    add_box(c, -81, -76, 85 - 9.6, 85 + 9.6, 45 - 6.5, 45 + 6.5, CUT)

    return c


# =============================================================================
# 2. CHASSIS REAR HALF (160 x 120 x 70 mm, Y: -120..0)
# =============================================================================

def build_chassis_rear(root):
    c = new_comp(root, "02_Chassis_Rear_Half")
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation

    add_box(c, -80, 80, -120, 0, 0, 70, NEW)
    add_box(c, -77, 77, -117, 1, 4, 71, CUT)

    # Internal joining flange at Y = -8..0 mm (bolts to Front Half; Z=60 clears Z=32..56 rocker boss!)
    add_box(c, -77, -67, -8, 0, 4, 66, JOIN)
    add_box(c, 67, 77, -8, 0, 4, 66, JOIN)
    add_cyl_y(c, -72, -9, 1, 20, 3.3, CUT)
    add_cyl_y(c, -72, -9, 1, 60, 3.3, CUT)
    add_cyl_y(c, 72, -9, 1, 20, 3.3, CUT)
    add_cyl_y(c, 72, -9, 1, 60, 3.3, CUT)

    # Reinforced Main Rocker Pivot Bosses on Left & Right walls at (±80, -10, +44)
    # 11 mm thick boss (X = ±69..±80) housing 2x 623ZZ bearings (inner ±69..±73, outer ±76..±80) -> fits BOM M3x30!
    for sx in (-1, 1):
        x_in = sx * 69.0
        x_out = sx * 80.0
        add_box(c, min(x_in, x_out), max(x_in, x_out), -22, 0, 32, 56, JOIN)
        add_cyl_x(c, min(x_in, x_out) - 1, max(x_in, x_out) + 1, -10, 44, 6.5, CUT)
        add_cyl_x(c, sx * 76.0, sx * 81.0, -10, 44, 10.2, CUT)
        add_cyl_x(c, sx * 68.0, sx * 73.0, -10, 44, 10.2, CUT)
        # Wire-entry cable slot (12 x 8 mm) clear of raised rocker boss at Y = -45, Z = +48
        add_box(c, sx * 76.0, sx * 81.0, -51, -39, 44, 52, CUT)

    # Center Differential Pivot Bridge at Y = -38..-22, Z = 66..70
    add_box(c, -77, 77, -38, -22, 66, 70, JOIN)
    # 1.5 mm tall Ø6.0 mm inner-ring bearing seat boss (Z = 70..71.5) — clears 623ZZ outer ring & bar!
    add_cyl_z(c, 0, -30, 70, 71.5, 6.0, JOIN)
    add_cyl_z(c, 0, -30, 65, 72.5, 3.3, CUT)

    # Rear cross-bridge at Y = -115..-80, Z = 66..70 for Rear Helipad Stops & V-156-1C25 Switch
    add_box(c, -77, 77, -115, -80, 66, 70, JOIN)
    # Cutout slot (31 x 16 mm) for Omron V-156-1C25 body + bracket back wall + bottom terminals
    add_box(c, -15.5, 15.5, -98.5, -82.5, 65.0, 71.0, CUT)
    # Mounting holes for Rear Travel-Stop Columns (±60, -108) & Switch Bracket (±20, -90)
    cut_holes_z(c, [(-20, -90), (20, -90), (-60, -108), (60, -108)], 65, 71, 3.3)

    # --- Internal Electronics Mounts (Verified Clear of Y=0 Split & Rocker Bosses!) ---
    # 1. L298N (43x43 mm, 37x37 mm M3 hole pitch) centered at X = -35, Y = -32
    #    Leaves 7.5 mm wire clearance from Left Rocker Boss (-64) and 10.5 mm from Y=0 split!
    l298_pts = [(-35 - 18.5, -32 - 18.5), (-35 + 18.5, -32 - 18.5),
                (-35 - 18.5, -32 + 18.5), (-35 + 18.5, -32 + 18.5)]
    # 2. Perfboard holding 2x ESP32 DevKit V1 (110 x 44 mm) centered at X = 0, Y = -88
    esp_pts = [(-50, -68), (50, -68), (-50, -108), (50, -108)]
    for px, py in l298_pts + esp_pts:
        add_cyl_z(c, px, py, 4, 8, 6.5, JOIN)
    cut_holes_z(c, l298_pts + esp_pts, 3, 9, 2.8)

    # 3. 2x Bare LM2596 Buck Converters (43.6 x 21.0 mm each) in universal raised cradles
    #    Both strictly inside Rear Half: #1 at Y=-56..-34, #2 at Y=-31..-9, X=+15..+60
    for y_lo, y_hi in ((-56.0, -34.0), (-31.0, -9.0)):
        # 2 mm bottom support rails so solder pins never touch floor
        add_box(c, 15.0, 60.0, y_lo, y_lo + 2.5, 4.0, 6.0, JOIN)
        add_box(c, 15.0, 60.0, y_hi - 2.5, y_hi, 4.0, 6.0, JOIN)
        # Perimeter retention walls (6 mm tall, 0.7 mm PCB clearance)
        add_box(c, 13.0, 15.0, y_lo, y_hi, 4.0, 10.0, JOIN)
        add_box(c, 60.0, 62.0, y_lo, y_hi, 4.0, 10.0, JOIN)
        add_box(c, 13.0, 62.0, y_lo - 2.0, y_lo, 4.0, 10.0, JOIN)
        add_box(c, 13.0, 62.0, y_hi, y_hi + 2.0, 4.0, 10.0, JOIN)

    return c


# =============================================================================
# 3. REMOVABLE BATTERY HATCH (94 x 93 x 3 mm)
# =============================================================================

def build_battery_hatch(root):
    c = new_comp(root, "03_Chassis_Battery_Hatch")
    add_box(c, -76, 18, 26.0, 116, 70.2, 73.2,
            adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    cut_holes_z(c, [(-71, 28.5), (-71, 113.5)], 69.5, 74.0, 3.3)
    add_cyl_z(c, -30, 108, 69.5, 74.0, 10.0,
              adsk.fusion.FeatureOperations.CutFeatureOperation)
    return c


# =============================================================================
# 4. ROCKER ARMS (L & R — Single-Piece, Coplanar, Bogie in Front, Single Rear)
# =============================================================================

def build_rocker_arm(root, side_sign):
    label = "L" if side_sign < 0 else "R"
    c = new_comp(root, f"04_Rocker_Arm_{label}")
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation

    x_in = side_sign * 86.0
    x_out = side_sign * 98.0
    x_lo, x_hi = min(x_in, x_out), max(x_in, x_out)

    # 1. Main Rocker Pivot (Y=-10, Z=44) -> angles DOWN to Bogie Pivot (Y=+62.5, Z=36)
    add_bar_yz(c, x_lo, x_hi, -10, 44, 62.5, 36, 16.0,
               adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    # 2. Main Rocker Pivot (Y=-10, Z=44) -> angles DOWN to Rear Steering Shoulder (Y=-120, Z=35)
    add_bar_yz(c, x_lo, x_hi, -10, 44, -120, 35, 16.0, JOIN)
    # 3. Vertical Differential Ear rising straight up to Z = 76
    add_bar_yz(c, x_lo, x_hi, -10, 44, -10, 76, 12.0, JOIN)

    # Built-in 6.0 mm inner-ring spacer boss (Ø6.0 mm OD, X = ±80..±86) -> clamps solidly onto outer 623ZZ inner ring!
    sp_lo = min(side_sign * 80.0, side_sign * 86.0)
    sp_hi = max(side_sign * 80.0, side_sign * 86.0)
    add_cyl_x(c, sp_lo, sp_hi, -10, 44, 6.0, JOIN)

    # Main Rocker Pivot M3 shaft hole + 6 mm counterbore (X = ±92..±98) so BOM M3x30 bolt fits with 3 mm spare thread!
    add_cyl_x(c, min(x_lo, sp_lo) - 1, max(x_hi, sp_hi) + 1, -10, 44, 3.3, CUT)
    cb_lo = min(side_sign * 92.0, side_sign * 99.0)
    cb_hi = max(side_sign * 92.0, side_sign * 99.0)
    add_cyl_x(c, cb_lo, cb_hi, -10, 44, 6.2, CUT)
    add_cyl_x(c, x_lo - 1, x_hi + 1, -10, 76, 3.3, CUT)

    # Front Bogie Pivot: 2x 623ZZ pockets (outer + inner faces of 12 mm arm) at (Y=62.5, Z=36)
    add_cyl_x(c, x_lo - 1, x_hi + 1, 62.5, 36, 6.5, CUT)
    add_cyl_x(c, x_lo - 1, x_lo + 4.0, 62.5, 36, 10.2, CUT)
    add_cyl_x(c, x_hi - 4.0, x_hi + 1, 62.5, 36, 10.2, CUT)

    # Rear Outrigger Boss stepping out to Rear Steering Axis (X = ±135, Y = -120, Z = 29..41)
    cx = side_sign * 135.0
    cy = -120.0
    add_box(c, min(x_lo, cx), max(x_hi, cx), cy - 8.0, cy + 8.0, 29.0, 41.0, JOIN)
    add_cyl_z(c, cx, cy, 29.0, 41.0, 18.0, JOIN)
    add_cyl_z(c, cx, cy, 28.0, 42.0, 3.3, CUT)

    # Screw-down SG90 Steering Bracket directly above rear pivot (cx, cy)
    add_sg90_bracket_z(c, cx, cy, 41.0, side_sign)

    return c


# =============================================================================
# 5. FRONT 2-WHEEL BOGIE ARMS (L & R — Front Steered + Middle Fixed TT Plate)
# =============================================================================

def build_bogie_arm(root, side_sign):
    label = "L" if side_sign < 0 else "R"
    c = new_comp(root, f"05_Bogie_Arm_{label}")
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation

    x_lo = min(side_sign * 100.0, side_sign * 112.0)
    x_hi = max(side_sign * 100.0, side_sign * 112.0)

    # Authentic NASA Perseverance UPWARD-ARCH (^) Bogie Arm!
    # Bogie Pivot at (Y = +62.5, Z = +36.0) -> arches slightly DOWN to Front (120, 34) AND DOWN to Middle (5, 7)
    add_bar_yz(c, x_lo, x_hi, 62.5, 36.0, 120.0, 34.0, 15.0, NEW)
    add_bar_yz(c, x_lo, x_hi, 62.5, 36.0,   5.0,  7.0, 15.0, JOIN)

    # Built-in 2.0 mm inner-ring spacer boss (Ø6.0 mm OD, X = ±98..±100) -> bridges gap cleanly onto outer 623ZZ inner ring!
    sp_lo = min(side_sign * 98.0, side_sign * 100.0)
    sp_hi = max(side_sign * 98.0, side_sign * 100.0)
    add_cyl_x(c, sp_lo, sp_hi, 62.5, 36.0, 6.0, JOIN)

    add_cyl_x(c, min(x_lo, sp_lo) - 1, max(x_hi, sp_hi) + 1, 62.5, 36.0, 3.3, CUT)

    # Front Outrigger Boss (X = ±135, Y = +120, Z = 29..41)
    cx = side_sign * 135.0
    cy = 120.0
    add_box(c, min(x_lo, cx), max(x_hi, cx), cy - 8.0, cy + 8.0, 29.0, 41.0, JOIN)
    add_cyl_z(c, cx, cy, 29.0, 41.0, 18.0, JOIN)
    add_cyl_z(c, cx, cy, 28.0, 42.0, 3.3, CUT)
    add_sg90_bracket_z(c, cx, cy, 41.0, side_sign)

    # Middle Fixed TT Motor Mount — 1:1 STEP Verified 3 mm Open-Side Plate!
    # 3 mm plate (X = ±117..±120) gives 4.5 mm full D-shaft engagement into Ø66 mm wheel!
    px1, px2 = side_sign * 117.0, side_sign * 120.0
    px_lo, px_hi = min(px1, px2), max(px1, px2)
    add_box(c, min(x_lo, px_lo), max(x_hi, px_hi), -23.0, 14.0, 2.0, 9.0, JOIN)
    add_box(c, px_lo, px_hi, -23.0, 14.0, -25.0, 9.0, JOIN)
    # Output shaft hole Ø10.0 mm at (Y = +5.0, Z = -12.5)
    add_cyl_x(c, px_lo - 1, px_hi + 1, 5.0, -12.5, 10.0, CUT)
    # TT Gearbox alignment nub clearance hole Ø4.6 mm (11.25 mm behind shaft -> Y = -6.25)
    add_cyl_x(c, px_lo - 1, px_hi + 1, 5.0 - 11.25, -12.5, 4.6, CUT)
    # 2x M3 TT gearbox bolt holes (20.5 mm behind shaft, 17.6 mm vertical pitch, Ø3.6 mm)
    add_cyl_x(c, px_lo - 1, px_hi + 1, 5.0 - 20.5, -12.5 - 8.8, 3.6, CUT)
    add_cyl_x(c, px_lo - 1, px_hi + 1, 5.0 - 20.5, -12.5 + 8.8, 3.6, CUT)

    return c


# =============================================================================
# 6. IDENTICAL BEARING-SUPPORTED STEERING KNUCKLES (4x: FL, FR, RL, RR)
# =============================================================================

def build_steering_knuckle(root, name, cx, cy, side_sign):
    """3-piece Micro Sawppy Beta 3 steering assembly at (cx, cy):
    - Compact circular Top Cap (Ø24 mm + +Y clamp tab -> max radius 16.5 mm, clears riser at 19 mm!)
    - Separable Bottom Bearing Plate (Z = 24..29 -> 3.5 mm above Ø66 mm tire) + C-Spine
    - 3 mm Open-Side 15° Angled TT Motor Mounting Plate with Ø4.6 mm alignment nub hole
    - Mechanical Trim Disc (Z = 46.5..50.5 with SG90 horn slot at Z = 48.5..50.5)
    """
    c = new_comp(root, f"06_Steering_Knuckle_{name}")
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation

    # --- A. SEPARABLE Top Cap (Z = 41..46, circular body + OUTBOARD clamp tab so inboard side is 100% open for ±45° steering!) ---
    tx1 = min(cx, cx + side_sign * 15.5)
    tx2 = max(cx, cx + side_sign * 15.5)
    sx1 = min(cx + side_sign * 10.5, cx + side_sign * 15.5)
    sx2 = max(cx + side_sign * 10.5, cx + side_sign * 15.5)
    bolt_x = cx + side_sign * 13.0

    add_cyl_z(c, cx, cy, 41.0, 46.0, 24.0, NEW)
    add_box(c, tx1, tx2, cy - 9.0, cy + 9.0, 41.0, 46.0, JOIN)
    add_cyl_z(c, cx, cy, 40.5, 45.0, 10.2, CUT)
    add_cyl_z(c, cx, cy, 44.5, 46.5, 6.5, CUT)
    # 2x M3 clamp bolts on OUTBOARD tab with FLUSH counterbores (Z = 43.4..46.5, Ø6.2 mm)
    cut_holes_z(c, [(bolt_x, cy - 5.5), (bolt_x, cy + 5.5)], 40.5, 46.5, 3.3)
    cut_holes_z(c, [(bolt_x, cy - 5.5), (bolt_x, cy + 5.5)], 43.4, 46.5, 6.2)

    # --- B. SEPARABLE Bottom Bearing Plate + OUTBOARD C-Spine (Z = 24..40.8, 3.5 mm above tire!) ---
    add_cyl_z(c, cx, cy, 24.0, 29.0, 24.0, NEW)
    add_box(c, tx1, tx2, cy - 9.0, cy + 9.0, 24.0, 29.0, JOIN)
    add_cyl_z(c, cx, cy, 25.0, 29.5, 10.2, CUT)
    add_cyl_z(c, cx, cy, 23.5, 25.5, 6.5, CUT)

    # Vertical C-bracket spine on OUTBOARD side (Z = 24..40.8) -> 180° open inboard for full ±45°+ steering!
    add_box(c, sx1, sx2, cy - 9.0, cy + 9.0, 24.0, 40.8, JOIN)
    cut_holes_z(c, [(bolt_x, cy - 5.5), (bolt_x, cy + 5.5)], 31.0, 41.0, 2.8)

    # --- 1:1 STEP Verified 3 mm Open-Side HORIZONTAL (0°) TT Motor Mounting Plate ---
    # Mounted HORIZONTALLY (Z = -23.7..-1.3 mm) so the entire TT motor sits BELOW the chassis belly (Z = 0)
    # and BELOW bogie/rocker arms (Z >= +2 mm) -> ZERO collision even at full ±45° steering lock!
    px1 = cx - side_sign * 18.0  # ±117 mm (inner face against yellow TT gearbox)
    px2 = cx - side_sign * 15.0  # ±120 mm (outer face, 1.75 mm clear of Ø66x26.5 tire)
    px_lo, px_hi = min(px1, px2), max(px1, px2)

    tail_dir = -1.0 if cy > 0 else 1.0

    # Horizontal bridge from Bottom Bearing Plate inboard to top of mounting plate
    add_box(c, min(px_lo, cx - 10), max(px_hi, cx + 10), cy - 10.0, cy + 12.0, 24.0, 29.0, JOIN)
    # Rigid vertical hanger neck
    add_box(c, px_lo, px_hi, cy - 10.0, cy + 10.0, -4.0, 24.0, JOIN)
    # Horizontal 0° TT mounting plate extending 28 mm along motor axis from shaft (cy, -12.5)
    y_end = cy + tail_dir * 28.0
    add_bar_yz(c, px_lo, px_hi, cy, -12.5, y_end, -12.5, 25.0, JOIN)

    # Output shaft hole Ø10.0 mm at exact wheel center (cy, Z = -12.5)
    add_cyl_x(c, px_lo - 1.0, px_hi + 1.0, cy, -12.5, 10.0, CUT)
    # TT Gearbox alignment nub hole Ø4.6 mm (11.25 mm behind shaft)
    add_cyl_x(c, px_lo - 1.0, px_hi + 1.0, cy + tail_dir * 11.25, -12.5, 4.6, CUT)
    # 2x M3 TT gearbox bolt holes (20.5 mm behind shaft, 17.6 mm vertical pitch, Ø3.6 mm)
    add_cyl_x(c, px_lo - 1.0, px_hi + 1.0, cy + tail_dir * 20.5, -12.5 + 8.8, 3.6, CUT)
    add_cyl_x(c, px_lo - 1.0, px_hi + 1.0, cy + tail_dir * 20.5, -12.5 - 8.8, 3.6, CUT)

    # --- C. Mechanical Steering Trim Disc (Z = 48.5..52.5, 2.5 mm above Top Cap -> clears pivot bolt head!) ---
    # 2.5 mm spacer boss on Trim Disc bottom at (cx, cy - 8.5) rests on Top Cap for M3 trim screw!
    add_cyl_z(c, cx, cy, 48.5, 52.5, 24.0, NEW)
    add_box(c, cx - 5.0, cx + 5.0, cy, cy + 17.5, 48.5, 52.5, JOIN)
    add_cyl_z(c, cx, cy + 17.5, 48.5, 52.5, 7.6, JOIN)
    add_box(c, cx - 5.0, cx + 5.0, cy - 11.5, cy - 5.5, 46.2, 48.5, JOIN)  # Trim screw spacer foot
    # Exact 1:1 tapered teardrop SG90 horn pocket (Ø8.7 hub -> Ø3.7 tip at 17.0 mm, 2.2 mm deep!)
    cut_sg90_horn_pocket_z(c, cx, cy, 50.3, 53.0, arm_dir_y=1.0)
    # Trim adjustment screw slot (±12° trim at cy - 8.5)
    add_box(c, cx - 3.5, cx + 3.5, cy - 10.2, cy - 6.8, 46.0, 53.0, CUT)
    # Matching M3 tap hole in Top Cap at (cx, cy - 8.5)
    add_cyl_z(c, cx, cy - 8.5, 41.0, 46.5, 2.8, CUT)

    return c


# =============================================================================
# 7. DIFFERENTIAL BAR & RIGID M3 TIE-RODS (Inside 20 mm Helipad Gap)
# =============================================================================

def build_differential(root):
    bar = new_comp(root, "07a_Differential_Bar")
    add_box(bar, -98, 98, -38, -22, 72, 80,
            adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    add_cyl_z(bar, 0, -30, 71, 81, 6.5, adsk.fusion.FeatureOperations.CutFeatureOperation)
    add_cyl_z(bar, 0, -30, 71.5, 75.5, 10.2, adsk.fusion.FeatureOperations.CutFeatureOperation)
    add_cyl_z(bar, 0, -30, 76.5, 80.5, 10.2, adsk.fusion.FeatureOperations.CutFeatureOperation)
    add_cyl_x(bar, -99, -86, -30, 76, 2.8, adsk.fusion.FeatureOperations.CutFeatureOperation)
    add_cyl_x(bar, 86, 99, -30, 76, 2.8, adsk.fusion.FeatureOperations.CutFeatureOperation)

    for sx, lbl in ((-1, "L"), (1, "R")):
        rod = new_comp(root, f"07b_Diff_Tie_Rod_{lbl}")
        x_lo = min(sx * 98.5, sx * 103.5)
        x_hi = max(sx * 98.5, sx * 103.5)
        add_bar_yz(rod, x_lo, x_hi, -30, 76, -10, 76, 9.0,
                   adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        add_cyl_x(rod, x_lo - 1, x_hi + 1, -30, 76, 3.4,
                  adsk.fusion.FeatureOperations.CutFeatureOperation)
        add_cyl_x(rod, x_lo - 1, x_hi + 1, -10, 76, 3.4,
                  adsk.fusion.FeatureOperations.CutFeatureOperation)


# =============================================================================
# 8. FLOATING 200 x 200 x 4 mm HELIPAD PLATE (Z = 90..94)
# =============================================================================

def build_helipad(root):
    c = new_comp(root, "08_Helipad_Plate")
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation

    add_box(c, -100, 100, -180, 20, 90, 94, NEW)

    # 4x Flush 5 mm Black-Lens 940 nm IR Photodiode Holes (Ø5.3 mm clone-safe for 5.0-5.2 mm Starlectric diodes)
    ir_pts = [(0, 14), (0, -174), (-94, -80), (94, -80)]
    cut_holes_z(c, ir_pts, 89, 95, 5.3)

    # 4x Downwash vent slots outside the central 100 x 100 mm drone leg footprint
    for sx in (-1, 1):
        for sy in (-1, 1):
            vx = sx * 72.0
            vy = -80.0 + sy * 68.0
            add_box(c, vx - 10, vx + 10, vy - 6, vy + 6, 89, 95, CUT)

    # Working Rounded Front Hinge Ear Knuckles at (±60, +18, Z = 85.0)
    # 9.0 mm wide inside 10.0 mm clevis slot (0.5 mm/side free play) -> pivots smoothly 0°..90° UP and 1.5 mm DOWN!
    for sx in (-1, 1):
        hx = sx * 60.0
        add_box(c, hx - 4.5, hx + 4.5, 13.5, 20.0, 85.0, 90.0, JOIN)
        add_cyl_x(c, hx - 4.5, hx + 4.5, 18.0, 85.0, 9.0, JOIN)
        add_cyl_x(c, hx - 5.5, hx + 5.5, 18.0, 85.0, 3.4, CUT)

    return c


# =============================================================================
# 9. HELIPAD HINGE STANDOFFS (20 mm) & RECESSED V-156-1C25 SWITCH BRACKET
# =============================================================================

def build_helipad_mounts(root):
    c = new_comp(root, "09_Helipad_Standoffs_And_Switch_Riser")
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation

    # 2x Working Rounded-Top Front Hinge Clevis Columns at (±60, +18, Z = 70..85 + R5.0 rounded top!)
    # Base flange bolts OUTSIDE the clevis at (±60 ± 14, +18) so clevis slot is 100% empty!
    for i, sx in enumerate((-1, 1)):
        hx = sx * 60.0
        op_first = NEW if i == 0 else JOIN
        # Wide mounting base flange (36 x 14 x 4 mm at Z = 70..74)
        add_box(c, hx - 18, hx + 18, 11, 25, 70, 74, op_first)
        cut_holes_z(c, [(hx - 14, 18), (hx + 14, 18)], 69, 75, 3.3)
        # Left & Right clevis ears (10 mm inner slot for 9 mm helipad knuckle, rounded Ø10 mm top at Z = 85.0!)
        for dx1, dx2 in ((-10.0, -5.0), (5.0, 10.0)):
            add_box(c, hx + dx1, hx + dx2, 13.0, 23.0, 74.0, 85.0, JOIN)
            add_cyl_x(c, hx + dx1, hx + dx2, 18.0, 85.0, 10.0, JOIN)
        # Horizontal M3 hinge pin hole at Z = 85.0
        add_cyl_x(c, hx - 11, hx + 11, 18, 85.0, 3.3, CUT)

    # 2x Rear Support / Travel-Stop Columns at (±60, -108, Z = 70..88.5)
    # Deep Ø6.2 mm counterbore (Z = 84..89) recesses the M3 screw head 2.1 mm BELOW the Z = 88.5 stop face!
    for sx in (-1, 1):
        rx = sx * 60.0
        add_cyl_z(c, rx, -108, 70, 88.5, 14.0, JOIN)
        add_cyl_z(c, rx, -108, 69, 89.0, 3.3, CUT)
        add_cyl_z(c, rx, -108, 84.0, 89.0, 6.2, CUT)

    # Recessed Omron V-156-1C25 Switch Mounting Bracket (Datasheet Verified!)
    # Omron V-156-1C25: body 27.8 x 10.3 x 15.9 mm, M3 holes at 22.2 mm pitch (2.8 mm from bottom),
    # Operating Position OP = 20.7 mm above M3 holes!
    # Placing M3 holes at Z = 68.0 mm puts OP at Z = 88.7 mm (clicks right before Z = 88.5 stop!)
    # Top mounting ears bolt to Rear Bridge at (±20, -90, Z = 70..73)
    add_box(c, -25, -15, -96, -84, 70, 73, JOIN)
    add_box(c,  15,  25, -96, -84, 70, 73, JOIN)
    cut_holes_z(c, [(-20, -90), (20, -90)], 69, 74, 3.3)
    # Recessed back wall dropping down cleanly through the 31x16 mm bridge slot (X = -15..+15, Y = -98..-94.2, Z = 63..78)
    add_box(c, -25, 25, -98, -94.2, 70, 73, JOIN)
    add_box(c, -15, 15, -98, -94.2, 63, 78, JOIN)
    # 2x M3 mounting holes for V-156-1C25 (exact 22.2 mm pitch -> X = ±11.1 mm, Z = 68.0 mm)
    add_cyl_y(c, -11.1, -99, -93, 68.0, 3.3, CUT)
    add_cyl_y(c,  11.1, -99, -93, 68.0, 3.3, CUT)

    return c


# =============================================================================
# 10. WORKING 2-AXIS PAN + TILT MASTCAM-Z (4 Separate Moving Parts — 1:1 Verified)
# =============================================================================

def build_mastcam_z(root):
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation

    mx, my = 55.0, 95.0  # Front-Right bay mount (matches NASA Perseverance!)

    # --- 10a. Stationary Mast Column + Cylindrical Pan Servo Collar ---
    col = new_comp(root, "10a_Mast_Column")
    add_box(col, mx - 17, mx + 17, my - 17, my + 17, 70, 74, NEW)
    cut_holes_z(col, [(mx - 12, my - 12), (mx + 12, my - 12),
                      (mx - 12, my + 12), (mx + 12, my + 12)], 69, 75, 3.3)
    add_cyl_z(col, mx, my, 74, 160, 20.0, JOIN)
    add_cyl_z(col, mx, my, 160, 193, 50.0, JOIN)
    add_cyl_z(col, mx, my, 69, 167, 12.0, CUT)

    # Pan SG90 shelf at Z = 182.0 mm (1:1 STEP verified: flange underside at 182.0 ->
    # spline tip reaches +14.0 mm = Z = 196.0 mm, horn sits cleanly inside Z=194..199 turntable!)
    add_cyl_z(col, mx, my, 182.0, 194.0, 44.0, CUT)
    add_box(col, mx - 6.3, mx + 6.3, my - 6.0, my + 20.5, 165.5, 183.0, CUT)
    cut_holes_z(col, [(mx, my - 8.25), (mx, my + 19.25)], 174.0, 183.0, 2.2)

    # --- 10b. Rotating Pan Turret & Raised Upright Tilt Servo Bracket ---
    tur = new_comp(root, "10b_Mast_Pan_Turret")
    # Circular turntable (Ø42 x 5 mm, Z = 194..199 -> encloses full 22.5 mm tapered SG90 horn!)
    add_cyl_z(tur, mx, my, 194, 199, 42.0, NEW)
    # Exact 1:1 tapered teardrop Pan SG90 horn pocket on underside (Z = 193.5..196.2)
    cut_sg90_horn_pocket_z(tur, mx, my, 193.5, 196.2, arm_dir_y=1.0)

    # Upright Tilt Servo Bracket: flange face at X = mx + 7.5 mm, spline at Z = 223.0 mm!
    # Lower flange edge sits at Z = 201.7 mm -> 2.7 mm clean air gap above Z = 199 turntable!
    add_box(tur, mx - 8.5, mx + 7.5, my - 10.0, my + 10.0, 199.0, 234.5, JOIN)
    # Horizontal cutout for Tilt SG90 body (23.2 mm tall along Z: 205.8..229.0, 12.6 mm along Y)
    add_box(tur, mx - 9.5, mx + 8.5, my - 6.3, my + 6.3, 205.8, 229.0, CUT)
    # 2x M2 holes on Tilt SG90 flange (27.5 mm pitch: Z = 223 - 18.95 = 204.05 & Z = 223 + 8.25 = 231.25)
    add_cyl_x(tur, mx - 9.5, mx + 8.5, my, 204.05, 2.2, CUT)
    add_cyl_x(tur, mx - 9.5, mx + 8.5, my, 231.25, 2.2, CUT)

    # Opposing Passive M3 Pivot Ear on -X side (X = mx-18..mx-13, Z = 199..231)
    add_box(tur, mx - 18.0, mx - 13.0, my - 7.0, my + 7.0, 199.0, 231.0, JOIN)
    add_cyl_x(tur, mx - 19.0, mx - 12.0, my, 223.0, 3.3, CUT)

    # --- 10c. Tilting Perseverance-Style Mastcam-Z Camera Head (VERTICAL Landscape ESP32-CAM!) ---
    # Real AI-Thinker ESP32-CAM (40.5 W x 27.0 H x 1.6 T) has OV2640 lens perpendicular (+Y) to PCB face!
    # Head outer shell: 54 W x 30 D x 34 H (Z = 236..270 -> 1.5 mm clear above Z=234.5 Tilt bracket)
    head = new_comp(root, "10c_Mast_Cam_Head")
    add_box(head, mx - 27, mx + 27, my - 15.0, my + 15.0, 236.0, 270.0, NEW)
    # Two downward yoke cheeks (inner span 37 mm: X = mx±18.5..mx±24.5, Z = 213..244)
    add_box(head, mx + 18.5, mx + 24.5, my - 8, my + 8, 213.0, 244.0, JOIN)
    add_box(head, mx - 24.5, mx - 18.5, my - 8, my + 8, 213.0, 236.0, JOIN)
    # Exact 1:1 tapered teardrop Tilt SG90 horn pocket on inner face of +X cheek (centered on Z = 223)
    cut_sg90_horn_pocket_x(head, mx + 18.0, mx + 21.8, my, 223.0, arm_dir_z=1.0)
    # Opposing M3 passive pivot hole on -X cheek (at Z = 223)
    add_cyl_x(head, mx - 25.5, mx - 17.5, my, 223.0, 3.3, CUT)

    # Internal Vertical ESP32-CAM Cavity (41.2 W x 27.8 H, open at rear Y = my - 15 to Y = my + 12.0)
    # Front wall is 3.0 mm thick (Y = my + 12.0..my + 15.0); PCB seats upright at Y = my + 3.4..my + 5.0,
    # leaving 18.4 mm clear behind PCB for male header pins + female Dupont jumpers!
    z_cam = 253.0  # Center Z of 27.0 mm tall upright ESP32-CAM (Z = 239.5..266.5)
    add_box(head, mx - 20.6, mx + 20.6, my - 16.0, my + 12.0, z_cam - 13.9, z_cam + 13.9, CUT)
    # 4x Front-wall PCB depth-stop standoffs (Y = my + 5.1..my + 12.0) -> seats PCB front face at Y = my + 5.0!
    for sx in (-1, 1):
        for sz in (-1, 1):
            bx1 = mx + sx * 18.0
            bx2 = mx + sx * 20.6
            bz1 = z_cam + sz * 11.3
            bz2 = z_cam + sz * 13.9
            add_box(head, min(bx1, bx2), max(bx1, bx2), my + 5.1, my + 12.0, min(bz1, bz2), max(bz1, bz2), JOIN)

    # Raised circular front lens bezel centered on OV2640 lens (X = mx + 11.5, Z = 253.0)
    add_cyl_y(head, mx + 11.5, my + 15.0, my + 19.0, z_cam, 14.0, JOIN)
    # Camera lens aperture (Ø9.5 mm through front wall & bezel)
    add_cyl_y(head, mx + 11.5, my + 11.0, my + 20.0, z_cam, 9.5, CUT)
    # ESP32-CAM Flash LED window (Ø6.0 mm at X = mx - 6.0, Z = 244.0)
    add_cyl_y(head, mx - 6.0, my + 11.0, my + 16.0, z_cam - 9.0, 6.0, CUT)
    # 2x M3 rear-cap mounting holes
    add_cyl_y(head, mx - 24.0, my - 16.0, my - 9.0, z_cam, 2.8, CUT)
    add_cyl_y(head, mx + 24.0, my - 16.0, my - 9.0, z_cam, 2.8, CUT)

    # --- 10d. Removable Rear Cap (with PCB retention ribs + bottom Dupont wire exit!) ---
    cap = new_comp(root, "10d_Mast_Cam_Rear_Cap")
    add_box(cap, mx - 27, mx + 27, my - 19.2, my - 15.2, 236.0, 270.0, NEW)
    # 2x slim rear PCB retention fingers kissing left/right back corners of PCB (Y = my-15.2..my+3.1)
    # Clear of center RF shield and top/bottom pin header rows!
    add_box(cap, mx - 20.2, mx - 18.2, my - 15.2, my + 3.1, z_cam - 4.0, z_cam + 4.0, JOIN)
    add_box(cap, mx + 18.2, mx + 20.2, my - 15.2, my + 3.1, z_cam - 4.0, z_cam + 4.0, JOIN)
    add_cyl_y(cap, mx - 24.0, my - 20.0, my - 14.5, z_cam, 3.3, CUT)
    add_cyl_y(cap, mx + 24.0, my - 20.0, my - 14.5, z_cam, 3.3, CUT)
    # Bottom wire-exit notch for 5V/GND/FTDI wires
    add_box(cap, mx - 6.0, mx + 6.0, my - 20.0, my - 14.5, 235.5, 242.0, CUT)


# =============================================================================
# 98. ALL FASTENERS & BEARINGS (Real Phillips '+' M3/M2 Screws, Hex Nyloc Nuts, 623ZZ)
# =============================================================================

def add_hex_prism(comp, axis, c1, c2, p_lo, p_hi, across_flats_mm,
                  op=adsk.fusion.FeatureOperations.NewBodyFeatureOperation):
    """Draw a true 6-sided hexagonal nut prism along 'x', 'y', or 'z'."""
    if p_lo > p_hi: p_lo, p_hi = p_hi, p_lo
    r_circ = (across_flats_mm / 2.0) / math.cos(math.radians(30.0))
    if axis == 'z':
        pl = offset_plane(comp, comp.xYConstructionPlane, p_lo, 'z')
        sk = comp.sketches.add(pl)
        pts = [sk.modelToSketchSpace(adsk.core.Point3D.create(
            mm(c1 + r_circ * math.cos(math.radians(60 * k))),
            mm(c2 + r_circ * math.sin(math.radians(60 * k))), mm(p_lo))) for k in range(6)]
        flip = False
    elif axis == 'x':
        pl = offset_plane(comp, comp.yZConstructionPlane, p_lo, 'x')
        sk = comp.sketches.add(pl)
        pts = [sk.modelToSketchSpace(adsk.core.Point3D.create(
            mm(p_lo),
            mm(c1 + r_circ * math.cos(math.radians(60 * k))),
            mm(c2 + r_circ * math.sin(math.radians(60 * k))))) for k in range(6)]
        flip = (pl.geometry.normal.x < 0)
    else:
        pl = offset_plane(comp, comp.xZConstructionPlane, p_lo, 'y')
        sk = comp.sketches.add(pl)
        pts = [sk.modelToSketchSpace(adsk.core.Point3D.create(
            mm(c1 + r_circ * math.cos(math.radians(60 * k))),
            mm(p_lo),
            mm(c2 + r_circ * math.sin(math.radians(60 * k))))) for k in range(6)]
        flip = (pl.geometry.normal.y < 0)
    lines = sk.sketchCurves.sketchLines
    for k in range(6):
        lines.addByTwoPoints(pts[k], pts[(k + 1) % 6])
    return extrude_profiles(comp, sk.profiles.item(0), p_hi - p_lo, op, flip=flip)


def add_m3_screw_z(comp, cx, cy, z_head, length_mm, dir_z=-1.0, with_nut=False, nut_dist=None, dia=3.0, head_d=5.6):
    """Draw a realistic ISO 7045 Phillips (+) Pan-Head screw + flush hex nyloc nut along Z."""
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
    h_h = 2.4 if dia >= 2.8 else 1.6
    z_h2 = z_head - dir_z * h_h
    z_top = max(z_head, z_h2)
    z_bot = min(z_head, z_h2)
    add_cyl_z(comp, cx, cy, z_bot, z_top, head_d, NEW)
    z_tip = z_head + dir_z * length_mm
    add_cyl_z(comp, cx, cy, min(z_head, z_tip), max(z_head, z_tip), dia, JOIN)
    sw = 0.85 if dia >= 2.8 else 0.6
    sl = 3.2 if dia >= 2.8 else 2.2
    sd = 1.2 if dia >= 2.8 else 0.8
    if dir_z < 0:
        z_s1, z_s2 = z_top - sd, z_top + 0.2
    else:
        z_s1, z_s2 = z_bot - 0.2, z_bot + sd
    add_box(comp, cx - sl/2, cx + sl/2, cy - sw/2, cy + sw/2, z_s1, z_s2, CUT)
    add_box(comp, cx - sw/2, cx + sw/2, cy - sl/2, cy + sl/2, z_s1, z_s2, CUT)
    if with_nut:
        if nut_dist is not None:
            z_n1 = z_head + dir_z * nut_dist
            z_n2 = z_head + dir_z * (nut_dist + 4.0)
        else:
            z_n1 = z_tip - dir_z * 4.5
            z_n2 = z_tip - dir_z * 0.5
        add_hex_prism(comp, 'z', cx, cy, min(z_n1, z_n2), max(z_n1, z_n2), 5.5, NEW)


def add_m3_screw_x(comp, x_head, cy, cz, length_mm, dir_x=1.0, with_nut=False, nut_dist=None, dia=3.0, head_d=5.6):
    """Draw a realistic Phillips (+) Pan-Head screw + flush hex nyloc nut along X."""
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
    h_h = 2.4 if dia >= 2.8 else 1.6
    x_h2 = x_head - dir_x * h_h
    x_lo, x_hi = min(x_head, x_h2), max(x_head, x_h2)
    add_cyl_x(comp, x_lo, x_hi, cy, cz, head_d, NEW)
    x_tip = x_head + dir_x * length_mm
    add_cyl_x(comp, min(x_head, x_tip), max(x_head, x_tip), cy, cz, dia, JOIN)
    sw = 0.85 if dia >= 2.8 else 0.6
    sl = 3.2 if dia >= 2.8 else 2.2
    sd = 1.2 if dia >= 2.8 else 0.8
    if dir_x < 0:
        x_s1, x_s2 = x_hi - sd, x_hi + 0.2
    else:
        x_s1, x_s2 = x_lo - 0.2, x_lo + sd
    add_box(comp, x_s1, x_s2, cy - sl/2, cy + sl/2, cz - sw/2, cz + sw/2, CUT)
    add_box(comp, x_s1, x_s2, cy - sw/2, cy + sw/2, cz - sl/2, cz + sl/2, CUT)
    if with_nut:
        if nut_dist is not None:
            x_n1 = x_head + dir_x * nut_dist
            x_n2 = x_head + dir_x * (nut_dist + 4.0)
        else:
            x_n1 = x_tip - dir_x * 4.5
            x_n2 = x_tip - dir_x * 0.5
        add_hex_prism(comp, 'x', cy, cz, min(x_n1, x_n2), max(x_n1, x_n2), 5.5, NEW)


def add_m3_screw_y(comp, cx, y_head, cz, length_mm, dir_y=1.0, with_nut=False, nut_dist=None, dia=3.0, head_d=5.6):
    """Draw a realistic Phillips (+) Pan-Head screw + flush hex nyloc nut along Y."""
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
    h_h = 2.4 if dia >= 2.8 else 1.6
    y_h2 = y_head - dir_y * h_h
    y_lo, y_hi = min(y_head, y_h2), max(y_head, y_h2)
    add_cyl_y(comp, cx, y_lo, y_hi, cz, head_d, NEW)
    y_tip = y_head + dir_y * length_mm
    add_cyl_y(comp, cx, min(y_head, y_tip), max(y_head, y_tip), cz, dia, JOIN)
    sw = 0.85 if dia >= 2.8 else 0.6
    sl = 3.2 if dia >= 2.8 else 2.2
    sd = 1.2 if dia >= 2.8 else 0.8
    if dir_y < 0:
        y_s1, y_s2 = y_hi - sd, y_hi + 0.2
    else:
        y_s1, y_s2 = y_lo - 0.2, y_lo + sd
    add_box(comp, cx - sl/2, cx + sl/2, y_s1, y_s2, cz - sw/2, cz + sw/2, CUT)
    add_box(comp, cx - sw/2, cx + sw/2, y_s1, y_s2, cz - sl/2, cz + sl/2, CUT)
    if with_nut:
        if nut_dist is not None:
            y_n1 = y_head + dir_y * nut_dist
            y_n2 = y_head + dir_y * (nut_dist + 4.0)
        else:
            y_n1 = y_tip - dir_y * 4.5
            y_n2 = y_tip - dir_y * 0.5
        add_hex_prism(comp, 'y', cx, cz, min(y_n1, y_n2), max(y_n1, y_n2), 5.5, NEW)


def add_623zz_z(comp, cx, cy, z_center):
    """Draw an exact 623ZZ ball bearing (OD 10.0, ID 3.0, W 4.0) along Z."""
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
    add_cyl_z(comp, cx, cy, z_center - 2.0, z_center + 2.0, 10.0, NEW)
    add_cyl_z(comp, cx, cy, z_center - 2.2, z_center + 2.2, 3.0, CUT)


def add_623zz_x(comp, x_center, cy, cz):
    """Draw an exact 623ZZ ball bearing (OD 10.0, ID 3.0, W 4.0) along X."""
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
    add_cyl_x(comp, x_center - 2.0, x_center + 2.0, cy, cz, 10.0, NEW)
    add_cyl_x(comp, x_center - 2.2, x_center + 2.2, cy, cz, 3.0, CUT)


def build_fasteners_and_bearings(root):
    b = new_comp(root, "98a_Bearings_623ZZ_DO_NOT_PRINT")
    f = new_comp(root, "98b_Fasteners_Screws_Nuts_DO_NOT_PRINT")

    # 1. Chassis Front-to-Rear joining bolts (4x M3 x 20 mm + flush hex nyloc nuts at Z=20 & Z=60)
    for sx in (-1, 1):
        for z in (20.0, 60.0):
            add_m3_screw_y(f, sx * 72.0, 8.0, z, 20.0, dir_y=-1.0, with_nut=True, nut_dist=16.0)

    # 2. Main Rocker-to-Chassis Pivots (4x 623ZZ + 2x BOM M3 x 30 mm bolts seated in 6 mm counterbore at ±92!)
    # Stack = 6 mm arm + 6 mm spacer + 11 mm chassis boss = 23 mm -> nut at ±69..±65, tip at ±62 (3 mm locking thread!)
    for sx in (-1, 1):
        add_623zz_x(b, sx * 78.0, -10.0, 44.0)  # outer bearing (±76..±80)
        add_623zz_x(b, sx * 71.0, -10.0, 44.0)  # inner bearing (±69..±73)
        add_m3_screw_x(f, sx * 92.0, -10.0, 44.0, 30.0, dir_x=-sx, with_nut=True, nut_dist=23.0)

    # 3. Bogie-to-Rocker Hinges (4x 623ZZ + 2x M3 x 30 mm bolts from OUTSIDE in -> tip flush at ±82, 2 mm clear of ±80 chassis!)
    for sx in (-1, 1):
        add_623zz_x(b, sx * 88.0, 62.5, 36.0)
        add_623zz_x(b, sx * 96.0, 62.5, 36.0)
        add_m3_screw_x(f, sx * 112.0, 62.5, 36.0, 30.0, dir_x=-sx, with_nut=True, nut_dist=26.0)

    # 4. Corner Steering Knuckles (8x 623ZZ + 4x M3x25 pivot + 8x M3x10 FLUSH counterbored clamps + 4x M3x12 trim)
    for sx in (-1, 1):
        for cy in (120.0, -120.0):
            cx = sx * 135.0
            add_623zz_z(b, cx, cy, 43.0)  # top 623ZZ
            add_623zz_z(b, cx, cy, 27.0)  # bottom 623ZZ
            add_m3_screw_z(f, cx, cy, 45.0, 25.0, dir_z=-1.0, with_nut=True, nut_dist=20.0)
            # Counterbored flush at Z = 43.4 on OUTBOARD tab (head Z = 43.4..45.8 -> below Z = 46.0 Top Cap!)
            bolt_x = cx + sx * 13.0
            add_m3_screw_z(f, bolt_x, cy - 5.5, 43.4, 10.0, dir_z=-1.0)
            add_m3_screw_z(f, bolt_x, cy + 5.5, 43.4, 10.0, dir_z=-1.0)
            # Trim Disc M3x12 lock screw (sits on Z = 52.5 Trim Disc, threads into Z = 41..46 Top Cap)
            add_m3_screw_z(f, cx, cy - 8.5, 52.5, 11.0, dir_z=-1.0)

    # 5. All 6x HORIZONTAL (0°) TT Motor Mounting Bolts (12x M3 x 30 mm + FLUSH hex nyloc at 21.6 mm!)
    for sx in (-1, 1):
        for cy, tail_dir in ((120.0, -1.0), (5.0, -1.0), (-120.0, +1.0)):
            for dz in (-8.8, +8.8):
                add_m3_screw_x(f, sx * 120.0, cy + tail_dir * 20.5, -12.5 + dz, 30.0, dir_x=-sx, with_nut=True, nut_dist=21.6)

    # 6. Differential Bar Center Pivot (2x 623ZZ + 1x M3 x 20 mm) & Tie-Rod Bolts (4x M3)
    add_623zz_z(b, 0.0, -30.0, 73.5)
    add_623zz_z(b, 0.0, -30.0, 78.5)
    add_m3_screw_z(f, 0.0, -30.0, 81.0, 20.0, dir_z=-1.0, with_nut=True, nut_dist=15.0)
    for sx in (-1, 1):
        add_m3_screw_x(f, sx * 103.5, -30.0, 76.0, 12.0, dir_x=-sx)
        add_m3_screw_x(f, sx * 103.5, -10.0, 76.0, 22.0, dir_x=-sx, with_nut=True, nut_dist=17.5)

    # 7. Working Helipad Hinge Pins (Z = 85.0) + OUTSIDE-Clevis Base Bolts + RECESSED Rear Stop Bolts (Z = 84.0!)
    for sx in (-1, 1):
        hx = sx * 60.0
        add_m3_screw_x(f, hx + sx * 10.0, 18.0, 85.0, 25.0, dir_x=-sx, with_nut=True, nut_dist=20.0)
        add_m3_screw_z(f, hx - 14.0, 18.0, 74.0, 12.0, dir_z=-1.0, with_nut=True, nut_dist=8.0)
        add_m3_screw_z(f, hx + 14.0, 18.0, 74.0, 12.0, dir_z=-1.0, with_nut=True, nut_dist=8.0)
        # Rear stop column screw RECESSED inside Ø6.2 counterbore at Z = 84.0 (head 84.0..86.4 -> 2.1 mm BELOW Z=88.5!)
        add_m3_screw_z(f, hx, -108.0, 84.0, 22.0, dir_z=-1.0, with_nut=True, nut_dist=18.0)
    add_m3_screw_y(f, -11.1, -98.0, 68.0, 20.0, dir_y=1.0, with_nut=True, nut_dist=14.1)
    add_m3_screw_y(f,  11.1, -98.0, 68.0, 20.0, dir_y=1.0, with_nut=True, nut_dist=14.1)
    add_m3_screw_z(f, -20.0, -90.0, 73.0, 12.0, dir_z=-1.0, with_nut=True, nut_dist=7.0)
    add_m3_screw_z(f,  20.0, -90.0, 73.0, 12.0, dir_z=-1.0, with_nut=True, nut_dist=7.0)

    # 8. Mastcam-Z Front-Right Base (4x M3x12), Tilt Passive Pivot (1x M3x16), Rear Cap (2x M3x10), Front-Left Hatch (2x M3x10)
    mx, my = 55.0, 95.0
    for dx in (-12.0, 12.0):
        for dy in (-12.0, 12.0):
            add_m3_screw_z(f, mx + dx, my + dy, 74.0, 12.0, dir_z=-1.0, with_nut=True, nut_dist=8.0)
    add_m3_screw_x(f, mx - 24.5, my, 223.0, 16.0, dir_x=1.0, with_nut=True, nut_dist=11.5)
    add_m3_screw_y(f, mx - 24.0, my - 19.2, 253.0, 10.0, dir_y=1.0)
    add_m3_screw_y(f, mx + 24.0, my - 19.2, 253.0, 10.0, dir_y=1.0)
    add_m3_screw_z(f, -71.0, 28.5, 73.2, 10.0, dir_z=-1.0)
    add_m3_screw_z(f, -71.0, 113.5, 73.2, 10.0, dir_z=-1.0)

    # 9. L298N (4x M3x10) + ESP32 Perfboard (4x M3x10)
    for px, py in [(-53.5, -50.5), (-16.5, -50.5), (-53.5, -13.5), (-16.5, -13.5),
                   (-50.0, -68.0), (50.0, -68.0), (-50.0, -108.0), (50.0, -108.0)]:
        add_m3_screw_z(f, px, py, 10.0, 8.0, dir_z=-1.0)

    # 10. 12x M2 x 8 mm Phillips (+) Servo Screws on ALL 6x SG90 Servos!
    for sx in (-1, 1):
        for cy in (120.0, -120.0):
            cx = sx * 135.0
            add_m3_screw_z(f, cx, cy - 8.25, 64.0, 8.0, dir_z=-1.0, dia=2.0, head_d=3.8)
            add_m3_screw_z(f, cx, cy + 19.25, 64.0, 8.0, dir_z=-1.0, dia=2.0, head_d=3.8)
    add_m3_screw_z(f, mx, my - 8.25, 184.5, 8.0, dir_z=-1.0, dia=2.0, head_d=3.8)
    add_m3_screw_z(f, mx, my + 19.25, 184.5, 8.0, dir_z=-1.0, dia=2.0, head_d=3.8)
    add_m3_screw_x(f, mx + 10.0, my, 204.05, 8.0, dir_x=-1.0, dia=2.0, head_d=3.8)
    add_m3_screw_x(f, mx + 10.0, my, 231.25, 8.0, dir_x=-1.0, dia=2.0, head_d=3.8)

    return b, f


# =============================================================================
# 99. 1:1 IMPORTED STEP HARDWARE & WHEELS (Hide before exporting STLs!)
# =============================================================================

def make_transform(origin_mm, x_axis, y_axis, z_axis):
    m = adsk.core.Matrix3D.create()
    o0 = adsk.core.Point3D.create(0, 0, 0)
    x0 = adsk.core.Vector3D.create(1, 0, 0)
    y0 = adsk.core.Vector3D.create(0, 1, 0)
    z0 = adsk.core.Vector3D.create(0, 0, 1)
    o1 = adsk.core.Point3D.create(mm(origin_mm[0]), mm(origin_mm[1]), mm(origin_mm[2]))
    vx = adsk.core.Vector3D.create(*x_axis)
    vy = adsk.core.Vector3D.create(*y_axis)
    vz = adsk.core.Vector3D.create(*z_axis)
    m.setToAlignCoordinateSystems(o0, x0, y0, z0, o1, vx, vy, vz)
    return m


def cross3(a, b):
    return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])


def import_step_instance(app, parent_comp, step_path, name, transform):
    """Import a 1:1 STEP file at identity into a clean sub-component, then apply transform
    so subsequent addExistingComponent(comp, tr) calls never double-transform!"""
    occ = parent_comp.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = name
    im = app.importManager
    opts = im.createSTEPImportOptions(step_path)
    im.importToTarget(opts, comp)
    occ.transform = transform
    return occ


def make_horn_transform(to_origin_mm, to_x, to_y, to_z):
    """Map SG90_Horn_FreeCAD.step hub center (26.97, 36.34, 25.67) to target slot."""
    m = adsk.core.Matrix3D.create()
    o0 = adsk.core.Point3D.create(mm(26.97), mm(36.34), mm(25.67))
    x0 = adsk.core.Vector3D.create(1, 0, 0)
    y0 = adsk.core.Vector3D.create(0, 1, 0)
    z0 = adsk.core.Vector3D.create(0, 0, 1)
    o1 = adsk.core.Point3D.create(mm(to_origin_mm[0]), mm(to_origin_mm[1]), mm(to_origin_mm[2]))
    m.setToAlignCoordinateSystems(o0, x0, y0, z0, o1,
                                  adsk.core.Vector3D.create(*to_x),
                                  adsk.core.Vector3D.create(*to_y),
                                  adsk.core.Vector3D.create(*to_z))
    return m


def build_reference_hardware(app, root):
    # 1. 6x Reference Ø66 x 26.5 mm TT Rubber Wheels
    w = new_comp(root, "99a_Reference_Wheels_DO_NOT_PRINT")
    positions = [
        (-135, 120), (135, 120),
        (-135, 5),   (135, 5),
        (-135, -120), (135, -120),
    ]
    for wx, wy in positions:
        add_cyl_x(w, wx - 13.25, wx + 13.25, wy, -12.5, 66.0,
                  adsk.fusion.FeatureOperations.NewBodyFeatureOperation)

    # 2. 1:1 Reference Hardware (Real Imported STEP Models + Datasheet-Exact Electronics)
    hw = new_comp(root, "99b_Reference_Hardware_DO_NOT_PRINT")
    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation

    tt_step = os.path.join(REF_PARTS_DIR, "TT_Motor_Adafruit_3777.step")
    sg90_step = os.path.join(REF_PARTS_DIR, "SG90_FreeCAD.step")
    horn_step = os.path.join(REF_PARTS_DIR, "SG90_Horn_FreeCAD.step")

    # 2a. Import ALL 6x Real 1:1 Adafruit #3777 TT Motor STEP Models — HORIZONTAL (0°) for full ±45° clearance!
    if os.path.exists(tt_step):
        tt_configs = [
            ("TT_Motor_FL", -1,  120.0, -12.5, -1.0, 0.0),
            ("TT_Motor_FR", +1,  120.0, -12.5, -1.0, 0.0),
            ("TT_Motor_ML", -1,    5.0, -12.5, -1.0, 0.0),
            ("TT_Motor_MR", +1,    5.0, -12.5, -1.0, 0.0),
            ("TT_Motor_RL", -1, -120.0, -12.5, +1.0, 0.0),
            ("TT_Motor_RR", +1, -120.0, -12.5, +1.0, 0.0),
        ]
        for nm, sx, sy, sz, tdir, deg in tt_configs:
            ang = math.radians(deg)
            ca, sa = math.cos(ang), math.sin(ang)
            y_ax = (-sx, 0.0, 0.0)
            z_ax = (0.0, -tdir * ca, -sa)
            x_ax = cross3(y_ax, z_ax)
            orig = (sx * 107.7, sy, sz)
            tr = make_transform(orig, x_ax, y_ax, z_ax)
            import_step_instance(app, hw, tt_step, nm, tr)

    # 2b. Import ALL 6x Real 1:1 FreeCAD TowerPro SG90 STEP Models (Steering plate Z = 61.5, Mastcam-Z +55, +95!)
    mx, my = 55.0, 95.0
    if os.path.exists(sg90_step):
        sg_configs = [
            ("SG90_FL", make_transform((-135.0,  120.0 + 16.6, 61.5 + 18.4), (1, 0, 0), (0, -1, 0), (0, 0, -1))),
            ("SG90_FR", make_transform(( 135.0,  120.0 + 16.6, 61.5 + 18.4), (1, 0, 0), (0, -1, 0), (0, 0, -1))),
            ("SG90_RL", make_transform((-135.0, -120.0 + 16.6, 61.5 + 18.4), (1, 0, 0), (0, -1, 0), (0, 0, -1))),
            ("SG90_RR", make_transform(( 135.0, -120.0 + 16.6, 61.5 + 18.4), (1, 0, 0), (0, -1, 0), (0, 0, -1))),
            ("SG90_Mast_Pan",  make_transform((mx, my + 16.6, 182.0 - 15.9), (-1, 0, 0), (0, -1, 0), (0, 0, 1))),
            ("SG90_Mast_Tilt", make_transform((mx + 7.5 - 15.9, my, 223.0 - 16.6), (0, 1, 0), (0, 0, 1), (1, 0, 0))),
        ]
        for nm, tr in sg_configs:
            import_step_instance(app, hw, sg90_step, nm, tr)

    # 2c. Import ALL 6x Real 1:1 White SG90 Servo Horns Seated Inside Their Exact Tapered Teardrop Pockets!
    if os.path.exists(horn_step):
        horn_configs = [
            ("SG90_Horn_FL", make_horn_transform((-135.0,  120.0, 50.5), (0, 1, 0), (-1, 0, 0), (0, 0, 1))),
            ("SG90_Horn_FR", make_horn_transform(( 135.0,  120.0, 50.5), (0, 1, 0), (-1, 0, 0), (0, 0, 1))),
            ("SG90_Horn_RL", make_horn_transform((-135.0, -120.0, 50.5), (0, 1, 0), (-1, 0, 0), (0, 0, 1))),
            ("SG90_Horn_RR", make_horn_transform(( 135.0, -120.0, 50.5), (0, 1, 0), (-1, 0, 0), (0, 0, 1))),
            ("SG90_Horn_Mast_Pan",  make_horn_transform((mx, my, 196.0), (0, 1, 0), (1, 0, 0), (0, 0, -1))),
            ("SG90_Horn_Mast_Tilt", make_horn_transform((mx + 21.5, my, 223.0), (0, 0, 1), (0, 1, 0), (-1, 0, 0))),
        ]
        for nm, tr in horn_configs:
            import_step_instance(app, hw, horn_step, nm, tr)

    # 2d. Detailed 1:1 VERTICAL Landscape AI-Thinker ESP32-CAM (40.5 W x 27.0 H x 1.6 T in XZ plane!)
    # OV2640 lens sits on top of the microSD slot pointing straight FORWARD (+Y) through the front bezel!
    z_cam = 253.0
    cam = new_comp(hw, "ESP32_CAM_AI_Thinker")
    add_box(cam, mx - 20.25, mx + 20.25, my + 3.4, my + 5.0,  z_cam - 13.5, z_cam + 13.5, NEW)  # 40.5x27x1.6 PCB
    add_box(cam, mx + 5.5,   mx + 20.0,  my + 5.0, my + 7.0,  z_cam - 7.5,  z_cam + 7.5,  NEW)  # MicroSD Card Slot
    add_box(cam, mx + 7.25,  mx + 15.75, my + 7.0, my + 9.5,  z_cam - 4.25, z_cam + 4.25, NEW)  # 8.5x8.5 OV2640 Cube
    add_cyl_y(cam, mx + 11.5, my + 9.5,  my + 15.5, z_cam, 7.8, NEW)                            # OV2640 Lens Barrel (+Y!)
    add_box(cam, mx - 8.5,   mx - 3.5,   my + 5.0, my + 6.5,  z_cam - 11.5, z_cam - 6.5,  NEW)  # SMD Flash LED
    add_box(cam, mx - 13.0,  mx + 5.0,   my + 0.2, my + 3.4,  z_cam - 8.0,  z_cam + 8.0,  NEW)  # Back ESP32-S RF Shield
    # 2x8 Rear Male Pin Header Rows (protruding -Y toward removable rear cap for Dupont jumpers!)
    add_box(cam, mx - 10.0,  mx + 10.0,  my - 5.0, my + 3.4,  z_cam + 10.5, z_cam + 12.8, NEW)  # Top 8-pin header
    add_box(cam, mx - 10.0,  mx + 10.0,  my - 5.0, my + 3.4,  z_cam - 12.8, z_cam - 10.5, NEW)  # Bottom 8-pin header

    bat = new_comp(hw, "Battery_2S_18650_Pack")
    add_box(bat, -20.5, 20.5, 35.0, 112.0, 4.0, 24.5, NEW)
    add_cyl_y(bat, -10.0, 40.0, 105.0, 15.0, 18.0, NEW)
    add_cyl_y(bat,  10.0, 40.0, 105.0, 15.0, 18.0, NEW)

    sw_pwr = new_comp(hw, "Switch_KCD1_101_Power")
    add_box(sw_pwr, -82.0, -80.0, 85.0 - 10.5, 85.0 + 10.5, 45.0 - 7.5, 45.0 + 7.5, NEW)
    add_box(sw_pwr, -80.0, -61.0, 85.0 - 9.5, 85.0 + 9.5, 45.0 - 6.4, 45.0 + 6.4, NEW)

    l298 = new_comp(hw, "Driver_L298N")
    add_box(l298, -56.5, -13.5, -53.5, -10.5, 8.0, 10.0, NEW)
    add_box(l298, -48.0, -22.0, -51.0, -39.0, 10.0, 35.0, NEW)

    bucks = new_comp(hw, "Bucks_2x_LM2596")
    add_box(bucks, 15.7, 59.3, -55.5, -34.5, 6.0, 20.0, NEW)
    add_box(bucks, 15.7, 59.3, -30.5,  -9.5, 6.0, 20.0, NEW)

    esps = new_comp(hw, "Perfboard_2x_ESP32_DevKit")
    add_box(esps, -55.0, 55.0, -110.0, -66.0, 8.0, 9.6, NEW)
    add_box(esps, -52.0,  -0.0, -102.0, -74.0, 9.6, 22.6, NEW)
    add_box(esps,   2.0,  54.0, -102.0, -74.0, 9.6, 22.6, NEW)

    msw = new_comp(hw, "Switch_Omron_V156_1C25")
    add_box(msw, -13.9, 13.9, -94.2, -83.9, 65.2, 81.1, NEW)
    add_box(msw, -11.0, 11.0, -90.0, -88.0, 56.0, 65.2, NEW)
    add_box(msw, -10.0, 12.0, -90.5, -87.5, 81.1, 88.7, NEW)

    # Realistic 1:1 Starlectric 5 mm Black-Lens 940 nm IR Photodiodes (8.6 mm body height, Ø5.8 mm base flange, 2x leads!)
    irs = new_comp(hw, "Sensors_4x_940nm_IR_Photodiodes")
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
    for ix, iy in [(0, 14), (0, -174), (-94, -80), (94, -80)]:
        add_cyl_z(irs, ix, iy, 84.4, 85.4, 5.8, NEW)   # Ø5.8 mm bottom flange
        add_cyl_z(irs, ix, iy, 85.4, 94.0, 5.0, JOIN)  # True 8.6 mm tall Ø5.0 mm black body flush with Z=94 top!
        add_cyl_z(irs, ix - 1.27, iy, 75.0, 84.4, 0.5, NEW)  # Anode lead (2.54 mm pitch)
        add_cyl_z(irs, ix + 1.27, iy, 75.0, 84.4, 0.5, NEW)  # Cathode lead


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface

        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        try:
            design.designIntent = adsk.fusion.DesignIntentTypes.AssemblyDesignIntentType
        except Exception:
            pass
        design.designType = adsk.fusion.DesignTypes.DirectDesignType
        root = design.rootComponent

        build_chassis_front(root)
        build_chassis_rear(root)
        build_battery_hatch(root)

        build_rocker_arm(root, -1)
        build_rocker_arm(root, +1)
        build_bogie_arm(root, -1)
        build_bogie_arm(root, +1)

        build_steering_knuckle(root, "FL", -135.0,  120.0, -1)
        build_steering_knuckle(root, "FR",  135.0,  120.0, +1)
        build_steering_knuckle(root, "RL", -135.0, -120.0, -1)
        build_steering_knuckle(root, "RR",  135.0, -120.0, +1)

        build_differential(root)
        build_helipad(root)
        build_helipad_mounts(root)
        build_mastcam_z(root)

        build_fasteners_and_bearings(root)
        build_reference_hardware(app, root)

        app.activeViewport.fit()

        if context is not None:
            ui.messageBox(
                "Mars Rover Rev 2 (1:1 Verified) built successfully!\n\n"
                "• 98_Fasteners_And_Bearings_DO_NOT_PRINT: All 623ZZ & M3 screws\n"
                "• 99a/99b_Reference_*_DO_NOT_PRINT: 1:1 STEP TT motors, SG90s & electronics\n"
                "• Hide 98/99a/99b before exporting STLs for 3D printing."
            )

    except Exception:
        if ui and context is not None:
            ui.messageBox("MarsRoverBuilder failed:\n{}".format(traceback.format_exc()))
        else:
            raise
