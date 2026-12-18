"""Three Distinctly Styled Rigged WorldBuilder Knights (Blender 5.3).

Generates 3 contrasting playable knights, each matching the WorldBuilder character
proportions & expressive open-faced style while rejecting legacy bucket-helm blocks.
Every variant shares the strict 11-bone humanoid armature + live 4-limb 2-bone IK
+ separate hand-attached Sword (`Hand_R`) and Shield (`Hand_L`) props:

  1. Knight_Emerald_Templar  — Woodland Paladin: Bronze & Enameled Emerald Plate,
     Chapel-de-Fer Kettle Helm, Stag/Leaf Crest, Fur Shoulder Pelt, Oak Round Shield,
     Leaf-Blade Bastard Sword, braided beard & amber-hazel eyes.
  2. Knight_Shadow_Onyx      — Midnight Raven-Knight: Blackened Steel & Plum/Silver Plate,
     Winged Open Barbute Helm, Crescent Chestplate, Elongated Kite Shield,
     Flamberge Crescent-Hilt Sabre, dark braids & violet-indigo eyes.
  3. Knight_Sunfire_Champion — Imperial Crown Paladin: Ivory Enamel & 24k Gold Plate,
     5-Point Sun-Crown Open Armet, Sunburst Scalloped Pauldrons, Bouche Jousting Targe,
     Sunburst Claymore, golden locks & hero mustache.

Outputs in tools/blender/KnightRig/:
  Knight_Emerald_Templar.blend / .glb
  Knight_Shadow_Onyx.blend     / .glb
  Knight_Sunfire_Champion.blend / .glb
  knights_variants_lineup.png
  knights_variants_closeup.png
  knights_variants_back_props.png

Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/KnightRig/build_knight_variants.py
"""

from math import cos, pi, radians, sin, tau
from pathlib import Path
import sys
import bpy
from mathutils import Euler, Vector

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import build_knight as bk
from build_knight import (
    MeshRigBuilder, attach_prop_to_bone, build_11bone_ik_armature,
    hex_lin, stage_scene, shoot,
)

# --- Extended WorldBuilder Variant Swatches ---
C_INK = "s:221d28"
C_WHITE = "s:fffaf2"
C_GLINT = "s:e6f6ff"
C_BLUSH = "d:d88269"
C_MOUTH = "d:884637"
C_OAK = "d:855836"
C_FUR = "d:dcd0b8"
C_LEATHER = "s:5e3824"
C_LEATHER_DARK = "s:332016"

C_EMERALD = "m:2f7d58"
C_EMERALD_DARK = "m:1c4a35"
C_BRONZE = "m:c98544"
C_FOREST = "d:1d4f38"
C_MOSS_SATIN = "s:2d6e4e"

C_OBSIDIAN = "m:262d3a"
C_OBSIDIAN_LITE = "m:4b566c"
C_SILVER = "m:cfd6e2"
C_PLUM = "d:63224e"
C_PLUM_SATIN = "s:782b5d"
C_RUBY = "s:c42848"

C_IVORY = "m:ebe6d8"
C_GOLD = "m:f0b83a"
C_GOLD_DEEP = "m:b8832c"
C_CRIMSON = "d:a8262e"
C_CRIMSON_SATIN = "s:b82c36"
C_AMBER_GEM = "s:ff9e2c"

BONE_NAMES = (
    "Hips", "Chest", "Head",
    "Arm_L", "Hand_L", "Arm_R", "Hand_R",
    "Thigh_L", "Calf_L", "Thigh_R", "Calf_R",
)


def _hpt(x, y, z):
    return (x * 1.13, y * 1.13, 1.340 + z * 1.13)


def add_expressive_face(m, skin, hair, iris, blush_c=C_BLUSH, beard=None, brow_bangs="waves", lashes=False):
    """Build parameterized WorldBuilder expressive face inside Head bone group."""
    m.set_weights({"Head": 1.0})
    s_lathe = [
        (0.000, 0.063, 0.066, 0.035), (0.026, 0.143, 0.131, 0.033),
        (0.088, 0.219, 0.180, 0.023), (0.150, 0.258, 0.212, 0.012),
        (0.238, 0.266, 0.223, 0.003), (0.337, 0.254, 0.215, 0.000),
        (0.433, 0.212, 0.182, 0.000), (0.483, 0.143, 0.124, 0.000),
        (0.506, 0.081, 0.076, 0.000),
    ]
    m.lathe([(1.340 + z * 1.13, rx * 1.13, ry * 1.13, yo * 1.13, 0.0) for z, rx, ry, yo in s_lathe], skin, n=22)

    for s in (-1, 1):
        ex, ey, ez = _hpt(s * 0.256, 0.0, 0.16)
        m.oval(ex, ey, ez, 0.054, 0.040, 0.074, skin, n=10, m=5)
        bx, by, bz = _hpt(s * 0.156, 0.182, 0.129)
        m.oval(bx, by, bz, 0.046, 0.011, 0.020, blush_c, tilt=(0.0, 0.12 * s, 0.0), n=10, m=4)
        ix, iy, iz = _hpt(s * 0.105, 0.206, 0.201)
        m.oval(ix, iy, iz, 0.053, 0.027, 0.080, C_INK, n=14, m=7)
        m.oval(ix, iy + 0.022, iz - 0.012, 0.037, 0.009, 0.056, iris, n=12, m=5)
        m.oval(ix, iy + 0.031, iz + 0.002, 0.025, 0.006, 0.045, C_INK, n=10, m=5)
        m.oval(ix - 0.014, iy + 0.039, iz + 0.035, 0.015, 0.004, 0.016, C_WHITE, n=8, m=4)
        m.oval(ix + 0.017, iy + 0.033, iz - 0.031, 0.007, 0.004, 0.007, C_GLINT, n=6, m=4)
        if lashes:
            m.strand([
                (*_hpt(s * 0.075, 0.220, 0.258), 0.008),
                (*_hpt(s * 0.138, 0.208, 0.262), 0.009),
                (*_hpt(s * 0.165, 0.195, 0.246), 0.006),
            ], C_INK, n=5)
        m.strand([
            (*_hpt(s * 0.050, 0.213, 0.278), 0.007),
            (*_hpt(s * 0.093, 0.207, 0.295), 0.017),
            (*_hpt(s * 0.141, 0.186, 0.293), 0.014),
            (*_hpt(s * 0.170, 0.166, 0.280), 0.004),
        ], hair, n=6)

    nx, ny, nz = _hpt(0.0, 0.219, 0.145)
    m.oval(nx, ny, nz, 0.036, 0.034, 0.027, skin, n=10, m=5)
    m.strand([
        (*_hpt(-0.042, 0.205, 0.092), 0.004),
        (*_hpt(-0.017, 0.210, 0.085), 0.006),
        (*_hpt( 0.017, 0.210, 0.085), 0.006),
        (*_hpt( 0.042, 0.205, 0.094), 0.004),
    ], C_MOUTH, n=6)

    if beard == "braid":
        # Friendly sculpted woodland beard + two braided chin tails
        m.strand([
            (*_hpt(-0.14, 0.14, 0.10), 0.022), (*_hpt(-0.07, 0.19, 0.05), 0.028),
            (*_hpt( 0.00, 0.21, 0.03), 0.034),
            (*_hpt( 0.07, 0.19, 0.05), 0.028), (*_hpt( 0.14, 0.14, 0.10), 0.022),
        ], hair, n=8)
        m.lathe([(1.285, 0.042, 0.040, 0.21, 0.0), (1.365, 0.058, 0.050, 0.21, 0.0)], hair, n=10)
        m.oval(0.0, 0.24, 1.29, 0.024, 0.024, 0.024, C_BRONZE, n=8, m=4)
    elif beard == "imperial":
        # Sweeping golden hero mustache!
        for s in (-1, 1):
            m.strand([
                (*_hpt(0.0, 0.222, 0.115), 0.015),
                (*_hpt(s * 0.055, 0.218, 0.112), 0.017),
                (*_hpt(s * 0.112, 0.192, 0.125), 0.008),
            ], hair, n=6)

    # Framing brow curls / swept parted locks (optional if hairstyle helper supplies custom hair)
    if brow_bangs not in (None, "none"):
        for s in (-1, 1):
            m.oval(s * 0.278, 0.05, 1.58, 0.044, 0.070, 0.115, hair, tilt=(0.0, 0.14 * s, 0.0), n=8, m=4)
            if brow_bangs == "braids":
                # Flowing side-braids behind ears!
                m.strand([
                    (s * 0.25, 0.02, 1.55, 0.034),
                    (s * 0.27, 0.06, 1.42, 0.030),
                    (s * 0.25, 0.10, 1.31, 0.022),
                ], hair, n=7)
                m.oval(s * 0.25, 0.10, 1.30, 0.026, 0.026, 0.026, C_SILVER, n=6, m=4)
            else:
                m.oval(s * 0.10, 0.23, 1.66, 0.088, 0.042, 0.042, hair,
                       tilt=(0.12, s * -0.25, 0.0), n=8, m=4)


