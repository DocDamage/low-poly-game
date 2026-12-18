"""Four Distinctly Styled Female WorldBuilder Knights (Blender 5.3).

Generates 4 contrasting female knights matching the expressive WorldBuilder
character art style & proportions (open-faced helms, lashes & rosy blush,
varied sculpted hairstyles peeking from helms, tailored cuirass & split armored
battle-skirts) rigged on the strict 11-bone humanoid armature + live 4-limb
2-bone IK + separate hand-attached Swords (`Hand_R`) and Shields (`Hand_L`):

  1. Knight_Valkyrie_Azure    — Sky-Silver & Cobalt: Swan-Wing Circlet Sallet,
     blonde high ponytail, pleated cobalt skirt, Winged Longsword & Heater Shield.
  2. Knight_Crimson_Rose      — Rose-Gold & Burgundy: Rose-Coronet Tiara Helm,
     auburn wavy bob, scalloped burgundy skirt, Thorn Rapier & Rose Buckler.
  3. Knight_Moonlight_Astral  — Pearl & Midnight Indigo: Lunar Crescent Open Barbute,
     silver braided buns, split astral skirt, Moonlight Blade & Crescent Kite Shield.
  4. Knight_Solaris_Lioness   — Sun-Bronze & Ivory: Lioness Plumed Crown Helm,
     espresso coiled buns, terracotta sash skirt, Solaris Khopesh & Sun-Disc Shield.

Outputs in tools/blender/KnightRig/:
  Knight_Valkyrie_Azure.blend / .glb
  Knight_Crimson_Rose.blend / .glb
  Knight_Moonlight_Astral.blend / .glb
  Knight_Solaris_Lioness.blend / .glb
  female_knights_lineup.png
  female_knights_closeup.png
  female_knights_back_props.png

Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/KnightRig/build_female_knights.py
"""

from math import cos, pi, radians, sin, tau
from pathlib import Path
import sys
import bpy

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from build_knight import (
    MeshRigBuilder, attach_prop_to_bone, build_11bone_ik_armature,
    stage_scene, shoot,
)
from build_knight_variants import (
    BONE_NAMES, C_BLUSH, C_CRIMSON, C_CRIMSON_SATIN, C_GOLD, C_GOLD_DEEP,
    C_INK, C_LEATHER, C_LEATHER_DARK, C_OAK, C_RUBY, C_SILVER,
    add_draped_cape, add_expressive_face,
)

# --- Extended Female Knight Swatches ---
C_COBALT = "d:204e96"
C_COBALT_SATIN = "s:2862ba"
C_SKY_METAL = "m:6d9ed4"
C_WHITE = "d:f2efe8"

C_ROSE_GOLD = "m:d98b78"
C_ROSE_MID = "m:b06458"
C_BURGUNDY = "d:7a1b34"
C_BURGUNDY_SATIN = "s:962240"

C_PEARL = "m:e4eaf5"
C_PEARL_MID = "m:a6b2c8"
C_INDIGO = "d:242458"
C_INDIGO_SATIN = "s:33347a"
C_MOON_GOLD = "m:e8d088"
C_AMETHYST = "s:9158d1"

C_BRONZE = "m:c98544"
C_WARM_IVORY = "m:efe3cb"
C_WARM_MID = "m:bfa888"
C_TERRACOTTA = "d:c24a2b"
C_TERRA_SATIN = "s:d45735"
C_AMBER_GEM = "s:ff9e2c"


def add_female_hairstyle(m, style, hair_c, ornament_c):
    """Sculpt distinctive WorldBuilder hairstyles peeking naturally out of open helms."""
    m.set_weights({"Head": 1.0})
    if style == "ponytail":
        # Swept front bangs + high flowing ponytail cascading down rear helm gap
        for s in (-1, 1):
            m.oval(s * 0.11, 0.228, 1.655, 0.095, 0.044, 0.046, hair_c, tilt=(0.14, s * -0.28, 0.0), n=8, m=4)
            m.oval(s * 0.27, 0.06, 1.56, 0.046, 0.072, 0.11, hair_c, tilt=(0.0, s * 0.12, 0.0), n=8, m=4)
        m.oval(0.0, -0.27, 1.62, 0.046, 0.046, 0.046, ornament_c, n=8, m=4)
        m.strand([
            (0.0, -0.28, 1.61, 0.055),
            (0.0, -0.34, 1.48, 0.072),
            (0.0, -0.39, 1.32, 0.058),
            (0.0, -0.43, 1.18, 0.026),
        ], hair_c, n=9)

    elif style == "wavy_bob":
        # Lush shoulder-skimming wavy curls framing both cheeks
        for s in (-1, 1):
            m.oval(s * 0.12, 0.224, 1.65, 0.095, 0.042, 0.046, hair_c, tilt=(0.12, s * -0.25, 0.0), n=8, m=4)
            for k, (dx, dy, dz, r) in enumerate((
                (0.275,  0.04, 1.56, 0.072),
                (0.290,  0.00, 1.45, 0.078),
                (0.265, -0.05, 1.36, 0.068),
            )):
                m.oval(s * dx, dy, dz, r, r * 1.15, r * 1.25, hair_c, n=9, m=5)
        m.oval(0.0, -0.24, 1.44, 0.22, 0.09, 0.16, hair_c, n=10, m=5)

    elif style == "silver_buns":
        # Twin coiled lunar buns + sleek side-swept silver bangs
        for s in (-1, 1):
            m.oval(s * 0.10, 0.230, 1.655, 0.088, 0.040, 0.044, hair_c, tilt=(0.12, s * -0.22, 0.0), n=8, m=4)
            m.oval(s * 0.285, -0.06, 1.56, 0.105, 0.105, 0.105, hair_c, n=10, m=5)
            m.oval(s * 0.305, -0.06, 1.56, 0.036, 0.045, 0.045, ornament_c, n=8, m=4)
            m.strand([(s * 0.26, -0.04, 1.48, 0.030), (s * 0.25, 0.06, 1.34, 0.022)], hair_c, n=7)

    elif style == "coiled_buns":
        # High coiled dual puffs & golden ear locks peeking below open helm rim
        for s in (-1, 1):
            m.oval(s * 0.10, 0.226, 1.648, 0.095, 0.045, 0.048, hair_c, tilt=(0.10, s * -0.18, 0.0), n=8, m=4)
            m.oval(s * 0.26, 0.02, 1.52, 0.068, 0.085, 0.115, hair_c, n=9, m=5)
            m.oval(s * 0.26, -0.16, 1.66, 0.11, 0.11, 0.11, hair_c, n=10, m=5)
            m.oval(s * 0.26, -0.16, 1.66, 0.04, 0.04, 0.04, ornament_c, n=7, m=4)


