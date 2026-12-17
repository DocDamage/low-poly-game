"""Rich Story-mode & Avalon interior, facade, and industrial detail helpers for WorldBuilder packs."""

import math
from math import cos, pi, radians, sin, tau
import bpy
import avalon_world_kit as wk
from avalon_world_kit import (
    AMBER, BEACH, BRICK, CANVAS, CHROME, CLAY, CLEAR_GLASS, COAL, COPPER,
    CREAM, FIRE_GLOW, GLASS, GOLD, HEDGE, INK, IRONGREEN, LAMPGLOW, LAWN, LEAF,
    MARIGOLD, NAVY, OCHRE, OLIVE, ORANGE, PALE, PLUM, RED, ROOFGREEN, RUST_RED,
    SAIL, SAND, SEAL, SLATE, SNOW, STEEL, STONE, STRAW, TEAK, TEAL, Builder,
)


def add_plank_floor(m: Builder, cx, cy, z0, w, d, c1=TEAK, c2=CLAY, plank_w=0.45):
    """Hardwood planked floor with staggered board joints matching kings_bedchamber.png & lodge_lobby.png."""
    nx = max(4, int((w - 0.35) / plank_w))
    pw = (w - 0.35) / nx
    cols = (c1, c2, OCHRE)
    for i in range(nx):
        px = cx - (w - 0.35) * 0.5 + (i + 0.5) * pw
        n_seg = 2 if (i % 2 == 0) else 3
        sd = (d - 0.35) / n_seg
        for j in range(n_seg):
            py = cy - (d - 0.35) * 0.5 + (j + 0.5) * sd
            m.box(px, py, z0 + 0.015, pw - 0.025, sd - 0.025, 0.03, cols[(i + j) % 3])


def add_bordered_rug(m: Builder, cx, cy, z0, w=2.6, d=1.8, col=RED, trim=NAVY, fringe=CREAM):
    """Fringed bordered Avalon carpet matching Story & MedievalKingdom interiors."""
    m.box(cx, cy, z0 + 0.032, w, d, 0.022, col)
    m.box(cx, cy, z0 + 0.036, w - 0.24, d - 0.24, 0.022, trim)
    m.box(cx, cy, z0 + 0.040, w - 0.34, d - 0.34, 0.022, col)
    nf = max(5, int(d / 0.16))
    for k in range(nf):
        fy = cy - d * 0.44 + k * (d * 0.88 / max(1, nf - 1))
        for sx in (-1, 1):
            m.box(cx + sx * (w * 0.5 + 0.07), fy, z0 + 0.028, 0.14, 0.05, 0.014, fringe)


def add_fireplace_hearth(m: Builder, x, y, z0, rot_z=0.0):
    """Carved limestone hearth, oak mantelpiece, iron logs & glowing multi-flame fire."""
    cr, sr = cos(rot_z), sin(rot_z)
    def W(lx, ly, lz):
        return (x + lx * cr - ly * sr, y + lx * sr + ly * cr, z0 + lz)
    # Stone apron & fire surround
    for lx, ly, lz, bw, bd, bh, cc in (
        (0.0, -0.10, 0.06, 2.35, 1.05, 0.12, STONE),
        (-0.88, 0.15, 0.90, 0.52, 0.65, 1.56, PALE),
        ( 0.88, 0.15, 0.90, 0.52, 0.65, 1.56, PALE),
        ( 0.0,  0.35, 1.05, 1.35, 0.26, 1.85, STONE),
        ( 0.0,  0.15, 1.52, 2.28, 0.68, 0.34, PALE),
        ( 0.0,  0.12, 1.76, 2.50, 0.78, 0.16, TEAK),
        ( 0.0,  0.20, 0.42, 1.25, 0.40, 0.58, INK),
    ):
        wx, wy, wz = W(lx, ly, lz)
        m.box(wx, wy, wz, bw, bd, bh, cc, tilt_z=rot_z)
    # Logs + glowing yellow/orange fire tongues
    lx0, ly0, lz0 = W(-0.42, 0.02, 0.22)
    lx1, ly1, lz1 = W( 0.42, 0.02, 0.22)
    m.rod((lx0, ly0, lz0), (lx1, ly1, lz1), 0.08, TEAK, 6)
    for fx, fcol, fh in ((-0.26, FIRE_GLOW, 0.38), (0.0, LAMPGLOW, 0.54), (0.26, FIRE_GLOW, 0.40)):
        wx, wy, wz = W(fx, 0.02, 0.22)
        m.cone(wx, wy, wz, 0.16, 0.02, fh, fcol, n=6)


