"""Shared dimensions of Titan Dam. Valley floor is z = 0; the arch centre lies downstream at (0, -R)."""
from math import cos, degrees, radians, sin

R = 260.0                                                  # upstream face
CREST, WATER, TAIL = 180.0, 169.5, 5.0
HALF = degrees(420 / (2 * R))                              # 420 m of crest
GR = 253.0                                                 # gallery centre line
STEP = degrees(10 / GR)                                    # one 10 m gallery cell
LEVELS = [8 + 14 * k for k in range(12)]
LIFTS = (-8, 12)                                           # gallery cells with a lift
BAY0, BAY, BAYS = 3.0, 2.75, 8                             # spillway: first angle, width, gates
SILL = 158.0
DECK = 15.0                                                # powerhouse yard and generator floor
ADIT = -5                                                  # gallery cell that leads to the powerhouse


def thick(z):
    return 12 + max(0.0, 168 - z) / 168 * 40


def polar(r, deg, z=0.0):
    """World point at radius r and angle deg from the crown; +deg is east."""
    a = radians(deg)
    return (r * sin(a), -R + r * cos(a), z)


def span(level):
    """First and last gallery cell of a level."""
    e = level // 3
    return LIFTS[0] - e, LIFTS[1] + e


def floor_half(z):
    """Half width of the valley at height z beside the dam."""
    return 112 + 78 * max(0.0, z) / 180