def add_female_helm(m, style):
    """Build 4 distinctive open-faced female knight helms & circlets."""
    m.set_weights({"Head": 1.0})
    if style == "swan_sallet":
        # Valkyrie Azure: Gleaming silver open sallet w/ sapphire gem brow & upswept Swan Wings!
        m.lathe([
            (1.635, 0.305, 0.262, -0.005), (1.750, 0.312, 0.268, -0.006),
            (1.880, 0.276, 0.238, -0.008), (1.970, 0.182, 0.158, -0.010),
            (2.012, 0.060, 0.052, -0.010),
        ], C_SILVER, n=18)
        # Cobalt-gold filigree brow circlet + centered sapphire teardrop crest
        m.strand([
            (-0.29, 0.05, 1.66, 0.016), (-0.16, 0.22, 1.69, 0.018),
            ( 0.00, 0.28, 1.72, 0.022),
            ( 0.16, 0.22, 1.69, 0.018), ( 0.29, 0.05, 1.66, 0.016),
        ], C_GOLD, n=7)
        m.oval(0.0, 0.288, 1.73, 0.032, 0.020, 0.042, C_COBALT_SATIN, n=8, m=4)
        for s in (-1, 1):
            # Sleek multi-feather upswept swan wings framing temples!
            for idx, (dz, dy, lz, tilt) in enumerate((
                (1.86, -0.05, 0.34, -24),
                (1.78, -0.10, 0.26, -34),
                (1.71, -0.14, 0.18, -46),
            )):
                m.rbox(s * (0.315 + idx * 0.006), dy, dz, 0.022, 0.072, lz,
                       C_WHITE if idx != 1 else C_SKY_METAL, bevel=0.006,
                       rot=(radians(tilt), radians(-15 * s), 0.0))
            m.oval(s * 0.302, 0.02, 1.71, 0.022, 0.024, 0.024, C_GOLD, n=8, m=4)

    elif style == "rose_coronet":
        # Crimson Rose: Rose-gold tiara-barbute w/ burgundy cabochons & graceful petal brow!
        m.lathe([
            (1.640, 0.304, 0.260, -0.004), (1.755, 0.310, 0.266, -0.006),
            (1.885, 0.272, 0.236, -0.008), (1.970, 0.175, 0.152, -0.010),
            (2.010, 0.055, 0.048, -0.010),
        ], C_ROSE_GOLD, n=18)
        m.lathe([(1.642, 0.314, 0.270, -0.004), (1.682, 0.316, 0.272, -0.004)], C_GOLD, n=18)
        # Crown peaks around front/sides + burgundy gem cabochons
        for k in range(-2, 3):
            a = k * 0.48
            h = 0.12 if k == 0 else (0.085 if abs(k) == 1 else 0.060)
            m.rbox(sin(a) * 0.26, cos(a) * 0.24, 1.76 + h * 0.5, 0.032, 0.022, h, C_GOLD, bevel=0.005,
                   rot=(radians(-10), radians(k * 14), 0.0))
        m.oval(0.0, 0.276, 1.74, 0.034, 0.020, 0.034, C_BURGUNDY_SATIN, n=8, m=4)
        for s in (-1, 1):
            m.oval(s * 0.305, 0.03, 1.69, 0.024, 0.024, 0.024, C_BURGUNDY_SATIN, n=8, m=4)
        # Draped petal-tail rear hood
        m.rbox(0.0, -0.25, 1.60, 0.32, 0.08, 0.14, C_ROSE_MID, bevel=0.012, rot=(radians(-24), 0.0, 0.0))

    elif style == "lunar_diadem":
        # Moonlight Astral: Pearl-chrome dome w/ glowing golden Crescent Moon Diadem & amethyst center!
        m.lathe([
            (1.640, 0.304, 0.260, -0.004), (1.755, 0.310, 0.266, -0.006),
            (1.885, 0.272, 0.236, -0.008), (1.970, 0.175, 0.152, -0.010),
            (2.010, 0.055, 0.048, -0.010),
        ], C_PEARL, n=18)
        m.lathe([(1.640, 0.314, 0.270, -0.004), (1.675, 0.314, 0.270, -0.004)], C_MOON_GOLD, n=18)
        # Upright golden Crescent Moon horns rising smoothly from front brow!
        for s in (-1, 1):
            m.strand([
                (0.00, 0.265, 1.78, 0.018),
                (s * 0.085, 0.255, 1.84, 0.020),
                (s * 0.130, 0.225, 1.95, 0.016),
                (s * 0.105, 0.195, 2.04, 0.007),
            ], C_MOON_GOLD, n=7)
        m.oval(0.0, 0.276, 1.77, 0.030, 0.020, 0.040, C_AMETHYST, n=8, m=4)
        for s in (-1, 1):
            m.rbox(s * 0.268, 0.07, 1.52, 0.028, 0.12, 0.14, C_PEARL_MID, bevel=0.008,
                   rot=(radians(12), radians(8 * s), radians(-22 * s)))

    elif style == "lioness_crown":
        # Solaris Lioness: Open bronze Corinthian brow-helm w/ swept ivory-gold mane crest!
        m.lathe([
            (1.635, 0.305, 0.262, -0.005), (1.750, 0.312, 0.268, -0.006),
            (1.880, 0.276, 0.238, -0.008), (1.970, 0.182, 0.158, -0.010),
            (2.012, 0.060, 0.052, -0.010),
        ], C_BRONZE, n=18)
        m.strand([
            (-0.29, 0.05, 1.65, 0.018), (-0.15, 0.22, 1.69, 0.020),
            ( 0.00, 0.28, 1.72, 0.022),
            ( 0.15, 0.22, 1.69, 0.020), ( 0.29, 0.05, 1.65, 0.018),
        ], C_GOLD, n=7)
        m.oval(0.0, 0.288, 1.73, 0.034, 0.020, 0.034, C_AMBER_GEM, n=8, m=4)
        for s in (-1, 1):
            m.rbox(s * 0.268, 0.08, 1.50, 0.030, 0.13, 0.15, C_BRONZE, bevel=0.008,
                   rot=(radians(14), radians(10 * s), radians(-22 * s)))
        # Sculpted bronze comb + sweeping terracotta lioness horsehair crest
        m.strand([(0.0, 0.18, 1.88, 0.024), (0.0, -0.05, 2.02, 0.024), (0.0, -0.30, 1.90, 0.018)], C_GOLD, n=7)
        m.strand([(0.0, 0.10, 1.95, 0.040), (0.0, -0.10, 2.09, 0.048), (0.0, -0.36, 1.96, 0.042), (0.0, -0.46, 1.75, 0.026)],
                 C_TERRACOTTA, n=9)