def add_helm_variant(m, style):
    """Build 3 completely different open-faced low-poly knight helmets."""
    m.set_weights({"Head": 1.0})
    if style == "kettle":
        # Emerald Templar: Wide-brimmed Chapel-de-Fer Kettle Helm with bronze dome & stag crest!
        m.lathe([
            (1.630, 0.300, 0.258, -0.005),
            (1.750, 0.308, 0.266, -0.006),
            (1.880, 0.262, 0.228, -0.008),
            (1.965, 0.165, 0.145, -0.008),
            (2.010, 0.045, 0.042, -0.008),
        ], C_EMERALD, n=18)
        # Flared swept bronze kettle brim pitching up in front for clear face view!
        b_rows = []
        for ring_r, dz, f_lift in ((0.305, 0.035, 0.055), (0.435, -0.045, 0.095), (0.445, -0.058, 0.095)):
            row = []
            for i in range(18):
                a = i * tau / 18
                ca, sa = cos(a), sin(a)
                pz = 1.635 + dz + f_lift * max(0.0, sa) ** 1.2
                row.append((ring_r * ca, -0.01 + (ring_r * 0.88) * sa, pz))
            b_rows.append(row)
        m.surface(b_rows, C_BRONZE, closed=True, caps=True)
        # Twin bronze oak-stag horn crest rising cleanly from helm brow!
        m.oval(0.0, 0.25, 1.80, 0.048, 0.025, 0.055, C_GOLD, n=8, m=4)
        for s in (-1, 1):
            m.strand([
                (s * 0.10, 0.05, 1.93, 0.022),
                (s * 0.22, -0.02, 2.04, 0.020),
                (s * 0.30, -0.06, 2.16, 0.012),
            ], C_GOLD, n=7)
            m.strand([
                (s * 0.20, -0.01, 2.02, 0.014),
                (s * 0.24,  0.07, 2.12, 0.008),
            ], C_GOLD, n=6)

    elif style == "winged_barbute":
        # Shadow Onyx: Sleek blackened-steel Barbute wrapping temples & jaw with silver Raven Wings!
        m.lathe([
            (1.625, 0.308, 0.264, -0.012),
            (1.745, 0.312, 0.270, -0.012),
            (1.885, 0.276, 0.240, -0.012),
            (1.980, 0.178, 0.155, -0.012),
            (2.025, 0.055, 0.048, -0.012),
        ], C_OBSIDIAN, n=18)
        # Swept silver nasal brow V-crown + dark cheek plates framing open face
        m.strand([
            (-0.28, 0.08, 1.66, 0.018), (-0.16, 0.22, 1.69, 0.020),
            ( 0.00, 0.28, 1.66, 0.024),
            ( 0.16, 0.22, 1.69, 0.020), ( 0.28, 0.08, 1.66, 0.018),
        ], C_SILVER, n=7)
        for s in (-1, 1):
            m.rbox(s * 0.272, 0.08, 1.49, 0.036, 0.15, 0.19, C_OBSIDIAN, bevel=0.010,
                   rot=(radians(15), radians(10 * s), radians(-22 * s)))
            # Sweeping feathered raven/valkyrie silver wing on each temple!
            for tier, (dy, dz, l_z, ang_x) in enumerate((
                (-0.04, 1.80, 0.30, -28),
                (-0.09, 1.72, 0.24, -40),
                (-0.13, 1.65, 0.18, -50),
            )):
                m.rbox(s * (0.31 + tier * 0.006), dy, dz, 0.024, 0.075, l_z,
                       C_SILVER if tier != 1 else C_OBSIDIAN_LITE, bevel=0.006,
                       rot=(radians(ang_x), radians(-14 * s), 0.0))
            m.oval(s * 0.305, 0.03, 1.71, 0.024, 0.024, 0.024, C_RUBY, n=8, m=4)
        # Tapered curved silver-rimmed neck guard hugging back of barbute cleanly
        t_rows = []
        for ty, tz, tw in ((-0.215, 1.59, 0.255), (-0.245, 1.54, 0.270), (-0.280, 1.49, 0.280)):
            t_rows.append([
                (tw * cos(pi * 1.18 + u * pi * 0.64), ty - 0.03 * (1.0 - abs(2 * u - 1)), tz)
                for u in (k2 / 6.0 for k2 in range(7))
            ])
        m.surface(t_rows, C_OBSIDIAN_LITE, closed=False, caps=False)
        m.strand([(p[0], p[1] - 0.005, p[2], 0.010) for p in t_rows[-1]], C_SILVER, n=6)

    elif style == "sun_crown":
        # Sunfire Champion: Gleaming ivory-and-gold Armet topped by a 5-point Royal Sun Diadem!
        m.lathe([
            (1.630, 0.308, 0.264, -0.005),
            (1.745, 0.314, 0.270, -0.006),
            (1.880, 0.278, 0.242, -0.008),
            (1.970, 0.185, 0.160, -0.010),
            (2.015, 0.065, 0.055, -0.010),
        ], C_IVORY, n=18)
        m.lathe([(1.640, 0.318, 0.274, -0.005), (1.685, 0.320, 0.276, -0.005)], C_GOLD, n=18)
        # Open raised crimson-gold hinged sun-visor crown + 5 golden rays!
        m.oval(0.0, 0.275, 1.74, 0.042, 0.022, 0.045, C_AMBER_GEM, n=8, m=4)
        for k in range(-2, 3):
            a = k * 0.42
            h_ray = 0.165 if k == 0 else (0.125 if abs(k) == 1 else 0.095)
            m.rbox(sin(a) * 0.27, cos(a) * 0.24, 1.84 + h_ray * 0.45, 0.036, 0.022, h_ray, C_GOLD,
                   bevel=0.006, rot=(radians(-12), radians(k * 16), 0.0))
        for s in (-1, 1):
            m.rbox(s * 0.272, 0.07, 1.49, 0.038, 0.15, 0.17, C_IVORY, bevel=0.010,
                   rot=(radians(12), radians(10 * s), radians(-22 * s)))
            m.oval(s * 0.320, 0.01, 1.66, 0.026, 0.026, 0.026, C_GOLD, n=8, m=4)
        # Gold crest comb & amber plume
        m.strand([
            (0.0, 0.14, 1.98, 0.028), (0.0, -0.08, 2.08, 0.038), (0.0, -0.32, 1.92, 0.028), (0.0, -0.44, 1.72, 0.018),
        ], C_CRIMSON, n=8)


