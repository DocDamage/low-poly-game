"""Four Distinctly Styled Rigged WorldBuilder Ninjas (Blender 5.3).

Generates 4 playable ninjas matching the expressive WorldBuilder character art
style, rigged cleanly on the strict 11-bone humanoid armature + live 4-limb
2-bone IK, with separate hand-attached swords and back/belt-line scabbards:

  1. Ninja_Midnight_Shinobi (Single Katana): Midnight-navy shinobi gi, half-mask
     menpo, hachigane forehead guard, spiky hair, Hand_R Katana + Back Scabbard.
  2. Ninja_Crimson_Kunoichi (Single Katana): Scarlet/ivory sleeveless kunoichi
     attire, flowing crimson scarf, high auburn ponytail, Hand_R Katana + Back Scabbard.
  3. Ninja_Shadow_Ronin (Dual Katana + Wakizashi): Slate-charcoal & jade-teal armor
     with swept roningasa brimmed hat & goatee, Hand_R Katana, Hand_L Wakizashi,
     Back Katana Scabbard + Left Belt-Line Wakizashi Scabbard.
  4. Ninja_Moon_Kitsune (Dual Katana + Wakizashi): Snow-ivory & amethyst mystic
     kunoichi attire, temple-worn golden Kitsune fox mask, twin silver braids,
     Hand_R Katana, Hand_L Wakizashi, Back Katana Scabbard + Belt Wakizashi Scabbard.

Outputs in tools/blender/NinjaRig/:
  Ninja_Midnight_Shinobi.blend / .glb
  Ninja_Crimson_Kunoichi.blend / .glb
  Ninja_Shadow_Ronin.blend     / .glb
  Ninja_Moon_Kitsune.blend     / .glb
  ninjas_lineup.png
  ninjas_closeup.png
  ninjas_back_scabbards.png

Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/NinjaRig/build_ninjas.py
"""

from math import cos, pi, radians, sin, tau
from pathlib import Path
import sys
import bpy
from mathutils import Euler, Matrix, Vector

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
    BONE_NAMES, C_BLUSH, C_GOLD, C_INK, C_LEATHER, C_LEATHER_DARK, C_SILVER,
    C_WHITE, add_expressive_face,
)

# --- Extended WorldBuilder Shinobi Swatches ---
C_NAVY_DARK = "d:19243d"
C_CHARCOAL = "d:272b35"
C_SLATE = "d:3f4b56"
C_JADE = "d:2c6e5c"
C_JADE_SATIN = "s:3a8c74"
C_CRIMSON = "d:b52630"
C_CRIMSON_SATIN = "s:c92c37"
C_IVORY = "d:ebe6da"
C_VIOLET = "d:4c2c7a"
C_VIOLET_SATIN = "s:6d42ad"
C_STEEL_DARK = "m:3b4352"
C_STEEL_BLADE = "m:dce3ee"
C_STEEL_SPINE = "m:626d80"
C_STRAW = "d:cfa868"
C_LACQUER_BLACK = "s:1c1e26"
C_LACQUER_RED = "s:8c1d26"
C_LACQUER_PEARL = "s:e8e4da"


