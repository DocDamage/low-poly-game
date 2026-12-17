"""Avalon-style Destructible Combat Robots, Customization Parts & League Cast (Blender 5.3).

Exports:
  RobotBattleArena_Bots_And_Cast.blend
  RobotBattleArena_Bots_And_Cast.glb
Renders:
  bots_custom_lineup.png
  bots_cast.png
"""

import math
import sys
from math import cos, pi, radians, sin, tau
from pathlib import Path

import bpy

BLENDER_ROOT = Path(__file__).resolve().parents[1]
if str(BLENDER_ROOT) not in sys.path:
    sys.path.insert(0, str(BLENDER_ROOT))

import avalon_world_kit as wk
from avalon_world_kit import (
    AMBER, BLACK, BRICK, CANVAS, CHROME, CLAY, CLEAR_GLASS, COAL, COAT, COPPER,
    CREAM, FIRE_GLOW, GLASS, GLOW, GOLD, HAIR, INK, IRIS, IRONGREEN, JUMPSUIT,
    KNIT, LAMPGLOW, LEAF, MARIGOLD, MOSS, NAVY, OCHRE, OLIVE, ORANGE, PANTS,
    PLUM, RED, RUST, RUST_RED, SAFELIGHT, SAGE, SAIL, SAND, SEAL, SKIN, SLATE,
    SNOW, STEEL, STONE, STRAW, TEAK, TEAL, TIRE, TRIM, Builder, Piece,
    avalon_paint, clean_export_glb, family, fresh, npcs,
)

HERE = wk.kit.HERE = Path(__file__).resolve().parent
CYAN_GLOW = "4ef0ff"


def build_bot_wheel(name, coll, parent, at, r=0.18, w=0.14, rim_col=GOLD, treads=10):
    """Compact high-grip vulcanized combat drive wheel."""
    m = Builder()
    hw = w * 0.5
    m.surface([[(x, rr * cos(t * tau / 14), rr * sin(t * tau / 14)) for t in range(14)]
               for x, rr in ((-hw, r * 0.88), (-hw * 0.7, r), (hw * 0.7, r), (hw, r * 0.88))], TIRE)
    for k in range(treads):
        a = k * tau / treads
        m.box(0.0, r * cos(a), r * sin(a), w * 0.90, 0.04, 0.03, TIRE, tilt_x=a)
    for sx in (-1, 1):
        m.disc(sx * (hw + 0.008), 0.0, 0.0, r * 0.56, 0.025, rim_col, "x", 12)
        m.disc(sx * (hw + 0.015), 0.0, 0.0, r * 0.24, 0.035, CHROME, "x", 10)
    w_ob = m.build_mesh(name, coll)
    w_ob.parent = parent
    w_ob.location = at
    return w_ob