def add_draped_cape(m, col, trim_col, pointed=False, wide=0.35):
    """Draped cloak softly blended between Chest (top) and Hips (hem)."""
    specs = [
        (1.295, 0.15,        -0.175, 0.016, {"Chest": 1.0}),
        (1.120, 0.21,        -0.238, 0.016, {"Chest": 0.90, "Hips": 0.10}),
        (0.880, wide * 0.78, -0.292, 0.016, {"Chest": 0.70, "Hips": 0.30}),
        (0.640, wide * 0.92, -0.342, 0.015, {"Chest": 0.45, "Hips": 0.55}),
        (0.420 if not pointed else 0.350, wide if not pointed else wide * 0.45, -0.395, 0.014, {"Chest": 0.30, "Hips": 0.70}),
    ]
    rows, rws = [], []
    for cz, cw, cy, thick, cw_dict in specs:
        front = [(-cw + (2 * cw) * (k / 4.0), cy - 0.038 * (abs(k - 2) / 2.0), cz) for k in range(5)]
        back  = [( cw - (2 * cw) * (k / 4.0), cy - thick - 0.038 * (abs(2 - k) / 2.0), cz) for k in range(5)]
        rows.append(front + back)
        rws.append(cw_dict)
    m.surface(rows, col, closed=True, caps=True, row_weights=rws)
    m.set_weights({"Chest": 0.4, "Hips": 0.6})
    m.strand([
        (-wide * 0.85, -0.385, 0.44 if not pointed else 0.40, 0.010),
        ( 0.00,        -0.370, 0.42 if not pointed else 0.35, 0.012),
        ( wide * 0.85, -0.385, 0.44 if not pointed else 0.40, 0.010),
    ], trim_col, n=6)