def add_ninja_headgear_and_mask(m, spec):
    """Build expressive ninja hair, cloth menpo half-mask, headband, hat or kitsune mask."""
    m.set_weights({"Head": 1.0})
    hair_c = spec["hair"]
    style = spec["head_style"]

    # Expressive face stays clearly readable (eyes + brows + optional cloth menpo mask over nose/chin!)
    mask_c = spec.get("mask_col")
    if mask_c:
        # Tailored shinobi lower face mask expanded +0.024m clear of skin lathe -> zero z-fighting!
        m.lathe([
            (1.318, 0.115, 0.115, 0.040),
            (1.368, 0.210, 0.188, 0.036),
            (1.445, 0.285, 0.242, 0.024),
            (1.508, 0.304, 0.258, 0.016),
        ], mask_c, n=20)
        # Subtle nose bridge contour & upper mask fold trim
        m.strand([
            (-0.20, 0.17, 1.500, 0.014), (-0.10, 0.25, 1.512, 0.015),
            ( 0.00, 0.285, 1.528, 0.018),
            ( 0.10, 0.25, 1.512, 0.015), ( 0.20, 0.17, 1.500, 0.014),
        ], mask_c, n=6)

    # Full cranial hair cap + distinct silhouette per ninja
    m.lathe([
        (1.585, 0.302, 0.258, -0.008),
        (1.735, 0.306, 0.264, -0.008),
        (1.865, 0.262, 0.228, -0.008),
        (1.945, 0.130, 0.115, -0.008),
    ], hair_c, n=18)

    if style == "spiky_shinobi":
        # Forehead cloth headband w/ steel hachigane plate + trailing tie ribbons + spiky dark-blue hair!
        m.lathe([(1.645, 0.312, 0.270, -0.006), (1.705, 0.312, 0.270, -0.006)], spec["accent"], n=18)
        m.rbox(0.0, 0.270, 1.675, 0.19, 0.026, 0.056, C_SILVER, bevel=0.005)
        for s in (-1, 1):
            m.strand([(0.0, -0.27, 1.67, 0.018), (s * 0.10, -0.35, 1.58, 0.016), (s * 0.16, -0.44, 1.45, 0.008)],
                     spec["accent"], n=6)
        for k in range(7):
            a = -0.95 + k * 0.32
            m.rbox(sin(a) * 0.20, cos(a) * 0.16 - 0.02, 1.88 + 0.08 * (1 - abs(a) * 0.4),
                   0.065, 0.075, 0.16, hair_c, bevel=0.015, rot=(radians(-18), radians(a * 28), 0.0))
        m.rbox(0.0, -0.10, 1.96, 0.09, 0.14, 0.18, hair_c, bevel=0.020, rot=(radians(-35), 0.0, 0.0))

    elif style == "kunoichi_ponytail":
        # Headband + gold lotus clip + long flowing auburn ponytail & side face-framing bangs!
        m.lathe([(1.645, 0.310, 0.268, -0.006), (1.695, 0.310, 0.268, -0.006)], spec["accent"], n=18)
        m.oval(0.0, 0.276, 1.67, 0.032, 0.018, 0.032, C_GOLD, n=8, m=4)
        for s in (-1, 1):
            m.oval(s * 0.11, 0.23, 1.64, 0.092, 0.042, 0.046, hair_c, tilt=(0.14, s * -0.26, 0.0), n=8, m=4)
            m.oval(s * 0.27, 0.06, 1.54, 0.048, 0.070, 0.115, hair_c, tilt=(0.0, s * 0.12, 0.0), n=8, m=4)
        m.oval(0.0, -0.28, 1.66, 0.042, 0.042, 0.042, C_GOLD, n=8, m=4)
        m.strand([(0.0, -0.29, 1.65, 0.055), (0.0, -0.37, 1.50, 0.076), (0.0, -0.43, 1.31, 0.058), (0.0, -0.46, 1.15, 0.024)],
                 hair_c, n=9)

    elif style == "roningasa":
        # Tilted-back wide conical woven Kasa hat (raised cleanly clear of top hair cap!)
        k_rows = []
        tilt_m = Euler((radians(-22), 0.0, 0.0), "XYZ").to_matrix()
        center = Vector((0.0, -0.05, 1.895))
        for ring_r, dz in ((0.015, 0.24), (0.16, 0.17), (0.34, 0.09), (0.54, -0.01), (0.56, -0.03)):
            k_rows.append([
                tuple(center + tilt_m @ Vector((ring_r * cos(i * tau / 18), ring_r * sin(i * tau / 18), dz)))
                for i in range(18)
            ])
        m.surface(k_rows, C_STRAW, closed=True, caps=True)
        # Gold finial cap & woven bamboo rim band + ninja goatee & mustache
        top_pt = center + tilt_m @ Vector((0.0, 0.0, 0.24))
        m.oval(top_pt.x, top_pt.y, top_pt.z, 0.05, 0.05, 0.03, C_GOLD, tilt=(radians(-24), 0.0, 0.0), n=10, m=4)
        m.lathe([(1.31, 0.048, 0.044, 0.19, 0.0), (1.37, 0.056, 0.048, 0.19, 0.0)], hair_c, n=10)
        for s in (-1, 1):
            m.strand([(0.0, 0.252, 1.47, 0.012), (s * 0.055, 0.245, 1.46, 0.014), (s * 0.095, 0.220, 1.44, 0.008)],
                     hair_c, n=6)

    elif style == "kitsune_mask":
        # Temple-angled golden/ivory Kitsune Fox Mask perched jauntily on upper-right brow!
        for s in (-1, 1):
            m.oval(s * 0.10, 0.23, 1.64, 0.088, 0.042, 0.046, hair_c, tilt=(0.12, s * -0.22, 0.0), n=8, m=4)
            m.strand([(s * 0.27, 0.04, 1.56, 0.044), (s * 0.29, 0.07, 1.40, 0.038), (s * 0.26, 0.10, 1.25, 0.024)],
                     hair_c, n=7)
            m.oval(s * 0.26, 0.10, 1.24, 0.028, 0.028, 0.028, C_GOLD, n=6, m=4)
        # Headband + perched Kitsune Fox Mask on left-temple/forehead (+X)
        m.lathe([(1.645, 0.308, 0.266, -0.006), (1.690, 0.308, 0.266, -0.006)], spec["accent"], n=18)
        m_rot = (radians(-22), radians(16), radians(-34))
        mx, my, mz = 0.20, 0.21, 1.80
        m.rbox(mx, my, mz, 0.20, 0.055, 0.20, C_WHITE, bevel=0.028, rot=m_rot)
        for es in (-1, 1):
            # Twin pointed fox ears + crimson eye streaks on fox mask
            m.rbox(mx + es * 0.075, my - 0.01, mz + 0.12, 0.055, 0.026, 0.095, C_WHITE, bevel=0.010, rot=m_rot)
            m.rbox(mx + es * 0.075, my + 0.005, mz + 0.12, 0.030, 0.016, 0.060, C_CRIMSON_SATIN, bevel=0.004, rot=m_rot)
            m.rbox(mx + es * 0.048, my + 0.025, mz + 0.02, 0.045, 0.014, 0.018, C_CRIMSON_SATIN, bevel=0.002, rot=m_rot)
        m.oval(mx + 0.02, my + 0.035, mz - 0.045, 0.018, 0.016, 0.018, C_CRIMSON_SATIN, n=6, m=4)


