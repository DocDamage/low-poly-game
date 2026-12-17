"""
WorldBuilder Asset Generator: Desert Ghost Town Supernatural Encounters & Cast (12 Assets)
  Row 1 (6 Supernatural Encounters):
    1. Ghost_PhantomTrainCar     - Spectral teal glowing ghost caboose on haunted iron rails
    2. Ghost_SelfPlayingPiano    - Saloon upright piano w/ glowing ectoplasm green melody orb
    3. Ghost_PossessedMineCart   - Gold ore cart overflowing w/ cursed glowing ingots & spirit wisp
    4. Ghost_HauntedGallowsOak   - Twisted dead desert oak hanging a glowing cursed lantern
    5. Ghost_CursedDesertWell    - Cracked stone well emitting violet phantom vortex
    6. Ghost_RisingGraveCrypt    - Tilted Boot Hill headstone w/ skeletal hand & glowing lantern
  Row 2 (6 Desert Ghost Town Cast):
    7. Char_SpectralGunslinger   - Glowing cyan-white phantom cowboy in duster coat & Stetson
    8. Char_GhostMiner           - Translucent teal miner spirit carrying spectral pickaxe & lamp
    9. Char_SpectralSaloonLady   - Luminous pale-green 1880s saloon apparition in wide gown
   10. Char_LivingProspector     - Weathered bearded gold miner w/ wide brim hat & gold pan
   11. Char_GhostHunter_Occultist - Paranormal researcher w/ EMF meter & spirit camera
   12. Char_BanditOutlaw         - Dusty outlaw w/ red bandana mask & revolver
"""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\DesertGhostTown")

DESERT_DUST = "d49b6b"
WOOD_WEATH = "6b5342"
WOOD_DARK = "423226"
TIMBER_TAN = "8f6d4e"
STONE_GREY = "7c828a"
IRON_RUST = "4f3730"
GOLD_ORE = "ebc02a"
SKIN_TAN = "c98e62"
SKIN_LIGHT = "f2c6a0"
DUSTER_BR = "5e402c"
BANDIT_RED = "bd3228"
HAT_DARK = "2b221e"
BEARD_GREY = "b8c0c8"
EYE_BLACK = "0d0f14"

GHOST_TEAL = "5cf5dc"
GHOST_GREEN = "7dff98"
GHOST_VIOLET = "b86eff"
LANTERN_AMBER = "ffaa2e"