def add_standard_armor_limbs(m, primary, mid, dark, trim, accent, cape_style="square"):
    """Build contoured torso, belt/tassets, pauldrons, gauntlets, thighs, poleyns & sabatons."""
    # Torso & contoured cuirass (Chest)
    m.set_weights({"Chest": 1.0})
    m.lathe([
        (0.798, 0.210, 0.162, 0.0), (0.875, 0.198, 0.155, 0.008),
        (1.045, 0.232, 0.184, 0.012), (1.205, 0.254, 0.192, 0.010),
        (1.295, 0.222, 0.168, 0.0), (1.355, 0.128, 0.118, 0.0),
    ], accent, n=18)

    c_rows = []
    for rz, rx, ry, yo, ridge in (
        (0.840, 0.208, 0.158, 0.005, 0.020),
        (0.945, 0.202, 0.154, 0.012, 0.025),
        (1.105, 0.252, 0.196, 0.024, 0.048),
        (1.225, 0.262, 0.198, 0.018, 0.036),
        (1.300, 0.215, 0.165, 0.000, 0.010),
    ):
        row = []
        for i in range(18):
            a = i * tau / 18
            prow = ridge * (max(0.0, sin(a)) ** 3)
            row.append((rx * cos(a), yo + ry * sin(a) + prow, rz))
        c_rows.append(row)
    m.surface(c_rows, primary, closed=True, caps=True)
    m.lathe([(0.835, 0.214, 0.164, 0.005), (0.865, 0.214, 0.164, 0.005)], trim, n=18)
    m.lathe([(1.280, 0.185, 0.155, 0.0), (1.335, 0.152, 0.135, 0.0), (1.365, 0.136, 0.126, 0.0)], mid, n=16)
    m.lathe([(1.325, 0.158, 0.140, 0.0), (1.352, 0.152, 0.135, 0.0)], trim, n=16)
    for s in (-1, 1):
        m.oval(s * 0.145, 0.155, 1.285, 0.034, 0.024, 0.034, trim, n=8, m=4)

    add_draped_cape(m, accent, trim, pointed=(cape_style == "pointed"), wide=0.35)

    # Belt & hip tassets (Hips)
    m.set_weights({"Hips": 1.0})
    m.lathe([(0.715, 0.218, 0.170, 0.002), (0.818, 0.212, 0.165, 0.004)], accent, n=18)
    m.lathe([(0.778, 0.228, 0.178, 0.004), (0.836, 0.228, 0.178, 0.004)], C_LEATHER, n=18)
    m.rbox(0.0, 0.184, 0.808, 0.088, 0.032, 0.072, trim, bevel=0.008)
    for s in (-1, 1):
        for tier, tz, tw, th in ((0, 0.725, 0.165, 0.105), (1, 0.640, 0.150, 0.095)):
            m.rbox(s * (0.145 + tier * 0.008), 0.105 - tier * 0.005, tz, tw, 0.13, th,
                   primary if tier == 0 else mid, bevel=0.015,
                   rot=(radians(-8), radians(16 * s), radians(24 * s)))
        m.rbox(s * 0.158, 0.158, 0.596, 0.145, 0.022, 0.020, trim, bevel=0.005,
               rot=(radians(-8), radians(16 * s), radians(24 * s)))
    m.rbox(0.0, 0.168, 0.665, 0.155, 0.032, 0.24, accent, bevel=0.008, rot=(radians(-6), 0.0, 0.0))
    m.rbox(0.0, 0.182, 0.665, 0.032, 0.016, 0.21, trim, bevel=0.004, rot=(radians(-6), 0.0, 0.0))

    # Limbs: Arms, Gauntlets, Thighs, Poleyns, Greaves, Sabatons
    for s, tag in ((1, "L"), (-1, "R")):
        m.set_weights({f"Arm_{tag}": 1.0})
        sx, sy, sz = 0.214 * s, 0.0, 1.222
        m.lathe([
            (sz + 0.035, 0.052, 0.056, 0.0, sx), (sz - 0.040, 0.088, 0.092, 0.0, sx),
            (sz - 0.160, 0.080, 0.084, -0.006, sx), (0.952, 0.072, 0.076, -0.012, sx),
        ], dark, n=14)
        m.lathe([(sz - 0.105, 0.086, 0.088, -0.005, sx), (sz - 0.205, 0.082, 0.084, -0.008, sx)], mid, n=14)
        for dz, rx, ry, rz, col in (
            (0.020, 0.118, 0.132, 0.078, primary),
            (-0.042, 0.108, 0.118, 0.052, mid),
            (-0.092, 0.098, 0.106, 0.040, primary),
        ):
            m.oval(sx + s * 0.038, sy, sz + dz, rx, ry, rz, col, tilt=(0.0, radians(14 * s), 0.0), n=12, m=6)
        m.oval(sx + s * 0.045, sy, sz + 0.035, 0.028, 0.028, 0.028, trim, n=8, m=4)
        m.lathe([(sz - 0.105, 0.102, 0.110, 0.0, sx + s * 0.030),
                 (sz - 0.085, 0.106, 0.114, 0.0, sx + s * 0.030)], trim, n=14)

        m.set_weights({f"Hand_{tag}": 1.0})
        ex, ey, ez = 0.214 * s, -0.012, 0.952
        m.oval(ex + s * 0.020, ey - 0.028, ez, 0.084, 0.078, 0.072, primary, n=12, m=6)
        m.oval(ex + s * 0.078, ey - 0.022, ez, 0.024, 0.052, 0.052, trim, n=10, m=5)
        m.lathe([(ez + 0.012, 0.074, 0.076, ey, ex), (0.840, 0.072, 0.074, ey * 0.5, ex),
                 (0.745, 0.064, 0.066, 0.0, ex)], primary, n=14)
        m.lathe([(0.735, 0.066, 0.068, 0.0, ex), (0.768, 0.084, 0.086, 0.0, ex)], mid, n=14)
        m.lathe([(0.758, 0.086, 0.088, 0.0, ex), (0.775, 0.088, 0.090, 0.0, ex)], trim, n=14)

        fx, fy, fz = ex, 0.0, 0.702
        m.oval(fx, fy, fz, 0.054, 0.056, 0.068, C_LEATHER_DARK, n=10, m=5)
        m.rbox(fx + s * 0.024, fy + 0.005, fz + 0.006, 0.036, 0.074, 0.082, primary, bevel=0.008)
        m.rbox(fx + s * 0.028, fy + 0.036, fz + 0.010, 0.028, 0.022, 0.068, trim, bevel=0.004)
        m.oval(fx + s * 0.005, fy + 0.044, fz - 0.008, 0.044, 0.026, 0.052, mid, n=8, m=4)
        m.oval(fx - s * 0.038, fy + 0.032, fz + 0.026, 0.024, 0.032, 0.036, primary,
               tilt=(radians(20), radians(-25 * s), 0.0), n=8, m=4)

        m.set_weights({f"Thigh_{tag}": 1.0})
        tx = 0.094 * s
        m.lathe([(0.840, 0.106, 0.122, 0.0, tx), (0.680, 0.104, 0.116, 0.004, tx),
                 (0.550, 0.096, 0.104, 0.008, tx), (0.438, 0.088, 0.094, 0.012, tx)], dark, n=14)
        m.rbox(tx + s * 0.012, 0.036, 0.610, 0.158, 0.125, 0.275, primary, bevel=0.026,
               rot=(radians(-3), 0.0, radians(-8 * s)))
        m.rbox(tx + s * 0.012, 0.086, 0.485, 0.145, 0.028, 0.024, trim, bevel=0.004)

        m.set_weights({f"Calf_{tag}": 1.0})
        kx, ky, kz = tx, 0.012, 0.438
        m.oval(kx, ky + 0.068, kz, 0.084, 0.072, 0.086, primary, n=12, m=6)
        m.oval(kx + s * 0.076, ky + 0.026, kz, 0.026, 0.056, 0.056, trim, n=10, m=4)
        m.lathe([(0.455, 0.092, 0.096, ky, kx), (0.285, 0.088, 0.092, ky * 0.5, kx),
                 (0.115, 0.080, 0.084, 0.0, kx)], mid, n=14)
        m.rbox(kx, 0.052, 0.275, 0.124, 0.076, 0.265, primary, bevel=0.022)
        m.lathe([(0.000, 0.094, 0.150, 0.048, kx), (0.032, 0.098, 0.156, 0.050, kx),
                 (0.092, 0.084, 0.122, 0.038, kx)], dark, n=14)
        for seg, (sy_p, sz_p, sw, sl, sh) in enumerate((
            (0.055, 0.078, 0.155, 0.105, 0.060),
            (0.115, 0.058, 0.140, 0.090, 0.054),
            (0.172, 0.042, 0.112, 0.072, 0.044),
        )):
            m.rbox(kx, sy_p, sz_p, sw, sl, sh, primary if seg % 2 == 0 else mid, bevel=0.014,
                   rot=(radians(12 + seg * 5), 0.0, 0.0))