def add_ninja_body(m, spec):
    """Build sleek layered shinobi tunic, quilted shoulder pads, obi belt, kote bracers & tabi boots."""
    pri, sec, trim = spec["primary"], spec["secondary"], spec["trim"]
    accent = spec["accent"]

    # Torso: Fitted crossed V-collar shinobi gi & armor chest panel (Chest)
    m.set_weights({"Chest": 1.0})
    m.lathe([
        (0.798, 0.198, 0.152, 0.0), (0.890, 0.184, 0.142, 0.006),
        (1.060, 0.224, 0.174, 0.012), (1.210, 0.240, 0.182, 0.008),
        (1.300, 0.205, 0.156, 0.0), (1.355, 0.122, 0.112, 0.0),
    ], pri, n=18)
    # Crossed Kimono/Shinobi lapels + armored chest chestplate plate
    for s in (-1, 1):
        m.rbox(s * 0.055, 0.176, 1.18, 0.085, 0.026, 0.26, accent, bevel=0.006, rot=(0.0, radians(28 * s), 0.0))
    m.rbox(0.0, 0.184, 1.11, 0.24, 0.045, 0.20, sec, bevel=0.018)
    m.rbox(0.0, 0.216, 1.11, 0.06, 0.016, 0.14, trim, bevel=0.004)
    # Optional flowing neck scarf sweeping over LEFT (-X) side cleanly clear of back scabbard mouth!
    if spec.get("scarf"):
        m.lathe([(1.275, 0.165, 0.152, -0.005), (1.345, 0.156, 0.144, -0.005)], accent, n=16)
        m.strand([
            (-0.10, -0.14, 1.29, 0.042),
            (-0.17, -0.25, 1.16, 0.048),
            (-0.24, -0.38, 0.96, 0.040),
            (-0.28, -0.50, 0.78, 0.022),
        ], accent, n=8)
    # Shoulder leather baldric strap nested flush beneath chestplate emblem & over back scabbard
    m.strand([
        (-0.14,  0.160, 1.27, 0.018),
        ( 0.00,  0.172, 1.08, 0.018),
        ( 0.15,  0.155, 0.88, 0.018),
        ( 0.17, -0.155, 0.86, 0.020),
        ( 0.00, -0.185, 1.07, 0.022),
        (-0.14, -0.165, 1.27, 0.020),
    ], C_LEATHER_DARK, n=6)

    # Obi Sash Waist Belt & Split Hakama Shinobi Flaps (Hips)
    m.set_weights({"Hips": 1.0})
    m.lathe([(0.720, 0.208, 0.160, 0.002), (0.810, 0.202, 0.156, 0.004)], pri, n=18)
    m.lathe([(0.775, 0.218, 0.168, 0.004), (0.855, 0.218, 0.168, 0.004)], accent, n=18)
    m.lathe([(0.805, 0.224, 0.174, 0.004), (0.828, 0.224, 0.174, 0.004)], trim, n=18)
    # Split front/rear tunic flaps + hip kunai pouch on right hip!
    m.rbox(0.0,  0.165, 0.680, 0.165, 0.026, 0.24, sec, bevel=0.008, rot=(radians(-6), 0.0, 0.0))
    m.rbox(0.0, -0.165, 0.680, 0.210, 0.026, 0.24, pri, bevel=0.008, rot=(radians(6), 0.0, 0.0))
    m.rbox(-0.215, -0.02, 0.775, 0.065, 0.095, 0.12, C_LEATHER, bevel=0.010)
    m.rbox(-0.225, -0.02, 0.815, 0.055, 0.085, 0.032, trim, bevel=0.004)

    # Limbs: Quilted Shoulder Pads, Wrapped Forearm Kote, Hakama Thighs, Gaiters & Tabi Boots
    for s, tag in ((1, "L"), (-1, "R")):
        m.set_weights({f"Arm_{tag}": 1.0})
        sx, sy, sz = 0.214 * s, 0.0, 1.222
        m.lathe([(sz + 0.032, 0.048, 0.052, 0.0, sx), (sz - 0.040, 0.080, 0.084, 0.0, sx),
                 (sz - 0.160, 0.072, 0.076, -0.006, sx), (0.952, 0.066, 0.070, -0.012, sx)], pri, n=14)
        # Compact lamellar shinobi shoulder guard (sode)
        m.rbox(sx + s * 0.042, 0.0, sz + 0.012, 0.115, 0.155, 0.088, sec, bevel=0.014,
               rot=(0.0, radians(18 * s), 0.0))
        m.rbox(sx + s * 0.048, 0.0, sz - 0.024, 0.110, 0.145, 0.020, trim, bevel=0.004,
               rot=(0.0, radians(18 * s), 0.0))

        m.set_weights({f"Hand_{tag}": 1.0})
        ex, ey, ez = 0.214 * s, -0.012, 0.952
        m.lathe([(ez + 0.012, 0.066, 0.068, ey, ex), (0.840, 0.068, 0.070, ey * 0.5, ex),
                 (0.740, 0.060, 0.062, 0.0, ex)], C_LEATHER_DARK, n=14)
        # Armored Kote forearm guard plate & wrapped wrist bandages
        m.rbox(ex + s * 0.046, 0.0, 0.855, 0.038, 0.078, 0.175, sec, bevel=0.008)
        m.lathe([(0.735, 0.062, 0.064, 0.0, ex), (0.768, 0.066, 0.068, 0.0, ex)], accent, n=14)
        # Wrapped shinobi fist (dark fingerless tekko + exposed skin fingers/thumb)
        fx, fy, fz = ex, 0.0, 0.702
        m.oval(fx, fy, fz, 0.050, 0.054, 0.066, C_INK, n=10, m=5)
        m.rbox(fx + s * 0.024, fy + 0.005, fz + 0.006, 0.030, 0.068, 0.074, sec, bevel=0.006)
        m.oval(fx + s * 0.005, fy + 0.044, fz - 0.006, 0.040, 0.024, 0.048, spec["skin"], n=8, m=4)
        m.oval(fx - s * 0.036, fy + 0.030, fz + 0.024, 0.022, 0.028, 0.032, spec["skin"],
               tilt=(radians(20), radians(-25 * s), 0.0), n=8, m=4)

        m.set_weights({f"Thigh_{tag}": 1.0})
        tx = 0.094 * s
        # Slightly fuller tapered hakama shinobi trousers tucking cleanly into kyahan shin wraps!
        m.lathe([(0.840, 0.108, 0.124, 0.0, tx), (0.675, 0.114, 0.126, 0.004, tx),
                 (0.540, 0.104, 0.114, 0.008, tx), (0.438, 0.088, 0.094, 0.012, tx)], pri, n=14)

        m.set_weights({f"Calf_{tag}": 1.0})
        kx, ky, kz = tx, 0.012, 0.438
        m.lathe([(0.455, 0.088, 0.092, ky, kx), (0.285, 0.084, 0.088, ky * 0.5, kx),
                 (0.110, 0.074, 0.078, 0.0, kx)], C_LEATHER_DARK, n=14)
        # Wrapped crisscross shin bands + front shin armor splint + split-toe ninja tabi boots!
        for b_z in (0.39, 0.29, 0.19):
            m.lathe([(b_z, 0.086, 0.090, ky * 0.4, kx), (b_z + 0.024, 0.086, 0.090, ky * 0.4, kx)], accent, n=14)
        m.rbox(kx, 0.054, 0.285, 0.096, 0.048, 0.24, sec, bevel=0.014)
        m.lathe([(0.000, 0.088, 0.146, 0.046, kx), (0.042, 0.090, 0.148, 0.048, kx),
                 (0.105, 0.078, 0.112, 0.036, kx)], C_INK, n=14)


