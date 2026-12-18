"""Eight Iconic WorldBuilder Holiday Characters — Rigged w/ 11 Bones & IK (Blender 5.3).

Generates 8 stylized holiday characters matching WorldBuilder character proportions,
vertex-color PBR finishes, strict 11-bone humanoid armatures, live 4-limb 2-bone IK,
and separate hand-attached seasonal props:

  Row A (Winter & Autumn Magic):
    1. Holiday_Santa_Claus     — Fur-trimmed crimson suit, fluffy white beard & hat;
                                 Props: Brass Handbell (Hand_R), Toy Gift Sack (Hand_L).
    2. Holiday_Workshop_Elf    — Pointed elf ears, jingle-bell hat, green/red tunic;
                                 Props: Giant Candy Cane (Hand_R), Wrapped Gift (Hand_L).
    3. Holiday_Frosty_Snowman  — Stacked snowballs weighted to 11 bones, carrot nose,
                                 striped knit scarf & top hat; Prop: Broomstick (Hand_R).
    4. Holiday_StPatricks_Leprechaun — Shamrock buckled top hat, orange beard, green coat;
                                 Props: Shillelagh Cane (Hand_R), Pot of Gold (Hand_L).

  Row B (Spooky & Spring Celebrations):
    5. Holiday_Pumpkin_Witch   — Crooked buckled witch hat, violet/black dress & stripes;
                                 Props: Star Broomstick (Hand_R), Jack-o'-Lantern (Hand_L).
    6. Holiday_Headless_Jack   — Glowing carved Jack-o'-Lantern head, pinstripe tailcoat;
                                 Props: Twisted Iron Lantern Staff (Hand_R).
    7. Holiday_Easter_Bunny    — Pastel mint waistcoat, tall floppy bunny ears & tail;
                                 Props: Painted Easter Egg (Hand_R), Egg Basket (Hand_L).
    8. Holiday_Cupid_Cherub    — Rose tunic, feathered white back wings & halo headband;
                                 Props: Heart Arrow (Hand_R), Golden Bow (Hand_L).

Outputs in tools/blender/HolidayCast/:
  Holiday_<Name>.blend / .glb   (for all 8 characters)
  holiday_row1_front.png
  holiday_row2_front.png
  holiday_all_back_props.png

Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/HolidayCast/build_holiday_cast.py
"""

from math import cos, pi, radians, sin, tau
from pathlib import Path
import sys
import bpy