def add_variant_chest_accents(m, variant):
    m.set_weights({"Chest": 1.0})
    if variant == "emerald":
        # Rugged fur shoulder pelt draped across right/left collar + bronze oak leaf badge
        for k in range(4):
            u = k / 3.0
            m.oval(-0.18 + u * 0.34, 0.08 - u * 0.08, 1.31 - u * 0.04, 0.095, 0.115, 0.052, C_FUR,
                   tilt=(radians(15), radians(-18 + k * 8), 0.0), n=10, m=5)
        m.strand([(-0.13, 0.21, 1.15, 0.014), (0.0, 0.268, 1.06, 0.018), (0.13, 0.21, 1.15, 0.014)], C_GOLD, n=6)
        m.oval(0.0, 0.268, 1.12, 0.042, 0.016, 0.048, C_BRONZE, n=8, m=4)
    elif variant == "shadow":
        # Gleaming silver crescent-moon breastplate relief & ruby core + shoulder wings!
        m.strand([
            (-0.105, 0.228, 1.145, 0.014),
            (-0.055, 0.264, 1.080, 0.018),
            ( 0.000, 0.274, 1.055, 0.020),
            ( 0.055, 0.264, 1.080, 0.018),
            ( 0.105, 0.228, 1.145, 0.014),
        ], C_SILVER, n=7)
        m.oval(0.0, 0.272, 1.13, 0.032, 0.018, 0.036, C_RUBY, n=8, m=4)
        m.set_weights({"Arm_L": 1.0})
        m.rbox(0.32, -0.02, 1.31, 0.028, 0.11, 0.14, C_SILVER, bevel=0.006, rot=(radians(-15), radians(-22), 0.0))
        m.set_weights({"Arm_R": 1.0})
        m.rbox(-0.32, -0.02, 1.31, 0.028, 0.11, 0.14, C_SILVER, bevel=0.006, rot=(radians(-15), radians(22), 0.0))
    elif variant == "sunfire":
        # Golden Sunburst chest plate emblem + braided crimson/gold pauldrons & aiguillette!
        m.oval(0.0, 0.272, 1.12, 0.044, 0.018, 0.044, C_GOLD, n=10, m=5)
        m.oval(0.0, 0.282, 1.12, 0.024, 0.012, 0.024, C_AMBER_GEM, n=8, m=4)
        for ray in range(8):
            a = ray * tau / 8
            m.rbox(cos(a) * 0.068, 0.262 - 0.012 * abs(cos(a)), 1.12 + sin(a) * 0.068,
                   0.018, 0.016, 0.056, C_GOLD, bevel=0.003, rot=(0.0, radians(-90) + a, 0.0))
        m.strand([(-0.18, 0.19, 1.24, 0.016), (-0.08, 0.24, 1.16, 0.016), (0.04, 0.24, 1.18, 0.014)], C_GOLD, n=6)


def build_variant_sword(coll, name, style):
    """Build 3 distinct sword props centered at grip (0,0,0), blade along +Z."""
    m = MeshRigBuilder()
    m.set_weights({})
    if style == "emerald":
        # Leaf-bladed Paladin Longsword w/ bronze S-quillons & glowing green gem pommel
        m.lathe([(-0.115, 0.023, 0.027), (0.0, 0.028, 0.032), (0.105, 0.024, 0.028)], C_LEATHER, n=10)
        m.lathe([(-0.175, 0.022, 0.016), (-0.145, 0.050, 0.032), (-0.115, 0.028, 0.026)], C_BRONZE, n=10)
        m.oval(0.0, 0.0, -0.155, 0.024, 0.036, 0.024, C_MOSS_SATIN, n=8, m=4)
        # Swept S-curve bronze crossguard
        m.strand([(-0.15, -0.02, 0.135, 0.016), (-0.07, 0.0, 0.120, 0.020), (0.0, 0.0, 0.122, 0.026),
                  (0.07, 0.0, 0.120, 0.020), (0.15, 0.02, 0.105, 0.016)], C_BRONZE, n=7)
        # Graceful waisted leaf-blade!
        rings = [
            (0.135, 0.042, 0.020), (0.340, 0.034, 0.018),
            (0.680, 0.054, 0.022), (0.940, 0.032, 0.014), (1.060, 0.002, 0.002),
        ]
        rows = [[(0.0, -th, z), (w, 0.0, z), (0.0, th, z), (-w, 0.0, z)] for z, w, th in rings]
        m.surface(rows, C_SILVER, closed=True, caps=True)
        m.rbox(0.0, 0.0, 0.45, 0.016, 0.026, 0.56, C_EMERALD, bevel=0.002)

    elif style == "shadow":
        # Gothic Crescent-Hilt Flamberge/Estoc w/ silver upward horn-quillons & ruby pommel
        m.lathe([(-0.130, 0.022, 0.026), (0.0, 0.028, 0.032), (0.105, 0.024, 0.028)], C_INK, n=10)
        m.lathe([(-0.200, 0.014, 0.014), (-0.165, 0.052, 0.030), (-0.130, 0.026, 0.024)], C_SILVER, n=8)
        m.oval(0.0, 0.0, -0.175, 0.022, 0.034, 0.022, C_RUBY, n=8, m=4)
        m.strand([(-0.16, 0.0, 0.195, 0.015), (-0.08, 0.0, 0.135, 0.020), (0.0, 0.0, 0.120, 0.028),
                  (0.08, 0.0, 0.135, 0.020), (0.16, 0.0, 0.195, 0.015)], C_SILVER, n=7)
        # Flamberge undulating low-poly blade!
        rows = []
        for k in range(8):
            z = 0.135 + k * 0.135
            wave = 0.012 * sin(k * 2.1)
            w = 0.044 * (1.0 - 0.65 * (k / 7.0) ** 1.6)
            th = 0.020 * (1.0 - 0.70 * (k / 7.0) ** 1.6)
            rows.append([(wave, -th, z), (wave + w, 0.0, z), (wave, th, z), (wave - w, 0.0, z)])
        rows.append([(0.0, -0.001, 1.13), (0.002, 0.0, 1.13), (0.0, 0.001, 1.13), (-0.002, 0.0, 1.13)])
        m.surface(rows, C_SILVER, closed=True, caps=True)
        m.rbox(0.0, 0.0, 0.48, 0.016, 0.026, 0.60, C_OBSIDIAN_LITE, bevel=0.002)

    elif style == "sunfire":
        # Imperial Sunburst Broadsword w/ broad winged gold guard, amber core & crimson velvet grip
        m.lathe([(-0.125, 0.024, 0.028), (0.0, 0.029, 0.033), (0.105, 0.025, 0.029)], C_CRIMSON_SATIN, n=10)
        m.lathe([(-0.190, 0.016, 0.016), (-0.160, 0.056, 0.032), (-0.125, 0.030, 0.026)], C_GOLD, n=10)
        m.rbox(0.0, 0.0, 0.124, 0.30, 0.048, 0.042, C_GOLD, bevel=0.008)
        m.oval(0.0, 0.0, 0.125, 0.046, 0.038, 0.046, C_AMBER_GEM, n=8, m=4)
        for s in (-1, 1):
            m.rbox(s * 0.16, 0.0, 0.155, 0.065, 0.036, 0.048, C_GOLD, bevel=0.006, rot=(0.0, radians(-32 * s), 0.0))
        rings = [
            (0.145, 0.052, 0.024), (0.500, 0.048, 0.022),
            (0.920, 0.036, 0.016), (1.070, 0.016, 0.008), (1.125, 0.002, 0.002),
        ]
        rows = [[(0.0, -th, z), (w, 0.0, z), (0.0, th, z), (-w, 0.0, z)] for z, w, th in rings]
        m.surface(rows, C_SILVER, closed=True, caps=True)
        m.rbox(0.0, 0.0, 0.52, 0.020, 0.028, 0.68, C_GOLD, bevel=0.002)

    return m.build_object(name, coll)