def add_female_armor_and_limbs(m, primary, mid, dark, trim, accent, gem_c):
    """Tailored contoured female cuirass + battle-skirt pleats + articulated 11-bone armor limbs."""
    # Cinched tunic & contoured cuirass (Chest)
    m.set_weights({"Chest": 1.0})
    m.lathe([
        (0.798, 0.186, 0.144, 0.0), (0.885, 0.168, 0.132, 0.006),
        (1.045, 0.214, 0.172, 0.014), (1.195, 0.232, 0.178, 0.010),
        (1.290, 0.200, 0.152, 0.0), (1.350, 0.120, 0.110, 0.0),
    ], accent, n=18)

    c_rows = []
    for rz, rx, ry, yo, prow in (
        (0.840, 0.184, 0.142, 0.004, 0.014),
        (0.925, 0.170, 0.132, 0.010, 0.018),
        (1.100, 0.232, 0.182, 0.026, 0.046),
        (1.215, 0.238, 0.184, 0.018, 0.032),
        (1.295, 0.198, 0.152, 0.000, 0.008),
    ):
        row = []
        for i in range(18):
            a = i * tau / 18
            bump = prow * (max(0.0, sin(a)) ** 2.6)
            row.append((rx * cos(a), yo + ry * sin(a) + bump, rz))
        c_rows.append(row)
    m.surface(c_rows, primary, closed=True, caps=True)
    m.lathe([(0.835, 0.188, 0.146, 0.004), (0.865, 0.188, 0.146, 0.004)], trim, n=18)
    m.lathe([(1.275, 0.172, 0.144, 0.0), (1.330, 0.142, 0.128, 0.0), (1.360, 0.128, 0.118, 0.0)], mid, n=16)
    m.lathe([(1.320, 0.148, 0.132, 0.0), (1.345, 0.142, 0.126, 0.0)], trim, n=16)

    # Flush V-filigree + centered gemstone brooch on breastplate
    m.strand([
        (-0.120, 0.195, 1.155, 0.012), (-0.060, 0.234, 1.100, 0.014),
        ( 0.000, 0.252, 1.060, 0.016),
        ( 0.060, 0.234, 1.100, 0.014), ( 0.120, 0.195, 1.155, 0.012),
    ], trim, n=6)
    m.oval(0.0, 0.256, 1.120, 0.032, 0.016, 0.036, gem_c, n=8, m=4)
    for s in (-1, 1):
        m.oval(s * 0.135, 0.145, 1.280, 0.030, 0.022, 0.030, trim, n=8, m=4)

    add_draped_cape(m, accent, trim, pointed=True, wide=0.33)

    # Tailored Sword Belt + Flared Pleated Battle-Skirt & Side Tassets (Hips)
    m.set_weights({"Hips": 1.0})
    m.lathe([(0.775, 0.205, 0.160, 0.004), (0.835, 0.202, 0.158, 0.004)], C_LEATHER, n=18)
    m.rbox(0.0, 0.168, 0.806, 0.080, 0.030, 0.068, trim, bevel=0.008)

    # Contoured open-front tailored armored battle skirt (clean silhouette, clear stride)
    skirt_specs = [
        (0.805, 0.205, 0.162,  0.002),
        (0.680, 0.228, 0.184, -0.004),
        (0.555, 0.246, 0.198, -0.010),
    ]
    sk_rows = []
    for sz, rx, ry, yo in skirt_specs:
        # Arc from front-left (+65 deg) around back to front-right (+115 deg) -> clean front split!
        sk_rows.append([
            (rx * cos(radians(122) + (k / 12.0) * radians(296)),
             yo + ry * sin(radians(122) + (k / 12.0) * radians(296)),
             sz)
            for k in range(13)
        ])
    m.surface(sk_rows, accent, closed=False, caps=False)
    m.strand([(p[0], p[1], p[2], 0.012) for p in sk_rows[-1]], trim, n=6)

    # Side sculpted armored hip-tasset panels + center banner sash
    for s in (-1, 1):
        m.rbox(s * 0.185, 0.06, 0.695, 0.135, 0.165, 0.185, primary, bevel=0.022,
               rot=(radians(-6), radians(18 * s), radians(18 * s)))
        m.rbox(s * 0.205, 0.09, 0.612, 0.125, 0.145, 0.022, trim, bevel=0.005,
               rot=(radians(-6), radians(18 * s), radians(18 * s)))
    m.rbox(0.0, 0.165, 0.665, 0.145, 0.028, 0.245, accent, bevel=0.008, rot=(radians(-8), 0.0, 0.0))
    m.rbox(0.0, 0.180, 0.665, 0.028, 0.015, 0.215, trim, bevel=0.004, rot=(radians(-8), 0.0, 0.0))

    # Slender Articulated Arms, Gauntlets, Legs & Heeled Armored Boots
    for s, tag in ((1, "L"), (-1, "R")):
        m.set_weights({f"Arm_{tag}": 1.0})
        sx, sy, sz = 0.214 * s, 0.0, 1.222
        m.lathe([
            (sz + 0.032, 0.046, 0.050, 0.0, sx), (sz - 0.040, 0.076, 0.080, 0.0, sx),
            (sz - 0.160, 0.070, 0.074, -0.006, sx), (0.952, 0.064, 0.068, -0.012, sx),
        ], dark, n=14)
        m.lathe([(sz - 0.105, 0.076, 0.078, -0.005, sx), (sz - 0.200, 0.072, 0.074, -0.008, sx)], mid, n=14)
        # Elegant scalloped wing pauldrons
        for dz, rx, ry, rz, col in (
            (0.020, 0.108, 0.120, 0.070, primary),
            (-0.040, 0.098, 0.108, 0.045, mid),
        ):
            m.oval(sx + s * 0.034, sy, sz + dz, rx, ry, rz, col, tilt=(0.0, radians(14 * s), 0.0), n=12, m=6)
        m.oval(sx + s * 0.042, sy, sz + 0.032, 0.026, 0.026, 0.026, trim, n=8, m=4)
        m.lathe([(sz - 0.072, 0.096, 0.102, 0.0, sx + s * 0.028),
                 (sz - 0.054, 0.100, 0.106, 0.0, sx + s * 0.028)], trim, n=14)

        m.set_weights({f"Hand_{tag}": 1.0})
        ex, ey, ez = 0.214 * s, -0.012, 0.952
        m.oval(ex + s * 0.018, ey - 0.024, ez, 0.074, 0.070, 0.066, primary, n=12, m=6)
        m.oval(ex + s * 0.070, ey - 0.020, ez, 0.022, 0.046, 0.046, trim, n=10, m=5)
        m.lathe([(ez + 0.012, 0.066, 0.068, ey, ex), (0.840, 0.064, 0.066, ey * 0.5, ex),
                 (0.745, 0.058, 0.060, 0.0, ex)], primary, n=14)
        m.lathe([(0.735, 0.060, 0.062, 0.0, ex), (0.768, 0.076, 0.078, 0.0, ex)], mid, n=14)
        m.lathe([(0.758, 0.078, 0.080, 0.0, ex), (0.775, 0.080, 0.082, 0.0, ex)], trim, n=14)

        fx, fy, fz = ex, 0.0, 0.702
        m.oval(fx, fy, fz, 0.050, 0.052, 0.064, C_LEATHER_DARK, n=10, m=5)
        m.rbox(fx + s * 0.022, fy + 0.005, fz + 0.006, 0.032, 0.068, 0.076, primary, bevel=0.008)
        m.rbox(fx + s * 0.026, fy + 0.034, fz + 0.010, 0.024, 0.020, 0.062, trim, bevel=0.004)
        m.oval(fx + s * 0.004, fy + 0.042, fz - 0.006, 0.040, 0.024, 0.048, mid, n=8, m=4)
        m.oval(fx - s * 0.036, fy + 0.030, fz + 0.024, 0.022, 0.030, 0.034, primary,
               tilt=(radians(20), radians(-25 * s), 0.0), n=8, m=4)

        m.set_weights({f"Thigh_{tag}": 1.0})
        tx = 0.094 * s
        m.lathe([(0.840, 0.096, 0.112, 0.0, tx), (0.680, 0.092, 0.104, 0.004, tx),
                 (0.550, 0.084, 0.092, 0.008, tx), (0.438, 0.078, 0.084, 0.012, tx)], dark, n=14)
        m.rbox(tx + s * 0.010, 0.034, 0.600, 0.140, 0.112, 0.255, primary, bevel=0.024,
               rot=(radians(-3), 0.0, radians(-8 * s)))

        m.set_weights({f"Calf_{tag}": 1.0})
        kx, ky, kz = tx, 0.012, 0.438
        m.oval(kx, ky + 0.062, kz, 0.076, 0.066, 0.078, primary, n=12, m=6)
        m.oval(kx + s * 0.068, ky + 0.022, kz, 0.022, 0.048, 0.048, trim, n=10, m=4)
        m.lathe([(0.455, 0.082, 0.086, ky, kx), (0.285, 0.078, 0.082, ky * 0.5, kx),
                 (0.115, 0.072, 0.076, 0.0, kx)], mid, n=14)
        m.rbox(kx, 0.048, 0.275, 0.112, 0.068, 0.255, primary, bevel=0.020)
        # Articulated sabaton boots resting flat at Z=0.0
        m.lathe([(0.000, 0.086, 0.142, 0.046, kx), (0.032, 0.090, 0.148, 0.048, kx),
                 (0.092, 0.078, 0.114, 0.036, kx)], dark, n=14)
        for seg, (sy_p, sz_p, sw, sl, sh) in enumerate((
            (0.055, 0.074, 0.140, 0.096, 0.054),
            (0.115, 0.054, 0.125, 0.084, 0.048),
            (0.170, 0.038, 0.100, 0.068, 0.040),
        )):
            m.rbox(kx, sy_p, sz_p, sw, sl, sh, primary if seg % 2 == 0 else mid, bevel=0.012,
                   rot=(radians(12 + seg * 5), 0.0, 0.0))


