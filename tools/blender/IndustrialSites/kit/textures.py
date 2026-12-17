"""Tileable PBR sets painted with numpy: albedo, normal and packed occlusion / roughness / metallic, plus emission.

Albedo stays pale because the paint colour comes from the mesh's vertex colours.
"""
from pathlib import Path
import bpy
import numpy as np

OUT = Path(__file__).resolve().parent.parent / "out" / "textures"
# name: (pixels, metres per repeat, roughness, metallic, bump)
SETS = {
    "rock": (2048, 9.0, .92, 0, 5.0), "concrete": (2048, 6.0, .86, 0, 1.6), "grass": (2048, 8.0, .97, 0, 3.0),
    "dirt": (2048, 8.0, .95, 0, 3.2), "gravel": (1024, 3.0, .93, 0, 5.0), "asphalt": (1024, 4.0, .9, 0, 1.8),
    "paint": (1024, 2.0, .48, .15, .5), "steel": (1024, 2.0, .36, .85, .7), "rust": (1024, 2.0, .88, .25, 2.4),
    "rubber": (512, 1.0, .85, 0, 1.0), "wood": (1024, 2.0, .72, 0, 1.8), "brick": (1024, 2.0, .88, 0, 3.0),
    "tile": (1024, 2.0, .3, 0, 1.4), "plaster": (512, 3.0, .9, 0, .5), "fabric": (512, .6, .95, 0, 1.4),
    "leaf": (512, 1.5, .85, 0, 2.6), "bark": (512, 1.0, .95, 0, 4.0), "glow": (512, 1.0, .5, 0, 0),
    "water": (512, 6.0, .1, 0, 0), "screen": (512, 1.0, .25, 0, 0), "glass": (512, 4.0, .08, 0, .05),
}


def noise(n, scale, seed, power=1.6):
    """Periodic noise: random phases under a band-limited spectrum."""
    r = np.random.default_rng(seed)
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(n) * n, np.fft.rfftfreq(n) * n, indexing="ij"))
    a = np.exp(-(scale / np.maximum(f, 1e-3)) ** 2) / np.maximum(f, 1) ** power
    h = np.fft.irfft2(a * np.exp(2j * np.pi * r.random(f.shape)), s=(n, n))
    h = (h - h.mean()) / h.std()
    return np.clip(h * .2 + .5, 0, 1)


def cells(n, count, seed):
    """Distance to the two nearest scattered points, wrapped: pebbles and cracks."""
    r = np.random.default_rng(seed)
    m = n // 2
    g = int(count ** .5)
    p = (np.stack(np.meshgrid(np.arange(g), np.arange(g), indexing="ij"), -1) + r.random((g, g, 2)) * .9) / g
    y, x = np.meshgrid(np.arange(m) / m, np.arange(m) / m, indexing="ij")
    cy, cx = (y * g).astype(int), (x * g).astype(int)
    d1, d2 = np.full((m, m), 9.0), np.full((m, m), 9.0)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            q = p[(cy + i) % g, (cx + j) % g]
            dy, dx = np.abs(q[..., 0] - y), np.abs(q[..., 1] - x)
            d = np.hypot(np.minimum(dy, 1 - dy), np.minimum(dx, 1 - dx)) * g
            d2 = np.minimum(d2, np.maximum(d, d1))
            d1 = np.minimum(d1, d)
    return np.kron(d1, np.ones((2, 2))), np.kron(d2, np.ones((2, 2)))


def lines(n, rows, cols, gap, shift=0.0):
    """1 inside a block, 0 in the joint."""
    y, x = np.meshgrid(np.arange(n) / n, np.arange(n) / n, indexing="ij")
    r = np.floor(y * rows)
    fy, fx = (y * rows) % 1, (x * cols + (r % 2) * shift) % 1
    e = np.minimum(np.minimum(fy, 1 - fy) / rows, np.minimum(fx, 1 - fx) / cols)
    return np.clip(e / gap, 0, 1), r * 31 + np.floor((x * cols + (r % 2) * shift) % cols)