def build_variant_shield(coll, name, style):
    """Build 3 distinct curved shield props centered at left-fist grip bar (0,0,0), face +X."""
    m = MeshRigBuilder()
    m.set_weights({})

    if style == "emerald":
        # Circular Domed Oak Round Shield (radius ~0.31m) + Bronze Iron Rim & Spiral Boss!
        r_outer, curve_d = 0.315, 0.042
        front_rings, back_rings = [], []
        for frac, cd in ((0.08, 0.042), (0.45, 0.032), (0.78, 0.016), (1.00, 0.0)):
            r = r_outer * frac
            front_rings.append([(0.105 + cd, r * cos(k * tau / 16), r * sin(k * tau / 16)) for k in range(16)])
            back_rings.append([(0.082 + cd, r * cos(k * tau / 16), r * sin(k * tau / 16)) for k in range(16)])
        m.surface(front_rings, C_OAK, closed=True, caps=True)
        m.surface(list(reversed(back_rings)), C_OAK, closed=True, caps=True)
        # Bronze outer iron rim hoop + 8 rivets + emerald sunburst boss!
        m.surface([front_rings[-1], back_rings[-1]], C_BRONZE, closed=True, caps=False)
        m.strand([(0.110, 0.308 * cos(k * tau / 16), 0.308 * sin(k * tau / 16), 0.018) for k in range(17)], C_BRONZE, n=6)
        for k in range(8):
            a = k * tau / 8
            m.oval(0.118, 0.27 * cos(a), 0.27 * sin(a), 0.015, 0.015, 0.015, C_GOLD, n=6, m=4)
        # Conical raised bronze + emerald central boss along +X
        r0 = [(0.142, 0.085 * cos(k * tau / 12), 0.085 * sin(k * tau / 12)) for k in range(12)]
        r1 = [(0.195, 0.025 * cos(k * tau / 12), 0.025 * sin(k * tau / 12)) for k in range(12)]
        m.surface([r0, r1], C_BRONZE, closed=True, caps=True)
        m.oval(0.195, 0.0, 0.0, 0.022, 0.028, 0.028, C_MOSS_SATIN, n=8, m=4)
        for ray in range(4):
            a = ray * pi * 0.5 + radians(45)
            m.rbox(0.138, 0.16 * cos(a), 0.16 * sin(a), 0.016, 0.026, 0.18, C_BRONZE, bevel=0.004, rot=(a, 0.0, 0.0))

    elif style == "shadow":
        # Elongated Pointed Almond Kite Shield (tall 0.68m, sleek point clear of cape hem)
        z_specs = [
            ( 0.240, 0.140, 0.042),
            ( 0.310, 0.205, 0.056),
            ( 0.200, 0.225, 0.062),
            ( 0.050, 0.200, 0.054),
            (-0.110, 0.145, 0.040),
            (-0.260, 0.075, 0.022),
            (-0.360, 0.018, 0.006),
        ]
        frows, brows = [], []
        for sz, hw, cd in z_specs:
            fr, br = [], []
            for c in range(7):
                u = (c / 6.0) * 2.0 - 1.0
                sx = 0.095 + cd * (1.0 - u * u)
                fr.append((sx, u * hw, sz))
                br.append((sx - 0.026, u * hw, sz))
            frows.append(fr)
            brows.append(br)
        m.surface(frows, C_PLUM_SATIN, closed=False, caps=False)
        m.surface([list(reversed(r)) for r in brows], C_OAK, closed=False, caps=False)
        for k in range(len(z_specs) - 1):
            m.quad((frows[k][-1], frows[k + 1][-1], brows[k + 1][-1], brows[k][-1]), C_SILVER)
            m.quad((frows[k + 1][0], frows[k][0], brows[k][0], brows[k + 1][0]), C_SILVER)
        for c in range(6):
            m.quad((frows[0][c], frows[0][c + 1], brows[0][c + 1], brows[0][c]), C_SILVER)
        for s_side in (-1, 1):
            m.strand([(0.104 + cd * 0.12, s_side * hw * 0.94, sz, 0.015) for sz, hw, cd in z_specs], C_SILVER, n=6)
        # Central silver moon-crescent + ruby shield boss
        m.rbox(0.156, 0.0, -0.02, 0.016, 0.036, 0.60, C_SILVER, bevel=0.004)
        for s_h in (-1, 1):
            m.rbox(0.156, s_h * 0.08, 0.12, 0.016, 0.12, 0.034, C_SILVER, bevel=0.004, rot=(radians(34 * s_h), 0.0, 0.0))
        m.oval(0.172, 0.0, 0.09, 0.034, 0.044, 0.044, C_RUBY, n=8, m=4)

    elif style == "sunfire":
        # Scalloped Bouche Jousting Targe w/ gilded scrollwork & 8-ray sunburst boss!
        z_specs = [
            ( 0.310, 0.255, 0.068),
            ( 0.180, 0.245, 0.064),
            ( 0.020, 0.238, 0.060),
            (-0.150, 0.220, 0.052),
            (-0.290, 0.175, 0.038),
            (-0.340, 0.050, 0.016),
        ]
        frows, brows = [], []
        for sz, hw, cd in z_specs:
            fr, br = [], []
            for c in range(7):
                u = (c / 6.0) * 2.0 - 1.0
                # Lance-notch indent on upper-right edge (+Y, +Z)
                notch = 0.045 if (sz > 0.15 and u > 0.65) else 0.0
                sx = 0.095 + cd * (1.0 - u * u)
                fr.append((sx, u * (hw - notch), sz))
                br.append((sx - 0.028, u * (hw - notch), sz))
            frows.append(fr)
            brows.append(br)
        m.surface(frows, C_CRIMSON_SATIN, closed=False, caps=False)
        m.surface([list(reversed(r)) for r in brows], C_OAK, closed=False, caps=False)
        for k in range(len(z_specs) - 1):
            m.quad((frows[k][-1], frows[k + 1][-1], brows[k + 1][-1], brows[k][-1]), C_GOLD)
            m.quad((frows[k + 1][0], frows[k][0], brows[k][0], brows[k + 1][0]), C_GOLD)
        for c in range(6):
            m.quad((frows[0][c], frows[0][c + 1], brows[0][c + 1], brows[0][c]), C_GOLD)
        m.strand([(0.104 + 0.068 * (1 - ((c / 6) * 2 - 1) ** 2), ((c / 6) * 2 - 1) * 0.24, 0.305, 0.018) for c in range(7)], C_GOLD, n=6)
        for s_side in (-1, 1):
            m.strand([(0.104 + cd * 0.12, s_side * hw * 0.92, sz, 0.016) for sz, hw, cd in z_specs], C_GOLD, n=6)
        # Radiant 8-ray sun-star boss!
        m.oval(0.165, 0.0, 0.03, 0.042, 0.068, 0.068, C_GOLD, n=10, m=5)
        m.oval(0.195, 0.0, 0.03, 0.024, 0.032, 0.032, C_AMBER_GEM, n=8, m=4)
        for ray in range(8):
            a = ray * tau / 8
            m.rbox(0.162, 0.115 * cos(a), 0.03 + 0.115 * sin(a), 0.016, 0.028, 0.12, C_GOLD, bevel=0.004, rot=(a, 0.0, 0.0))

    # Universal ergonomic grip bar at (0, 0, 0) + forearm cradle at z = +0.15
    m.rbox(0.055, -0.02, 0.15, 0.028, 0.065, 0.040, C_LEATHER, bevel=0.005)
    m.rbox(0.055,  0.02, 0.15, 0.028, 0.065, 0.040, C_LEATHER, bevel=0.005)
    m.rbox(0.015,  0.00, 0.00, 0.026, 0.140, 0.028, C_LEATHER_DARK, bevel=0.005)
    for gy in (-0.062, 0.062):
        m.rbox(0.065, gy, 0.00, 0.105, 0.022, 0.024, C_INK, bevel=0.004)
    return m.build_object(name, coll)