class MeshBuilder:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.colors = []
        self._hex_cache = {}

    def rgba(self, hex_str):
        if hex_str not in self._hex_cache:
            h = hex_str.lstrip("#")
            self._hex_cache[hex_str] = (
                int(h[0:2], 16) / 255.0,
                int(h[2:4], 16) / 255.0,
                int(h[4:6], 16) / 255.0,
                1.0,
            )
        return self._hex_cache[hex_str]

    def box(self, cx, cy, cz, sx, sy, sz, col, tilt_x=0.0, tilt_y=0.0, tilt_z=0.0):
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        corners = [
            Vector((-hx, -hy, -hz)), Vector((hx, -hy, -hz)), Vector((hx, hy, -hz)), Vector((-hx, hy, -hz)),
            Vector((-hx, -hy, hz)), Vector((hx, -hy, hz)), Vector((hx, hy, hz)), Vector((-hx, hy, hz)),
        ]
        rot = Euler((tilt_x, tilt_y, tilt_z), 'XYZ').to_matrix()
        c_vec = Vector((cx, cy, cz))
        off = len(self.verts)
        for p in corners:
            self.verts.append(tuple(c_vec + rot @ p))
        self.faces.extend([
            (off + 3, off + 2, off + 1, off + 0),
            (off + 4, off + 5, off + 6, off + 7),
            (off + 0, off + 1, off + 5, off + 4),
            (off + 1, off + 2, off + 6, off + 5),
            (off + 2, off + 3, off + 7, off + 6),
            (off + 3, off + 0, off + 4, off + 7),
        ])
        self.colors.extend([col] * 6)

    def rod(self, a, b, radius, col, segs=8):
        va, vb = Vector(a), Vector(b)
        d = vb - va
        if d.length < 1e-6:
            return
        dn = d.normalized()
        up = Vector((0.0, 0.0, 1.0)) if abs(dn.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        u = dn.cross(up).normalized()
        v = dn.cross(u).normalized()
        pts = []
        for c in (va, vb):
            for i in range(segs):
                th = tau * i / segs
                pts.append(tuple(c + (u * cos(th) + v * sin(th)) * radius))
        off = len(self.verts)
        self.verts.extend(pts)
        for i in range(segs):
            inext = (i + 1) % segs
            self.faces.append((off + i, off + inext, off + segs + inext, off + segs + i))
            self.colors.append(col)
        self.faces.append(tuple(off + i for i in range(segs - 1, -1, -1)))
        self.faces.append(tuple(off + segs + i for i in range(segs)))
        self.colors.extend([col, col])

    def tapered_cyl(self, cx, cy, z0, z1, r0, r1, col, segs=10):
        pts = []
        for z, r in ((z0, r0), (z1, r1)):
            for i in range(segs):
                th = tau * i / segs
                pts.append((cx + r * cos(th), cy + r * sin(th), z))
        off = len(self.verts)
        self.verts.extend(pts)
        for i in range(segs):
            inext = (i + 1) % segs
            self.faces.append((off + i, off + inext, off + segs + inext, off + segs + i))
            self.colors.append(col)
        self.faces.append(tuple(off + i for i in range(segs - 1, -1, -1)))
        self.faces.append(tuple(off + segs + i for i in range(segs)))
        self.colors.extend([col, col])

    def oval(self, cx, cy, cz, rx, ry, rz, col, n=10, m=4, tilt_z=0.0):
        rot = Euler((0.0, 0.0, tilt_z), 'XYZ').to_matrix()
        c_vec = Vector((cx, cy, cz))
        rings = []
        for j in range(1, m):
            ph = pi * j / m
            sp, cp = sin(ph), cos(ph)
            ring = []
            for i in range(n):
                th = tau * i / n
                p = Vector((rx * sp * cos(th), ry * sp * sin(th), rz * cp))
                ring.append(len(self.verts))
                self.verts.append(tuple(c_vec + rot @ p))
            rings.append(ring)
        top_idx = len(self.verts)
        self.verts.append(tuple(c_vec + rot @ Vector((0.0, 0.0, rz))))
        bot_idx = len(self.verts)
        self.verts.append(tuple(c_vec + rot @ Vector((0.0, 0.0, -rz))))
        for i in range(n):
            inext = (i + 1) % n
            self.faces.append((top_idx, rings[0][i], rings[0][inext]))
            self.faces.append((bot_idx, rings[-1][inext], rings[-1][i]))
            self.colors.extend([col, col])
        for j in range(len(rings) - 1):
            r0, r1 = rings[j], rings[j + 1]
            for i in range(n):
                inext = (i + 1) % n
                self.faces.append((r0[i], r1[i], r1[inext], r0[inext]))
                self.colors.append(col)

    def build_western_char(self, leg_c, torso_c, skin_c, hat_c, gown=False, arm_r=(0.24, 0.14, 0.94), arm_l=(-0.22, 0.08, 0.90)):
        if gown:
            self.tapered_cyl(0.0, 0.0, 0.0, 0.92, 0.38, 0.18, torso_c, segs=10)
        else:
            for sx in (-0.11, 0.11):
                self.box(sx, 0.03, 0.06, 0.12, 0.22, 0.12, HAT_DARK if skin_c != GHOST_TEAL else GHOST_TEAL)
                self.rod((sx, 0.0, 0.12), (sx, 0.0, 0.72), 0.075, leg_c, 7)
        self.oval(0.0, 0.0, 1.02, 0.20, 0.14, 0.32, torso_c, n=10, m=5)
        self.rod((-0.20, 0.0, 1.24), arm_l, 0.055, torso_c, 7)
        self.rod((0.20, 0.0, 1.24), arm_r, 0.055, torso_c, 7)
        self.oval(0.0, 0.01, 1.56, 0.15, 0.16, 0.17, skin_c, n=10, m=5)
        for ex in (-0.055, 0.055):
            self.oval(ex, 0.15, 1.57, 0.025, 0.02, 0.025, EYE_BLACK, n=6, m=3)
        if hat_c is not None:
            self.oval(0.0, 0.0, 1.70, 0.26, 0.26, 0.035, hat_c, n=10, m=3)
            self.oval(0.0, 0.0, 1.78, 0.13, 0.13, 0.11, hat_c, n=8, m=4)

    def build_mesh(self, name, collection):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        ca = mesh.color_attributes.new(name="Wardrobe", type="FLOAT_COLOR", domain="CORNER")
        mesh.color_attributes.active_color = ca
        ca.data.foreach_set("color", [v for f, c in zip(self.faces, self.colors) for _ in f for v in self.rgba(c)])
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        collection.objects.link(obj)
        self.verts.clear()
        self.faces.clear()
        self.colors.clear()
        return obj


def build_all(coll):
    objs = []

    # --- ROW 1: 6 SUPERNATURAL ENCOUNTERS ---
    # 1) Ghost_PhantomTrainCar (iron wheelsets/bogies grounding haunted car onto iron rails!)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.06, 2.8, 1.4, 0.12, IRON_RUST)
    for wx in (-0.85, 0.85):
        for wy in (-0.48, 0.48):
            mb.oval(wx, wy, 0.28, 0.22, 0.08, 0.22, IRON_RUST, n=8, m=3)
    mb.box(0.0, 0.0, 0.96, 2.4, 1.15, 1.15, GHOST_TEAL)
    mb.box(0.0, 0.0, 1.58, 2.6, 1.25, 0.18, GHOST_TEAL)
    mb.box(-0.5, 0.0, 1.88, 0.65, 0.65, 0.45, GHOST_GREEN)
    objs.append(mb.build_mesh("Ghost_PhantomTrainCar", coll))

    # 2) Ghost_SelfPlayingPiano
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.06, 2.2, 1.8, 0.12, WOOD_DARK)
    mb.box(0.0, -0.25, 0.78, 1.55, 0.65, 1.35, WOOD_WEATH)
    mb.box(0.0, 0.18, 0.72, 1.45, 0.35, 0.12, GHOST_GREEN)
    mb.oval(0.0, 0.25, 1.65, 0.28, 0.28, 0.32, GHOST_GREEN, n=8, m=4)
    objs.append(mb.build_mesh("Ghost_SelfPlayingPiano", coll))

    # 3) Ghost_PossessedMineCart
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 2.2, 1.6, 0.16, IRON_RUST)
    mb.box(0.0, 0.0, 0.62, 1.45, 1.05, 0.78, WOOD_DARK)
    mb.oval(0.0, 0.0, 1.05, 0.55, 0.38, 0.24, GOLD_ORE, n=8, m=4)
    mb.oval(0.0, 0.0, 1.55, 0.24, 0.24, 0.34, GHOST_TEAL, n=8, m=3)
    objs.append(mb.build_mesh("Ghost_PossessedMineCart", coll))

    # 4) Ghost_HauntedGallowsOak
    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.08, 1.25, 1.25, 0.14, DESERT_DUST, n=10, m=4)
    mb.rod((-0.3, 0.0, 0.1), (0.0, 0.0, 2.35), 0.18, WOOD_DARK, 7)
    mb.rod((0.0, 0.0, 2.15), (1.05, 0.0, 2.25), 0.10, WOOD_DARK, 6)
    mb.rod((0.95, 0.0, 2.25), (0.95, 0.0, 1.65), 0.025, IRON_RUST, 5)
    mb.oval(0.95, 0.0, 1.52, 0.16, 0.16, 0.22, LANTERN_AMBER, n=8, m=4)
    objs.append(mb.build_mesh("Ghost_HauntedGallowsOak", coll))

    # 5) Ghost_CursedDesertWell
    mb = MeshBuilder()
    mb.tapered_cyl(0.0, 0.0, 0.0, 0.85, 0.85, 0.82, STONE_GREY, segs=12)
    mb.tapered_cyl(0.0, 0.0, 0.85, 1.85, 0.52, 0.22, GHOST_VIOLET, segs=10)
    objs.append(mb.build_mesh("Ghost_CursedDesertWell", coll))

    # 6) Ghost_RisingGraveCrypt
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 2.2, 2.0, 0.16, DESERT_DUST)
    mb.box(0.0, -0.55, 0.72, 0.78, 0.22, 1.15, STONE_GREY, tilt_y=radians(10))
    mb.rod((0.0, 0.25, 0.16), (0.0, 0.25, 0.85), 0.06, GHOST_TEAL, 6)
    mb.oval(0.0, 0.25, 0.92, 0.18, 0.18, 0.18, GHOST_TEAL, n=7, m=3)
    objs.append(mb.build_mesh("Ghost_RisingGraveCrypt", coll))

    # --- ROW 2: 6 DESERT TOWN & GHOST CAST ---
    # 7) Char_SpectralGunslinger
    mb = MeshBuilder()
    mb.build_western_char(GHOST_TEAL, GHOST_TEAL, GHOST_TEAL, GHOST_TEAL)
    mb.box(0.24, 0.26, 0.94, 0.06, 0.28, 0.12, GHOST_GREEN)
    objs.append(mb.build_mesh("Char_SpectralGunslinger", coll))

    # 8) Char_GhostMiner
    mb = MeshBuilder()
    mb.build_western_char(GHOST_TEAL, GHOST_TEAL, GHOST_TEAL, GHOST_TEAL)
    mb.rod((0.24, 0.14, 0.88), (0.24, 0.36, 1.48), 0.035, IRON_RUST, 6)
    mb.oval(0.24, 0.36, 1.50, 0.14, 0.06, 0.06, LANTERN_AMBER, n=6, m=3)
    objs.append(mb.build_mesh("Char_GhostMiner", coll))

    # 9) Char_SpectralSaloonLady
    mb = MeshBuilder()
    mb.build_western_char(GHOST_GREEN, GHOST_GREEN, GHOST_GREEN, None, gown=True)
    objs.append(mb.build_mesh("Char_SpectralSaloonLady", coll))

    # 10) Char_LivingProspector
    mb = MeshBuilder()
    mb.build_western_char(DUSTER_BR, TIMBER_TAN if False else IRON_RUST, SKIN_TAN, HAT_DARK)
    mb.oval(0.0, 0.12, 1.44, 0.11, 0.09, 0.14, BEARD_GREY, n=8, m=4)
    mb.oval(0.24, 0.24, 0.94, 0.18, 0.18, 0.04, IRON_RUST, n=8, m=3)  # Gold pan!
    objs.append(mb.build_mesh("Char_LivingProspector", coll))

    # 11) Char_GhostHunter_Occultist
    mb = MeshBuilder()
    mb.build_western_char(STONE_GREY, DUSTER_BR, SKIN_LIGHT, HAT_DARK)
    mb.box(0.24, 0.24, 0.98, 0.12, 0.22, 0.10, GHOST_TEAL)  # Glowing EMF scanner!
    objs.append(mb.build_mesh("Char_GhostHunter_Occultist", coll))

    # 12) Char_BanditOutlaw
    mb = MeshBuilder()
    mb.build_western_char(HAT_DARK, DUSTER_BR, SKIN_TAN, HAT_DARK)
    mb.box(0.0, 0.14, 1.50, 0.22, 0.08, 0.10, BANDIT_RED)   # Outlaw bandana mask!
    mb.box(0.24, 0.24, 0.94, 0.06, 0.26, 0.12, STONE_GREY)
    objs.append(mb.build_mesh("Char_BanditOutlaw", coll))

    for idx, ob in enumerate(objs):
        row = idx // 6
        col = idx % 6
        ob.location = (-8.25 + col * 3.3, 2.5 - row * 4.8, 0.0)
    return objs