def build_combat_bot(name, coll, origin, yaw=0.0, variant="spinner",
                     body_col=TEAL, trim_col=CHROME, accent_col=ORANGE, glow_col=CYAN_GLOW):
    """Build a modular combat robot with internal LiPo/motors and detachable *_Weapon + *_Armor_L/R."""
    p = Piece(name, coll)
    m = p.m

    # 1. CNC Aluminum Internal Chassis & Exposed Internals (visible when armor plates detach!)
    m.cbox(0.0, 0.0, 0.16, 1.18, 1.48, 0.16, STEEL, 0.04)
    # Internal LiPo Battery Pack + Dual Brushless Drive Motors + Glowing Telemetry Core
    m.box(0.0, -0.18, 0.29, 0.54, 0.42, 0.14, CYAN_GLOW if glow_col == CYAN_GLOW else ORANGE)
    m.box(0.0, -0.18, 0.37, 0.56, 0.44, 0.03, INK)
    for sx in (-0.42, 0.42):
        for my in (-0.36, 0.34):
            m.lathe([(0.12, 0.11, 0.11, my, sx), (0.30, 0.11, 0.11, my, sx)], COPPER, 10)
    # Angled Front Titanium Wedge Ramp (+Y is front!)
    m.surface([
        [(-0.62, 0.72, 0.04), (0.62, 0.72, 0.04), (0.62, 0.35, 0.26), (-0.62, 0.35, 0.26)],
        [(-0.62, 0.72, 0.08), (0.62, 0.72, 0.08), (0.62, 0.35, 0.30), (-0.62, 0.35, 0.30)],
    ], body_col)
    # Hinged Front Wedgelets (3 serrated ground-scraping forks)
    for fx in (-0.38, 0.0, 0.38):
        m.box(fx, 0.88, 0.055, 0.18, 0.34, 0.05, trim_col, tilt_x=radians(10))

    # Top Armored Deck Shell + Neon Status Indicator Light + Name Badge
    m.cbox(0.0, -0.15, 0.35, 1.10, 1.05, 0.12, body_col, 0.04)
    m.box(0.0, -0.58, 0.42, 0.68, 0.10, 0.05, glow_col)
    p.t.text(name.replace("Bot_", "").upper()[:10], 0.0, -0.76, 0.22, 0.11, SNOW, "-y", fit=0.95)

    body = p.done()
    body.location = origin
    body.rotation_euler.z = yaw

    # 2. Detachable Left & Right Destructible Armor Skirts (*_Armor_L, *_Armor_R)
    for side_tag, sx in (("L", -1), ("R", 1)):
        am = Builder()
        am.cbox(0.0, 0.0, 0.0, 0.12, 1.44, 0.32, accent_col if side_tag == "L" else body_col, 0.03)
        for bz in (-0.08, 0.08):
            for by in (-0.48, 0.0, 0.48):
                am.ball(sx * 0.065, by, bz, 0.025, CHROME, 6, 4)
        a_ob = am.build_mesh(f"{name}_Armor_{side_tag}", coll)
        a_ob.parent = body
        a_ob.location = (sx * 0.72, -0.04, 0.22)

    # 3. Separately Parented Primary Weapon Assembly (*_Weapon)
    wm = Builder()
    w_loc = (0.0, 0.35, 0.44)
    if variant == "spinner":
        # Massive horizontal kinetic bar spinner on central turret shaft
        wm.lathe([(0.0, 0.16, 0.16, 0.0, 0.0), (0.14, 0.14, 0.14, 0.0, 0.0)], STEEL, 12)
        wm.cbox(0.0, 0.0, 0.12, 1.62, 0.22, 0.09, CHROME, 0.02)
        for sx in (-0.76, 0.76):
            wm.box(sx, sx * 0.08, 0.12, 0.18, 0.28, 0.11, ORANGE)
        w_loc = (0.0, 0.32, 0.42)
    elif variant == "hammer":
        # Overhead pneumatic forging hammer piston + spiked steel head
        wm.box(0.0, 0.0, 0.16, 0.24, 0.28, 0.26, COAL)
        wm.rod((0.0, 0.0, 0.22), (0.0, 0.85, 0.56), 0.055, CHROME, 8)
        wm.cbox(0.0, 0.92, 0.58, 0.34, 0.42, 0.26, GOLD, 0.04)
        wm.cone(0.0, 0.92, 0.38, 0.11, 0.015, 0.24, ORANGE, n=6)
        w_loc = (0.0, -0.10, 0.38)
    elif variant == "saw":
        # Overhead articulated hydraulic jaw + spinning toothed circular saw arm
        wm.box(0.0, 0.0, 0.12, 0.32, 0.32, 0.20, INK)
        wm.rod((0.0, 0.0, 0.18), (0.0, 0.65, 0.46), 0.05, AMBER, 6)
        wm.disc(0.0, 0.72, 0.46, 0.42, 0.05, STEEL, "x", 18)
        for t in range(12):
            ang = t * tau / 12
            wm.box(0.0, 0.72 + 0.43 * cos(ang), 0.46 + 0.43 * sin(ang), 0.06, 0.09, 0.06, FIRE_GLOW, tilt_x=ang)
        # Dual clamping side pincers
        for sx in (-0.36, 0.36):
            wm.rod((sx, 0.25, 0.02), (sx * 0.72, 0.88, -0.14), 0.045, STEEL, 6)
        w_loc = (0.0, 0.05, 0.40)
    elif variant == "flipper":
        # Wide pneumatic CO2 wedge flipper plate
        wm.surface([
            [(-0.52, -0.45, 0.0), (0.52, -0.45, 0.0), (0.46, 0.62, -0.26), (-0.46, 0.62, -0.26)],
            [(-0.52, -0.45, 0.08), (0.52, -0.45, 0.08), (0.46, 0.62, -0.20), (-0.46, 0.62, -0.20)],
        ], accent_col)
        wm.rod((0.0, -0.38, -0.05), (0.0, 0.20, -0.16), 0.06, CHROME, 8)
        w_loc = (0.0, 0.38, 0.34)
    else:  # "drum"
        # High-RPM heavy toothed vertical drum beater at front snout
        wm.rod((-0.52, 0.0, 0.0), (0.52, 0.0, 0.0), 0.06, INK, 8)
        wm.surface([[(x, 0.24 * cos(t * tau / 14), 0.24 * sin(t * tau / 14)) for t in range(14)]
                    for x in (-0.44, 0.44)], COPPER)
        for sx in (-0.28, 0.0, 0.28):
            for ang in (0.0, pi * 0.5, pi, 1.5 * pi):
                wm.box(sx, 0.25 * cos(ang), 0.25 * sin(ang), 0.14, 0.09, 0.07, GOLD, tilt_x=ang)
        w_loc = (0.0, 0.78, 0.24)

    w_ob = wm.build_mesh(f"{name}_Weapon", coll)
    w_ob.parent = body
    w_ob.location = w_loc

    # 4. 4 Armored Drive Wheels tucked cleanly inside wheel arches
    for wtag, sx, sy in (("FL", -1, 1), ("FR", 1, 1), ("RL", -1, -1), ("RR", 1, -1)):
        w_m = build_bot_wheel(f"{name}_Wheel_{wtag}", coll, body, (sx * 0.56, sy * 0.44, 0.18), r=0.18, w=0.14, rim_col=accent_col)
        if sx < 0:
            w_m.rotation_euler.z = pi

    avalon_paint(family(body), tag=name, emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, FIRE_GLOW, glow_col))
    return body