HERE = Path(__file__).resolve().parent
KNIGHT_DIR = HERE.parent / "KnightRig"
for p in (str(HERE), str(KNIGHT_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

import build_knight as bk
from build_knight import (
    MeshRigBuilder, attach_prop_to_bone, build_11bone_ik_armature,
    shoot, stage_scene,
)
from build_knight_variants import (
    BONE_NAMES, C_BLUSH, C_GOLD, C_INK, C_LEATHER, C_LEATHER_DARK, C_OAK,
    C_RUBY, C_SILVER, C_WHITE, add_expressive_face,
)

# --- Holiday Palette Swatches ---
C_SNOW = "d:f2f6fa"
C_SNOW_SHADE = "d:dce6f2"
C_FUR = "d:f5f1e8"
C_SANTA_RED = "d:bf242c"
C_SANTA_SATIN = "s:d42a34"
C_ELF_GREEN = "d:247a44"
C_ELF_BRIGHT = "d:2ea355"
C_CARROT = "s:f06e1f"
C_PUMPKIN = "s:eb6b1c"
C_PUMPKIN_GLOW = "s:ffb830"
C_WITCH_PLUM = "d:542275"
C_WITCH_SATIN = "s:7434a3"
C_PASTEL_MINT = "d:6cc49e"
C_PASTEL_CREAM = "d:f5edd8"
C_PASTEL_PINK = "s:f294b4"
C_PASTEL_BLUE = "s:7bc4eb"
C_PASTEL_GOLD = "s:f5d259"
C_VALENTINE = "d:de3e66"
C_VAL_SATIN = "s:f2527a"
C_IRISH_GREEN = "d:1e8238"
C_BRASS = "m:ebba42"
C_COAL = "s:23262e"
C_BROWN = "d:754a29"


def add_standard_clothes_limbs(m, sleeve_col, cuff_col, glove_col, thigh_col, shin_col, shoe_col, stripe_col=None):
    """Build articulated arms, cuffs, mittens/hands, thighs, shins & holiday boots."""
    for s, tag in ((1, "L"), (-1, "R")):
        m.set_weights({f"Arm_{tag}": 1.0})
        sx, sz = 0.214 * s, 1.222
        m.lathe([
            (sz + 0.032, 0.050, 0.054, 0.0, sx), (sz - 0.045, 0.082, 0.086, 0.0, sx),
            (sz - 0.165, 0.072, 0.076, -0.006, sx), (0.952, 0.066, 0.070, -0.012, sx),
        ], sleeve_col, n=14)

        m.set_weights({f"Hand_{tag}": 1.0})
        ex, ey, ez = 0.214 * s, -0.012, 0.952
        m.lathe([(ez + 0.012, 0.066, 0.068, ey, ex), (0.840, 0.066, 0.068, ey * 0.5, ex),
                 (0.742, 0.058, 0.060, 0.0, ex)], sleeve_col, n=14)
        m.lathe([(0.735, 0.074, 0.076, 0.0, ex), (0.775, 0.076, 0.078, 0.0, ex)], cuff_col, n=14)
        # Fist hand
        m.oval(ex, 0.0, 0.702, 0.050, 0.056, 0.068, glove_col, n=10, m=5)
        m.oval(ex - s * 0.036, 0.030, 0.726, 0.022, 0.028, 0.032, glove_col,
               tilt=(radians(20), radians(-25 * s), 0.0), n=8, m=4)

        m.set_weights({f"Thigh_{tag}": 1.0})
        tx = 0.094 * s
        m.lathe([(0.840, 0.104, 0.120, 0.0, tx), (0.675, 0.102, 0.114, 0.004, tx),
                 (0.540, 0.092, 0.102, 0.008, tx), (0.438, 0.084, 0.090, 0.012, tx)], thigh_col, n=14)

        m.set_weights({f"Calf_{tag}": 1.0})
        kx, ky = tx, 0.012
        m.lathe([(0.455, 0.084, 0.088, ky, kx), (0.285, 0.080, 0.084, ky * 0.5, kx),
                 (0.115, 0.074, 0.078, 0.0, kx)], shin_col, n=14)
        if stripe_col:
            for sz_b in (0.39, 0.29, 0.19):
                m.lathe([(sz_b, 0.084, 0.088, ky * 0.4, kx), (sz_b + 0.030, 0.084, 0.088, ky * 0.4, kx)],
                        stripe_col, n=14)
        m.lathe([(0.000, 0.090, 0.148, 0.048, kx), (0.040, 0.094, 0.154, 0.050, kx),
                 (0.105, 0.080, 0.114, 0.036, kx)], shoe_col, n=14)


def build_prop(coll, name, kind):
    """Build separate seasonal props centered at grip (0,0,0) for Hand_R or Hand_L."""
    m = MeshRigBuilder()
    m.set_weights({})

    if kind == "bell":
        # Golden Christmas Handbell (grip at 0,0,0; flaring bell at +Z)
        m.lathe([(-0.10, 0.020, 0.020), (0.08, 0.022, 0.022)], C_BROWN, n=10)
        m.lathe([(0.08, 0.028, 0.028), (0.12, 0.045, 0.045), (0.20, 0.085, 0.085), (0.24, 0.110, 0.110)], C_BRASS, n=14)
        m.oval(0.0, 0.0, 0.23, 0.024, 0.024, 0.024, C_RUBY, n=8, m=4)
    elif kind == "sack":
        # Bulging Santa Toy Sack held by tied neck at (0,0,0) hanging down/out
        m.lathe([(-0.04, 0.05, 0.05), (0.02, 0.035, 0.035)], C_GOLD, n=10)
        m.oval(0.0, -0.08, -0.26, 0.19, 0.21, 0.24, C_BROWN, n=14, m=7)
        m.rbox(-0.06, -0.04, -0.02, 0.11, 0.10, 0.10, C_SANTA_SATIN, bevel=0.01, rot=(0.2, 0.3, 0.1))
        m.rbox( 0.06, -0.05, -0.03, 0.09, 0.09, 0.12, C_ELF_BRIGHT, bevel=0.01, rot=(-0.2, -0.2, 0.2))
    elif kind == "candycane":
        # Giant Peppermint Candy Cane Staff gripped at (0,0,0)
        path = [(0.0, 0.0, -0.45 + k * 0.12, 0.026) for k in range(9)]
        for k in range(1, 8):
            a = k * pi / 7.0
            path.append((0.0, -0.095 + 0.095 * cos(a), 0.51 + 0.095 * sin(a), 0.026))
        m.strand(path, C_WHITE, n=10)
        for z in range(-4, 5, 2):
            m.lathe([(z * 0.10, 0.028, 0.028), (z * 0.10 + 0.05, 0.028, 0.028)], C_SANTA_SATIN, n=10)
    elif kind == "gift":
        m.rbox(0.0, 0.0, 0.0, 0.20, 0.20, 0.18, C_ELF_BRIGHT, bevel=0.01)
        m.rbox(0.0, 0.0, 0.0, 0.21, 0.04, 0.19, C_SANTA_SATIN, bevel=0.004)
        m.rbox(0.0, 0.0, 0.0, 0.04, 0.21, 0.19, C_SANTA_SATIN, bevel=0.004)
        m.oval(0.0, 0.0, 0.10, 0.05, 0.05, 0.03, C_GOLD, n=8, m=4)
    elif kind == "broom":
        # Wooden Handle along Z + straw broom head at -Z!
        m.lathe([(-0.62, 0.020, 0.020), (0.58, 0.020, 0.020)], C_BROWN, n=8)
        m.lathe([(-0.64, 0.055, 0.055), (-0.84, 0.105, 0.095), (-0.90, 0.085, 0.080)], "d:cfa858", n=12)
        m.lathe([(-0.66, 0.062, 0.062), (-0.62, 0.062, 0.062)], C_GOLD, n=12)
    elif kind == "lantern":
        # Carved Glowing Jack-o'-Lantern held by iron handle loop at (0,0,0)
        m.strand([(0.0, -0.05, -0.08, 0.008), (0.0, 0.0, 0.02, 0.010), (0.0, 0.05, -0.08, 0.008)], C_INK, n=6)
        m.oval(0.0, 0.0, -0.22, 0.15, 0.15, 0.13, C_PUMPKIN, n=12, m=6)
        m.lathe([(-0.10, 0.022, 0.022), (-0.05, 0.014, 0.014)], C_ELF_GREEN, n=7)
        for sx in (-0.055, 0.055):
            m.oval(sx, 0.138, -0.19, 0.028, 0.012, 0.028, C_PUMPKIN_GLOW, n=6, m=3)
        m.strand([(-0.06, 0.135, -0.25, 0.014), (0.0, 0.145, -0.27, 0.018), (0.06, 0.135, -0.25, 0.014)], C_PUMPKIN_GLOW, n=5)
    elif kind == "jack_staff":
        m.lathe([(-0.65, 0.020, 0.020), (0.52, 0.020, 0.020)], C_INK, n=8)
        m.oval(0.0, 0.0, 0.62, 0.11, 0.11, 0.10, C_PUMPKIN, n=12, m=5)
        m.oval(0.0, 0.10, 0.63, 0.03, 0.01, 0.03, C_PUMPKIN_GLOW, n=6, m=3)
        m.strand([(0.0, 0.0, 0.50, 0.016), (0.14, 0.0, 0.60, 0.014), (0.16, 0.0, 0.72, 0.010)], C_GOLD, n=6)
    elif kind == "easter_egg":
        m.oval(0.0, 0.0, 0.02, 0.115, 0.115, 0.155, C_PASTEL_PINK, n=14, m=7)
        m.lathe([(0.01, 0.118, 0.118), (0.05, 0.116, 0.116)], C_PASTEL_GOLD, n=14)
        m.lathe([(-0.06, 0.105, 0.105), (-0.03, 0.114, 0.114)], C_PASTEL_BLUE, n=14)
    elif kind == "basket":
        m.lathe([(-0.22, 0.11, 0.11), (-0.08, 0.16, 0.16)], C_OAK, n=12)
        m.strand([(-0.14, 0.0, -0.09, 0.012), (0.0, 0.0, 0.03, 0.014), (0.14, 0.0, -0.09, 0.012)], C_OAK, n=6)
        for ex, ey, col in ((-0.05, 0.04, C_PASTEL_BLUE), (0.06, -0.03, C_PASTEL_PINK), (0.0, 0.05, C_PASTEL_GOLD)):
            m.oval(ex, ey, -0.08, 0.055, 0.055, 0.075, col, n=8, m=4)
    elif kind == "cupid_bow":
        # Golden Heart-Curved Cupid Bow held at (0,0,0) in Left Hand
        path = []
        for k in range(11):
            u = (k / 10.0) * 2.0 - 1.0
            path.append((0.0, -0.18 * (u * u) + 0.02, u * 0.44, 0.018))
        m.strand(path, C_BRASS, n=7)
        m.strand([(0.0, -0.16, -0.44, 0.005), (0.0, -0.16, 0.44, 0.005)], C_WHITE, n=5)
        m.oval(0.0, 0.03, 0.0, 0.03, 0.03, 0.04, C_VAL_SATIN, n=8, m=4)
    elif kind == "cupid_arrow":
        m.lathe([(-0.26, 0.010, 0.010), (0.28, 0.010, 0.010)], C_BRASS, n=6)
        m.oval(0.0, 0.0, 0.30, 0.045, 0.016, 0.045, C_VAL_SATIN, n=8, m=4)
        m.rbox(0.0, 0.0, -0.24, 0.055, 0.012, 0.075, C_WHITE, bevel=0.003)
    elif kind == "shillelagh":
        m.lathe([(-0.48, 0.020, 0.020), (0.22, 0.028, 0.028)], C_OAK, n=8)
        m.oval(0.0, 0.02, 0.24, 0.055, 0.065, 0.050, C_BROWN, n=10, m=5)
        m.oval(0.0, 0.0, 0.14, 0.036, 0.036, 0.025, C_GOLD, n=8, m=4)
    elif kind == "pot_of_gold":
        m.lathe([(-0.26, 0.10, 0.10), (-0.18, 0.17, 0.17), (-0.08, 0.14, 0.14), (-0.05, 0.155, 0.155)], C_INK, n=14)
        m.strand([(-0.14, 0.0, -0.08, 0.010), (0.0, 0.0, 0.03, 0.012), (0.14, 0.0, -0.08, 0.010)], C_GOLD, n=6)
        for gx, gy in ((0.0, 0.0), (-0.06, 0.04), (0.06, -0.03), (-0.04, -0.06), (0.05, 0.05)):
            m.oval(gx, gy, -0.075, 0.048, 0.048, 0.024, C_BRASS, n=8, m=4)

    return m.build_object(name, coll)


def build_holiday_character(spec):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    name = spec["name"]
    key = spec["key"]
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)

    arm_obj, targets = build_11bone_ik_armature(coll)
    arm_obj.name = f"{name}_Rig"
    m = MeshRigBuilder()

    # === 1. HEAD + FACE / SPECIAL HEAD (Snowman / Pumpkin Jack) ===
    if key == "snowman":
        # Stacked rounded Frosty Snowball Head + carrot nose + coal eyes + top hat!
        m.set_weights({"Head": 1.0})
        m.oval(0.0, 0.0, 1.56, 0.255, 0.235, 0.235, C_SNOW, n=18, m=9)
        for s in (-1, 1):
            m.oval(s * 0.095, 0.215, 1.60, 0.032, 0.018, 0.036, C_COAL, n=8, m=4)
            m.oval(s * 0.145, 0.185, 1.52, 0.034, 0.012, 0.020, C_PASTEL_PINK, n=8, m=4)
        for k in range(5):
            ang = -0.5 + k * 0.25
            m.oval(sin(ang) * 0.09, 0.218, 1.49 - 0.015 * cos(ang * 2), 0.016, 0.014, 0.016, C_COAL, n=6, m=3)
        # Orange tapered carrot nose!
        m.lathe([(0.0, 0.038, 0.038), (0.08, 0.024, 0.024), (0.17, 0.004, 0.004)], C_CARROT, n=10)
        # Build carrot directly forward +Y!
        # Wait: lathe builds along +Z! Let's build conical carrot directly forward along +Y:
        m.verts = m.verts[:-30] if len(m.verts) > 30 else m.verts
        m.faces = [f for f in m.faces if max(f) < len(m.verts)]
        m.face_cols = m.face_cols[:len(m.faces)]
        m.v_weights = m.v_weights[:len(m.verts)]
        m.surface([
            [(0.036 * cos(t * tau / 10), 0.22, 1.55 + 0.036 * sin(t * tau / 10)) for t in range(10)],
            [(0.004 * cos(t * tau / 10), 0.40, 1.56 + 0.004 * sin(t * tau / 10)) for t in range(10)],
        ], C_CARROT, closed=True, caps=True)
        # Black Velvet Top Hat + crimson ribbon & holly berry!
        m.lathe([(1.74, 0.34, 0.32, -0.01), (1.765, 0.34, 0.32, -0.01)], C_INK, n=18)
        m.lathe([(1.765, 0.21, 0.19, -0.01), (1.82, 0.215, 0.195, -0.01)], C_SANTA_RED, n=16)
        m.lathe([(1.82, 0.21, 0.19, -0.01), (2.06, 0.225, 0.205, -0.01)], C_INK, n=16)
        m.oval(-0.18, 0.16, 1.80, 0.045, 0.02, 0.02, C_ELF_BRIGHT, n=6, m=3)
        m.oval(-0.18, 0.18, 1.80, 0.022, 0.022, 0.022, C_SANTA_SATIN, n=6, m=3)

    elif key == "jack":
        # Glowing Carved Pumpkin Skull Head + vine stem!
        m.set_weights({"Head": 1.0})
        rows = []
        for j in range(9):
            phi = (j / 8.0 - 0.5) * 2.95
            row = []
            for i in range(20):
                a = i * tau / 20
                rib = 1.0 + 0.08 * abs(sin(a * 5))
                rx, ry, rz = 0.29 * rib, 0.25 * rib, 0.25
                row.append((rx * cos(phi) * cos(a), ry * cos(phi) * sin(a), 1.59 + rz * sin(phi)))
            rows.append(row)
        m.surface(rows, C_PUMPKIN, closed=True, caps=True)
        # Green curled pumpkin stem on top
        m.strand([(0.0, 0.0, 1.82, 0.040), (0.02, -0.03, 1.91, 0.030), (0.06, -0.06, 1.96, 0.016)], C_ELF_GREEN, n=7)
        # Glowing triangular Jack-o'-lantern eyes & jagged grin
        for s in (-1, 1):
            m.oval(s * 0.11, 0.23, 1.64, 0.048, 0.024, 0.045, C_PUMPKIN_GLOW, n=6, m=3)
        m.strand([
            (-0.12, 0.22, 1.51, 0.018), (-0.06, 0.24, 1.48, 0.022),
            ( 0.00, 0.25, 1.50, 0.024),
            ( 0.06, 0.24, 1.48, 0.022), ( 0.12, 0.22, 1.51, 0.018),
        ], C_PUMPKIN_GLOW, n=6)

    else:
        add_expressive_face(
            m, skin=spec["skin"], hair=spec["hair"], iris=spec["iris"],
            brow_bangs="none" if key in ("witch", "bunny", "cupid", "elf", "santa") else "waves",
            lashes=key in ("witch", "bunny", "cupid"),
        )
        m.set_weights({"Head": 1.0})
        if key == "santa":
            # Full snow-white hair cap + jolly fluffy beard & mustache + full-cover Santa Hat!
            m.lathe([
                (1.56, 0.308, 0.264, -0.008), (1.72, 0.312, 0.270, -0.008),
                (1.86, 0.270, 0.236, -0.008), (1.94, 0.140, 0.125, -0.008),
            ], C_FUR, n=18)
            m.oval(0.0, 0.15, 1.36, 0.21, 0.14, 0.14, C_FUR, n=14, m=6)
            m.oval(0.0, 0.21, 1.24, 0.16, 0.10, 0.11, C_FUR, n=12, m=5)
            for s in (-1, 1):
                m.strand([(0.0, 0.24, 1.47, 0.024), (s * 0.07, 0.23, 1.46, 0.028), (s * 0.15, 0.20, 1.44, 0.016)], C_FUR, n=7)
            m.lathe([(1.64, 0.330, 0.290, -0.006), (1.73, 0.332, 0.292, -0.006)], C_FUR, n=18)
            m.lathe([
                (1.72, 0.318, 0.280, -0.008), (1.84, 0.295, 0.258, -0.020),
                (1.96, 0.205, 0.180, -0.060), (2.06, 0.095, 0.088, -0.140),
                (2.02, 0.028, 0.028, -0.240),
            ], C_SANTA_RED, n=18)
            m.oval(0.0, -0.26, 2.00, 0.072, 0.072, 0.072, C_FUR, n=10, m=5)
        elif key == "elf":
            # Ginger hair cap + pointed Elf Ears + full-cover Jingle Bell Hat!
            m.lathe([
                (1.56, 0.306, 0.262, -0.008), (1.72, 0.310, 0.268, -0.008),
                (1.86, 0.268, 0.234, -0.008), (1.94, 0.135, 0.120, -0.008),
            ], spec["hair"], n=18)
            for s in (-1, 1):
                m.oval(s * 0.11, 0.228, 1.64, 0.09, 0.04, 0.042, spec["hair"], tilt=(0.12, s * -0.25, 0.0), n=8, m=4)
                m.rbox(s * 0.33, 0.0, 1.54, 0.14, 0.035, 0.045, spec["skin"], bevel=0.008, rot=(0.0, radians(-18 * s), 0.0))
            m.lathe([(1.64, 0.326, 0.286, -0.006), (1.72, 0.328, 0.288, -0.006)], C_SANTA_SATIN, n=18)
            m.lathe([
                (1.71, 0.322, 0.282, -0.008), (1.84, 0.305, 0.268, -0.025),
                (1.96, 0.205, 0.180, -0.080), (2.10, 0.065, 0.060, -0.180),
                (2.02, 0.020, 0.020, -0.260),
            ], C_ELF_BRIGHT, n=18)
            m.oval(0.0, -0.28, 2.00, 0.055, 0.055, 0.055, C_BRASS, n=8, m=4)
        elif key == "leprechaun":
            m.strand([(-0.22, 0.06, 1.52, 0.040), (-0.14, 0.17, 1.40, 0.045), (0.0, 0.21, 1.36, 0.052),
                      (0.14, 0.17, 1.40, 0.045), (0.22, 0.06, 1.52, 0.040)], "d:d45d1e", n=8)
            m.lathe([(1.65, 0.42, 0.39, -0.01), (1.685, 0.42, 0.39, -0.01)], C_IRISH_GREEN, n=18)
            m.lathe([(1.685, 0.315, 0.280, -0.01), (1.745, 0.320, 0.285, -0.01)], C_INK, n=18)
            m.lathe([(1.745, 0.310, 0.275, -0.01), (1.985, 0.335, 0.300, -0.01)], C_IRISH_GREEN, n=18)
            m.rbox(0.0, 0.255, 1.71, 0.085, 0.024, 0.065, C_BRASS, bevel=0.004)
            for lx, lz in ((-0.12, 1.80), (-0.16, 1.84), (-0.10, 1.85)):
                m.oval(lx, 0.262, lz, 0.026, 0.012, 0.026, C_ELF_BRIGHT, n=6, m=3)
        elif key == "witch":
            # Copper hair cap + wavy curls + full-cover wide-brim buckled Witch Hat!
            m.lathe([
                (1.56, 0.305, 0.262, -0.008), (1.72, 0.310, 0.268, -0.008),
                (1.86, 0.265, 0.232, -0.008), (1.94, 0.130, 0.120, -0.008),
            ], spec["hair"], n=18)
            for s in (-1, 1):
                m.oval(s * 0.11, 0.228, 1.64, 0.09, 0.04, 0.042, spec["hair"], tilt=(0.12, s * -0.25, 0.0), n=8, m=4)
                for dy, dz, r in ((0.04, 1.56, 0.072), (0.0, 1.44, 0.078), (-0.05, 1.35, 0.065)):
                    m.oval(s * 0.28, dy, dz, r, r * 1.15, r * 1.25, spec["hair"], n=8, m=4)
            m.lathe([(1.64, 0.49, 0.46, -0.01), (1.67, 0.49, 0.46, -0.01)], C_INK, n=18)
            m.lathe([(1.67, 0.322, 0.282, -0.008), (1.74, 0.324, 0.284, -0.008)], C_WITCH_SATIN, n=18)
            m.lathe([
                (1.73, 0.316, 0.276, -0.008), (1.90, 0.225, 0.200, -0.020),
                (2.08, 0.105, 0.095, -0.060), (2.20, 0.020, 0.020, -0.140),
            ], C_INK, n=18)
            m.rbox(0.0, 0.278, 1.70, 0.085, 0.024, 0.060, C_BRASS, bevel=0.004)
        elif key == "bunny":
            # Full plush cream fleece Bunny Hood wrapping skull + pastel bunny ears & pink nose!
            m.lathe([
                (1.56, 0.310, 0.268, -0.008), (1.72, 0.314, 0.272, -0.008),
                (1.86, 0.275, 0.240, -0.008), (1.94, 0.150, 0.135, -0.008),
            ], C_PASTEL_CREAM, n=18)
            for s in (-1, 1):
                m.oval(s * 0.10, 0.228, 1.655, 0.092, 0.044, 0.046, spec["hair"], tilt=(0.12, s * -0.22, 0.0), n=8, m=4)
                tilt_e = (radians(-6), radians(10 * s), 0.0) if s > 0 else (radians(14), radians(-14), radians(12))
                m.rbox(s * 0.13, -0.02, 2.02, 0.10, 0.055, 0.34, C_PASTEL_CREAM, bevel=0.024, rot=tilt_e)
                m.rbox(s * 0.13,  0.012, 2.02, 0.062, 0.020, 0.25, C_PASTEL_PINK, bevel=0.012, rot=tilt_e)
            m.oval(0.0, 0.265, 1.50, 0.028, 0.024, 0.020, C_PASTEL_PINK, n=8, m=4)
        elif key == "cupid":
            # Full Golden Curly Hair Cap + Bangs + Floating Golden Halo!
            m.lathe([
                (1.56, 0.310, 0.266, -0.008), (1.72, 0.314, 0.272, -0.008),
                (1.86, 0.272, 0.238, -0.008), (1.94, 0.145, 0.130, -0.008),
            ], spec["hair"], n=18)
            for s in (-1, 1):
                m.oval(s * 0.10, 0.228, 1.65, 0.092, 0.044, 0.046, spec["hair"], tilt=(0.12, s * -0.24, 0.0), n=8, m=4)
                m.oval(s * 0.27, 0.04, 1.56, 0.055, 0.075, 0.105, spec["hair"], tilt=(0.0, s * 0.12, 0.0), n=8, m=4)
            m.strand([(0.24 * cos(t * tau / 18), 0.22 * sin(t * tau / 18), 1.98, 0.016) for t in range(19)], C_BRASS, n=6)
            m.oval(0.0, 0.27, 1.70, 0.045, 0.018, 0.045, C_VAL_SATIN, n=8, m=4)

    # === 2. TORSO + HIPS + LIMBS ===
    if key == "snowman":
        # Sculpted Rounded Snowball Torso (Chest) + Bottom Snowball Pelvis (Hips) + Stick Arms!
        m.set_weights({"Chest": 1.0})
        m.oval(0.0, 0.0, 1.08, 0.285, 0.245, 0.245, C_SNOW, n=18, m=8)
        for bz in (1.16, 1.02):
            m.oval(0.0, 0.242, bz, 0.026, 0.014, 0.026, C_COAL, n=8, m=4)
        # Cozy striped red/green knit scarf + trailing front scarf tail!
        m.lathe([(1.28, 0.18, 0.16, 0.0), (1.36, 0.17, 0.15, 0.0)], C_SANTA_RED, n=16)
        m.strand([(0.08, 0.20, 1.29, 0.040), (0.11, 0.24, 1.12, 0.042), (0.13, 0.25, 0.96, 0.036)], C_ELF_BRIGHT, n=7)

        m.set_weights({"Hips": 1.0})
        m.oval(0.0, 0.0, 0.64, 0.36, 0.32, 0.30, C_SNOW_SHADE, n=18, m=8)
        m.oval(0.0, 0.29, 0.72, 0.028, 0.014, 0.028, C_COAL, n=8, m=4)

        for s, tag in ((1, "L"), (-1, "R")):
            m.set_weights({f"Arm_{tag}": 1.0})
            m.lathe([(1.222, 0.032, 0.032, 0.0, 0.214 * s), (0.952, 0.026, 0.026, -0.012, 0.214 * s)], C_BROWN, n=8)
            m.set_weights({f"Hand_{tag}": 1.0})
            m.lathe([(0.952, 0.026, 0.026, -0.012, 0.214 * s), (0.74, 0.024, 0.024, 0.0, 0.214 * s)], C_BROWN, n=8)
            m.oval(0.214 * s, 0.0, 0.702, 0.056, 0.062, 0.072, C_SANTA_SATIN, n=10, m=5)
            m.set_weights({f"Thigh_{tag}": 1.0})
            m.lathe([(0.68, 0.125, 0.125, 0.0, 0.094 * s), (0.438, 0.115, 0.115, 0.012, 0.094 * s)], C_SNOW_SHADE, n=12)
            m.set_weights({f"Calf_{tag}": 1.0})
            m.lathe([(0.438, 0.115, 0.115, 0.012, 0.094 * s), (0.10, 0.105, 0.105, 0.0, 0.094 * s)], C_SNOW, n=12)
            m.lathe([(0.0, 0.105, 0.155, 0.045, 0.094 * s), (0.09, 0.095, 0.125, 0.035, 0.094 * s)], C_INK, n=12)
    else:
        m.set_weights({"Chest": 1.0})
        m.lathe([
            (0.798, 0.215, 0.166, 0.0), (0.900, 0.205, 0.160, 0.008),
            (1.060, 0.236, 0.184, 0.012), (1.205, 0.246, 0.188, 0.008),
            (1.300, 0.208, 0.158, 0.0), (1.355, 0.124, 0.114, 0.0),
        ], spec["coat"], n=18)
        if spec.get("fur_trim"):
            m.lathe([(1.280, 0.220, 0.172, 0.0), (1.345, 0.185, 0.152, 0.0)], C_FUR, n=16)
            m.rbox(0.0, 0.182, 1.06, 0.075, 0.024, 0.42, C_FUR, bevel=0.008)
        if key == "cupid":
            # Twin Feathered White Angel Wings on Chest back!
            for s in (-1, 1):
                for tier, (dx, dy, dz, l_w, l_h, rot_y) in enumerate((
                    (0.24, -0.22, 1.32, 0.34, 0.18, 22),
                    (0.22, -0.24, 1.18, 0.28, 0.15, 12),
                    (0.18, -0.25, 1.06, 0.20, 0.12, 2),
                )):
                    m.rbox(s * dx, dy, dz, l_w, 0.036, l_h, C_WHITE, bevel=0.010,
                           rot=(radians(-10), radians(-rot_y * s), radians(16 * s)))
            m.strand([(-0.14, 0.18, 1.28, 0.022), (0.04, 0.20, 1.05, 0.022), (0.16, 0.17, 0.85, 0.022)], C_BRASS, n=7)
        if key == "jack":
            # Pinstripe chest cravat & spiderweb bowtie
            m.rbox(0.0, 0.182, 1.15, 0.12, 0.025, 0.26, C_PASTEL_CREAM, bevel=0.006)
            m.rbox(0.0, 0.196, 1.25, 0.11, 0.025, 0.055, C_PUMPKIN, bevel=0.005)
        if key == "bunny":
            # Pastel Waistcoat V + Yellow Bowtie
            m.rbox(0.0, 0.182, 1.15, 0.12, 0.024, 0.28, C_PASTEL_CREAM, bevel=0.006)
            m.rbox(0.0, 0.198, 1.27, 0.11, 0.026, 0.052, C_PASTEL_GOLD, bevel=0.006)

        m.set_weights({"Hips": 1.0})
        m.lathe([(0.720, 0.222, 0.172, 0.002), (0.810, 0.216, 0.168, 0.004)], spec["coat"], n=18)
        m.lathe([(0.778, 0.230, 0.180, 0.004), (0.838, 0.230, 0.180, 0.004)], spec["belt"], n=18)
        m.rbox(0.0, 0.185, 0.808, 0.088, 0.032, 0.072, C_BRASS, bevel=0.008)
        if spec.get("skirt"):
            m.lathe([(0.805, 0.222, 0.175, 0.0), (0.640, 0.295, 0.235, -0.005), (0.500, 0.340, 0.275, -0.010)],
                    spec["skirt"], n=18)
        if key == "santa":
            m.lathe([(0.54, 0.290, 0.235, 0.0), (0.62, 0.280, 0.225, 0.0)], C_FUR, n=18)
        if key == "bunny":
            m.oval(0.0, -0.22, 0.74, 0.075, 0.075, 0.075, C_WHITE, n=10, m=5)

        add_standard_clothes_limbs(
            m, spec["coat"], spec["cuff"], spec["glove"], spec["pants"], spec["shin"],
            spec["shoe"], stripe_col=spec.get("stripe"),
        )

    body_obj = m.build_object(f"{name}_Body", coll, bone_names=BONE_NAMES)
    mod = body_obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm_obj
    body_obj.parent = arm_obj

    export_objs = [arm_obj, body_obj]
    if spec.get("prop_r"):
        pr = build_prop(coll, f"{name}_{spec['prop_r_name']}", spec["prop_r"])
        attach_prop_to_bone(pr, arm_obj, "Hand_R", (-0.015, 0.0, 0.0), (radians(-15), radians(-10), 0.0))
        export_objs.append(pr)
    if spec.get("prop_l"):
        pl = build_prop(coll, f"{name}_{spec['prop_l_name']}", spec["prop_l"])
        attach_prop_to_bone(pl, arm_obj, "Hand_L", (0.015, 0.0, 0.0), (radians(10), radians(8), 0.0))
        export_objs.append(pl)

    # Frame 1 rest & Frame 24 lively holiday IK poses!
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
    pb["Hips"].location = (0.0, 0.0, -0.04)
    pb["Hips"].rotation_euler = (radians(3), 0.0, radians(spec.get("turn", -12)))
    pb["Chest"].rotation_euler = (radians(4), 0.0, radians(-spec.get("turn", -12) * 0.6))
    targets["IK_Hand_R"].location = spec["ik_r"]
    targets["IK_Hand_L"].location = spec["ik_l"]
    targets["Pole_Elbow_R"].location = (-0.54, -0.26, 0.96)
    targets["Pole_Elbow_L"].location = ( 0.54, -0.24, 0.94)
    targets["IK_Foot_R"].location = (-0.13, -0.10, 0.082)
    targets["IK_Foot_L"].location = ( 0.13,  0.12, 0.082)
    for bname in ("Hips", "Chest"):
        pb[bname].keyframe_insert(data_path="location", frame=24)
        pb[bname].keyframe_insert(data_path="rotation_euler", frame=24)
    for t in targets.values():
        t.keyframe_insert(data_path="location", frame=24)

    bpy.ops.object.select_all(action="DESELECT")
    for ob in export_objs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    glb_path = HERE / f"{name}.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path), export_format="GLB", use_selection=True,
        export_yup=True, export_apply=False, export_def_bones=True, export_animations=True,
    )

    bpy.context.preferences.filepaths.save_version = 0
    blend_path = HERE / f"{name}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), compress=True)
    print(f"Built {name}: bones={len(arm_obj.data.bones)} -> {glb_path.name}")
    return blend_path