def build_female_sword(coll, name, key):
    """Build 4 distinct swords centered cleanly at fist grip (0,0,0)."""
    m = MeshRigBuilder()
    m.set_weights({})
    if key == "valkyrie":
        # Swan-Winged Longsword: upswept feather quillons & sapphire pommel
        m.lathe([(-0.115, 0.022, 0.026), (0.0, 0.026, 0.030), (0.105, 0.023, 0.027)], C_COBALT_SATIN, n=10)
        m.lathe([(-0.175, 0.016, 0.016), (-0.145, 0.048, 0.030), (-0.115, 0.026, 0.024)], C_GOLD, n=10)
        m.oval(0.0, 0.0, -0.155, 0.022, 0.034, 0.022, C_COBALT_SATIN, n=8, m=4)
        m.strand([(-0.16, 0.0, 0.175, 0.014), (-0.07, 0.0, 0.125, 0.020), (0.0, 0.0, 0.122, 0.026),
                  (0.07, 0.0, 0.125, 0.020), (0.16, 0.0, 0.175, 0.014)], C_SILVER, n=7)
        rows = [[(0.0, -th, z), (w, 0.0, z), (0.0, th, z), (-w, 0.0, z)]
                for z, w, th in ((0.135, 0.040, 0.018), (0.550, 0.035, 0.016), (0.940, 0.022, 0.010), (1.060, 0.002, 0.002))]
        m.surface(rows, C_PEARL, closed=True, caps=True)
        m.rbox(0.0, 0.0, 0.48, 0.014, 0.022, 0.62, C_SKY_METAL, bevel=0.002)

    elif key == "rose":
        # Rose-Gold Thorn Rapier w/ swept knuckle-bow guard!
        m.lathe([(-0.110, 0.021, 0.025), (0.0, 0.025, 0.029), (0.105, 0.022, 0.026)], C_BURGUNDY_SATIN, n=10)
        m.lathe([(-0.170, 0.014, 0.014), (-0.140, 0.045, 0.028), (-0.110, 0.024, 0.022)], C_ROSE_GOLD, n=10)
        m.strand([(0.0, -0.02, 0.12, 0.012), (0.0, -0.095, 0.04, 0.010), (0.0, -0.095, -0.06, 0.010), (0.0, -0.02, -0.13, 0.012)],
                 C_GOLD, n=6)
        m.rbox(0.0, 0.0, 0.122, 0.22, 0.038, 0.028, C_GOLD, bevel=0.006)
        m.oval(0.0, 0.0, 0.124, 0.038, 0.032, 0.038, C_ROSE_GOLD, n=8, m=4)
        rows = [[(0.0, -th, z), (w, 0.0, z), (0.0, th, z), (-w, 0.0, z)]
                for z, w, th in ((0.135, 0.028, 0.016), (0.580, 0.022, 0.014), (0.980, 0.012, 0.008), (1.090, 0.001, 0.001))]
        m.surface(rows, C_SILVER, closed=True, caps=True)

    elif key == "moonlight":
        # Crescent-Hilt Pearl Moonlight Blade
        m.lathe([(-0.120, 0.022, 0.026), (0.0, 0.027, 0.031), (0.105, 0.023, 0.027)], C_INDIGO_SATIN, n=10)
        m.lathe([(-0.185, 0.016, 0.016), (-0.155, 0.048, 0.030), (-0.120, 0.026, 0.024)], C_MOON_GOLD, n=10)
        m.oval(0.0, 0.0, -0.165, 0.022, 0.034, 0.022, C_AMETHYST, n=8, m=4)
        m.strand([(-0.145, 0.0, 0.19, 0.015), (-0.075, 0.0, 0.13, 0.020), (0.0, 0.0, 0.12, 0.025),
                  (0.075, 0.0, 0.13, 0.020), (0.145, 0.0, 0.19, 0.015)], C_MOON_GOLD, n=7)
        rows = [[(0.0, -th, z), (w, 0.0, z), (0.0, th, z), (-w, 0.0, z)]
                for z, w, th in ((0.135, 0.046, 0.018), (0.620, 0.042, 0.016), (0.960, 0.026, 0.011), (1.080, 0.002, 0.002))]
        m.surface(rows, C_PEARL, closed=True, caps=True)
        m.rbox(0.0, 0.0, 0.48, 0.018, 0.024, 0.62, C_AMETHYST, bevel=0.002)

    elif key == "solaris":
        # Solaris Sun-Falchion / Khopesh w/ forward-curved crescent sickle edge!
        m.lathe([(-0.115, 0.023, 0.027), (0.0, 0.028, 0.032), (0.105, 0.024, 0.028)], C_TERRA_SATIN, n=10)
        m.lathe([(-0.180, 0.018, 0.018), (-0.145, 0.052, 0.032), (-0.115, 0.028, 0.024)], C_GOLD, n=10)
        m.rbox(0.0, 0.0, 0.124, 0.24, 0.042, 0.034, C_BRONZE, bevel=0.007)
        m.oval(0.0, 0.0, 0.125, 0.036, 0.030, 0.036, C_AMBER_GEM, n=8, m=4)
        khopesh = [
            (0.135, 0.000, 0.036, 0.018),
            (0.420, 0.000, 0.036, 0.018),
            (0.640, 0.095, 0.052, 0.020),
            (0.880, 0.085, 0.048, 0.018),
            (1.040, 0.010, 0.018, 0.010),
        ]
        rows = [[(cx, -th, z), (cx + w, 0.0, z), (cx, th, z), (cx - w, 0.0, z)] for z, cx, w, th in khopesh]
        m.surface(rows, C_SILVER, closed=True, caps=True)
        m.rbox(0.045, 0.0, 0.72, 0.016, 0.022, 0.36, C_BRONZE, bevel=0.002)

    return m.build_object(name, coll)