def build_katana_or_wakizashi(coll, name, handle_c, guard_c, blade_len=0.84, hilt_len=0.22):
    """Build authentic curved Japanese Katana or shorter Wakizashi as a separate mesh prop.
    Centered at grip (0, 0, 0): -Z = pommel kashira, +Z = tsuba guard & curved blade tip.
    """
    m = MeshRigBuilder()
    m.set_weights({})
    h_back = -hilt_len * 0.52
    h_front = hilt_len * 0.48

    # Oval wrapped tsuka hilt + kashira butt cap
    m.lathe([
        (h_back, 0.018, 0.025), (0.0, 0.022, 0.029), (h_front, 0.020, 0.027),
    ], handle_c, n=10)
    m.lathe([(h_back - 0.018, 0.018, 0.024), (h_back + 0.005, 0.020, 0.027)], guard_c, n=10)
    # Diamond cord wrap bands along hilt
    for k in range(3):
        zc = h_back + (k + 0.5) * (hilt_len / 3.0)
        m.lathe([(zc - 0.010, 0.023, 0.030), (zc + 0.010, 0.023, 0.030)], C_INK, n=10)

    # Tsuba handguard disc & brass habaki blade collar
    tsuba_z = h_front + 0.010
    r_tsuba = 0.056 if blade_len > 0.65 else 0.044
    m.lathe([(tsuba_z - 0.007, r_tsuba, r_tsuba), (tsuba_z + 0.007, r_tsuba, r_tsuba)], guard_c, n=12)
    m.rbox(0.0, 0.0, tsuba_z + 0.022, 0.018, 0.036, 0.024, C_GOLD, bevel=0.003)

    # Gently curved single-edged Japanese blade (sori curve toward spine -Y, sharp edge +Y)!
    #Wait: build spine along +Y? Let's curve +Y forward edge gracefully backward along Y:
    # Blade runs along +Z; cutting edge sits along +Y (forward edge), mune spine on -Y!
    segs = 7
    edge_rows = []
    spine_rows = []
    for k in range(segs + 1):
        u = k / segs
        z = tsuba_z + 0.030 + u * blade_len
        curve_y = -0.048 * (u ** 1.8) * (blade_len / 0.84)
        width = (0.034 if blade_len > 0.65 else 0.028) * (1.0 - 0.25 * (u ** 2))
        thick = 0.010 if u < 0.85 else 0.004
        # Cross section: sharp edge at +Y, widest bevel at shinogi, flat mune at -Y
        if k == segs:
            # Kissaki point
            edge_rows.append([
                (-0.001, curve_y - 0.002, z + 0.022),
                ( 0.001, curve_y - 0.002, z + 0.022),
                ( 0.000, curve_y + 0.002, z + 0.022),
            ])
        else:
            edge_rows.append([
                (-thick, curve_y - width * 0.45, z),
                ( thick, curve_y - width * 0.45, z),
                ( 0.000, curve_y + width * 0.55, z),
            ])
    m.surface(edge_rows, C_STEEL_BLADE, closed=True, caps=True)
    # Darkened mune spine band along lower 80% of blade
    spine_rows = []
    for k in range(segs):
        u = k / segs
        z = tsuba_z + 0.030 + u * blade_len
        curve_y = -0.048 * (u ** 1.8) * (blade_len / 0.84)
        width = (0.034 if blade_len > 0.65 else 0.028) * (1.0 - 0.25 * (u ** 2))
        spine_rows.append([
            (-0.0105, curve_y - width * 0.48, z),
            ( 0.0105, curve_y - width * 0.48, z),
            ( 0.0105, curve_y - width * 0.20, z),
            (-0.0105, curve_y - width * 0.20, z),
        ])
    m.surface(spine_rows, C_STEEL_SPINE, closed=True, caps=True)
    return m.build_object(name, coll)