def add_sofa_with_pillows(m: Builder, x, y, z0, wd=2.0, col=NAVY, pillow=AMBER, rot_z=0.0):
    """Lush Story upholstered sofa/armchair with tapered wooden feet & throw pillows."""
    cr, sr = cos(rot_z), sin(rot_z)
    def W(lx, ly, lz):
        return (x + lx * cr - ly * sr, y + lx * sr + ly * cr, z0 + lz)
    for lx, ly, lz, bw, bd, bh, cc in (
        (0.0, 0.0,  0.26, wd, 0.88, 0.28, col),
        (0.0, 0.36, 0.64, wd, 0.22, 0.60, col),
        (-wd * 0.5 + 0.09, 0.0, 0.45, 0.18, 0.90, 0.40, col),
        ( wd * 0.5 - 0.09, 0.0, 0.45, 0.18, 0.90, 0.40, col),
        (0.0, -0.06, 0.46, wd - 0.38, 0.72, 0.16, SAIL if col != NAVY else TEAL),
    ):
        wx, wy, wz = W(lx, ly, lz)
        m.cbox(wx, wy, wz, bw, bd, bh, cc, 0.04) if rot_z == 0.0 else m.box(wx, wy, wz, bw, bd, bh, cc, tilt_z=rot_z)
    if pillow and wd > 1.35:
        for s in (-1, 1):
            wx, wy, wz = W(s * (wd * 0.5 - 0.34), 0.16, 0.70)
            m.box(wx, wy, wz, 0.36, 0.16, 0.34, pillow, tilt_z=rot_z)
    for sx in (-wd * 0.5 + 0.14, wd * 0.5 - 0.14):
        for sy in (-0.34, 0.34):
            wx, wy, wz = W(sx, sy, 0.08)
            m.box(wx, wy, wz, 0.09, 0.09, 0.16, TEAK, tilt_z=rot_z)


def add_packed_bookcase(m: Builder, x, y, z0, w=1.7, h=2.1, rot_z=0.0):
    """Timber bookcase tightly packed with varied multicolored vertical/tilted books."""
    cr, sr = cos(rot_z), sin(rot_z)
    def W(lx, ly, lz):
        return (x + lx * cr - ly * sr, y + lx * sr + ly * cr, z0 + lz)
    for lx, ly, lz, bw, bd, bh, cc in (
        (0.0, 0.14, h * 0.5, w, 0.08, h, TEAK),
        (-w * 0.5 + 0.04, 0.0, h * 0.5, 0.08, 0.36, h, TEAK),
        ( w * 0.5 - 0.04, 0.0, h * 0.5, 0.08, 0.36, h, TEAK),
    ):
        wx, wy, wz = W(lx, ly, lz)
        m.box(wx, wy, wz, bw, bd, bh, cc, tilt_z=rot_z)
    book_cols = (RED, NAVY, GOLD, IRONGREEN, PLUM, TEAL, CREAM, BRICK)
    n_shelves = 4
    for s in range(n_shelves):
        sz = 0.24 + s * ((h - 0.36) / n_shelves)
        wx, wy, wz = W(0.0, 0.0, sz)
        m.box(wx, wy, wz, w - 0.08, 0.34, 0.05, TEAK, tilt_z=rot_z)
        n_b = max(6, int((w - 0.22) / 0.12))
        for b in range(n_b):
            bx_l = -w * 0.5 + 0.15 + b * ((w - 0.30) / n_b)
            bh_b = 0.24 + ((b * 3 + s) % 3) * 0.055
            wx, wy, wz = W(bx_l, -0.02, sz + 0.025 + bh_b * 0.5)
            m.box(wx, wy, wz, 0.09, 0.24, bh_b, book_cols[(b + s * 2) % len(book_cols)], tilt_z=rot_z)


