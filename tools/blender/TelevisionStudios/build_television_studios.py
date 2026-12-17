"""Avalon Television Studios: game show, sitcom, talent theatre, reality house, news desk and a stunt street.

Lobby, four sound stages, newsroom, control room and dressing rooms in the story-mode style. The monitors show live
cameras and every programme can be played in StoryAttractions/demo.
Run: blender --background --factory-startup --python-exit-code 1 --python build_television_studios.py [-- none | view names]
"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from story_fair import *

W = World("TelevisionStudios", Path(__file__).resolve().parent)
B, R, S = "Studios", "Studio_Roof", "Backlot"
F, LH, SH = .16, 4.6, 8.0                                  # floor, low rooms, sound stages
DARK, VIOLET, SKY = "2c3244", "5b3f86", "3f86a8"
win = lambda at, w=2.4, z0=1.2, z1=3.3, **k: dict(at=at, w=w, z0=z0, z1=z1, kind="win", **k)
arch = lambda at, w=2.6, z1=3.2: dict(at=at, w=w, z1=z1, kind="arch")
CREW = dict(Hat=5, HatColor=INK, Shirt=13, Coat="393f49", Pants="221d28")


def tv_camera(x, y, turn, z=0.0, zone=B, who=None):
    with W.place(x, y, z, turn):
        m = W.pen(zone)
        for k in range(3):
            a = k * tau / 3 + pi / 6; m.rod((0, 0, .5), (.45 * cos(a), .45 * sin(a), .08), .035, INK, 6); m.disc(.45 * cos(a), .45 * sin(a), .07, .07, .05, INK, "x", 8)
        m.cyl(0, 0, .45, 1.2, .06, STEEL, 9); m.cbox(0, .0, 1.4, .34, .7, .36, COAL, .04); m.rod((0, .35, 1.4), (0, .62, 1.4), .11, SEAL, 12); m.rod((0, .6, 1.4), (0, .64, 1.4), .09, "s:3d6f86", 12); m.cbox(0, -.3, 1.66, .26, .24, .18, INK, .02); m.ball(.1, .3, 1.62, .035, "g:ff5a4a", 7, 5)
        m.rod((.12, -.35, 1.3), (.2, -.75, 1.12), .018, INK, 5)
        W.hard(0, 0, 0, .8, .9, 1.6)
        if who:
            person(W, who, (0, -.95, 0), 0, SERVE, "idle", talk=False, **dict(CREW, Skin=random.Random(who).choice(SKINS)))


def rig(x0, x1, y0, y1, z, cols=(LAMP, "g:ffb0d0", "g:9fd8ff"), rows=2, n=6, energy=1.6):
    """Lighting truss with lanterns."""
    r = W.pen(R)
    for j in range(rows):
        y = y0 + (y1 - y0) * (j + .5) / rows
        for d, e in ((0, 0), (.3, .0), (.15, .26)):
            r.rod((x0, y + d, z + e), (x1, y + d, z + e), .035, STEEL, 5)
        for k in range(int((x1 - x0) / .6)):
            x = x0 + k * .6; r.rod((x, y, z), (x + .3, y + .15, z + .26), .018, STEEL, 4); r.rod((x + .3, y + .15, z + .26), (x + .6, y + .3, z), .018, STEEL, 4)
        for x in (x0 + .5, x1 - .5):
            r.rod((x, y + .15, z + .2), (x, y + .15, z + 2), .02, INK, 4)
        for k in range(n):
            x = x0 + (k + .5) * (x1 - x0) / n
            r.lathe([(z - .5, .2, .2, y, x), (z - .12, .14, .14, y, x), (z, .05, .05, y, x)], INK, 10); r.cyl(x, y, z - .52, z - .5, .17, cols[(k + j) % len(cols)], 10)
        W.light((x0 + x1) / 2, y, z - 1.2, energy, 13, "fff0dc")


def onair(x, y, z, face, name):
    m = W.pen(B); s = FACES[face]
    m.box(x, y, z, *((1.5, .14) if s[0] == 0 else (.14, 1.5)), .46, INK); m.text("ON AIR", x + s[0] * .09, y + s[1] * .09, z, .26, "g:ff5a4a", face, fit=1.3)


# ---------------------------------------------------------------- building
def shell():
    """Lobby block in front (y -40..-22), stages behind (y -22..20), backlot to the north."""
    m, r = W.pen(B), W.pen(R)
    m.slabs(-48.3, 48.3, -40.3, 20.3, 0, F - .05, STONE)
    out = "e9dcc0"
    kw = dict(z=F, out=out, mull=TEAL)
    low, hi = dict(kw, h=LH), dict(kw, h=SH)
    wall(W, B, (-30, -40), (-8, -40), holes=[win(3, 3), win(8, 3), win(13, 3), win(18.5, 3)], **low); wall(W, B, (8, -40), (30, -40), holes=[win(3.5, 3), win(9, 3), win(14, 3), win(19, 3)], **low)
    wall(W, B, (-8, -40), (8, -40), holes=[win(3, 3, .6, 3.6), dict(at=8, w=3.4, z1=3.4, kind="door", name="StudioDoor", label="studio doors", col=NAVY), win(13, 3, .6, 3.6)], **low)
    wall(W, B, (30, -40), (30, -22), holes=[win(5, 3), win(13, 3)], **low); wall(W, B, (-30, -22), (-30, -40), holes=[win(5, 3), win(13, 3)], **low)
    for x0, x1 in ((-48, -30), (30, 48)):
        wall(W, B, (x0, -22), (x1, -22), **hi)
    wall(W, B, (48, -22), (48, 20), holes=[dict(at=36, w=2.0, z1=2.8, kind="door", name="HouseBack", label="stage door", col=RED, glass=False)], **hi); wall(W, B, (-48, 20), (-48, -22), **hi)
    wall(W, B, (48, 20), (-48, 20), holes=[dict(at=12, w=3, z1=3.4, kind="door", name="BackE", label="backlot door", col=TEAL, glass=False), dict(at=48, w=3.6, z1=3.6, kind="door", name="BackM", label="backlot doors", col=TEAL, glass=False), dict(at=84, w=3, z1=3.4, kind="door", name="BackW", label="backlot door", col=TEAL, glass=False)], **hi)
    # between lobby block and stages, then between the stages themselves
    wall(W, B, (-30, -22), (30, -22), z=F, h=LH, both=True, holes=[arch(9), arch(30, 4.4, 3.5), arch(51)]); wall(W, B, (-30, -22), (30, -22), z=F + LH, h=SH - LH, out=out, inn=DARK, dado=None, crown=False)
    for x, dd in ((-24, (8, 34)), (-4, (8, 34)), (4, (8, 34)), (24, (8, 34))):
        wall(W, B, (x, -22), (x, 20), z=F, h=SH, both=True, inn=CREAM if abs(x) < 10 else CREAM, holes=[dict(at=dd[0], w=2.6, z1=3.2, kind="arch")] + ([dict(at=dd[1], w=2.6, z1=3.2, kind="arch")]))
    for x in (-8, 8):
        wall(W, B, (x, -40), (x, -22), z=F, h=LH, both=True, holes=[arch(10, 3.0)])
    for x in (-19, 19):
        wall(W, B, (x, -40), (x, -22), z=F, h=LH, both=True, holes=[arch(10, 2.2)])
    tiles(W, B, -8, 8, -40, -22, F, CREAM, NAVY, 1.33, border=GOLD)
    for x0, x1, y0, y1, c in ((-19, -8, -40, -22, TEAK), (-30, -19, -40, -22, "8f9ba3"), (8, 19, -40, -22, CLAY), (19, 30, -40, -22, TEAK)):
        planks(W, B, x0, x1, y0, y1, F, c)
    for x0, x1, c in ((-48, -24, "474e63"), (-24, -4, "6a5a4e"), (4, 24, "4a3a52"), (24, 48, "6a5a4e")):
        planks(W, B, x0, x1, -22, 20, F, c, width=1.2)
    tiles(W, B, -4, 4, -22, 20, F, CREAM, TEAL, 1.0)
    for x0, x1 in ((-30, -19), (-19, -8), (-8, 8), (8, 19), (19, 30)):
        ceiling(W, R, x0, x1, -40, -22, F + LH, 2.0)
        for y in (-36, -26.5):
            if x0 != -8: brass_lamp(W, R, (x0 + x1) / 2, y, F + LH, 1.5, 9, .6)
    parapet(W, R, -30, 30, -40, -22, F + LH + .12, CREAM, TEAL, .9)
    for x0, x1 in ((-48, -24), (-24, -4), (-4, 4), (4, 24), (24, 48)):
        ceiling(W, R, x0, x1, -22, 20, F + SH, 4, c=DARK if x1 - x0 > 8 else CREAM, beam=COAL if x1 - x0 > 8 else TEAK)
    for k in range(6):
        brass_lamp(W, R, 0, -19 + k * 7, F + SH, 1.5, 9, 3.2)
    parapet(W, R, -48, 48, -22, 20, F + SH + .12, CREAM, TEAL, 1.0)
    for x0, x1, t, c in ((-48, -30, "STAGE 1", RED), (30, 48, "STAGE 4", TEAL)):
        W.pen(B).slabs(x0 + .6, x1 - .6, -22.4, -22.2, 3, 6.6, c); W.pen(B).text(t, (x0 + x1) / 2, -22.46, 4.9, 2.4, CREAM, "-y", fit=14)
    quoins(W, B, [(x, y) for x in (-30, 30) for y in (-40,)] , F, F + LH); quoins(W, B, [(x, y) for x in (-48, 48) for y in (-22, 20)], F, F + SH)
    # marquee and mast
    r.slabs(-9, 9, -44, -39.8, F + 3.9, F + 4.3, NAVY); r.slabs(-9.2, 9.2, -44.2, -44, F + 3.7, F + 5.3, NAVY); [r.slabs(*sorted((s * 9.2, s * 9.0)), -44.2, -40, F + 3.7, F + 5.3, NAVY) for s in (-1, 1)]
    r.text("AVALON TELEVISION", 0, -44.26, F + 4.5, 1.15, GOLD, "-y", fit=16.6)
    for k in range(46):
        r.ball(-9 + k * .4, -44.3, F + (3.78 if k % 2 else 5.24), .08, LAMP, 6, 4)
    for s in (-1, 1):
        column(W.pen(B), s * 8.2, -43.2, 0, F + 3.9, .3, CREAM, 12); W.hard(s * 8.2, -43.2, 0, .7, .7, 4)
    z = F + SH + .3
    for s in (-1, 1):
        for t in (-1, 1):
            r.rod((s * 1.8, -16 + t * 1.8, z), (0, -16, z + 17), .1, RED, 6)
    for k in range(8):
        q, h = 1.8 * (1 - k / 8), z + 17 * k / 8; pts = [(-q, -16 - q, h), (q, -16 - q, h), (q, -16 + q, h), (-q, -16 + q, h)]; q2, h2 = 1.8 * (1 - (k + 1) / 8), z + 17 * (k + 1) / 8
        for i in range(4):
            r.rod(pts[i], pts[(i + 1) % 4], .05, CREAM, 5); sx, sy = pts[(i + 1) % 4][0], pts[(i + 1) % 4][1] + 16; r.rod(pts[i], (sx / max(q, .01) * q2, -16 + sy / max(q, .01) * q2, h2), .04, CREAM, 4)
    r.ball(0, -16, z + 17.2, .28, "g:ff5a4a", 10, 6); [r.ring(0, -16, z + 13 + k * 1.3, 1.0 + .35 * k, .05, GOLD, n=20) for k in range(3)]
    d = Pen(); d.lathe([(0, .1, .1), (.35, 1.2, 1.2), (.8, 1.9, 1.9), (.84, 1.9, 1.9), (.4, 1.15, 1.15), (.06, .1, .1)], CREAM, 18); d.rod((0, 0, .1), (0, 0, 1.5), .04, STEEL, 6); d.ball(0, 0, 1.5, .12, RED, 8, 5)
    for k, x in enumerate((-14, 15)):
        W.node(f"Dish_{k}", d if k == 0 else None, (x, -30, F + LH + 1.6), k * 120, mesh=W.nodes[-1]["mesh"] if k else None, rot=(-.8, 0)); r.cyl(x, -30, F + LH + .3, F + LH + 1.6, .16, STEEL, 8)
    for n, b in (("Studio lobby", (-8, 8, -40, -22)), ("Newsroom", (-19, -8, -40, -22)), ("Control room", (-30, -19, -40, -22)), ("Dressing rooms", (8, 19, -40, -22)), ("Canteen", (19, 30, -40, -22)), ("Stage 1, Wheel of Misfortune", (-48, -24, -22, 20)), ("Stage 2, The Upstairs Downstairs", (-24, -4, -22, 20)), ("Stage 3, Avalon's Got Something", (4, 24, -22, 20)), ("Stage 4, The House", (24, 48, -22, 20)), ("Studio corridor", (-4, 4, -22, 20))):
        W.room(n, *b, -.2, 9)


def lobby():
    m = W.pen(B)
    with W.place(0, 0, F):
        counter(W, B, 0, -30.5, 0, 0, 5.4, .9, NAVY); person(W, "Desk_Priya", (0, -29.3, 0), 180, SERVE, "idle", ["Welcome to Avalon Television. You are on in five minutes. Everybody is.", "Stage One is the quiz, Two the sitcom, Three the talent show, Four the House.", "Stunts are out the back. Sign the form. Then sign the second form."], "Priya, front desk", Shirt=6, Outer=3, OuterColor=RED, Coat="fff4da", Cut=11, Skin="ad6849", Ear=4)
        board(m, "YOU ARE ON IN FIVE", 0, -31.02, .62, 3.6, .42, RED, CREAM); chandelier(W, R, 0, -34.5, LH, 1.2, 1.4, 2.0, 11)
        for s in (-1, 1):
            sofa(W, B, s * 5.2, -36.8, 0, -90 * s, 2.4, RED, AMBER); plant(W, B, s * 7.2, -39, 0, 1.7, CREAM)
            for k in range(3):
                picture(W, B, s * 7.8, -38.0 + k * 2.0, 2.5, -90 * s, 1.1, 1.4, 3 + 4 * k + (s > 0) * 12)
        rug(W, B, 0, -36.4, 0, 0, 5, 3, NAVY); m.disc(0, -22.3, 4.15, .36, .1, GOLD, n=20)
        for s, t in ((-1, "< QUIZ   COMEDY"), (1, "TALENT   HOUSE >")):
            board(m, t, s * 5.4, -22.3, 3.1, 3.2, .5, TEAL, CREAM)
        # trophy case
        for s in (-1, 1):
            case(W, B, s * 6.8, -24.2, 0, 1.4, .9, 1.0, TEAL); [m.spin(s * 6.8 + (k - 1) * .38, -24.2, .9, [(0, .1), (.04, .1), (.06, .03), (.2, .03), (.24, .11), (.4, .13)], GOLD, 10) for k in range(3)]
    for s, a, b in ((-1, "STAGE 2", VIOLET), (1, "STAGE 3", AMBER)):
        for y in (-14, 12):
            m.box(s * 3.78, y, F + 4.1, .08, 2.6, .7, b); m.text(a, s * 3.72, y, F + 4.1, .42, CREAM, "-x" if s > 0 else "+x")
            onair(s * 3.74, y, F + 4.8, "-x" if s > 0 else "+x", "")
    for k in range(5):
        for s in (-1, 1):
            if k != 1: picture(W, B, s * 3.78, -18 + k * 5.6 + 1.5, F + 2.4, -90 * s, 1.5, 1.1, k * 4 + (s > 0) * 7)


# ---------------------------------------------------------------- stage 1: the quiz
def quiz():
    x, y = -36, 4
    with W.place(x, y, F):
        m = W.pen(B)
        m.cyl(0, 0, 0, .3, 7.4, NAVY, 36); m.cyl(0, 0, .3, .34, 7.2, VIOLET, 36); m.ring(0, 0, .32, 7.3, .06, LAMP, n=48)
        for q in (0, 45): W.hard(0, 0, 0, 13.6 if q == 0 else 10.4, 5.6 if q == 0 else 10.4, .33, 0) ; W.hard(0, 0, 0, 5.6, 13.6, .33)
        for k in range(7):                                 # fan of lit panels behind
            a = radians(30 + k * 20); px, py = 7.9 * cos(a), 7.9 * sin(a)
            m.box(px, py, 2.6, 2.3, .16, 5.2, (RED, AMBER, TEAL, VIOLET)[k % 4], tilt_z=a - pi / 2); m.box(px * .985, py * .985, 2.6, .12, .12, 4.8, LAMP, tilt_z=a - pi / 2); W.hard(px, py, 0, 2.4, .3, 5, a * 180 / pi - 90)
            [m.ball(px * .975 + sin(a) * q, py * .975 - cos(a) * q, 4.9, .09, LAMP, 6, 4) for q in (-.9, -.45, .45, .9)]
        # the wheel
        w = Pen()
        for k in range(12):
            a0, a1 = k * tau / 12, (k + 1) * tau / 12
            w.surface([[(0, yy, 0), (2.1 * cos(a0), yy, 2.1 * sin(a0)), (2.1 * cos((a0 + a1) / 2), yy, 2.1 * sin((a0 + a1) / 2)), (2.1 * cos(a1), yy, 2.1 * sin(a1))] for yy in (-.1, .1)], (RED, AMBER, TEAL, CREAM)[k % 4]); w.rod((2.1 * cos(a0), -.16, 2.1 * sin(a0)), (2.1 * cos(a0), .0, 2.1 * sin(a0)), .05, GOLD, 6)
        w.ring(0, -.06, 0, 2.15, .1, GOLD, "y", 36); w.disc(0, -.14, 0, .5, .14, NAVY, n=18); [w.disc(1.4 * cos((k + .5) * tau / 12), -.12, 1.4 * sin((k + .5) * tau / 12), .2, .04, (CREAM, NAVY)[k % 4 == 3], n=(4, 12, 3)[k % 3]) for k in range(12)]
        W.node("BigWheel", w, (0, 5.2, 3.0)); m.cbox(0, 5.5, 1.2, .8, .5, 2.4, NAVY, .05); m.surface([[(-.18, 4.95, 5.45), (.18, 4.95, 5.45), (0, 4.95, 5.0)], [(-.18, 5.05, 5.45), (.18, 5.05, 5.45), (0, 5.05, 5.0)]], RED); W.hard(0, 5.5, 0, 4, .8, 3)
        for k in range(3):                                 # podiums
            px, c = -4.2 + k * 2.0, (RED, AMBER, TEAL)[k]
            m.cbox(px, 1.2, .85, 1.3, .7, 1.1, c, .05); m.cbox(px, 1.15, 1.44, 1.5, .9, .1, CREAM, .03); m.disc(px, .83, .95, .3, .04, NAVY, n=16); m.cyl(px, 1.0, 1.49, 1.56, .12, "g:ff5a4a", 12); W.hard(px, 1.2, .3, 1.4, .8, 1.2)
        for k, n in enumerate(("Contestant_Gus", "Contestant_Fay")):
            guest(W, n, (-4.2 + k * 2.0, 2.1, .34), 180, SERVE, ("idle", "clap")[k])
        g = Pen(); g.disc(0, 0, 0, .3, .06, "g:8fff9a", n=16); W.node("RightLamp", g, (-.2, .8, .95), hide=True)
        m.cbox(4.2, .6, .85, 1.1, .7, 1.1, VIOLET, .05); m.cbox(4.2, .6, 1.44, 1.3, .9, .1, GOLD, .03); W.hard(4.2, .6, .3, 1.2, .8, 1.2)
        person(W, "Host_Dash", (3.0, 1.6, .34), 150, HOLD, "idle", ["Stand at the third podium! The teal one! It matches your fear!", "The prize is a mystery. It is a mystery to me as well."], "Dash Sterling, host", hold=mic, Shirt=6, Outer=6, OuterColor=VIOLET, Coat="fff4da", Cut=14, Hair="241f28", Mouth=3, Skin="e7a777", Pants="221d28")
        goal(W, "quiz", (-.2, 2.15, 1.44), "Play Wheel of Misfortune", "Game show", turn=180, title="Dash Sterling", need=3, show=["RightLamp"], words="It is time to play WHEEL! OF! MISFORTUNE! Three right answers wins a thing!", reach=1.8, cheer=["THREE! You win the mystery thing! It is a smaller wheel!", "Bad luck! You leave with a pencil and our respect. Mostly the pencil."],
             asks=[["What do you call a goose that nobody can defeat?", ["Gerald", "The Unreasonable Goose", "Lunch"], 1, ["It IS the Unreasonable Goose! It is in the building!"]], ["How many sides has the Slightly Rectangular Table?", ["Four", "Three", "It depends who is sitting"], 0, ["FOUR! Slightly!"]], ["Newton's third law says every action has...", ["A stunt double", "An equal and opposite reaction", "A commercial break"], 1, ["Equal and opposite! Like my marriages!"]], ["What is always coming but never arrives?", ["Tomorrow", "The bus", "Both"], 2, ["BOTH! The judges were going to accept the bus!"]]])
        goal(W, "toggle", (0, 3.9, 1.44), "Spin the wheel", "Misfortune wheel", off="Stop the wheel", spin=[["BigWheel", "z", 3.2]], sound="rattle", reach=1.7, words="Round it goes! Everything on it is a misfortune. One of them is a holiday in March.")
        rig(-6.5, 6.5, -4, 4, 6.4, n=7); W.light(0, 2, 3.6, 1.6, 9, "ffe0ff")
        stairs(W, B, 0, -7.95, 0, .33, .6, 3, rails=(0, 0), c=NAVY, side=NAVY)
        stand(W, B, 0, -11.2 - .0, 0, 180, 15, 4, "474e63", VIOLET, None, 26, "QuizFan", ("clap", "cheer", "idle"))
        board(m, "WHEEL OF MISFORTUNE", 0, 8.3, 6.2, 10, 1.1, RED, GOLD); tv_camera(-6.4, -8.0, -40, 0, B, "Cam_Quiz_A"); tv_camera(6.4, -8.0, 40, 0, B, "Cam_Quiz_B"); tv_camera(9.0, 3.2, 100)
        crates(W, B, -10.4, 13.2, 0, 4, 3); crates(W, B, 9.4, -24.4, 0, 3, 6)
        guest(W, "Floor_Manager", (-8.6, -3.8, 0), -50, HOLD, "idle", hold=clipboard, **CREW)


# ---------------------------------------------------------------- stage 2: the sitcom
def sitcom():
    with W.place(-14, 8, F):
        m = W.pen(B)
        for x0, x1, yb, c in ((-9, 2, 5.6, "8fb8a8"), (2, 9.4, 5.6, "e3b98a")):   # two open-fronted rooms
            m.slabs(x0, x1, yb, yb + .16, 0, 3.6, c); W.hard((x0 + x1) / 2, yb + .08, 0, x1 - x0, .16, 3.6); m.slabs(x0, x1, yb - .05, yb, 0, .3, CREAM); m.slabs(x0, x1, yb - .1, yb, 3.45, 3.6, CREAM)
            for k in range(int((x1 - x0) / .9)):
                m.box(x0 + .45 + k * .9, yb - .015, 1.9, .3, .02, 3.0, tint(c, .9))
        m.slabs(-9.1, -8.95, 0, 5.7, 0, 3.6, "8fb8a8"); W.hard(-9.02, 2.9, 0, .16, 5.7, 3.6); m.slabs(1.92, 2.08, 2.6, 5.7, 0, 3.6, CREAM); W.hard(2, 4.15, 0, .16, 3.1, 3.6); m.slabs(9.25, 9.4, 2.8, 5.7, 0, 3.6, "e3b98a"); W.hard(9.3, 4.2, 0, .16, 2.9, 3.6)
        planks(W, B, -9, 2, -.6, 5.6, .04, TEAK, base=False); tiles(W, B, 2, 9.3, -.6, 5.6, .04, CREAM, RED, .8, base=False)
        for k in range(9):                                 # painted skyline seen through the set window
            m.box(-6.6 + k * .5, 5.53, 1.5 + .2 * ((k * 5) % 3), .42, .02, .9 + .4 * ((k * 5) % 3), (NAVY, SLATE, PLUM)[k % 3]) if 1 < k < 8 else None
        m.box(-4.4, 5.5, 1.85, 3.3, .05, .1, CREAM); [m.box(-4.4 + d, 5.5, 1.9, .1, .08, 2.2, CREAM) for d in (-1.6, 0, 1.6)]; [m.box(-4.4, 5.5, zz, 3.3, .08, .1, CREAM) for zz in (.85, 2.95)]
        sofa(W, B, -4.4, 2.6, .04, 0, 2.8, "c46a6a", AMBER); armchair(W, B, -7.4, 1.9, .04, 60, TEAL); table(W, B, -4.4, .8, .04, 0, 1.5, .7, TEAK, NAVY, .45); rug(W, B, -4.4, 1.4, .04, 0, 4.4, 2.8, NAVY); floor_lamp(W, B, -8.3, 4.6, .04); bookcase(W, B, -1.6, 5.3, .04, 0, 1.6, 2.2); screen(W, B, .9, 3.4, .04, -90, 1.2, "SetTV")
        with W.place(.7, 5.42, .04):
            p = Pen(); p.cbox(.5, 0, 1.1, .98, .08, 2.2, RED, .02); p.ball(.88, -.07, 1.05, .05, GOLD, 8, 5); W.node("SetDoor", p, (-.5, 0, 0)); W.pen(B).box(0, .0, 2.3, 1.3, .16, .14, CREAM); [W.pen(B).box(s * .57, 0, 1.15, .14, .16, 2.3, CREAM) for s in (-1, 1)]
        kitchen(W, B, 5.6, 5.2, .04, 0, 6.2, "e8834a", name="SetKitchen"); fridge(W, B, 8.7, 3.2, .04, -90, "SetFridge", "9fd0c4"); table(W, B, 5.4, 1.9, .04, 0, 1.9, 1.0, CREAM, RED, .78); [chair(W, B, 5.4 + s * 1.3, 1.9, .04, -90 * s, RED) for s in (-1, 1)]
        person(W, "Sit_Bev", (-5.6, .0, .04), 160, STAND, "idle", ["My character is sarcastic. I had to learn it from nothing.", "Every door on this set leads to the same corridor."], "Bev, plays Doris", skirt=(.6, .1, RED), Shirt=1, Coat="bd3f2d", Cut=20, Hair="e1ae5e", Neck=3, Ear=4, Skin="ffc99c")
        person(W, "Sit_Ray", (4.3, .2, .04), 170, STAND, "idle", ["I enter, I trip, I say the line. Nineteen years.", "The fridge is empty. The fridge has always been empty."], "Ray, plays Norman", Shirt=5, Coat="daa445", Cut=15, Specs=1, Hair="462e27")
        cake = Pen(); cake.cyl(0, 0, 0, .05, .34, CREAM, 14); cake.cyl(0, 0, .05, .25, .27, "f2c9d0", 14); cake.cyl(0, 0, .25, .3, .28, WHITE, 14); [cake.rod((.16 * cos(k), .16 * sin(k), .3), (.16 * cos(k), .16 * sin(k), .42), .015, (RED, TEAL)[k % 2], 5) for k in range(6)]; W.node("SetCake", cake, (5.4, 1.9, .86))
        goal(W, "quiz", (-2.2, -.4, 1.2), "Audition for the sitcom", "Sitcom audition", turn=0, title="Director Lola", need=2, words="You are the neighbour. You enter. Everybody claps, nobody knows why. Pick your line!", cheer=["CUT! You are hired. You are the neighbour until one of us dies.", ""], reach=1.8,
             asks=[["Doris says: 'Norman, why is there a goose in the bath?'", ["It was like that when I got here.", "That is no goose. That is my mother.", "He pays rent, Doris."], -1, ["(Huge laugh.) Good! Timing!", "(Gasp, then laugh.) Bold! The writers are taking notes.", "(Applause.) He pays RENT! Print that on a mug!"]], ["Now leave through the wardrobe. Say something on the way out.", ["I live in here now.", "Do not look in the freezer.", "Same time tomorrow?"], -1, ["(Laugh.) We may have to build you a set in there.", "(Nervous laugh.) The network will have questions.", "(Awww.) The hug take. Beautiful."]]])
        goal(W, "scene", (-2.2, -1.5, 1.2), "Call action on the scene", "Sitcom scene", length=16, spots=[[-14 + 4.4, 8 + .6, F + 1.75]], title="", reach=1.6, steps=[[0, "say", "Director Lola", "Quiet on set! Upstairs Downstairs, scene nine. ACTION!"], [2.2, "say", "Doris", "Norman? Did you remember my birthday?"], [4.4, "sound", "door"], [4.4, "turn", "SetDoor", "y", 95, .5], [5.2, "say", "Norman", "Remember it? I have been AVOIDING it for a WEEK!"], [5.4, "sound", "laugh"], [7.6, "move", "SetCake", [0, -1.4, .75], .5], [8.0, "say", "Doris", "Is that my ca..."], [8.3, "fx", "foam", 0], [8.3, "hide", "SetCake"], [8.3, "sound", "stamp"], [8.4, "act", "Sit_Ray", "fume"], [8.8, "sound", "laugh"], [10.6, "say", "Norman", "It is a little dry."], [10.8, "sound", "laugh"], [12.6, "say", "Director Lola", "CUT! Wonderful. Somebody hose Ray."], [12.8, "sound", "fanfare"]])
        person(W, "Director_Lola", (0, -2.0, 0), 10, HOLD, "idle", ["Comedy is tragedy plus a door.", "Ray did not know about the cake. Ray never knows about the cake."], "Lola, director", hold=lambda p: (p.lathe([(-.42, .12, .12, .3), (-.3, .04, .04, .1)], RED, 10),), Shirt=9, Coat="221d28", Hat=7, HatColor=RED, Specs=13, Skin="935940")
        with W.place(1.4, -2.6, 0, 5):
            q = W.pen(B); [q.rod((s * .28, -.22, 0), (s * .28, .22, .75), .025, TEAK, 5) or q.rod((s * .28, .22, 0), (s * .28, -.22, .75), .025, TEAK, 5) for s in (-1, 1)]; q.box(0, 0, .62, .56, .4, .03, NAVY); q.box(0, -.24, .98, .6, .03, .3, NAVY); q.text("DIRECTOR", 0, -.262, .98, .1, CREAM, "-y"); W.hard(0, 0, 0, .6, .5, .9)
        rig(-8.5, 8.5, -2, 3, 6.4, (LAMP, WARM), n=8); W.light(5.6, 2.2, 2.9, 1.2, 7); W.light(-4.4, 2, 2.9, 1.2, 7)
        tv_camera(-4.8, -3.8, 5, 0, B, "Cam_Sit_A"); tv_camera(5.6, -3.6, -2, 0, B, "Cam_Sit_B")
        stand(W, B, 0, -8.2, 0, 180, 14, 4, "6a5a4e", RED, None, 24, "SitcomFan", ("clap", "idle", "cheer"))
        sg = Pen(); sg.box(0, 0, 0, 3.0, .12, .7, INK); sg.text("APPLAUSE", 0, -.09, 0, .46, "g:ffd24a", "-y"); sg.text("APPLAUSE", 0, .09, 0, .46, "g:ffd24a", "+y"); W.node("ApplauseOn", sg, (0, -5.4, 5.0), hide=True); W.pen(R).box(0, -5.4, 5.0, 3.1, .1, .78, COAL); [W.pen(R).rod((s * 1.3, -5.4, 5.3), (s * 1.3, -5.4, SH), .025, INK, 5) for s in (-1, 1)]
        goal(W, "toggle", (8.4, -3.0, 1.1), "Throw the applause switch", "Applause sign", off="Release the audience", show=["ApplauseOn"], sound="laugh", reach=1.8, words="They clap. They have no choice. It is in the ticket.")
        m.cbox(8.4, -2.6, .55, .5, .4, 1.1, NAVY, .03); m.cyl(8.4, -2.75, 1.1, 1.18, .1, "g:ff5a4a", 12); W.hard(8.4, -2.6, 0, .5, .4, 1.1)
        crates(W, B, -8.6, 8.0, 0, 4, 11)
        for k in range(3):
            m.slabs(-4 + k * 3.2, -1.4 + k * 3.2, 9.6, 9.72, 0, 3.4, (TEAL, ROSE, AMBER)[k]); m.rod((-2.7 + k * 3.2, 9.7, 2.4), (-2.7 + k * 3.2, 10.8, 0), .05, TEAK, 5); W.hard(-2.7 + k * 3.2, 9.7, 0, 2.6, .3, 3.4)


# ---------------------------------------------------------------- stage 3: talent
def talent():
    with W.place(14, 6, F):
        m = W.pen(B)
        m.slabs(-8.6, 8.6, 0, 9.4, 0, 1.0, CLAY); W.hard(0, 4.7, 0, 17.2, 9.4, 1.0); planks(W, B, -8.6, 8.6, 0, 9.4, 1.05, TEAK, base=False); m.box(0, -.04, .95, 17.2, .1, .14, GOLD)
        for k in range(18): m.ball(-8.2 + k * .965, -.1, .62, .1, LAMP, 7, 5)
        for s in (-1, 1):
            stairs(W, B, s * 7.2, -2.0, 0, 1.05, 2.0, 1.6, rails=(0, 0), c=TEAK, side=CLAY)
            for k in range(8):
                a, b = s * (5.6 + k * .42), s * (5.6 + (k + 1) * .42); m.box((a + b) / 2, 1.0 + .12 * (k % 2), 4.2, .44, .16, 6.4, tint(RED, (.85, 1.12)[k % 2]))
            m.slabs(*sorted((s * 8.7, s * 9.5)), -.2, 1.4, 0, 7.4, GOLD); W.hard(s * 9.1, .6, 0, .8, 1.6, 7)
        for k in range(20):
            x = -8.6 + k * .9; m.surface([[(x - .48, .6 + d, 7.6), (x + .48, .6 + d, 7.6), (x + .48, .6 + d, 6.5), (x, .6 + d, 6.1), (x - .48, .6 + d, 6.5)] for d in (0, .08)], tint(RED, (.9, 1.1)[k % 2]))
        m.slabs(-9.5, 9.5, .3, .9, 7.1, 7.8, GOLD); m.slabs(-8.6, 8.6, 9.0, 9.2, 1.05, 7.5, VIOLET); W.hard(0, 9.1, 1, 17.2, .3, 6)
        for k in range(26):
            r = random.Random(k); m.disc(r.uniform(-8, 8), 8.94, r.uniform(2.2, 7), r.uniform(.08, .26), .04, (GOLD, LAMP)[k % 2], n=5)
        board(m, "AVALON'S GOT SOMETHING", 0, 8.9, 5.2, 9.4, 1.1, NAVY, GOLD)
        m.cyl(0, 1.7, 1.05, 1.07, .9, GOLD, 24); m.cyl(0, 2.6, 1.05, 1.1, .2, INK, 12); m.cyl(0, 2.6, 1.1, 2.5, .02, STEEL, 6); m.ball(0, 2.55, 2.55, .07, STEEL, 9, 6); W.hard(0, 2.6, 1.05, .2, .2, 1.5)
        crowd = [f"TalentFan_{k}" for k in range(22)]
        goal(W, "rhythm", (0, 1.7, 2.06), "Perform your act", "Talent contest", turn=180, inst="piano", notes=[60, 0, 64, 67, 0, 64, 60, 0, 62, 0, 65, 69, 0, 65, 62, 0, 64, 64, 67, 72, 0, 71, 69, 67, 65, 0, 62, 64, 60, 0, 72, 72], beat=.36, crowd=crowd + ["Judge_Simone", "Judge_Pip", "Judge_Rex"], title="Madame Simone", words="Whenever you are ready, darling. Press each key as the note reaches its ring.", cheer=["%d of %d! I laughed, I wept, I have not blinked. TEN!", "%d of %d. Charming. Frightening, but charming. You are through!", "%d of %d. Darling. No. Come back when the piano has forgiven you."], reach=2.0)
        piano(W, B, -5.0, 5.0, 1.05, 200)
        for k, (n, t, c, kw) in enumerate((("Judge_Simone", "Madame Simone", PLUM, dict(Cut=2, Hair="a8a2a1", Neck=4, Ear=4, Specs=6, Skin="f2b98f")), ("Judge_Pip", "Pip Fontaine", TEAL, dict(Cut=13, Hair="a34a28", Shirt=14, Skin="935940")), ("Judge_Rex", "Rex Grimshaw", RED, dict(Cut=17, beard=1, Shirt=6, Outer=6, OuterColor=INK, Skin="e7a777")))):
            x = -2.4 + k * 2.4; person(W, n, (x, -4.9, 0), 0, SIT, "idle", [("I have judged opera, dogs and one divorce.", "I say yes to everyone. It is a disease.", "I have never smiled. It is contractual.")[k]], t, solid=False, **dict(dict(Coat="6d3558", Pants="221d28"), **kw)); m.cbox(x, -4.95, .42, .55, .55, .12, c, .04); m.cbox(x, -5.2, .9, .55, .1, .8, c, .04)
            m.disc(x, -3.62, .58, .42, .05, GOLD, n=18); m.text(("10", "YES", "7")[k], x, -3.66, .6, .3, NAVY, "+y")
        m.cbox(0, -4.0, .5, 8, .7, 1.0, NAVY, .05); m.cbox(0, -4.0, 1.02, 8.3, .9, .08, CREAM, .03); W.hard(0, -4, 0, 8.2, .8, 1.1); [m.cyl(-2.4 + k * 2.4 + .6, -4.1, 1.06, 1.14, .13, "g:ff5a4a", 12) for k in range(3)]
        goal(W, "say", (1.2, -5.4, 1.1), "Press the judge's buzzer", "Judge's buzzer", words=["BZZZT! An innocent juggler leaves in tears.", "BZZZT! That was the fire alarm. He was very good, the fire alarm."], sound="buzz", reach=1.6)
        # flying rig and the trapdoor act
        person(W, "Act_Bruno", (4.6, 3.4, 1.05), 180, STAND, "dance", ["I do a dance called The Filing Cabinet.", "My partner is a mop. She is the talented one."], "Bruno, dancer", Shirt=8, Coat="5b3f86", Trim="eba952", Pants="221d28", Cut=14)
        goal(W, "scene", (6.6, 2.6, 2.1), "Fly the understudy", "Wire act", length=12, spots=[[14 + 4.6, 6 + 3.4, F + 5]], title="", reach=1.8, steps=[[0, "say", "Stage crew", "Wires checked! Probably! Hoist!"], [.6, "act", "Act_Bruno", "fall"], [.6, "sound", "servo"], [.6, "move", "Act_Bruno", [0, 0, 3.4], 1.6], [2.4, "say", "Bruno", "THIS IS NOT THE FILING CABINET!"], [2.4, "move", "Act_Bruno", [-7.6, .6, .4], 1.9], [4.5, "move", "Act_Bruno", [7.6, -.6, -.4], 1.9], [5.2, "fx", "confetti", 0], [6.6, "move", "Act_Bruno", [0, 0, -3.4], 1.4], [8.4, "act", "Act_Bruno", "bow"], [8.6, "say", "Bruno", "Thank you. I meant all of that."], [8.6, "sound", "fanfare"]])
        rig(-8, 8, -3, 3, 6.6, ("g:ffb0d0", LAMP, "g:c9a4ff"), n=7); W.light(0, 3, 4.4, 1.8, 10, "ffe2f0"); tv_camera(-7.6, -5.2, -35, 0, B, "Cam_Tal_A"); tv_camera(7.4, -6.2, 30, 0, B)
        stand(W, B, 0, -9.0, 0, 180, 14, 4, "4a3a52", PLUM, None, 22, "TalentFan", ("clap", "idle", "wave"))
        crates(W, B, 6.6, 10.4, 0, 4, 17)


# ---------------------------------------------------------------- stage 4: reality house
def house():
    with W.place(36, 2, F):
        m = W.pen(B); h = 3.4
        kw = dict(z=.05, h=h, out="f2c9a0", dado=None, crown=False)
        wall(W, B, (-10, -10), (10, -10), holes=[arch(10, 2.6, 2.7), win(4.4, 3, .8, 2.6), win(15.6, 3, .8, 2.6)], inn="f3e3c4", **kw); wall(W, B, (10, -10), (10, 9), holes=[dict(at=15, w=2.4, z1=2.7, kind="arch")], inn="f3e3c4", **kw); wall(W, B, (10, 9), (-10, 9), inn="f3e3c4", **kw); wall(W, B, (-10, 9), (-10, -10), holes=[arch(5, 2.2, 2.7)], inn="f3e3c4", **kw)
        wall(W, B, (-10, 1.4), (10, 1.4), z=.05, h=h, both=True, dado=None, crown=False, inn="f3e3c4", holes=[arch(4, 2.2, 2.7), arch(10.4, 2.2, 2.7), arch(16.4, 2.2, 2.7)]); wall(W, B, (-3, 1.4), (-3, 9), z=.05, h=h, both=True, dado=None, crown=False, inn="f3e3c4"); wall(W, B, (3.6, 1.4), (3.6, 9), z=.05, h=h, both=True, dado=None, crown=False, inn="f3e3c4")
        planks(W, B, -10, 10, -10, 1.4, .05, TEAK); planks(W, B, -10, -3, 1.4, 9, .05, "c9b0d8"); planks(W, B, -3, 3.6, 1.4, 9, .05, CLAY); tiles(W, B, 3.6, 10, 1.4, 9, .05, CREAM, TEAL, .8)
        # lounge and kitchen
        for a, (x, y) in ((0, (-5, -3.6)), (90, (-8, -6)), (-90, (-2, -6))): sofa(W, B, x, y, .05, a, 2.6, ("e8834a", "5fa08f", "c46a6a")[a // 90], CREAM)
        m.cyl(-5, -6.2, .05, .5, .8, WHITE, 20); m.cyl(-5, -6.2, .5, .56, .9, GOLD, 20); W.hard(-5, -6.2, 0, 1.5, 1.5, .55); rug(W, B, -5, -6, .05, 0, 5, 3.6, "5fa08f")
        kitchen(W, B, 6, -.0 + .95, .05, 0, 6, "5fa08f", name="HouseKitchen"); fridge(W, B, 9.4, -1.4, .05, -90, "HouseFridge"); table(W, B, 5.6, -3.0, .05, 0, 3.0, 1.1, WHITE, TEAK, .95); [barstool(m, 4.4 + k * .8, -4.0, .05, AMBER) for k in range(4)]; [seat(W, 4.4 + k * .8, -4.0, .83, "Perch at the island", 0.0, .9) for k in (0, 3)]; W.hard(5.6, -4, 0, 2.8, .4, .7)
        board(m, "THE HOUSE", 0, -10.35, 3.75, 6, .8, "c85f9a", WHITE)
        eye = Pen(); eye.ball(0, 0, 0, .42, WHITE, 14, 10); eye.ball(0, .28, 0, .22, TEAL, 12, 8); eye.ball(0, .4, 0, .12, INK, 10, 7); W.node("HouseEye", eye, (0, .95, 3.0), 180); m.cbox(0, 1.1, 3.0, 1.2, .2, 1.1, NAVY, .1); W.run("watch", nodes=["HouseEye"], add=0)
        for n, x, y, a, p, act, t, ln, kw2 in (
            ("House_Tiff", -5.9, -3.95, 180, SIT, "idle", "Tiffany, housemate", ["I am not here to make friends. I am here because of a clerical error.", "Somebody ate my yoghurt. I have a list."], dict(Cut=21, Hair="e1ae5e", Coat="c85f9a", Ear=4)),
            ("House_Kurt", 6.8, -1.2, 0, SERVE, "cook", "Kurt, housemate", ["I cook when I am sad. Dinner has nine courses.", "I said I would be honest, so: the yoghurt was me."], dict(Cut=15, beard=1, Shirt=10, Coat="447873", Skin="ad6849")),
            ("House_Odette", 1.2, -7.2, 140, STAND, "idle", "Odette, housemate", ["Vote for whoever you like. I have voted for myself. Nobody will expect it."], dict(Cut=11, Hair="241f28", Coat="daa445", Skin="73432f", skirt=(.5, .1, AMBER)))):
            person(W, n, (x, y, .05), a, p, act, ln, t, solid=p is not SIT, **kw2)
        # bedrooms
        for k, (x, c) in enumerate(((-8.6, "c85f9a"), (-6.4, AMBER), (-4.3, TEAL))): bed(W, B, x, 7.6, .05, 0, 1.4, c, CREAM)
        nightstand(W, B, -7.5, 8.5, .05); clothes_rail(W, B, -8.4, 2.2, .05, 0, 2, 6)
        bath(W, B, 7.0, 7.6, .05, 0, "HouseBath"); basin(W, B, 4.6, 8.6, .05, 0); toilet(W, B, 9.3, 3.2, .05, -90)
        # confessional
        cx = .3; m.slabs(-2.8, 3.4, 8.6, 8.82, .05, 3.4, "c85f9a"); [m.disc(cx + (k % 6 - 2.5) * 1.0, 8.56, .7 + (k // 6) * .9 + .4 * (k % 2), .2, .04, (GOLD, WHITE)[k % 2], n=5) for k in range(18)]
        m.cbox(cx, 7.4, .4, 1.5, 1.0, .5, PLUM, .08); m.cbox(cx, 7.85, 1.1, 1.7, .25, 1.6, PLUM, .1); W.hard(cx, 7.5, 0, 1.5, 1.1, .7); tv_camera(cx, 3.6, 0, .05); W.light(cx, 5.6, 2.9, 1.5, 6, "ffd0e8")
        goal(W, "quiz", (cx, 6.2, 1.05), "Enter the confessional", "Reality television", turn=180, title="The House", need=3, words="This is the House. You are alone. Also, forty thousand people are watching. Speak.", reach=1.7, cheer=["The House has heard you. The House will use the worst bits.", ""],
             asks=[["How are you finding your housemates?", ["With a torch", "They are like family. I do not visit my family.", "Who?"], -1, ["(The eye narrows.) Resourceful.", "(The eye softens.) Honest.", "(The eye widens.) Brutal. Ratings are up."]], ["Who ate the yoghurt?", ["Kurt. He has the eyes.", "I did, and I regret nothing.", "The yoghurt left by itself."], -1, ["Kurt has been informed. Kurt is crying into a risotto.", "A twist! The music department is thrilled.", "The House will check the tapes. The House IS the tapes."]], ["Whom do you vote out?", ["Tiffany", "Kurt", "The eye"], -1, ["Tiffany has packed. She packed before she arrived.", "Kurt leaves with a casserole for everyone.", "You cannot vote out the House. ...It is flattered, though."]]])
        goal(W, "scene", (0, -8.6, 1.2), "Announce a twist", "House twist", length=12, spots=[[36 - 5, 2 - 6, F + 3]], title="", reach=1.6, steps=[[0, "sound", "horn"], [.1, "say", "The House", "HOUSEMATES. There is a twist."], [2.6, "act", "House_Odette", "fume"], [2.6, "act", "House_Kurt", "fume"], [2.8, "say", "Tiffany", "There is ALWAYS a twist!"], [5.0, "say", "The House", "The twist is that there is no twist."], [7.0, "fx", "confetti", 0], [7.0, "act", "House_Odette", "cheer"], [7.2, "say", "Odette", "That is the worst one yet!"], [7.2, "sound", "laugh"]])
        for x in (-5, 5.5): brass_lamp(W, B, x, -5.4, 6.2, 1.8, 12)
        rig(-9, 9, -8, 0, 6.4, (LAMP, WARM), n=6, energy=1.2); W.light(-6.5, 5, 3.2, 1.2, 7); W.light(7, 5, 3.2, 1.2, 7)
        for x, y, a in ((-9.2, -9.0, -45), (9.0, -9.0, 45)): m.cbox(x, y, 2.95, .26, .4, .24, INK, .03) ; m.ball(x * .985, y + .22, 2.95, .07, "g:ff5a4a", 7, 5)
        guest(W, "House_Crew", (-5.2, -12.6, 0), 10, HOLD, "idle", hold=clipboard, **CREW); tv_camera(0, -14.2, 0, 0, B, "Cam_House"); crates(W, B, 8, -18, 0, 4, 21); crates(W, B, -10.6, 12.6, 0, 4, 23)


# ---------------------------------------------------------------- front rooms
def newsroom():
    with W.place(-13.5, -31, F):
        m = W.pen(B)
        m.slabs(-4.6, 4.6, 6.6, 8.6, 0, .25, NAVY); W.hard(0, 7.6, 0, 9.2, 2, .25)
        # green screen weather wall
        p = Pen(); p.box(0, 0, 0, 5.2, .06, 2.9, "4fb858"); W.node("GreenWall", p, (-2.4, 8.5, 2.0))
        q = Pen(); q.box(0, 0, 0, 5.2, .06, 2.9, "3f86a8")
        land = [(-2.2, -.9), (-1.2, -1.2), (.2, -1.0), (1.5, -1.2), (2.2, -.4), (1.6, .4), (1.9, 1.0), (.6, 1.1), (-.2, .6), (-1.4, .9), (-2.1, .1)]; q.surface([[(x, yy, z) for x, z in land] for yy in (-.07, -.03)], LEAF)
        for x, z, k in ((-1.3, .1, 0), (.1, -.3, 1), (1.4, .1, 2)):
            if k == 0: q.disc(x, -.11, z, .3, .04, "g:ffd24a", n=14); [q.rod((x + .36 * cos(a), -.11, z + .36 * sin(a)), (x + .5 * cos(a), -.11, z + .5 * sin(a)), .025, "g:ffd24a", 4) for a in (j * tau / 8 for j in range(8))]
            else: [q.disc(x + d, -.11, z + e, r, .04, WHITE, n=12) for d, e, r in ((-.22, 0, .2), (0, .1, .26), (.24, 0, .2))]; [q.rod((x + d, -.11, z - .3), (x + d - .06, -.11, z - .5), .02, ("g:9fd8ff", "g:ffd24a")[k == 2], 4) for d in (-.2, 0, .2)]
        q.text("TODAY: GEESE", 0, -.1, 1.25, .2, WHITE, "-y"); W.node("WeatherMap", q, (-2.4, 8.5, 2.0), hide=True)
        goal(W, "toggle", (-.1, 6.4, 1.2), "Present the weather", "Weather forecast", off="Back to green", show=["WeatherMap"], swap=["GreenWall"], sound="chime", reach=2.2, words="Sunny in the west, cloud in the middle, lightning in the east, and geese everywhere.")
        person(W, "Weather_Cloudia", (-4.4, 6.9, 0), 160, WAVE, "wave", ["I point at nothing and the nation believes me.", "Never wear green on this spot. Ask Derek. Derek was only a head."], "Cloudia Frost, weather", skirt=(.6, .08, "c85f9a"), Coat="c85f9a", Shirt=1, Cut=19, Hair="462e27", Ear=4, Skin="bf7651")
        # news desk
        m.cbox(0, -1.2, .5, 4.2, 1.0, 1.0, NAVY, .06); m.cbox(0, -1.2, 1.03, 4.5, 1.2, .08, CREAM, .03); m.disc(0, -1.74, .55, .34, .05, GOLD, n=20); m.text("A.T.V. NEWS", 0, -1.76, .2, .18, CREAM, "-y") ; W.hard(0, -1.2, 0, 4.4, 1.1, 1.1)
        person(W, "Anchor_Barnaby", (-.9, -.2, 0), 180, SERVE, "idle", ["Good evening. Our top story: it is evening.", "I have no trousers on. Nobody at home knows."], "Barnaby Quill, newsreader", Shirt=6, Outer=6, OuterColor=NAVY, Coat="fff4da", Cut=15, Hair="a8a2a1", Pants="c46a6a")
        goal(W, "scene", (1.2, .2, 1.2), "Read the late headlines", "News bulletin", length=13, spots=[[-13.5, -31, 3]], title="", reach=1.6, steps=[[0, "tune", "organ", [60, 0, 60, 67, 0, 72], .14], [1.0, "say", "You", "Good evening. A man has been knighted by accident in Olde Avalon."], [4.0, "say", "You", "Scientists confirm that the goose in the fountain is looking at you personally."], [7.2, "say", "You", "And finally: {title}, seen today in {look}, is reading the news."], [10.4, "say", "Barnaby Quill", "That is my autocue. That is my CHAIR."], [10.4, "sound", "laugh"]])
        for k, (y, t) in enumerate(((-7.4, "AVALON"), (-5.0, "HARBOR"), (-2.6, "ELSEWHERE"))):
            m.disc(5.3, y, 3.2, .5, .1, CREAM, "x", 20); m.ring(5.26, y, 3.2, .5, .05, GOLD, "x", 20); m.text(t, 5.24, y, 2.46, .2, NAVY, "-x"); m.rod((5.2, y, 3.2), (5.2, y + .2 + .1 * k, 3.42), .025, INK, 4); m.rod((5.2, y, 3.2), (5.2, y - .15 * k, 3.55), .018, INK, 4)
        for k, (x, y) in enumerate(((-3.2, -5.4), (.4, -5.4), (-3.2, -7.6))):
            table(W, B, x, y, 0, 0, 1.9, .9, TEAK, NAVY, .75); m.cbox(x, y + .1, 1.06, .5, .4, .42, CREAM, .05); m.box(x, y - .11, 1.08, .38, .02, .3, SCREEN); chair(W, B, x, y - .85, 0, 180, (RED, TEAL, AMBER)[k]); [m.box(x + .6, y, .8 + .015 * j, .3, .22, .012, (CREAM, WHITE)[j % 2], tilt_z=.1 * j) for j in range(5)]
        guest(W, "News_Typist", (.4, -6.2, 0), 0, SIT, "keys", solid=False); tv_camera(-.6, -3.6 + .0, 0, 0, B); board(m, "NEWSROOM", -2, 8.75, 3.95, 4, .5, RED, CREAM)


def control():
    with W.place(-24.5, -31, F):
        m = W.pen(B)
        m.box(0, 8.7, 2.5, 9.8, .14, 3.2, INK); names = []
        for k in range(7):
            x, z, s = ((-3.4, 3.4, 1.9), (-1.3, 3.4, 1.9), (.8, 3.4, 1.9), (2.9, 3.4, 1.9), (-3.0, 1.95, 2.0), (3.0, 1.95, 2.0), (0, 1.9, 3.2))[k]
            m.cbox(x, 8.6, z, s + .14, .12, s * .5625 + .14, COAL, .03); m.box(x, 8.53, z, s, .02, s * .5625, SCREEN)
        feeds = [([-36, -8.5, 3.0], [-36, 5, 1.8], "Camera one: Wheel of Misfortune."), ([-14, 2.0, 3.4], [-14, 12, 1.0], "Camera two: The Upstairs Downstairs."), ([14, -1.5, 3.6], [14, 9, 2.6], "Camera three: Avalon's Got Something."), ([36, -13, 3.0], [34, -3, 1.4], "Camera four: The House. It can see you too."), ([8, 34, 7], [4, 60, 2], "Camera five: the stunt street."), ([0, -44, 3], [0, -70, 1], "Camera six: the front gate. Someone waved.")]
        for k in range(4):
            names.append(f"Mon_{k}"); x, z = ((-3.4, 3.4), (-1.3, 3.4), (.8, 3.4), (2.9, 3.4))[k]; W.node(names[-1], None, (x, 8.49, z))
        W.node("Mon_Main", None, (0, 8.48, 1.9)); W.node("Mon_L", None, (-3.0, 8.49, 1.95)); W.node("Mon_R", None, (3.0, 8.49, 1.95))
        m.cbox(0, 5.4, .45, 7.6, 1.0, .9, NAVY, .05); m.box(0, 5.2, .98, 7.4, 1.0, .06, COAL, tilt_x=.18); W.hard(0, 5.4, 0, 7.6, 1.1, 1.0)
        for k in range(44): m.box(-3.4 + (k % 22) * .32, 5.0 + (k // 22) * .3, .985 + .055 * (k // 22), .14, .12, .05, ("g:ff6a4a", "g:8fe9d2", "g:ffd98a", CREAM)[(k * 7) % 4], tilt_x=.18)
        for x in (-2.3, 2.3): chair(W, B, x, 4.3, 0, 180, RED)
        person(W, "Vision_Mixer_Jo", (-2.3, 4.25, 0), 0, SIT, "keys", ["Cut to two. Cut to one. Why is there a goose on four?", "Whoever sits here decides what is true until half past ten."], "Jo, vision mixer", solid=False, **dict(CREW, Cut=11, Skin="935940"))
        guest(W, "Sound_Al", (3.6, 2.6, 0), -20, HOLD, "idle", hold=clipboard, **CREW)
        for k in range(4):
            x = -4.6; y = -7.6 + k * 1.5; m.cbox(x, y, 1.1, .9, 1.2, 2.2, COAL, .04); W.hard(x, y, 0, .9, 1.2, 2.2); [m.box(x + .46, y, .35 + j * .28, .02, 1.0, .18, STEEL) for j in range(7)]; [m.ball(x + .48, y - .4 + .13 * j, .63 + .28 * (k % 4), .02, ("g:8fe9d2", "g:ff6a4a")[j % 3 == 0], 5, 3) for j in range(7)]
        sofa(W, B, 2.6, -7.4, 0, 180, 2.4, TEAL, AMBER); table(W, B, 2.6, -5.6, 0, 0, 1.4, .7, TEAK, NAVY, .45); board(m, "CONTROL ROOM", 0, -8.7, 3.4, 4.6, .6, NAVY, GOLD, "+y"); plant(W, B, 4.6, 7.4, 0, 1.4, CREAM)
    for k in range(4):
        W.thing("feed", (-200, 0, -50), "", nodes=[f"Mon_{k}"], sizes=[1.9], pts=[feeds[k][0], feeds[k][1]], names=[""], hard_to_reach=True, reach=0)
    W.thing("feed", (-200, 0, -50), "", nodes=["Mon_L"], sizes=[2.0], pts=feeds[4][:2], names=[""], hard_to_reach=True, reach=0); W.thing("feed", (-200, 0, -50), "", nodes=["Mon_R"], sizes=[2.0], pts=feeds[5][:2], names=[""], hard_to_reach=True, reach=0)
    goal(W, "feed", (-24.5, -31 + 4.3, F + 1.1), "Cut to the next camera", "Control room", nodes=["Mon_Main"], sizes=[3.2], pts=[p for f in feeds for p in f[:2]], names=[f[2] for f in feeds], reach=2.0)


LOOKS = [("Star_Plain", dict(Coat="536663", Shirt=13, Cut=3, Knit=BRICK)), ("Star_Host", dict(Shirt=6, Outer=6, OuterColor=GOLD[2:], Coat="fff4da", Pants="221d28", Cut=14)), ("Star_Hero", dict(Coat="3f86a8", Shirt=14, Trim="eba952", Knit=RED, Cape=3, CapeColor=RED, Pants="bd3f2d", Hat=4, HatColor=RED)), ("Star_Diva", dict(Coat="c85f9a", Shirt=1, skirt=(.7, .22, "c85f9a"), Cut=21, Neck=4, Ear=4, Specs=13)), ("Star_Stunt", dict(Coat="daa445", Shirt=10, Pants="daa445", crest=lambda h: (h.lathe([(.1, .33, .31), (.34, .33, .32), (.5, .14, .14), (.53, .02, .02)], RED, 14), h.box(0, 0, .52, .1, .5, .02, WHITE))))]


def dressing():
    with W.place(13.5, -31, F):
        m = W.pen(B); n = costumes(W, (-3.4, 8.0, 0), 180, LOOKS)
        mirror(W, B, -3.4, 7.2, 0, 0, n, ["street clothes", "a golden host's jacket", "a superhero costume with working cape", "a gown and dark glasses, indoors", "a stunt suit with no visible exit"], ["Street clothes. You look like an audience.", "The golden jacket. You already know everybody's name and have forgotten it.", "The cape catches in lifts. We have lost three heroes.", "The diva. Do not speak. Let them wonder.", "The stunt suit. The last owner was two feet taller. At the time."], "Wardrobe", "Try on a costume", "Wardrobe mistress")
        for k in range(3):
            x = 4.9; y = -6.4 + k * 3.0
            with W.place(x, y, 0, -90):
                q = W.pen(B); q.cbox(0, .1, .74, 2.2, .6, .08, TEAK, .02); q.cbox(0, .3, .38, 2.0, .3, .7, NAVY, .03); W.hard(0, .1, 0, 2.2, .6, .8); q.cbox(0, .38, 1.7, 1.7, .08, 1.4, GOLD, .03); q.box(0, .33, 1.7, 1.5, .02, 1.2, "m:c9dfe6"); [q.ball(sx * .84, .3, 1.15 + j * .28, .06, LAMP, 7, 5) for sx in (-1, 1) for j in range(5)]; [q.spin(-.7 + j * .2, 0, .78, [(0, .04), (.1, .04), (.14, .02)], (RED, ROSE, AMBER, PLUM)[j % 4], 7) for j in range(7)]
            chair(W, B, x - 1.2, y, 0, 90, RED)
        person(W, "Makeup_Coco", (2.4, -3.6, 0), -60, HOLD, "paint", ["Hold still. I am painting on a personality.", "Barnaby needs two hours. One for each chin."], "Coco, make-up", hold=lambda p: p.rod((0, .05, -.3), (0, .25, -.28), .012, TEAK, 5), apron=ROSE, Shirt=4, Coat="447873", Cut=23, Hair="c46a6a", Skin="ffc99c")
        guest(W, "Star_Waiting", (3.75, -.4, 0), -90, SIT, "idle", solid=False, formal=True); clothes_rail(W, B, -4.4, -6, 0, 90, 2.4, 31); clothes_rail(W, B, -4.4, -2.6, 0, 90, 2.4, 32); rug(W, B, -.6, 3.6, 0, 0, 4, 2.6, PLUM); sofa(W, B, 2.6, 7.6, 0, 0, 2.4, PLUM, GOLD)
        person(W, "Wardrobe_Iris", (-.6, 6.6, 0), 190, STAND, "idle", ["If it sparkles, it is itchy. That is the law of wardrobe."], "Iris, wardrobe mistress", Shirt=9, Coat="221d28", Neck=1, Specs=1, Cut=2, Hair="a8a2a1"); board(m, "DRESSING ROOMS", 0, -8.7, 3.4, 4.8, .6, PLUM, GOLD, "+y")


def canteen():
    with W.place(24.5, -31, F):
        m = W.pen(B)
        counter(W, B, 0, 6.2, 0, 0, 6.4, .8, TEAL, stools=0); kitchen(W, B, 0, 8.5, 0, 0, 8, NAVY, name="CanteenStove", cups=False); person(W, "Cook_Dot", (0, 7.1, 0), 180, SERVE, "cook", ["Props ate the display sandwich again. It was painted foam.", "The soup is whatever was in yesterday's sitcom."], "Dot, canteen", apron=WHITE, chefhat=True, Shirt=4, Coat="c46a6a", Skin="f2b98f")
        feast(m, 0, 6.2, 1.18, 5.4, 44); goal(W, "taste", (0, 5.4, 1.2), "Order lunch", "Canteen", items=["a sandwich that has been on television", "soup with subtitles", "a custard pie, for eating, they insist", "chips, the only honest thing in the building"], verb="You get", reach=2.2)
        for k, (x, y) in enumerate(((-3, 1.6), (2.8, 1.6), (-3, -3), (2.8, -3), (0, -6.4))):
            round_table(W, B, x, y, 0, 0, .7, CREAM); [chair(W, B, x + 1.1 * cos(radians(a)), y + 1.1 * sin(radians(a)), 0, a - 90, (RED, AMBER)[k % 2]) for a in (35, 215)]
        a = radians(215); guest(W, "Extra_Roman", (-3 + 1.1 * cos(a), 1.6 + 1.1 * sin(a), 0), -55, SIT, "sip", solid=False, Cape=2, CapeColor=RED, Coat="daa445", crest=lambda h: (h.lathe([(.2, .32, .29), (.4, .3, .27), (.5, .06, .06)], GOLD, 12), [h.ball(0, .14 - k * .07, .54 - .01 * k * k, .07, RED, 6, 4) for k in range(5)])); a = radians(35); guest(W, "Extra_Alien", (2.8 + 1.1 * cos(a), -3 + 1.1 * sin(a), 0), 125, SIT, "idle", solid=False, Skin="8fbf6a", Coat="5b3f86", crest=lambda h: [(h.rod((s * .12, 0, .4), (s * .2, .05, .72), .015, LEAF, 5), h.ball(s * .2, .05, .75, .06, "g:b8ff7a", 8, 5)) for s in (-1, 1)]); board(m, "CANTEEN", 0, -8.7, 3.4, 3.6, .6, TEAL, CREAM, "+y")
        person(W, "Extra_Dino", (4.6, -6.2, 0), 60, STAND, "idle", ["I am in every crowd you have ever seen.", "Today I am a man, sitting."], "Dino, professional extra", Shirt=11, Coat="447873", Cut=15)


# ---------------------------------------------------------------- the stunt street
def backlot():
    m = W.pen(S)
    fronts = [(-27, 11, 7.5, "a5402c", "SALOON", TEAK), (-16, 9, 9.5, "c9a46a", "BANK", CREAM), (-7, 7, 6.8, TEAL, "BARBER", CREAM), (8, 9, 8.6, "6d7f95", "HOTEL", RED), (17.5, 8, 7.2, "c46a6a", "MILLINER", CREAM), (27, 10, 9.0, "71813a", "ROXY", AMBER)]
    y = 62
    for k, (x, wd, h, c, t, cc) in enumerate(fronts):
        a, b = x - wd / 2, x + wd / 2
        m.slabs(a, b, y, y + .3, 0, h, c); W.hard(x, y + .15, 0, wd, .5, h); m.slabs(a - .15, b + .15, y - .35, y + .35, h, h + .35, CREAM); m.slabs(a, b, y - .12, y, 3.4, 3.75, CREAM); board(m, t, x, y - .22, 4.2, wd * .7, .8, cc if cc != CREAM else NAVY, CREAM if cc != CREAM else GOLD); m.slabs(x - .7, x + .7, y - .06, y, 0, 2.5, CLAY); m.ball(x + .5, y - .1, 1.2, .07, GOLD, 7, 5)
        for q in (-1, 1):
            m.slabs(x + q * wd * .32 - .7, x + q * wd * .32 + .7, y - .05, y, .9, 2.7, "s:3d6f86"); [m.slabs(x + q * wd * .28 - .5, x + q * wd * .28 + .5, y - .05, y, z0, z0 + 1.5, "s:3d6f86") for z0 in [5.2] * (h > 6.5)]; m.slabs(x + q * wd * .32 - .85, x + q * wd * .32 + .85, y - .16, y, .75, .9, CREAM)
        if k % 2 == 0: awning(m, a + .4, b - .4, y - .05, 3.3, c if k else RED)
        for q in range(int(wd / 3)):                       # it is only a front
            px = a + 1.5 + q * 3; m.rod((px, y + .3, h * .85), (px, y + 3.4, 0), .08, TEAK, 5); m.rod((px, y + .3, .3), (px, y + 3.4, 0), .06, TEAK, 5)
    W.thing("say", (-27, 60.8, 1.2), "Knock on the saloon door", words=["It is painted on. Behind it is a plank and a Wednesday.", "Still painted on."], sound="clunk", reach=2.0)
    # jump tower and air bag
    tx, ty, th = -33, 40, 7.0
    for i in (-1, 1):
        for j in (-1, 1):
            m.rod((tx + i * 1.8, ty + j * 1.8, 0), (tx + i * 1.8, ty + j * 1.8, th + 2.6), .1, RED, 7)
        for k in range(4):
            m.rod((tx + i * 1.8, ty - 1.8, k * 1.7), (tx + i * 1.8, ty + 1.8, k * 1.7 + 1.7), .04, CREAM, 5); m.rod((tx - 1.8, ty + i * 1.8, k * 1.7), (tx + 1.8, ty + i * 1.8, k * 1.7 + 1.7), .04, CREAM, 5) if i > 0 else None
    lift(W, S, tx - 3.1, ty - .0, 1.9, th)
    planks(W, S, tx - 2, tx + 2.4, ty - 2, ty + 2, th, TEAK); planks(W, S, tx - 4.1, tx - 2, ty + .95, ty + 3.2, th, TEAK); planks(W, S, tx - 2, tx + 2.4, ty + 2, ty + 3.2, th, TEAK); gable(W, S, tx - 2, tx + 2, ty - 2, ty + 2, th + 2.6, 1.1, RED, over=.3, end=CREAM)
    for a, b in (((tx - 2, ty - 2), (tx + 2.4, ty - 2)), ((tx - 4.1, ty + 3.2), (tx + 2.4, ty + 3.2)), ((tx - 4.1, ty + .95), (tx - 4.1, ty + 3.2)), ((tx - 2, ty - 2), (tx - 2, ty + .95))): railing(W, S, a, b, th, GOLD, INK)
    bx = tx + 7.2
    m.cbox(bx, ty, .75, 7.4, 7.0, 1.5, "3f86a8", .3); m.cyl(bx, ty, 1.5, 1.52, 2.0, RED, 24); m.cyl(bx, ty, 1.52, 1.54, 1.3, WHITE, 24); m.cyl(bx, ty, 1.54, 1.56, .6, RED, 20); [m.box(bx + q * 1.8, ty, .76, .08, 7.06, 1.52, AMBER) for q in (-1, 0, 1)]; W.hard(bx, ty, 0, 7.4, 7, 1.45)
    for j in range(4): m.slabs(bx - 3.3, bx - 1.5, ty - 4.1 - j * .42, ty - 3.7 - j * .42, 0, 1.2 - j * .3, AMBER); W.hard(bx - 2.4, ty - 3.7 - j * .42 - .1, 0, 1.8, .42, 1.2 - j * .3)
    for s in (-1, 1): m.cbox(bx - 2.4 + s * 1.0, ty - 4.5, .6, .12, 1.9, 1.2, "3f86a8", .03)
    W.zone("leap", bx - 3.6, bx + 3.6, ty - 3.4, ty + 3.4, 1.2, 2.6, tick="High fall", title="Stunt coordinator", words=["Beautiful! Nobody was expecting the somersault, least of all you!", "Again! That one had feeling!"]); GOALS.append("High fall")
    board(m, "JUMP HERE", tx + 2.5, ty, th - .6, 3.4, .7, RED, WHITE, "+x"); label(m, "HIGH FALL", tx - 2.0, ty - 3.2, 0, "-y", 1.2, "Walk off the open side")
    person(W, "Stunt_Rocky", (tx + .6, ty - 4.2, 0), 190, WAVE, "wave", ["Take the lift up and walk off the open side. Yes, that is all of it.", "I have broken every bone except the funny one."], "Rocky Falls, stunt coordinator", Shirt=10, Coat="daa445", Pants="daa445", Cut=14, beard=1, Skin="e7a777", crest=None)
    # the exploding car
    cx, cy = 14, 46
    c = Pen()
    c.cbox(0, 0, .62, 1.9, 4.4, .6, RED, .14); c.cbox(0, -.2, 1.16, 1.7, 2.2, .62, "s:3d6f86", .14); c.cbox(0, -.2, 1.5, 1.55, 2.0, .1, RED, .04); [c.disc(i * .9, j * 1.4, .4, .4, .24, INK, "x", 14) for i in (-1, 1) for j in (-1, 1)]; [c.disc(i * 1.03, j * 1.4, .4, .2, .04, CHROME, "x", 10) for i in (-1, 1) for j in (-1, 1)]; [c.ball(i * .65, 2.2, .68, .15, LAMP, 8, 5) for i in (-1, 1)]; c.box(0, 2.24, .42, 1.9, .12, .16, CHROME); c.text("STUNT", .97, 0, .66, .4, WHITE, "+x")
    W.node("StuntCar", c, (cx, cy, 0), 90); W.hard(cx, cy, 0, 4.4, 1.9, 1.2)
    sc = Pen(); sc.cyl(0, 0, 0, .03, 2.4, INK, 12); [sc.box(1.1 * cos(k * 2.1), 1.0 * sin(k * 1.7), .14, .5, .3, .2, COAL, tilt_z=k) for k in range(7)]; W.node("Scorch", sc, (cx, cy, .01), hide=True)
    for k in range(10):
        a = k * tau / 10; px, py = cx + 5.2 * cos(a), cy + 4.4 * sin(a); m.lathe([(0, .2, .2, py, px), (.06, .2, .2, py, px), (.08, .13, .13, py, px), (.6, .03, .03, py, px)], "e8834a", 9); m.lathe([(.28, .105, .105, py, px), (.4, .078, .078, py, px)], WHITE, 9)
    goal(W, "scene", (cx - 8.2, cy - 5.2, 1.1), "Press the big red button", "Exploding car", length=12, spots=[[cx, cy, 1.2], [cx + 1, cy + .6, 2.4]], title="", reach=1.9, steps=[[0, "say", "Rocky Falls", "Is everybody clear? Is the GOOSE clear? Three... two..."], [2.4, "fx", "sparks", 0], [2.8, "fx", "blast", 0], [3.0, "fx", "blast", 1], [2.9, "show", "Scorch"], [2.9, "move", "StuntCar", [0, 0, 8.5], 1.0], [2.9, "turn", "StuntCar", "x", 360, 2.0], [3.9, "drop", "StuntCar", [0, 0, -8.5], 1.1], [5.0, "sound", "boom"], [5.0, "fx", "sparks", 0], [6.0, "say", "Rocky Falls", "Landed on its wheels! Who wants to drive it home?"], [6.2, "sound", "fanfare"]])
    m.cbox(cx - 8.2, cy - 4.7, .5, .9, .6, 1.0, AMBER, .04); m.cyl(cx - 8.2, cy - 4.8, 1.0, 1.06, .3, INK, 16); m.lathe([(1.06, .24, .24, cy - 4.8, cx - 8.2), (1.16, .2, .2, cy - 4.8, cx - 8.2), (1.2, .02, .02, cy - 4.8, cx - 8.2)], "g:ff5a4a", 16); W.hard(cx - 8.2, cy - 4.7, 0, .9, .6, 1.0)
    # breakaway fight, pie gallery
    px, py = 34, 34
    p = Pen(); p.cyl(0, 0, -.02, .03, .2, STEEL, 12); p.lathe([(.03, .19, .19), (.1, .14, .14), (.16, .02, .02)], WHITE, 12); W.node("Pie", p, (px, py, -4), hide=True)
    names, ends = [], []
    for k in range(5):
        x, yy = px - 4 + k * 2, py + 9 + (k % 2)
        person(W, f"Dummy_{k}", (x, yy, 0), 180, STAND, "still", talk=False, solid=False, **dict(dict(Shirt=6, Outer=6, OuterColor=(INK, NAVY, PLUM, CLAY, TEAL)[k], Coat="fff4da", Pants="221d28", Skin="dcb873", Cut=17, Hair="dcb873"))); names.append(f"Dummy_{k}"); ends.append([x, yy, 1.45]); m.cyl(x, yy, 0, .04, .4, INK, 14)
    m.cbox(px, py + 1.1, .45, 6, .8, .9, RED, .05); W.hard(px, py + 1.1, 0, 6, .8, .9); [(m.cyl(px - 2.6 + k * .65, py + 1.1, .9, .93, .2, STEEL, 12), m.lathe([(.93, .19, .19, py + 1.1, px - 2.6 + k * .65), (1.0, .14, .14, py + 1.1, px - 2.6 + k * .65), (1.06, .02, .02, py + 1.1, px - 2.6 + k * .65)], WHITE, 10)) for k in range(9)]
    m.slabs(px - 6, px + 6, py + 12, py + 12.2, 0, 3.6, VIOLET); W.hard(px, py + 12.1, 0, 12, .3, 3.6); board(m, "PIE THE EXECUTIVES", px, py + 11.9, 3.1, 8, .8, RED, CREAM)
    goal(W, "shoot", (px, py, 1.0), "Throw custard pies", "Custard pies", turn=0, node="Pie", ends=ends, nodes=names, r=.55, speed=18, drop=9.8, ammo=8, need=5, what="pies", rings=False, splat=["fff8ea", "f2c9d0"], title="Props department", words="Five executives. They cancelled a much loved programme. You have eight pies.", cheer=["All %d! The programme has been renewed for nine series.", "%d pied. The rest have called a meeting."], reach=2.2)
    person(W, "Props_Nan", (px - 4.0, py + .2, 0), -50, HOLD, "idle", ["They are dummies. The pies are real. It used to be the other way round."], "Nan, props", hold=tray, Shirt=13, Coat="447873", Cut=2, Hair="a8a2a1")
    # flying green screen
    gx, gy = -4, 38
    m.slabs(gx - 4, gx + 4, gy + 3, gy + 3.2, 0, 5, "4fb858"); m.slabs(gx - 4, gx + 4, gy - 1.4, gy + 3, 0, .05, "4fb858"); W.hard(gx, gy + 3.1, 0, 8, .3, 5); [m.rod((gx + s * 3.9, gy + 3.2, 4.8), (gx + s * 3.9, gy + 5, 0), .08, TEAK, 6) for s in (-1, 1)]
    q = Pen(); q.box(0, 0, 2.5, 8, .06, 5, "101a38"); r = random.Random(8); [q.ball(r.uniform(-3.8, 3.8), -.05, r.uniform(.3, 4.8), r.uniform(.02, .05), LAMP, 5, 3) for _ in range(60)]; q.ball(2.4, -.1, 3.7, .7, "e8b070", 14, 9); q.lathe([(3.68, 1.0, .12, -.1, 2.4), (3.72, 1.0, .12, -.1, 2.4)], "c9a860", 20); q.disc(-2.2, -.08, 1.4, .9, .06, "3f86a8", n=20); W.node("SpaceDrop", q, (gx, gy + 2.95, 0), hide=True)
    person(W, "Hero_Max", (gx, gy + 1.2, .05), 180, dict(STAND, arm=(-4, 165), fore=(11, 5)), "still", ["I do all my own standing in front of things."], "Captain Maximum", Shirt=14, Coat="3f86a8", Trim="eba952", Knit=RED, Pants="bd3f2d", Cape=3, CapeColor=RED, Cut=14, Hair="241f28")
    goal(W, "toggle", (gx + 2.6, gy - .8, 1.1), "Add the special effects", "Special effects", off="Turn the effects off", show=["SpaceDrop"], hover=["Hero_Max", 1.5], sound="whoosh", reach=2.2, words="He is flying! In space! Without lunch!")
    tv_camera(gx - 2.6, gy - 4.4, -18, 0, S, "Cam_FX"); tv_camera(cx - 3, cy - 8.4, -15, 0, S, "Cam_Boom"); tv_camera(bx + 1.5, ty - 8, 10, 0, S)
    for k, (x, yy, a) in enumerate(((-19, 52, 40), (2, 55, -30), (22, 54, 130), (-9, 48, 200))): guest(W, f"Backlot_{k}", (x, yy, 0), a, HOLD if k % 2 else STAND, "idle", **(CREW if k % 2 else {}), **({"hold": clipboard} if k % 2 else {}))
    W.room("Stunt street", -45, 45, 21, 62, -1, 12); W.room("Jump tower", tx - 4.2, tx + 2.4, ty - 2, ty + 3.2, 6.4, 9.6)


def grounds():
    g = W.pen("Ground", flat=True)
    flat(g, rect(-80, 80, -95, 90), [(rect(-48.2, 48.2, -22, 20.2), None), (rect(-30.2, 30.2, -40.2, -21), None), (rect(-46, 46, 20, 62.3), "b9aa8c"), (rect(-6, 6, -78, -40), "dccfae"), (ngon(0, -58, 13, 36), "dccfae"), (rect(-80, 80, -88, -78), COAL)], LAWN)
    W.hard(0, -2, -.5, 160, 190, .5)
    for x, y, a, b in ((-58, 0, .4, 160), (58, 0, .4, 160), (0, 68, 116, .4), (0, -78, 116, .4)): W.hard(x, y, 0, a, b, 5)
    m = W.pen(S)
    for s in (-1, 1):
        hedge(W, S, *sorted((s * 10, s * 56)), -76.6, -75.6); lamppost(W, S, s * 7.4, -50); lamppost(W, S, s * 7.4, -68); bench(W, S, s * 9.4, -58, 0, -90 * s); hedge(W, S, *sorted((s * 57, s * 58)), -75, 66)
        for k in range(4): tree(W, S, s * (20 + k * 9), -62 + 7 * (k % 2), 0, 5.6 + k % 2, k); flowers(m, s * (12 + k * 3), -42.4, 0, .7, 11)
        for k in range(3):
            for j in range(2): tree(W, S, s * 53, -12 + k * 26 + j * 9, 0, 6, k + j)
    m.cyl(0, -58, 0, .5, 3.0, NAVY, 24); m.cyl(0, -58, .5, .56, 3.1, GOLD, 24); W.hard(0, -58, 0, 5, 5, .6)   # a television set with a fountain of film
    m.cbox(0, -58, 2.6, 4.2, 2.2, 3.2, TEAK, .2); m.cbox(-.4, -59.12, 2.7, 2.9, .12, 2.3, CREAM, .08); W.hard(0, -58, .5, 4.2, 2.2, 3.8); m.box(-.4, -59.2, 2.7, 2.6, .04, 2.0, SCREEN); m.text("HELLO", -.4, -59.26, 2.7, .7, NAVY, "-y")
    for k in range(2): m.disc(1.6, -59.16, 3.3 - k * .9, .26, .12, GOLD, n=14)
    for s in (-1, 1): m.rod((0, -58, 4.2), (s * 1.5, -58, 6.2), .05, STEEL, 6); m.ball(s * 1.5, -58, 6.25, .13, RED, 8, 5); [m.rod((s * 1.6, -58 + t * .8, 1.1), (s * 1.9, -58 + t * 1.0, .5), .09, NAVY, 7) for t in (-1, 1)]
    board(m, "AUDIENCE TODAY", -11, -48, 2.5, 4, .6, RED, CREAM); [(m.rod((-11 + s * 1.6, -47.9, 0), (-11 + s * 1.6, -47.9, 2.3), .06, NAVY, 7), W.hard(-11 + s * 1.6, -47.9, 0, .15, .15, 2.4)) for s in (-1, 1)]
    for k, (x, y, a) in enumerate(((-3, -48.5, 10), (-4.2, -50, 5), (-3.2, -51.6, 0), (4, -64, 200), (6, -46.6, -30))): guest(W, f"Fan_{k}", (x, y, 0), a, (STAND, WAVE)[k == 4], ("idle", "wave")[k == 4], scale=(1, .8)[k % 2])
    person(W, "Usher_Bill", (3.6, -44.9, 0), 170, WAVE, "wave", ["Audience to the left, contestants to the right. You look like a contestant.", "If the sign says applaud, applaud. If the sign says run, run."], "Bill, usher", Shirt=8, Coat="bd3f2d", Trim="eba952", Hat=11, HatColor=RED, Skin="935940"); W.room("Studio plaza", -56, 56, -78, -40, -1, 8)


def main():
    shell(); lobby(); quiz(); sitcom(); talent(); house(); newsroom(); control(); dressing(); canteen(); backlot(); grounds()
    W.lay["info"].update(title="Avalon Television", spawn=[0, -71, .1], turn=0.0, goal="Screen credits", goals=GOALS, intro="Every stage is recording today. Earn all %d screen credits." % len(GOALS), goal_done="Roll the credits: your name is on every one of them, spelled wrong only twice.",
                         walks=[["into the lobby", [0, -46, .1], 0, 3.0, 1, -38, 1], ["up to the talent stage", [6.8, 2, .4], 0, 2.6, 2, 1.0, 1], ["up the air bag steps", [-28.2, 34.6, .1], 0, 1.8, 2, 1.0, 1]],
                         shots=[["front", [-12, -72, 3], [2, -40, 6], []], ["quiz", [-36.5, -6.5, 3.4], [-36, 8, 2.2], ["Spin the wheel"]], ["podium", [2.6, 0, 0], [0, 0, 0], ["Play Wheel of Misfortune"]], ["sitcom", [-14, -.5, 2.8], [-13, 11, 1.3], []], ["talent", [6.2, 0, 0], [0, 0, 0], ["Perform your act"]], ["house", [39, -6.8, 2.4], [30, -3, 1.0], []], ["control", [-24.5, -29.6, 2.0], [-24.5, -22.4, 2.4], []], ["news", [-17.6, -35.6, 2.4], [-13, -27, 1.4], ["Present the weather"]], ["boom", [4, 36, 3], [14, 47, 2.4], ["Press the big red button"]], ["pies", [2, 0, 0], [0, 0, 0], ["Throw custard pies"]]])
    print(len(GOALS), "goals")
    W.finish()
    W.shots([
        ("studio_front", (-26, -84, 12), (3, -34, 5.5), 28, []),
        ("studio_cutaway", (0, -74, 84), (0, 6, 0), 28, [R, "Dish_0", "Dish_1"]),
        ("wheel_of_misfortune", (-41, -7.6, 4.2), (-35.6, 6, 2.2), 20, []),
        ("sitcom_set", (-13.6, -1.4, 3.6), (-13.4, 11, 1.4), 18, []),
        ("talent_stage", (20, -5.5, 4.8), (12.5, 9, 2.6), 19, []),
        ("the_house", (44.6, -6.8, 3.0), (33, -3, 1.0), 17, []),
        ("newsroom", (-9, -38.8, 3.6), (-14.6, -27, 1.4), 17, []),
        ("control_room", (-20.4, -38.6, 3.4), (-25.4, -24, 1.8), 17, []),
        ("dressing_rooms", (9.2, -39, 3.2), (14.6, -28, 1.2), 17, []),
        ("canteen", (29, -39, 3.4), (23.4, -28, 1.0), 17, []),
        ("stunt_street", (0, 22.6, 11), (0, 56, 2), 20, []),
        ("studio_lobby", (6.8, -39, 3.2), (-2, -27, 1.6), 17, []),
    ])


main()