def build_scabbard(coll, name, lacquer_c, trim_c, length=0.86, is_back=True):
    """Build curved Saya scabbard centered at mid-mount (0,0,0), mouth (+Z), tip (-Z)."""
    m = MeshRigBuilder()
    m.set_weights({})
    segs = 6
    rows = []
    rx = 0.019 if is_back else 0.016
    ry = 0.030 if is_back else 0.024
    for k in range(segs + 1):
        u = k / segs - 0.5
        z = u * length
        # Matching gentle sori curve
        cy = -0.044 * ((u + 0.5) ** 1.8) * (length / 0.86)
        rows.append([
            (rx * cos(t * tau / 10), cy + ry * sin(t * tau / 10), z)
            for t in range(10)
        ])
    m.surface(rows, lacquer_c, closed=True, caps=True)

    # Gold/Metal Kojiri tip cap & Koiguchi mouth collar + dark scabbard throat opening + Kurikata cord tie!
    tip_y = 0.0
    m.lathe([(-length * 0.5 - 0.015, rx * 0.9, ry * 0.9, 0.0),
             (-length * 0.5 + 0.045, rx * 1.08, ry * 1.08, 0.0)], trim_c, n=10)
    mouth_y = -0.044 * (length / 0.86)
    m.lathe([(length * 0.5 - 0.040, rx * 1.12, ry * 1.12, mouth_y),
             (length * 0.5 + 0.010, rx * 1.14, ry * 1.14, mouth_y)], trim_c, n=10)
    m.lathe([(length * 0.5 + 0.008, rx * 0.65, ry * 0.72, mouth_y),
             (length * 0.5 + 0.014, rx * 0.65, ry * 0.72, mouth_y)], C_INK, n=10)
    # Kurikata cord knot near upper third
    ky = -0.044 * (0.72 ** 1.8) * (length / 0.86)
    m.rbox(0.0, ky + ry * 0.9, length * 0.22, 0.022, 0.024, 0.055, trim_c, bevel=0.004)
    return m.build_object(name, coll)