def add_potted_plant(m: Builder, x, y, z0, scale=1.0):
    """Story indoor glazed planter pot with soil & radiating tropical fronds."""
    m.lathe([(z0, 0.22 * scale, 0.22 * scale, y, x),
             (z0 + 0.42 * scale, 0.28 * scale, 0.28 * scale, y, x)], SNOW, 10)
    m.disc(x, y, z0 + 0.40 * scale, 0.25 * scale, 0.04 * scale, CLAY, "z", 8)
    for k in range(7):
        a = k * tau / 7
        m.box(x + cos(a) * 0.24 * scale, y + sin(a) * 0.24 * scale, z0 + 0.62 * scale,
              0.42 * scale, 0.14 * scale, 0.04 * scale, LAWN if k % 2 else HEDGE,
              tilt_y=radians(-28), tilt_z=a)


def add_wall_painting(m: Builder, x, y, z0, facing="-y", w=0.95, h=0.75, accent=RED):
    """Framed Avalon portrait/landscape artwork hung along an interior wall."""
    rot_z = 0.0 if facing == "-y" else (pi if facing == "+y" else (pi * 0.5 if facing == "+x" else -pi * 0.5))
    cr, sr = cos(rot_z), sin(rot_z)
    m.box(x, y, z0, w, 0.06, h, TEAK, tilt_z=rot_z)
    wx, wy = x + 0.03 * sr, y - 0.03 * cr
    m.box(wx, wy, z0, w - 0.14, 0.04, h - 0.14, CREAM, tilt_z=rot_z)
    m.box(wx + 0.015 * sr, wy - 0.015 * cr, z0 - 0.06, w * 0.45, 0.03, h * 0.42, accent, tilt_z=rot_z)
    m.ball(wx + 0.02 * sr, wy - 0.02 * cr, z0 + 0.14, 0.10, GOLD, 6, 4)


def add_pendant_saucer_lamp(mr: Builder, x, y, z_ceil, drop=0.85, r=0.42):
    """Illuminated brass saucer ceiling fixture (used in *_Roof) matching Story rooms."""
    mr.rod((x, y, z_ceil), (x, y, z_ceil - drop), 0.028, GOLD, 6)
    mr.disc(x, y, z_ceil - drop, r, 0.06, GOLD, "z", 12)
    mr.disc(x, y, z_ceil - drop - 0.03, r * 0.82, 0.05, LAMPGLOW, "z", 12)


def add_chandelier(mr: Builder, x, y, z_ceil, drop=1.1, r=1.05):
    """Two-tier golden ring chandelier with warm candle bulbs matching great_hall.png."""
    mr.rod((x, y, z_ceil), (x, y, z_ceil - drop), 0.04, GOLD, 6)
    mr.lathe([(z_ceil - drop - 0.06, r, r, y, x), (z_ceil - drop + 0.04, r, r, y, x)], GOLD, 14)
    for k in range(8):
        a = k * tau / 8
        bx, by = x + r * cos(a), y + r * sin(a)
        mr.rod((x, y, z_ceil - drop + 0.18), (bx, by, z_ceil - drop), 0.022, GOLD, 5)
        mr.ball(bx, by, z_ceil - drop + 0.10, 0.085, LAMPGLOW, 6, 4)