def pose_variant_guard(arm_obj, targets, variant):
    """Frame 1 neutral rest + Frame 24 distinct IK guard stance per knight."""
    scene = bpy.context.scene
    pb = arm_obj.pose.bones

    scene.frame_set(1)
    for b in pb:
        b.location = (0, 0, 0)
        b.rotation_mode = "XYZ"
        b.rotation_euler = (0, 0, 0)
        b.keyframe_insert(data_path="location", frame=1)
        b.keyframe_insert(data_path="rotation_euler", frame=1)
    targets["IK_Hand_R"].location = (-0.255, 0.035, 0.708)
    targets["IK_Hand_L"].location = ( 0.250, 0.020, 0.705)
    targets["IK_Foot_R"].location = (-0.094, 0.000, 0.078)
    targets["IK_Foot_L"].location = ( 0.094, 0.000, 0.078)
    for t in targets.values():
        t.keyframe_insert(data_path="location", frame=1)

    scene.frame_set(24)
    if variant == "emerald":
        # Warden Stance: Round shield ready in front, leaf blade held high & diagonal
        pb["Hips"].location = (0.0, 0.0, -0.05)
        pb["Hips"].rotation_euler = (radians(4), 0.0, radians(-14))
        pb["Chest"].rotation_euler = (radians(5), 0.0, radians(10))
        pb["Head"].rotation_euler = (radians(-4), 0.0, radians(6))
        targets["IK_Hand_R"].location = (-0.34, 0.30, 1.08)
        targets["IK_Hand_L"].location = ( 0.16, 0.38, 0.96)
        targets["Pole_Elbow_R"].location = (-0.54, -0.25, 0.96)
        targets["Pole_Elbow_L"].location = ( 0.56, -0.22, 0.90)
        targets["IK_Foot_R"].location = (-0.14, -0.14, 0.085)
        targets["IK_Foot_L"].location = ( 0.14,  0.16, 0.085)
        pb["Hand_R"].rotation_mode = "XYZ"
        pb["Hand_R"].rotation_euler = (radians(12), radians(-15), radians(10))
        pb["Hand_L"].rotation_mode = "XYZ"
        pb["Hand_L"].rotation_euler = (0.0, radians(40), 0.0)
    elif variant == "shadow":
        # Agile Stalker Stance: Low crouched hips, kite shield angled forward-left, flamberge sweeping wide-low!
        pb["Hips"].location = (0.0, 0.0, -0.08)
        pb["Hips"].rotation_euler = (radians(7), radians(4), radians(18))
        pb["Chest"].rotation_euler = (radians(8), radians(-4), radians(-12))
        pb["Head"].rotation_euler = (radians(-10), 0.0, radians(-8))
        targets["IK_Hand_R"].location = (-0.42, 0.24, 0.88)
        targets["IK_Hand_L"].location = ( 0.18, 0.42, 0.92)
        targets["Pole_Elbow_R"].location = (-0.56, -0.35, 0.95)
        targets["Pole_Elbow_L"].location = ( 0.54, -0.25, 0.88)
        targets["IK_Foot_R"].location = (-0.16, -0.16, 0.085)
        targets["IK_Foot_L"].location = ( 0.16,  0.18, 0.085)
        pb["Hand_R"].rotation_mode = "XYZ"
        pb["Hand_R"].rotation_euler = (radians(-22), radians(25), radians(-18))
        pb["Hand_L"].rotation_mode = "XYZ"
        pb["Hand_L"].rotation_euler = (0.0, radians(34), 0.0)
    elif variant == "sunfire":
        # Champion Salute: Tall upright stance, sunburst broadsword held high forward, targe proud!
        pb["Hips"].location = (0.0, 0.0, -0.03)
        pb["Hips"].rotation_euler = (radians(-2), 0.0, radians(-8))
        pb["Chest"].rotation_euler = (radians(3), 0.0, radians(6))
        pb["Head"].rotation_euler = (radians(-2), 0.0, radians(2))
        targets["IK_Hand_R"].location = (-0.42, 0.28, 1.06)
        targets["IK_Hand_L"].location = ( 0.20, 0.36, 0.92)
        targets["Pole_Elbow_R"].location = (-0.56, -0.26, 0.94)
        targets["Pole_Elbow_L"].location = ( 0.55, -0.24, 0.86)
        targets["IK_Foot_R"].location = (-0.13, -0.08, 0.082)
        targets["IK_Foot_L"].location = ( 0.13,  0.10, 0.082)
        pb["Hand_R"].rotation_mode = "XYZ"
        pb["Hand_R"].rotation_euler = (radians(20), radians(-22), radians(-14))
        pb["Hand_L"].rotation_mode = "XYZ"
        pb["Hand_L"].rotation_euler = (0.0, radians(36), 0.0)

    for bname in ("Hips", "Chest", "Head", "Hand_R", "Hand_L"):
        pb[bname].keyframe_insert(data_path="location", frame=24)
        pb[bname].keyframe_insert(data_path="rotation_euler", frame=24)
    for t in targets.values():
        t.keyframe_insert(data_path="location", frame=24)
    scene.frame_set(24)