def attach_world_matrix_to_bone(prop_obj, arm_obj, bone_name, world_pos, world_euler):
    """Attach a prop to any bone using exact rest-pose world transform (zero axis guesswork!)."""
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    pbone = arm_obj.pose.bones[bone_name]
    bone_tail_world = (
        arm_obj.matrix_world
        @ pbone.matrix
        @ Matrix.Translation((0.0, pbone.bone.length, 0.0))
    )
    desired_world = Matrix.Translation(world_pos) @ Euler(world_euler, "XYZ").to_matrix().to_4x4()
    local_mat = bone_tail_world.inverted() @ desired_world
    loc, rot, _ = local_mat.decompose()

    prop_obj.parent = arm_obj
    prop_obj.parent_type = "BONE"
    prop_obj.parent_bone = bone_name
    prop_obj.matrix_parent_inverse = Matrix.Identity(4)
    prop_obj.location = loc
    prop_obj.rotation_euler = rot.to_euler()


def pose_ninja_stance(arm_obj, targets, spec):
    """Frame 1 neutral rest + Frame 24 agile shinobi IK stance (single vs dual blade)."""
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
    pose_id = spec["pose"]
    if pose_id == "shinobi_single":
        # Classic single-katana shinobi guard: wide low stance, Katana poised forward-diagonal, left knife-hand forward
        pb["Hips"].location = (0.0, 0.0, -0.09)
        pb["Hips"].rotation_euler = (radians(8), 0.0, radians(-22))
        pb["Chest"].rotation_euler = (radians(8), 0.0, radians(14))
        pb["Head"].rotation_euler = (radians(-10), 0.0, radians(8))
        targets["IK_Hand_R"].location = (-0.34, 0.34, 0.96)
        targets["IK_Hand_L"].location = ( 0.22, 0.40, 1.02)
        targets["Pole_Elbow_R"].location = (-0.54, -0.24, 0.94)
        targets["Pole_Elbow_L"].location = ( 0.52, -0.18, 0.92)
        targets["IK_Foot_R"].location = (-0.18, -0.18, 0.088)
        targets["IK_Foot_L"].location = ( 0.16,  0.20, 0.088)
        pb["Hand_R"].rotation_mode = "XYZ"
        pb["Hand_R"].rotation_euler = (radians(-12), radians(-10), radians(-14))
    elif pose_id == "kunoichi_single":
        # Agile leaping balance: high rear-poised Katana, crisp forward stealth step
        pb["Hips"].location = (0.0, 0.0, -0.07)
        pb["Hips"].rotation_euler = (radians(6), radians(3), radians(24))
        pb["Chest"].rotation_euler = (radians(8), radians(-3), radians(-14))
        pb["Head"].rotation_euler = (radians(-8), 0.0, radians(-8))
        targets["IK_Hand_R"].location = (-0.42, 0.24, 1.02)
        targets["IK_Hand_L"].location = ( 0.24, 0.38, 1.04)
        targets["Pole_Elbow_R"].location = (-0.56, -0.32, 0.95)
        targets["Pole_Elbow_L"].location = ( 0.52, -0.22, 0.92)
        targets["IK_Foot_R"].location = (-0.15,  0.18, 0.085)
        targets["IK_Foot_L"].location = ( 0.17, -0.16, 0.085)
        pb["Hand_R"].rotation_mode = "XYZ"
        pb["Hand_R"].rotation_euler = (radians(18), radians(-22), radians(-14))
    elif pose_id == "dual_ronin":
        # Dual-blade Cross-Slash Stance: right Katana raised wide, left shorter Wakizashi swept forward-low!
        pb["Hips"].location = (0.0, 0.0, -0.10)
        pb["Hips"].rotation_euler = (radians(9), 0.0, radians(-18))
        pb["Chest"].rotation_euler = (radians(8), 0.0, radians(14))
        pb["Head"].rotation_euler = (radians(-10), 0.0, radians(6))
        targets["IK_Hand_R"].location = (-0.44, 0.28, 1.06)
        targets["IK_Hand_L"].location = ( 0.28, 0.38, 0.92)
        targets["Pole_Elbow_R"].location = (-0.58, -0.26, 0.96)
        targets["Pole_Elbow_L"].location = ( 0.54, -0.22, 0.88)
        targets["IK_Foot_R"].location = (-0.18, -0.16, 0.088)
        targets["IK_Foot_L"].location = ( 0.18,  0.18, 0.088)
        pb["Hand_R"].rotation_mode = "XYZ"
        pb["Hand_R"].rotation_euler = (radians(20), radians(-25), radians(-14))
        pb["Hand_L"].rotation_mode = "XYZ"
        pb["Hand_L"].rotation_euler = (radians(-20), radians(22), radians(12))
    elif pose_id == "dual_kitsune":
        # Twin-blade Kitsune Assassin Stance: crouched poise, Katana high-diagonal & Wakizashi crisp reverse-forward!
        pb["Hips"].location = (0.0, 0.0, -0.08)
        pb["Hips"].rotation_euler = (radians(7), 0.0, radians(18))
        pb["Chest"].rotation_euler = (radians(7), 0.0, radians(-12))
        pb["Head"].rotation_euler = (radians(-8), 0.0, radians(-6))
        targets["IK_Hand_R"].location = (-0.38, 0.34, 1.04)
        targets["IK_Hand_L"].location = ( 0.30, 0.38, 0.96)
        targets["Pole_Elbow_R"].location = (-0.54, -0.26, 0.95)
        targets["Pole_Elbow_L"].location = ( 0.52, -0.22, 0.90)
        targets["IK_Foot_R"].location = (-0.16,  0.16, 0.086)
        targets["IK_Foot_L"].location = ( 0.16, -0.16, 0.086)
        pb["Hand_R"].rotation_mode = "XYZ"
        pb["Hand_R"].rotation_euler = (radians(14), radians(-18), radians(-12))
        pb["Hand_L"].rotation_mode = "XYZ"
        pb["Hand_L"].rotation_euler = (radians(-16), radians(18), radians(16))

    for bname in ("Hips", "Chest", "Head", "Hand_R", "Hand_L"):
        pb[bname].keyframe_insert(data_path="location", frame=24)
        pb[bname].keyframe_insert(data_path="rotation_euler", frame=24)
    for t in targets.values():
        t.keyframe_insert(data_path="location", frame=24)
    scene.frame_set(24)