def surface(name, n):
    """Height 0..1 and brightness 0..1."""
    s = sum(map(ord, name))
    a, b = noise(n, 3, s), noise(n, 40, s + 1, 1.0)
    if name == "rock":
        d1, d2 = cells(n, 100, s)
        h = .55 * a + .12 * np.clip((d2 - d1) * 2.5, 0, 1) + .33 * b
        return h, .74 + .34 * (h - .5) + .12 * (b - .5)
    if name in ("gravel", "asphalt"):
        d1, _ = cells(n, 900 if name == "gravel" else 2500, s)
        h = np.clip(1 - d1 * 1.3, 0, 1) ** .6
        return h * .8 + b * .2, (.62 + .3 * h + .12 * (a - .5)) if name == "gravel" else (.78 + .1 * h + .1 * (a - .5))
    if name == "brick":
        m, k = lines(n, 16, 8, .006, .5)
        t = np.random.default_rng(3).random(4096)[k.astype(int) % 4096]
        return m * .8 + b * .2, .68 + m * (.12 + .16 * t) + .08 * (b - .5)
    if name == "tile":
        m, _ = lines(n, 4, 4, .004)
        return m, .72 + .22 * m + .04 * (a - .5)
    if name == "wood":
        y, x = np.meshgrid(np.arange(n) / n, np.arange(n) / n, indexing="ij")
        m, k = lines(n, 8, 1, .003)
        g = noise(n, 4, s)[:, :: 1]
        grain = .5 + .5 * np.sin(2 * np.pi * (y * 64 + 3 * g[:, (x[0] * n // 8).astype(int)]))
        t = np.random.default_rng(5).random(64)[k.astype(int) % 64]
        return m * (.7 + .3 * grain), .62 + .16 * m + .12 * grain * m + .12 * t
    if name in ("fabric", "bark", "leaf"):
        y, x = np.meshgrid(np.arange(n) / n, np.arange(n) / n, indexing="ij")
        w = {"fabric": np.sin(x * 400 * np.pi) * np.sin(y * 400 * np.pi), "bark": np.sin(2 * np.pi * (x * 14 + 2 * a)), "leaf": np.sin(2 * np.pi * (x * 9 + y * 9 + 2 * a))}[name]
        return .5 + .3 * w + .2 * (b - .5), .8 + .12 * w + .12 * (a - .5)
    if name == "steel":
        y = np.tile(noise(n, 60, s, .6)[:, :1], (1, n))
        return .6 * y + .4 * b, .84 + .14 * (y - .5) + .1 * (a - .5)
    if name == "paint":
        chips = np.clip((noise(n, 22, s + 4, 1.2) - .86) * 14, 0, 1)
        return .7 - .4 * chips + .1 * b, .93 - .3 * chips + .07 * (a - .5)
    if name == "concrete":
        m, _ = lines(n, 2, 3, .0015)
        pores = np.clip((noise(n, 90, s + 4, .4) - .8) * 8, 0, 1)
        streak = np.tile(noise(n, 8, s + 6)[:1, :], (n, 1))
        return .55 * m + .25 * a + .2 * b - .3 * pores, .84 + .08 * (a - .5) + .09 * (streak - .5) - .1 * pores - .07 * (1 - m)
    k = {"rust": .4, "dirt": .34, "grass": .4}.get(name, .06)
    return .5 * a + .5 * b, .82 + k * (a - .5) + k * .7 * (b - .5)


def picture(n):
    """A control-room display: traces, bars and a mimic line."""
    e = np.zeros((n, n, 3)) + (.01, .05, .08)
    r = np.random.default_rng(8)
    for k in range(8):
        e[:, int(k * n / 8)] = e[int(k * n / 8)] = (.03, .16, .2)
    for c, y0 in (((.2, 1, .8), .72), ((1, .7, .2), .55)):
        y = (y0 + .06 * np.sin(np.arange(n) * .05 + y0 * 9) + .03 * r.random(n)) * n
        for t in range(4):
            e[np.clip(y.astype(int) + t, 0, n - 1), np.arange(n)] = c
    for k in range(10):
        x, h = int((.06 + k * .09) * n), int(r.uniform(.08, .34) * n)
        e[20:20 + h, x:x + int(.055 * n)] = (.15, .65, 1) if k % 4 else (1, .35, .25)
    return e


def save(name, rgb):
    n = rgb.shape[0]
    im = bpy.data.images.new(name, n, n)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.dstack([np.clip(rgb, 0, 1), np.ones((n, n))]).astype(np.float32).ravel())
    im.file_format, im.filepath_raw = "JPEG", str(OUT / f"{name}.jpg")
    im.save(quality=92)
    bpy.data.images.remove(im)


def paint_all():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (n, _, rough, metal, bump) in SETS.items():
        if name == "screen":
            save("screen_emission", picture(n))
        h, val = (np.full((n, n), .5), np.full((n, n), .95)) if name in ("glow", "screen", "glass", "water") else surface(name, n)
        warm = {"rust": (1, .86, .74), "rock": (1, .985, .96), "dirt": (1, .97, .92)}.get(name, (1, 1, 1))
        save(f"{name}_albedo", val[..., None] * np.array(warm) * (.1 if name == "screen" else 1))
        gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * bump * n / 1024
        gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * bump * n / 1024
        nrm = np.dstack([-gx, -gy, np.ones_like(h)])
        save(f"{name}_normal", nrm / np.linalg.norm(nrm, axis=2, keepdims=True) * .5 + .5)
        ao = np.clip(1 - .5 * np.clip(.5 - h, 0, 1), 0, 1)
        save(f"{name}_orm", np.dstack([ao, np.clip(rough + .18 * (.5 - h), .03, 1), np.full_like(h, metal) * np.clip(val * 1.15, 0, 1)]))
    print("DONE textures", len(list(OUT.glob("*.jpg"))))