def build_bot_customization_rack(coll, origin, yaw=0.0):
    """Modular pit workshop rack holding swappable weapons, armor plates, wheels & LiPo charger."""
    p = Piece("Bot_Customization_Rack", coll)
    m = p.m
    m.box(0.0, 0.0, 0.05, 5.4, 1.6, 0.10, SLATE)
    # Steel A-frame weapon gantry
    for sx in (-2.4, 0.0, 2.4):
        m.rod((sx, -0.55, 0.10), (sx, 0.0, 1.65), 0.04, INK, 6)
        m.rod((sx,  0.55, 0.10), (sx, 0.0, 1.65), 0.04, INK, 6)
    m.rod((-2.5, 0.0, 1.65), (2.5, 0.0, 1.65), 0.04, AMBER, 6)
    m.box(0.0, 0.10, 0.62, 5.0, 0.90, 0.08, TEAK)
    # Swappable Bar Spinner, Toothed Saw Blade, Vertical Drum, CO2 Flipper & Bolted Armor Plates
    m.cbox(-1.6, 0.10, 0.78, 1.35, 0.18, 0.08, CHROME, 0.02)
    m.disc(-0.3, 0.25, 1.05, 0.36, 0.05, STEEL, "y", 16)
    m.surface([[(x, 0.10 + 0.18 * cos(t * tau / 12), 0.86 + 0.18 * sin(t * tau / 12)) for t in range(12)]
               for x in (0.45, 1.15)], COPPER)
    m.box(1.9, 0.10, 0.76, 0.78, 0.65, 0.10, PLUM, tilt_x=radians(-15))
    # Explosion-proof LiPo Battery Charging Case (on left corner)
    m.cbox(-2.1, -0.45, 0.88, 0.56, 0.42, 0.38, ORANGE, 0.03)
    m.box(-2.1, -0.68, 0.92, 0.34, 0.04, 0.14, CYAN_GLOW)
    p.t.text("BOT CUSTOMIZATION BAY", 0.0, -0.82, 0.14, 0.18, GOLD, "-y", fit=4.4)

    ob = p.done()
    ob.location = origin
    ob.rotation_euler.z = yaw
    for i, rc in enumerate((GOLD, TEAL, RED, CYAN_GLOW)):
        wm = build_bot_wheel(f"Custom_BotWheel_{i+1}", coll, ob, (0.3 + i * 0.55, -0.52, 0.24), r=0.19, w=0.15, rim_col=rc)
        wm.rotation_euler.z = radians(90)
    avalon_paint(family(ob), tag="BotRack", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    return ob


def build_wreckage_debris(coll, origin):
    """Sheared armor plates, broken spinner bar & scorched chassis debris props."""
    p = Piece("Bot_Wreckage_Debris", coll)
    m = p.m
    m.box(-1.1, 0.0, 0.06, 0.85, 0.32, 0.08, TEAL, tilt_z=0.35)
    m.box( 0.0, 0.2, 0.09, 1.15, 0.18, 0.07, CHROME, tilt_z=-0.48)
    m.box( 1.2, -0.1, 0.12, 0.65, 0.58, 0.18, COAL, tilt_z=0.22)
    m.box( 1.25, -0.12, 0.24, 0.28, 0.20, 0.06, FIRE_GLOW)
    ob = p.done()
    ob.location = origin
    avalon_paint(family(ob), tag="Wreckage", emissive_hexes=wk.kit.EMISSIVE + (FIRE_GLOW,))
    return ob


def build_robot_league_cast(coll, origin=(0.0, 0.0, 0.0)):
    """Build 10 expressive Robot League captains, RF operators, judges, safety tech & host."""
    cast_defs = [
        # Row 1: Five Team Captains carrying RF Controllers & Team Gear (facing -Y)
        ("Cast_Capt_Cobalt",  (-4.8, 0.4),  pi, dict(outfit="hivis",   coat=TEAL,      pants=INK,    trim=CHROME,   skin="ffc99c", hair="2c201b", hat="cap",    glasses="goggles", prop="controller")),
        ("Cast_Capt_Inferno", (-2.4, 0.4),  pi, dict(outfit="blazer",  coat=RED,       pants=COAL,   trim=GOLD,     skin="d88e61", hair="1b1a1c", hat="none",   glasses="goggles", prop="wrench")),
        ("Cast_Capt_SawJaw",  ( 0.0, 0.4),  pi, dict(outfit="apron",   coat=AMBER,     pants=NAVY,   trim=INK,      skin="e7a777", hair="5c3c28", hat="beanie", beard="full",      prop="controller")),
        ("Cast_Capt_Flipper", ( 2.4, 0.4),  pi, dict(outfit="cardigan",coat=PLUM,      pants=INK,    trim=CYAN_GLOW,skin="f2b98f", hair="b64b2e", hat="none",   prop="controller")),
        ("Cast_Capt_Wrecker", ( 4.8, 0.4),  pi, dict(outfit="apron",   coat=IRONGREEN, pants=TEAK,   trim=COPPER,   skin="935940", hair="66605c", hat="cap",    glasses="goggles", prop="trophy")),
        # Row 2: League Safety Tech, Referee, Lead Judge, Arena Host & Pit Engineer
        ("Cast_Safety_Tech",  (-3.6, -2.4), pi, dict(outfit="hivis",   coat=ORANGE,    pants=COAL,   trim=GOLD,     skin="bf7651", hair="1c1a1c", hat="hardhat", prop="extinguisher")),
        ("Cast_League_Ref",   (-1.2, -2.4), pi, dict(outfit="blazer",  coat=SNOW,      pants=INK,    trim=INK,      skin="73432f", hair="1c1c1e", hat="cap",     prop="clipboard")),
        ("Cast_Lead_Judge",   ( 1.2, -2.4), pi, dict(outfit="blazer",  coat=NAVY,      pants=COAL,   trim=GOLD,     skin="e7a777", hair="4c3527", hat="none",    prop="paddle")),
        ("Cast_Arena_Host",   ( 3.6, -2.4), pi, dict(outfit="blazer",  coat=BRICK,     pants=INK,    trim=CREAM,    skin="ad6849", hair="2c201b", hat="none",    prop="mic")),
        ("Cast_Pit_Engineer", ( 6.0, -2.4), pi, dict(outfit="cardigan",coat=SLATE,     pants=NAVY,   trim=ORANGE,   skin="ffc99c", hair="8d5d36", hat="cap",     prop="clipboard")),
    ]
    made = []
    for cid, (lx, ly), rot, spec in cast_defs:
        cfg = {
            "id": cid,
            "outfit": spec["outfit"],
            "hair_style": "short",
            "beard": spec.get("beard", "none"),
            "hat": spec["hat"] if spec["hat"] in ("cap", "beanie", "fedora", "none") else "none",
            "glasses": spec.get("glasses", "none"),
            "bag": "none",
            "prop": "none",
            "eyebrows": True,
            "blush": True,
        }
        parts = npcs.build_npc(coll, cfg)
        px, py = origin[0] + lx, origin[1] + ly
        hips = npcs.assemble_character(cid, parts, (px, py), rot, coll, pose_fn=npcs.p_hold)
        hips.location.z += origin[2]

        if spec["hat"] == "hardhat":
            acc = Builder()
            acc.oval(0.0, 0.0, 0.36, 0.21, 0.22, 0.14, GOLD, n=12, m=6)
            acc.box(0.0, 0.17, 0.31, 0.28, 0.14, 0.04, GOLD)
            aob = acc.build_mesh(f"{cid}_Hardhat", coll)
            aob.parent = parts["Head"]

        pr = spec.get("prop")
        if pr:
            pm = Builder()
            if pr == "controller":
                # Twin-stick RC Combat Bot Radio Transmitter w/ telemetry LED & antenna
                pm.cbox(0.0, 0.04, 0.04, 0.26, 0.16, 0.10, COAL, 0.02)
                for sx in (-0.07, 0.07):
                    pm.rod((sx, 0.04, 0.09), (sx, 0.04, 0.16), 0.012, CHROME, 5)
                pm.box(0.0, 0.04, 0.10, 0.09, 0.06, 0.02, CYAN_GLOW)
                pm.rod((0.0, 0.11, 0.06), (0.0, 0.11, 0.34), 0.009, STEEL, 4)
            elif pr == "wrench":
                pm.rod((0.0, 0.0, -0.18), (0.0, 0.0, 0.30), 0.024, CHROME, 6)
                pm.cbox(0.0, 0.0, 0.33, 0.11, 0.04, 0.08, STEEL, 0.02)
            elif pr == "trophy":
                # Giant Nut Championship Hex Trophy!
                pm.box(0.0, 0.0, 0.05, 0.16, 0.16, 0.09, INK)
                pm.lathe([(0.10, 0.12, 0.12, 0.0, 0.0), (0.26, 0.12, 0.12, 0.0, 0.0)], GOLD, 6)
            elif pr == "extinguisher":
                pm.lathe([(-0.18, 0.09, 0.09, 0.04, 0.0), (0.14, 0.09, 0.09, 0.04, 0.0)], RED, 10)
                pm.rod((0.0, 0.04, 0.14), (0.06, 0.14, 0.22), 0.018, INK, 5)
            elif pr == "clipboard":
                pm.box(0.0, 0.04, 0.04, 0.24, 0.03, 0.32, TEAK)
                pm.box(0.0, 0.06, 0.04, 0.20, 0.02, 0.26, SAIL)
            elif pr == "paddle":
                pm.rod((0.0, 0.0, -0.08), (0.0, 0.0, 0.20), 0.02, INK, 6)
                pm.disc(0.0, 0.0, 0.34, 0.19, 0.04, GOLD, "y", 14)
            elif pr == "mic":
                pm.rod((0.0, 0.02, -0.05), (0.0, 0.08, 0.22), 0.02, INK, 6)
                pm.ball(0.0, 0.09, 0.26, 0.055, CHROME, 8, 6)
            pob = pm.build_mesh(f"{cid}_Prop", coll)
            pob.parent = parts["Hand_R"]
            pob.location = (0.0, 0.06, -0.02)

        pal = {
            SKIN: spec["skin"],
            HAIR: spec["hair"],
            COAT: spec["coat"],
            PANTS: spec["pants"],
            TRIM: spec["trim"],
            KNIT: spec["coat"],
            IRIS: "2a4a6e",
            BLACK: INK,
            GOLD: GOLD,
            wk.WHISKERS: spec["hair"],
            npcs.SILVER: CHROME,
        }
        avalon_paint(family(hips), palette=pal, tag=cid, emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, FIRE_GLOW))
        made.append(hips)
    return made