def build_female_shield(coll, name, key):
    """Build 4 distinctive curved shields centered at Hand_L fist grip bar (0,0,0)."""
    m = MeshRigBuilder()
    m.set_weights({})

    if key == "valkyrie":
        # Winged Teal/Cobalt & Silver Heater Shield
        z_specs = ((0.30, 0.23, 0.060), (0.15, 0.22, 0.056), (0.0, 0.19, 0.048), (-0.18, 0.13, 0.032), (-0.33, 0.02, 0.006))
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
        m.surface(frows, C_COBALT_SATIN, closed=False, caps=False)
        m.surface([list(reversed(r)) for r in brows], C_OAK, closed=False, caps=False)
        for k in range(len(z_specs) - 1):
            m.quad((frows[k][-1], frows[k + 1][-1], brows[k + 1][-1], brows[k][-1]), C_SILVER)
            m.quad((frows[k + 1][0], frows[k][0], brows[k][0], brows[k + 1][0]), C_SILVER)
        for c in range(6):
            m.quad((frows[0][c], frows[0][c + 1], brows[0][c + 1], brows[0][c]), C_SILVER)
        for s_side in (-1, 1):
            m.strand([(0.104 + cd * 0.12, s_side * hw * 0.94, sz, 0.015) for sz, hw, cd in z_specs], C_SILVER, n=6)
            # Wing motif across front face
            m.rbox(0.145, s_side * 0.11, 0.08, 0.016, 0.14, 0.045, C_WHITE, bevel=0.004, rot=(radians(-28 * s_side), 0.0, 0.0))
        m.oval(0.170, 0.0, 0.04, 0.036, 0.048, 0.055, C_GOLD, n=8, m=4)

    elif key == "rose":
        # Scalloped Octagonal Rose Buckler w/ rose-gold border & petal star!
        r_out = 0.275
        fr, br = [], []
        for frac, cd in ((0.10, 0.040), (0.50, 0.030), (0.85, 0.014), (1.00, 0.0)):
            r = r_out * frac
            fr.append([(0.105 + cd, r * cos(k * tau / 12), r * sin(k * tau / 12)) for k in range(12)])
            br.append([(0.082 + cd, r * cos(k * tau / 12), r * sin(k * tau / 12)) for k in range(12)])
        m.surface(fr, C_BURGUNDY_SATIN, closed=True, caps=True)
        m.surface(list(reversed(br)), C_OAK, closed=True, caps=True)
        m.surface([fr[-1], br[-1]], C_ROSE_GOLD, closed=True, caps=False)
        m.strand([(0.110, 0.268 * cos(k * tau / 12), 0.268 * sin(k * tau / 12), 0.016) for k in range(13)], C_ROSE_GOLD, n=6)
        for p in range(6):
            a = p * tau / 6
            m.oval(0.145, 0.11 * cos(a), 0.11 * sin(a), 0.018, 0.048, 0.048, C_GOLD, tilt=(a, 0.0, 0.0), n=8, m=4)
        m.oval(0.165, 0.0, 0.0, 0.038, 0.046, 0.046, C_ROSE_GOLD, n=8, m=4)

    elif key == "moonlight":
        # Elongated Crescent-Moon Kite Shield
        z_specs = ((0.24, 0.14, 0.04), (0.31, 0.20, 0.055), (0.18, 0.22, 0.06), (0.02, 0.19, 0.05), (-0.16, 0.13, 0.035), (-0.34, 0.02, 0.006))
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
        m.surface(frows, C_INDIGO_SATIN, closed=False, caps=False)
        m.surface([list(reversed(r)) for r in brows], C_OAK, closed=False, caps=False)
        for k in range(len(z_specs) - 1):
            m.quad((frows[k][-1], frows[k + 1][-1], brows[k + 1][-1], brows[k][-1]), C_PEARL)
            m.quad((frows[k + 1][0], frows[k][0], brows[k][0], brows[k + 1][0]), C_PEARL)
        for c in range(6):
            m.quad((frows[0][c], frows[0][c + 1], brows[0][c + 1], brows[0][c]), C_PEARL)
        for s_side in (-1, 1):
            m.strand([(0.104 + cd * 0.12, s_side * hw * 0.94, sz, 0.014) for sz, hw, cd in z_specs], C_PEARL, n=6)
        # Crescent moon relief across front face + amethyst core
        m.strand([(0.145, -0.10, 0.14, 0.014), (0.156, 0.0, 0.02, 0.022), (0.145, 0.10, 0.14, 0.014)], C_MOON_GOLD, n=6)
        m.oval(0.168, 0.0, 0.12, 0.030, 0.038, 0.038, C_AMETHYST, n=8, m=4)

    elif key == "solaris":
        # Domed Terracotta-Ivory Scalloped Sun-Disc Shield w/ bronze sun rays
        r_out = 0.295
        fr, br = [], []
        for frac, cd in ((0.10, 0.044), (0.50, 0.032), (0.85, 0.015), (1.00, 0.0)):
            r = r_out * frac
            fr.append([(0.105 + cd, r * cos(k * tau / 16), r * sin(k * tau / 16)) for k in range(16)])
            br.append([(0.082 + cd, r * cos(k * tau / 16), r * sin(k * tau / 16)) for k in range(16)])
        m.surface(fr, C_TERRA_SATIN, closed=True, caps=True)
        m.surface(list(reversed(br)), C_OAK, closed=True, caps=True)
        m.surface([fr[-1], br[-1]], C_BRONZE, closed=True, caps=False)
        m.strand([(0.110, 0.288 * cos(k * tau / 16), 0.288 * sin(k * tau / 16), 0.017) for k in range(17)], C_BRONZE, n=6)
        for ray in range(8):
            a = ray * tau / 8
            m.rbox(0.148, 0.14 * cos(a), 0.14 * sin(a), 0.016, 0.028, 0.14, C_GOLD, bevel=0.004, rot=(a, 0.0, 0.0))
        m.oval(0.172, 0.0, 0.0, 0.038, 0.056, 0.056, C_GOLD, n=10, m=5)
        m.oval(0.198, 0.0, 0.0, 0.022, 0.028, 0.028, C_AMBER_GEM, n=8, m=4)

    # Ergonomic wrist straps & leather hand grip bar at (0, 0, 0)
    m.rbox(0.055, -0.02, 0.15, 0.028, 0.065, 0.040, C_LEATHER, bevel=0.005)
    m.rbox(0.055,  0.02, 0.15, 0.028, 0.065, 0.040, C_LEATHER, bevel=0.005)
    m.rbox(0.015,  0.00, 0.00, 0.026, 0.140, 0.028, C_LEATHER_DARK, bevel=0.005)
    for gy in (-0.062, 0.062):
        m.rbox(0.065, gy, 0.00, 0.105, 0.022, 0.024, C_INK, bevel=0.004)
    return m.build_object(name, coll)