def build_single_variant(spec):
    """Build, rig with 11 bones + IK, export .glb, and save .blend for one knight variant."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    name = spec["name"]
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)

    arm_obj, targets = build_11bone_ik_armature(coll)
    arm_obj.name = f"{name}_Rig"

    m = MeshRigBuilder()
    add_expressive_face(
        m,
        skin=spec["skin"], hair=spec["hair"], iris=spec["iris"],
        beard=spec.get("beard"), brow_bangs=spec.get("bangs", "waves"),
        lashes=spec.get("lashes", False),
    )
    add_helm_variant(m, spec["helm"])
    add_standard_armor_limbs(
        m, spec["primary"], spec["mid"], spec["dark"], spec["trim"], spec["accent"],
        cape_style=spec.get("cape", "square"),
    )
    add_variant_chest_accents(m, spec["key"])

    body_obj = m.build_object(f"{name}_Body", coll, bone_names=BONE_NAMES)
    mod = body_obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm_obj
    body_obj.parent = arm_obj

    sword_obj = build_variant_sword(coll, f"{name}_Sword", spec["key"])
    attach_prop_to_bone(sword_obj, arm_obj, "Hand_R", (-0.015, 0.0, 0.0), (radians(-16), radians(-12), 0.0))

    shield_obj = build_variant_shield(coll, f"{name}_Shield", spec["key"])
    attach_prop_to_bone(shield_obj, arm_obj, "Hand_L", (0.032, -0.02, 0.0), (radians(90), 0.0, 0.0))

    pose_variant_guard(arm_obj, targets, spec["key"])

    # Export clean GLB containing strictly 11-bone rig + body + hand-attached props
    bpy.ops.object.select_all(action="DESELECT")
    for ob in (arm_obj, body_obj, sword_obj, shield_obj):
        ob.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    glb_path = HERE / f"{name}.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=False,
        export_def_bones=True,
        export_animations=True,
    )

    bpy.context.preferences.filepaths.save_version = 0
    blend_path = HERE / f"{name}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), compress=True)
    print(f"Built {name}: bones={len(arm_obj.data.bones)} -> {glb_path.name}")
    return blend_path


SPECS = [
    {
        "name": "Knight_Emerald_Templar",
        "key": "emerald",
        "skin": "d:d88e61",
        "hair": "d:54311f",
        "iris": "s:5aa656",
        "beard": "braid",
        "helm": "kettle",
        "primary": C_EMERALD,
        "mid": C_EMERALD_DARK,
        "dark": C_LEATHER_DARK,
        "trim": C_BRONZE,
        "accent": C_FOREST,
        "cape": "square",
    },
    {
        "name": "Knight_Shadow_Onyx",
        "key": "shadow",
        "skin": "d:935940",
        "hair": "d:1a151d",
        "iris": "s:8a66cc",
        "lashes": True,
        "bangs": "braids",
        "helm": "winged_barbute",
        "primary": C_OBSIDIAN,
        "mid": C_OBSIDIAN_LITE,
        "dark": C_INK,
        "trim": C_SILVER,
        "accent": C_PLUM,
        "cape": "pointed",
    },
    {
        "name": "Knight_Sunfire_Champion",
        "key": "sunfire",
        "skin": "d:ffc99c",
        "hair": "d:d6a244",
        "iris": "s:4b82b8",
        "beard": "imperial",
        "helm": "sun_crown",
        "primary": C_IVORY,
        "mid": "m:c9c3b4",
        "dark": "m:6b6355",
        "trim": C_GOLD,
        "accent": C_CRIMSON,
        "cape": "square",
    },
]


def render_variant_showcase(blend_paths):
    """Link all 3 generated knights side-by-side at Frame 24 IK Guard and render multi-angle sheets."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _, floor = stage_scene()
    floor.scale = (3.4, 2.0, 1.0)

    offsets = (-1.65, 0.0, 1.65)
    for x_off, bpath in zip(offsets, blend_paths):
        with bpy.data.libraries.load(str(bpath), link=False) as (data_from, data_to):
            data_to.collections = list(data_from.collections)
        for coll in data_to.collections:
            bpy.context.scene.collection.children.link(coll)
            for ob in coll.objects:
                if ob.parent is None:
                    ob.location.x += x_off
        # Pedestal ring per knight
        pm = MeshRigBuilder()
        pm.lathe([(0.00, 0.62, 0.62, 0.0, x_off), (0.04, 0.60, 0.60, 0.0, x_off)], "m:8a94a0", n=24)
        pm.build_object(f"Pedestal_{bpath.stem}", bpy.context.scene.collection)

    bpy.context.scene.frame_set(24)
    bpy.context.view_layer.update()
    shoot("knights_variants_lineup.png",     ( 0.00,  6.20, 1.62), (0.0, 0.05, 1.05), 38, (1600, 960))
    shoot("knights_variants_closeup.png",    ( 0.00,  4.50, 1.52), (0.0, 0.08, 1.28), 42, (1600, 960))
    shoot("knights_variants_back_props.png", (-0.65, -5.60, 1.72), (0.0, 0.00, 1.00), 38, (1600, 960))


def main():
    blend_paths = [build_single_variant(spec) for spec in SPECS]
    if "--no-renders" not in sys.argv:
        render_variant_showcase(blend_paths)


if __name__ == "__main__":
    main()