def main():
    coll = fresh("RobotBattleArena_Bots_And_Cast")
    c_bt = bpy.data.collections.new("CombatBots_Heavyweight")
    c_rk = bpy.data.collections.new("Customization_And_Wreckage")
    c_cs = bpy.data.collections.new("League_Cast")
    for c in (c_bt, c_rk, c_cs):
        bpy.context.scene.collection.children.link(c)

    yaw_show = radians(152)
    build_combat_bot("Bot_CobaltSpinner", c_bt, (-4.4, 2.0, 0.0), yaw=yaw_show, variant="spinner",
                     body_col=TEAL, trim_col=CHROME, accent_col=ORANGE, glow_col=CYAN_GLOW)
    build_combat_bot("Bot_InfernoHammer", c_bt, (-2.2, 2.0, 0.0), yaw=yaw_show, variant="hammer",
                     body_col=RED, trim_col=GOLD, accent_col=GOLD, glow_col=FIRE_GLOW)
    build_combat_bot("Bot_SawJaw", c_bt, (0.0, 2.0, 0.0), yaw=yaw_show, variant="saw",
                     body_col=AMBER, trim_col=STEEL, accent_col=INK, glow_col=FIRE_GLOW)
    build_combat_bot("Bot_TwinFlipper", c_bt, (2.2, 2.0, 0.0), yaw=yaw_show, variant="flipper",
                     body_col=PLUM, trim_col=SAIL, accent_col=CYAN_GLOW, glow_col=CYAN_GLOW)
    build_combat_bot("Bot_DrumWrecker", c_bt, (4.4, 2.0, 0.0), yaw=yaw_show, variant="drum",
                     body_col=IRONGREEN, trim_col=COPPER, accent_col=COPPER, glow_col=LAMPGLOW)

    build_bot_customization_rack(c_rk, (2.6, -2.0, 0.0))
    build_wreckage_debris(c_rk, (-3.6, -2.0, 0.0))
    build_robot_league_cast(c_cs, origin=(0.0, -7.2, 0.0))

    clean_export_glb(HERE / "RobotBattleArena_Bots_And_Cast.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "RobotBattleArena_Bots_And_Cast.blend"), compress=True)
    print(f"Exported {HERE / 'RobotBattleArena_Bots_And_Cast.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(48, 0, 145), strength=3.1, sky="a9c8d8", sky_strength=0.82)
        shoot("bots_custom_lineup.png", (0.2, -10.8, 5.8), (0.0, 0.2, 0.45), 32, (1600, 820))
        shoot("bots_cast.png", (0.6, -22.0, 3.2), (0.6, -7.8, 1.05), 30, (1600, 760))


if __name__ == "__main__":
    main()