def pose_female_guard(arm_obj, targets, key):
    """Frame 1 neutral rest + Frame 24 distinct dynamic IK stance per knight."""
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
    if key == "valkyrie":
        pb["Hips"].location = (0.0, 0.0, -0.04)
        pb["Hips"].rotation_euler = (radians(3), 0.0, radians(-12))
        pb["Chest"].rotation_euler = (radians(4), 0.0, radians(10))
        pb["Head"].rotation_euler = (radians(-4), 0.0, radians(4))
        targets["IK_Hand_R"].location = (-0.40, 0.28, 1.06)
        targets["IK_Hand_L"].location = ( 0.18, 0.36, 0.94)
        targets["Pole_Elbow_R"].location = (-0.56, -0.25, 0.95)
        targets["Pole_Elbow_L"].location = ( 0.55, -0.24, 0.88)
        targets["IK_Foot_R"].location = (-0.13, -0.10, 0.082)
        targets["IK_Foot_L"].location = ( 0.13,  0.12, 0.082)
        pb["Hand_R"].rotation_mode = "XYZ"
        pb["Hand_R"].rotation_euler = (radians(18), radians(-18), radians(-12))
        pb["Hand_L"].rotation_mode = "XYZ"
        pb["Hand_L"].rotation_euler = (0.0, radians(38), 0.0)
    elif key == "rose":
        # En-garde fencer lunge: Rose Rapier angled forward in crisp thrust-guard!
        pb["Hips"].location = (0.0, 0.0, -0.06)
        pb["Hips"].rotation_euler = (radians(5), radians(-3), radians(16))
        pb["Chest"].rotation_euler = (radians(6), radians(3), radians(-12))
        pb["Head"].rotation_euler = (radians(-5), 0.0, radians(-4))
        targets["IK_Hand_R"].location = (-0.28, 0.44, 1.02)
        targets["IK_Hand_L"].location = ( 0.28, 0.24, 0.92)
        targets["Pole_Elbow_R"].location = (-0.46, -0.25, 0.94)
        targets["Pole_Elbow_L"].location = ( 0.54, -0.28, 0.88)
        targets["IK_Foot_R"].location = (-0.14,  0.16, 0.085)
        targets["IK_Foot_L"].location = ( 0.15, -0.14, 0.085)
        pb["Hand_R"].rotation_mode = "XYZ"
        pb["Hand_R"].rotation_euler = (radians(-10), radians(-15), radians(-8))
        pb["Hand_L"].rotation_mode = "XYZ"
        pb["Hand_L"].rotation_euler = (0.0, radians(28), 0.0)
    elif key == "moonlight":
        # Poised mystic stance: kite shield centered forward, moonlight sword held low diagonal
        pb["Hips"].location = (0.0, 0.0, -0.05)
        pb["Hips"].rotation_euler = (radians(4), 0.0, radians(-14))
        pb["Chest"].rotation_euler = (radians(4), 0.0, radians(10))
        pb["Head"].rotation_euler = (radians(-4), 0.0, radians(5))
        targets["IK_Hand_R"].location = (-0.38, 0.24, 0.88)
        targets["IK_Hand_L"].location = ( 0.18, 0.38, 0.96)
        targets["Pole_Elbow_R"].location = (-0.54, -0.32, 0.94)
        targets["Pole_Elbow_L"].location = ( 0.54, -0.24, 0.88)
        targets["IK_Foot_R"].location = (-0.13, -0.12, 0.082)
        targets["IK_Foot_L"].location = ( 0.14,  0.14, 0.082)
        pb["Hand_R"].rotation_mode = "XYZ"
        pb["Hand_R"].rotation_euler = (radians(-22), radians(-16), radians(-14))
        pb["Hand_L"].rotation_mode = "XYZ"
        pb["Hand_L"].rotation_euler = (0.0, radians(36), 0.0)
    elif key == "solaris":
        # Fierce Khopesh guard: round sun-disc forward, curved falchion poised beside shoulder!
        pb["Hips"].location = (0.0, 0.0, -0.05)
        pb["Hips"].rotation_euler = (radians(5), 0.0, radians(14))
        pb["Chest"].rotation_euler = (radians(5), 0.0, radians(-10))
        pb["Head"].rotation_euler = (radians(-5), 0.0, radians(-4))
        targets["IK_Hand_R"].location = (-0.46, 0.28, 1.04)
        targets["IK_Hand_L"].location = ( 0.20, 0.38, 0.94)
        targets["Pole_Elbow_R"].location = (-0.60, -0.26, 0.94)
        targets["Pole_Elbow_L"].location = ( 0.56, -0.24, 0.88)
        targets["IK_Foot_R"].location = (-0.14, -0.14, 0.084)
        targets["IK_Foot_L"].location = ( 0.14,  0.15, 0.084)
        pb["Hand_R"].rotation_mode = "XYZ"
        pb["Hand_R"].rotation_euler = (radians(14), radians(-34), radians(-18))
        pb["Hand_L"].rotation_mode = "XYZ"
        pb["Hand_L"].rotation_euler = (0.0, radians(40), 0.0)

    for bname in ("Hips", "Chest", "Head", "Hand_R", "Hand_L"):
        pb[bname].keyframe_insert(data_path="location", frame=24)
        pb[bname].keyframe_insert(data_path="rotation_euler", frame=24)
    for t in targets.values():
        t.keyframe_insert(data_path="location", frame=24)
    scene.frame_set(24)