SPECS = [
    # Group 1: Santa, Elf, Snowman, Leprechaun
    dict(
        name="Holiday_Santa_Claus", key="santa",
        skin="d:ffc99c", hair="d:f5f1e8", iris="s:4b9cd3",
        coat=C_SANTA_RED, cuff=C_FUR, glove=C_FUR, belt=C_INK, pants=C_SANTA_RED, shin=C_INK, shoe=C_INK, fur_trim=True, skirt=C_SANTA_RED,
        prop_r="bell", prop_r_name="Bell", prop_l="sack", prop_l_name="GiftSack",
        ik_r=(-0.36, 0.34, 1.12), ik_l=(0.30, 0.24, 0.96), turn=-12,
    ),
    dict(
        name="Holiday_Workshop_Elf", key="elf",
        skin="d:f2b98f", hair="d:b85426", iris="s:39a85a",
        coat=C_ELF_GREEN, cuff=C_SANTA_SATIN, glove=C_FUR, belt=C_LEATHER_DARK, pants=C_SANTA_RED, shin=C_ELF_BRIGHT, shoe=C_ELF_GREEN, stripe=C_WHITE,
        prop_r="candycane", prop_r_name="CandyCane", prop_l="gift", prop_l_name="Present",
        ik_r=(-0.44, 0.26, 0.96), ik_l=(0.28, 0.34, 0.94), turn=14,
    ),
    dict(
        name="Holiday_Frosty_Snowman", key="snowman",
        skin=C_SNOW, hair=C_INK, iris=C_INK,
        coat=C_SNOW, cuff=C_SNOW, glove=C_SANTA_SATIN, belt=C_INK, pants=C_SNOW, shin=C_SNOW, shoe=C_INK,
        prop_r="broom", prop_r_name="Broomstick", prop_l=None,
        ik_r=(-0.44, 0.24, 0.96), ik_l=(0.34, 0.22, 1.16), turn=-10,
    ),
    dict(
        name="Holiday_StPatricks_Leprechaun", key="leprechaun",
        skin="d:ffc99c", hair="d:d45d1e", iris="s:4482b8",
        coat=C_IRISH_GREEN, cuff=C_BRASS, glove="d:ffc99c", belt=C_LEATHER_DARK, pants=C_BROWN, shin=C_CREAM if hasattr(bk, "C_CREAM") else C_PASTEL_CREAM, shoe=C_INK,
        prop_r="shillelagh", prop_r_name="Cane", prop_l="pot_of_gold", prop_l_name="PotOfGold",
        ik_r=(-0.36, 0.28, 0.98), ik_l=(0.26, 0.38, 0.96), turn=12,
    ),
    # Group 2: Witch, Jack Pumpkinhead, Easter Bunny, Cupid
    dict(
        name="Holiday_Pumpkin_Witch", key="witch",
        skin="d:e7a777", hair="d:96381e", iris="s:48b86e",
        coat=C_WITCH_PLUM, cuff=C_BRASS, glove=C_INK, belt=C_INK, pants=C_WITCH_PLUM, shin=C_INK, shoe=C_INK, stripe=C_PUMPKIN, skirt=C_WITCH_PLUM,
        prop_r="broom", prop_r_name="Broom", prop_l="lantern", prop_l_name="JackLantern",
        ik_r=(-0.40, 0.28, 1.06), ik_l=(0.30, 0.36, 0.98), turn=-14,
    ),
    dict(
        name="Holiday_Headless_Jack", key="jack",
        skin=C_PUMPKIN, hair=C_INK, iris=C_PUMPKIN_GLOW,
        coat=C_WITCH_PLUM, cuff=C_PASTEL_CREAM, glove=C_WHITE, belt=C_INK, pants=C_INK, shin=C_INK, shoe=C_INK,
        prop_r="jack_staff", prop_r_name="Staff", prop_l=None,
        ik_r=(-0.44, 0.26, 0.96), ik_l=(0.32, 0.24, 1.12), turn=14,
    ),
    dict(
        name="Holiday_Easter_Bunny", key="bunny",
        skin="d:f2b98f", hair="d:d6a856", iris="s:5bb6eb",
        coat=C_PASTEL_MINT, cuff=C_PASTEL_CREAM, glove=C_WHITE, belt=C_PASTEL_PINK, pants=C_PASTEL_CREAM, shin=C_PASTEL_BLUE, shoe=C_BROWN,
        prop_r="easter_egg", prop_r_name="Egg", prop_l="basket", prop_l_name="Basket",
        ik_r=(-0.32, 0.36, 1.02), ik_l=(0.28, 0.36, 0.98), turn=-10,
    ),
    dict(
        name="Holiday_Cupid_Cherub", key="cupid",
        skin="d:ffc99c", hair="d:e5b54c", iris="s:e05c84",
        coat=C_VALENTINE, cuff=C_BRASS, glove="d:ffc99c", belt=C_BRASS, pants=C_PASTEL_CREAM, shin=C_PASTEL_CREAM, shoe=C_BRASS, skirt=C_PASTEL_CREAM,
        prop_r="cupid_arrow", prop_r_name="Arrow", prop_l="cupid_bow", prop_l_name="Bow",
        ik_r=(-0.34, 0.34, 1.02), ik_l=(0.24, 0.44, 1.04), turn=16,
    ),
]