def build_ninja(spec):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    name = spec["name"]
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)

    arm_obj, targets = build_11bone_ik_armature(coll)
    arm_obj.name = f"{name}_Rig"

    m = MeshRigBuilder()
    add_expressive_face(
        m, skin=spec["skin"], hair=spec["hair"], iris=spec["iris"],
        brow_bangs="none", lashes=spec.get("lashes", False),
    )
    add_ninja_headgear_and_mask(m, spec)
    add_ninja_body(m, spec)

    body_obj = m.build_object(f"{name}_Body", coll, bone_names=BONE_NAMES)
    mod = body_obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm_obj
    body_obj.parent = arm_obj

    export_objs = [arm_obj, body_obj]

    # 1. Larger Katana separate prop -> Hand_R
    katana_obj = build_katana_or_wakizashi(coll, f"{name}_Katana", spec["accent"], spec["trim"],
                                           blade_len=0.84, hilt_len=0.22)
    attach_prop_to_bone(katana_obj, arm_obj, "Hand_R", (-0.015, 0.0, 0.0), (radians(-16), radians(-12), 0.0))
    export_objs.append(katana_obj)

    # 2. Back Scabbard separate object attached to Chest (diagonal across back: top-left shoulder -> lower-right hip)
    back_scab = build_scabbard(coll, f"{name}_Scabbard_Back", spec["lacquer"], spec["trim"],
                               length=0.86, is_back=True)
    attach_world_matrix_to_bone(
        back_scab, arm_obj, "Chest",
        world_pos=(0.01, -0.205, 1.04),
        world_euler=(radians(-6), radians(38), 0.0),
    )
    export_objs.append(back_scab)

    # 3. Dual-blade Ninjas also get shorter Wakizashi -> Hand_L AND Belt-line Scabbard -> Hips!
    if spec["dual"]:
        waki_obj = build_katana_or_wakizashi(coll, f"{name}_Wakizashi", spec["accent"], spec["trim"],
                                             blade_len=0.48, hilt_len=0.16)
        attach_prop_to_bone(waki_obj, arm_obj, "Hand_L", (0.015, 0.0, 0.0), (radians(-16), radians(12), 0.0))
        export_objs.append(waki_obj)

        belt_scab = build_scabbard(coll, f"{name}_Scabbard_Belt", spec["lacquer"], spec["trim"],
                                   length=0.50, is_back=False)
        # Tucked along left obi belt line (+X = left hip) with gold koiguchi mouth forward (+Y) & tip trailing (-Y)!
        attach_world_matrix_to_bone(
            belt_scab, arm_obj, "Hips",
            world_pos=(0.225, -0.02, 0.805),
            world_euler=(radians(-112), radians(6), radians(-8)),
        )
        export_objs.append(belt_scab)

    pose_ninja_stance(arm_obj, targets, spec)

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
    print(f"Built {name}: bones={len(arm_obj.data.bones)}, dual={spec['dual']} -> {glb_path.name}")
    return blend_path