def build_female_knight(spec):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    name = spec["name"]
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)

    arm_obj, targets = build_11bone_ik_armature(coll)
    arm_obj.name = f"{name}_Rig"

    m = MeshRigBuilder()
    add_expressive_face(m, skin=spec["skin"], hair=spec["hair"], iris=spec["iris"],
                        brow_bangs="none", lashes=True)
    # Remove add_expressive_face's default sideburns inside custom hairstyles? Wait: keep sleek cheek curls seamless!
    add_female_hairstyle(m, spec["hairstyle"], spec["hair"], spec["trim"])
    add_female_helm(m, spec["helm"])
    add_female_armor_and_limbs(m, spec["primary"], spec["mid"], spec["dark"], spec["trim"], spec["accent"], spec["gem"])

    body_obj = m.build_object(f"{name}_Body", coll, bone_names=BONE_NAMES)
    mod = body_obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm_obj
    body_obj.parent = arm_obj

    sword_obj = build_female_sword(coll, f"{name}_Sword", spec["key"])
    attach_prop_to_bone(sword_obj, arm_obj, "Hand_R", (-0.015, 0.0, 0.0), (radians(-16), radians(-12), 0.0))

    shield_obj = build_female_shield(coll, f"{name}_Shield", spec["key"])
    attach_prop_to_bone(shield_obj, arm_obj, "Hand_L", (0.032, -0.02, 0.0), (radians(90), 0.0, 0.0))

    pose_female_guard(arm_obj, targets, spec["key"])

    bpy.ops.object.select_all(action="DESELECT")
    for ob in (arm_obj, body_obj, sword_obj, shield_obj):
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
    {
        "name": "Knight_Valkyrie_Azure",
        "key": "valkyrie",
        "skin": "d:f2b98f",
        "hair": "d:d8a64e",
        "iris": "s:3c94c4",
        "hairstyle": "ponytail",
        "helm": "swan_sallet",
        "primary": C_SILVER,
        "mid": "m:9aa4b4",
        "dark": C_LEATHER_DARK,
        "trim": C_GOLD,
        "accent": C_COBALT,
        "gem": C_COBALT_SATIN,
    },
    {
        "name": "Knight_Crimson_Rose",
        "key": "rose",
        "skin": "d:d88e61",
        "hair": "d:7a2e22",
        "iris": "s:4a9c68",
        "hairstyle": "wavy_bob",
        "helm": "rose_coronet",
        "primary": C_ROSE_GOLD,
        "mid": C_ROSE_MID,
        "dark": C_LEATHER_DARK,
        "trim": C_GOLD,
        "accent": C_BURGUNDY,
        "gem": C_BURGUNDY_SATIN,
    },
    {
        "name": "Knight_Moonlight_Astral",
        "key": "moonlight",
        "skin": "d:73432f",
        "hair": "d:dce2ee",
        "iris": "s:9e78e8",
        "hairstyle": "silver_buns",
        "helm": "lunar_diadem",
        "primary": C_PEARL,
        "mid": C_PEARL_MID,
        "dark": C_INK,
        "trim": "m:e8d088",
        "accent": C_INDIGO,
        "gem": C_AMETHYST,
    },
    {
        "name": "Knight_Solaris_Lioness",
        "key": "solaris",
        "skin": "d:bf7651",
        "hair": "d:281b1a",
        "iris": "s:d48a34",
        "hairstyle": "coiled_buns",
        "helm": "lioness_crown",
        "primary": C_BRONZE,
        "mid": C_WARM_IVORY,
        "dark": C_LEATHER_DARK,
        "trim": C_GOLD,
        "accent": C_TERRACOTTA,
        "gem": C_AMBER_GEM,
    },
]


def render_female_showcase(blend_paths):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _, floor = stage_scene()
    floor.scale = (4.2, 2.2, 1.0)

    offsets = (-2.25, -0.75, 0.75, 2.25)
    for x_off, bpath in zip(offsets, blend_paths):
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
    shoot("female_knights_lineup.png",     ( 0.00,  7.40, 1.65), (0.0, 0.05, 1.02), 38, (1800, 960))
    shoot("female_knights_closeup.png",    ( 0.00,  6.15, 1.54), (0.0, 0.06, 1.24), 42, (1800, 960))
    shoot("female_knights_back_props.png", (-0.50, -6.90, 1.72), (0.0, 0.00, 1.00), 38, (1800, 960))


def main():
    blend_paths = [build_female_knight(spec) for spec in SPECS]
    if "--no-renders" not in sys.argv:
        render_female_showcase(blend_paths)


if __name__ == "__main__":
    main()