def render_holiday_groups(blend_paths):
    bk.HERE = HERE
    for fname, subset in (("holiday_row1_front.png", blend_paths[:4]), ("holiday_row2_front.png", blend_paths[4:])):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        _, floor = stage_scene()
        floor.scale = (4.2, 2.2, 1.0)
        for x_off, bpath in zip((-2.25, -0.75, 0.75, 2.25), subset):
            with bpy.data.libraries.load(str(bpath), link=False) as (data_from, data_to):
                data_to.collections = list(data_from.collections)
            for coll in data_to.collections:
                bpy.context.scene.collection.children.link(coll)
                for ob in coll.objects:
                    if ob.parent is None:
                        ob.location.x += x_off
            pm = MeshRigBuilder()
            pm.lathe([(0.00, 0.58, 0.58, 0.0, x_off), (0.04, 0.56, 0.56, 0.0, x_off)], "m:8a94a0", n=24)
            pm.build_object(f"Pedestal_{bpath.stem}", bpy.context.scene.collection)
        bpy.context.scene.frame_set(24)
        bpy.context.view_layer.update()
        shoot(fname, (0.00, 7.40, 1.65), (0.0, 0.05, 1.04), 38, (1800, 960))

    # Combined rear check for wings/tails/capes/scarves & back props across all 8 in 2 staggered rows!
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _, floor = stage_scene()
    floor.scale = (4.8, 3.5, 1.0)
    for row_idx, subset in enumerate((blend_paths[:4], blend_paths[4:])):
        y_off = -1.1 if row_idx == 0 else 1.1
        for x_off, bpath in zip((-2.25, -0.75, 0.75, 2.25), subset):
            with bpy.data.libraries.load(str(bpath), link=False) as (data_from, data_to):
                data_to.collections = list(data_from.collections)
            for coll in data_to.collections:
                bpy.context.scene.collection.children.link(coll)
                for ob in coll.objects:
                    if ob.parent is None:
                        ob.location.x += x_off
                        ob.location.y += y_off
    bpy.context.scene.frame_set(24)
    bpy.context.view_layer.update()
    shoot("holiday_all_back_props.png", (0.00, -7.80, 2.45), (0.0, 0.0, 0.96), 40, (1800, 960))


def main():
    blend_paths = [build_holiday_character(spec) for spec in SPECS]
    if "--no-renders" not in sys.argv:
        render_holiday_groups(blend_paths)


if __name__ == "__main__":
    main()