def add_half_timber_frame(m: Builder, p0, p1, z0, H, wood=TEAK, side_out=True):
    """Exposed Story/Medieval half-timber vertical studs, lintel & diagonal braces on plaster walls."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    ang = math.atan2(dy, dx)
    ux, uy = dx / L, dy / L
    # outward normal = (uy, -ux)
    nx, ny = (uy * 0.12, -ux * 0.12) if side_out else (-uy * 0.12, ux * 0.12)
    for f_s in (0.04, 0.96):
        cx = p0[0] + ux * (L * f_s) + nx
        cy = p0[1] + uy * (L * f_s) + ny
        m.box(cx, cy, z0 + H * 0.5, 0.16, 0.10, H, wood, tilt_z=ang)
    m.box((p0[0] + p1[0]) * 0.5 + nx, (p0[1] + p1[1]) * 0.5 + ny, z0 + H - 0.10, L, 0.12, 0.16, wood, tilt_z=ang)
    m.box((p0[0] + p1[0]) * 0.5 + nx, (p0[1] + p1[1]) * 0.5 + ny, z0 + 0.10,     L, 0.12, 0.16, wood, tilt_z=ang)


def add_dining_setting(m: Builder, x, y, z0, w=2.2, d=1.0, cloth=CREAM, rot_z=0.0):
    """Oak table with draped linen tablecloth, plates, chalices & roast platters."""
    cr, sr = cos(rot_z), sin(rot_z)
    def W(lx, ly, lz):
        return (x + lx * cr - ly * sr, y + lx * sr + ly * cr, z0 + lz)
    m.box(x, y, z0 + 0.74, w, d, 0.09, cloth or TEAK, tilt_z=rot_z)
    if cloth:
        m.box(x, y, z0 + 0.62, w - 0.04, d - 0.04, 0.24, cloth, tilt_z=rot_z)
    for sx in (-w * 0.44, w * 0.44):
        for sy in (-d * 0.42, d * 0.42):
            wx, wy, wz = W(sx, sy, 0.36)
            m.box(wx, wy, wz, 0.08, 0.08, 0.72, TEAK, tilt_z=rot_z)
    for px_l in (-w * 0.30, 0.0, w * 0.30):
        wx, wy, wz = W(px_l, 0.0, 0.80)
        m.disc(wx, wy, wz, 0.18, 0.03, GOLD, "z", 8)
        m.ball(wx + 0.05 * cr, wy + 0.05 * sr, wz + 0.06, 0.075, RED if px_l == 0 else AMBER, 6, 4)


def place_cast_crowd_figures(coll, spots, tag="Crowd"):
    """Lightweight grounded Avalon townsfolk/workers for bustling plazas, bleachers & workstations."""
    b = Builder()
    skin_cols = ("f2b98f", "d88e61", "935940", "ffc99c", "bf7651")
    coat_cols = (NAVY, RED, TEAL, MARIGOLD, PLUM, IRONGREEN, RUST_RED, ORANGE)
    for idx, (x, y, z, rot_z, seated) in enumerate(spots):
        sk = skin_cols[idx % len(skin_cols)]
        cc = coat_cols[idx % len(coat_cols)]
        pc = (INK, COAL, TEAK, NAVY)[idx % 4]
        hc = ("1c1a1c", "5c3c28", "b8b4ad", "8a3f28")[idx % 4]
        cr, sr = cos(rot_z), sin(rot_z)
        z_hip = z + (0.48 if seated else 0.72)
        if seated:
            for sx in (-0.12, 0.12):
                b.box(x + sx * cr - 0.14 * sr, y + sx * sr + 0.14 * cr, z_hip, 0.15, 0.36, 0.14, pc, tilt_z=rot_z)
                b.box(x + sx * cr - 0.28 * sr, y + sx * sr + 0.28 * cr, z + 0.24, 0.14, 0.14, 0.42, pc, tilt_z=rot_z)
        else:
            for sx in (-0.12, 0.12):
                b.box(x + sx * cr, y + sx * sr, z + 0.36, 0.15, 0.16, 0.72, pc, tilt_z=rot_z)
        b.cbox(x, y, z_hip + 0.28, 0.42, 0.28, 0.48, cc, 0.05)
        b.cbox(x, y, z_hip + 0.72, 0.38, 0.36, 0.36, sk, 0.07)
        b.cbox(x - 0.03 * sr, y + 0.03 * cr, z_hip + 0.86, 0.40, 0.38, 0.18, hc, 0.04)
    ob = b.build_mesh(tag, coll)
    wk.avalon_paint([ob], tag=tag)
    return ob