SPECS = [
    {
        "name": "Ninja_Midnight_Shinobi",
        "dual": False,
        "pose": "shinobi_single",
        "head_style": "spiky_shinobi",
        "mask_col": C_NAVY_DARK,
        "skin": "d:edb18c",
        "hair": "d:1b2336",
        "iris": "s:4482b8",
        "primary": C_NAVY_DARK,
        "secondary": C_STEEL_DARK,
        "accent": C_CRIMSON,
        "trim": C_GOLD,
        "lacquer": C_LACQUER_BLACK,
    },
    {
        "name": "Ninja_Crimson_Kunoichi",
        "dual": False,
        "pose": "kunoichi_single",
        "head_style": "kunoichi_ponytail",
        "mask_col": C_CRIMSON,
        "lashes": True,
        "scarf": True,
        "skin": "d:f2b98f",
        "hair": "d:7a2e22",
        "iris": "s:4aa86e",
        "primary": C_CHARCOAL,
        "secondary": C_CRIMSON,
        "accent": C_CRIMSON_SATIN,
        "trim": C_GOLD,
        "lacquer": C_LACQUER_RED,
    },
    {
        "name": "Ninja_Shadow_Ronin",
        "dual": True,
        "pose": "dual_ronin",
        "head_style": "roningasa",
        "mask_col": None,
        "skin": "d:d88e61",
        "hair": "d:544842",
        "iris": "s:c48636",
        "primary": C_SLATE,
        "secondary": C_JADE,
        "accent": C_JADE_SATIN,
        "trim": C_GOLD,
        "lacquer": C_LACQUER_BLACK,
    },
    {
        "name": "Ninja_Moon_Kitsune",
        "dual": True,
        "pose": "dual_kitsune",
        "head_style": "kitsune_mask",
        "mask_col": None,
        "lashes": True,
        "skin": "d:935940",
        "hair": "d:e2e6ef",
        "iris": "s:9d6de8",
        "primary": C_IVORY,
        "secondary": C_VIOLET,
        "accent": C_VIOLET_SATIN,
        "trim": C_GOLD,
        "lacquer": C_LACQUER_PEARL,
    },
]


def render_ninja_showcase(blend_paths):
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

    bk.HERE = HERE
    bpy.context.scene.frame_set(24)
    bpy.context.view_layer.update()
    shoot("ninjas_lineup.png",         ( 0.00,  7.40, 1.65), (0.0, 0.05, 1.02), 38, (1800, 960))
    shoot("ninjas_closeup.png",        ( 0.00,  6.40, 1.52), (0.0, 0.06, 1.22), 42, (1800, 960))
    shoot("ninjas_back_scabbards.png", (-0.50, -6.80, 1.72), (0.0, 0.00, 1.00), 38, (1800, 960))


def main():
    blend_paths = [build_ninja(spec) for spec in SPECS]
    if "--no-renders" not in sys.argv:
        render_ninja_showcase(blend_paths)


if __name__ == "__main__":
    main()