def hex_to_linear(h):
    return tuple((int(h[k:k + 2], 16) / 255.0) ** 2.2 for k in (0, 2, 4))


def apply_preview_materials(objs, emissive_hexes=()):
    emissive_lin = {tuple(round(c, 3) for c in hex_to_linear(h)) for h in emissive_hexes}
    mats = {}
    for obj in objs:
        me = obj.data
        ca = me.color_attributes.active_color
        for poly in me.polygons:
            r, g, b, _ = ca.data[poly.loop_start].color
            rgb = (r ** 2.2, g ** 2.2, b ** 2.2)
            key = tuple(round(c, 4) for c in rgb)
            if key not in mats:
                mat = bpy.data.materials.new(f"GhostCast_Mat_{len(mats)}")
                mat.diffuse_color = (*rgb, 1.0)
                if not mat.node_tree:
                    mat.use_nodes = True
                bsdf = mat.node_tree.nodes.get("Principled BSDF") if mat.node_tree else None
                if bsdf:
                    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
                    bsdf.inputs["Roughness"].default_value = 0.83
                    if tuple(round(c, 3) for c in rgb) in emissive_lin:
                        bsdf.inputs["Emission Color"].default_value = (*rgb, 1.0)
                        bsdf.inputs["Emission Strength"].default_value = 3.2
                mats[key] = mat
            mat = mats[key]
            if mat.name not in [m.name for m in me.materials]:
                me.materials.append(mat)
            poly.material_index = me.materials.find(mat.name)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    coll = bpy.data.collections.new("GhostTownEncounters")
    bpy.context.scene.collection.children.link(coll)

    objs = build_all(coll)
    apply_preview_materials(objs, emissive_hexes=(GHOST_TEAL, GHOST_GREEN, GHOST_VIOLET, LANTERN_AMBER))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "DesertGhostTown_Encounters_Cast.glb"),
        export_format='GLB',
        export_apply=True,
        export_attributes=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "DesertGhostTown_Encounters_Cast.blend"))
    print("Saved DesertGhostTown_Encounters_Cast.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
