"""
WorldBuilder Asset Generator: Maximum-Security Island Prison ("Blackrock Penitentiary")
Modular compound featuring:
  1. Prison_IslandAndPerimeter   - Rocky coastal island, ocean surround, seawall, 4 spotlight guard towers, perimeter fence, helipad & ferry dock
  2. Prison_Cellblock_Cutaway    - Open-front 2-tier Cellblock D (barred cells, orange bunks, Cell #14 escape tunnel breach & dummy!), mess hall & stairs
  3. Prison_Visitation_And_Intake - Reinforced glass visitation booths, security metal detectors, Warden command office & rec yard w/ escape raft!
"""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\IslandPrison")

OCEAN_BLUE = "255d7d"
ROCK_SLATE = "4b525c"
ROCK_DARK = "363c45"
CONCRETE = "b8bec4"
CONCRETE_DARK = "6e7680"
WALL_PRISON = "9ca3ab"
CELL_ORANGE = "eb681e"
STEEL_DARK = "232830"
STEEL_GREY = "586573"
GLASS_TINT = "4e7894"
GRASS_YARD = "4b7a48"
FENCE_DARK = "2d343d"
YELLOW_HAZARD = "ebb024"
FERRY_NAVY = "203a59"
FERRY_WHITE = "edf2f7"
RAFT_ORANGE = "f26619"

GLOW_SEARCH = "fff0a8"
GLOW_RED = "ff3b30"
GLOW_CYAN = "52dcff"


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

    def tapered_cyl(self, cx, cy, z0, z1, r0, r1, col, segs=12):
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

    def oval(self, cx, cy, cz, rx, ry, rz, col, n=12, m=5, tilt_z=0.0):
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


def build_island_and_perimeter(coll):
    mb = MeshBuilder()

    # Ocean surround + Craggy Island plateau + Coastal cliffs
    mb.box(0.0, 0.0, -0.85, 84.0, 74.0, 0.40, OCEAN_BLUE)
    mb.oval(0.0, 0.0, -0.15, 29.0, 24.5, 1.35, ROCK_SLATE, n=18, m=5)
    mb.box(0.0, 0.0, 0.55, 44.0, 36.0, 1.25, CONCRETE_DARK)    # Prison plateau deck (top Z=1.18)

    # Perimeter Concrete Seawall + Chainlink Guard Fences (low cutaway in front -Y for interior view!)
    for sx in (-21.5, 21.5):
        mb.box(sx, 0.0, 2.35, 0.75, 35.0, 2.4, WALL_PRISON)
    mb.box(0.0, 17.5, 2.35, 43.8, 0.75, 2.4, WALL_PRISON)
    mb.box(-14.0, -17.5, 2.15, 15.0, 0.65, 2.0, WALL_PRISON)
    mb.box(14.0, -17.5, 2.15, 15.0, 0.65, 2.0, WALL_PRISON)

    # 4 Tall Corner Spotlight Guard Towers (raised cleanly atop seawall corners)
    for tx, ty in [(-21.0, -17.0), (21.0, -17.0), (-21.0, 17.0), (21.0, 17.0)]:
        mb.box(tx, ty, 3.85, 2.2, 2.2, 5.4, CONCRETE)
        mb.box(tx, ty, 7.25, 2.8, 2.8, 1.85, CONCRETE_DARK)
        mb.box(tx, ty, 7.45, 2.9, 2.9, 0.75, GLASS_TINT)
        mb.box(tx, ty, 8.35, 3.2, 3.2, 0.35, STEEL_DARK)
        # Rotating Searchlight housing pointing inward + Red Beacon
        sx_dir = -1.0 if tx > 0 else 1.0
        mb.oval(tx + sx_dir * 1.1, ty, 7.2, 0.38, 0.38, 0.38, GLOW_SEARCH, n=8, m=4)
        mb.oval(tx, ty, 8.65, 0.20, 0.20, 0.20, GLOW_RED, n=8, m=3)

    # Supply Boat Dock & Armored Ferry at South-West Coast (X=-26..-34, Y=-8)
    mb.box(-26.5, -8.0, 0.35, 10.5, 3.2, 0.65, CONCRETE_DARK)
    mb.box(-33.5, -13.5, 0.15, 4.2, 9.2, 1.45, FERRY_NAVY)     # Armored Prison Ferry Boat!
    mb.box(-33.5, -14.2, 1.35, 3.2, 5.2, 1.15, FERRY_WHITE)
    mb.box(-33.5, -14.8, 2.15, 2.2, 2.2, 0.75, STEEL_DARK)

    # Lighthouse Tower on North-West Crag + Helipad on East Apron!
    mb.tapered_cyl(-24.5, 14.5, 0.8, 11.2, 1.55, 0.95, FERRY_WHITE, segs=12)
    mb.tapered_cyl(-24.5, 14.5, 11.2, 12.2, 1.15, 1.15, GLOW_SEARCH, segs=10)
    mb.tapered_cyl(-24.5, 14.5, 12.2, 13.4, 1.25, 0.08, STEEL_DARK, segs=12)
    mb.tapered_cyl(25.0, 0.0, 0.65, 1.15, 3.6, 3.6, CONCRETE_DARK, segs=14)  # Helipad
    mb.box(25.0, 0.0, 1.18, 2.2, 0.45, 0.06, YELLOW_HAZARD)

    return mb.build_mesh("Prison_IslandAndPerimeter", coll)


def build_cellblock_cutaway(coll):
    """2-Tier Cutaway Cellblock D (facing open toward -Y): Steel bars, bunks, catwalk & Cell #14 Escape Breach!"""
    mb = MeshBuilder()
    z0 = 1.18  # Top of prison slab!

    # Cellblock D Wing (North-West quadrant X=-9.5, Y=+7.5)
    bx, by = -9.0, 7.5
    mb.box(bx, by, z0 + 0.12, 18.5, 10.5, 0.24, CONCRETE)
    mb.box(bx, by + 4.9, z0 + 3.4, 18.5, 0.65, 6.8, WALL_PRISON)    # Back block wall
    mb.box(bx - 8.9, by, z0 + 3.4, 0.65, 10.5, 6.8, WALL_PRISON)    # Left end wall

    # 2 Stacked Tiers of 5 Barred Cells along Back Hall (Y = by+1.8..by+4.6)
    for tier in range(2):
        cz = z0 + 0.24 + tier * 3.1
        mb.box(bx, by + 2.2, cz - 0.10, 17.5, 4.8, 0.20, CONCRETE_DARK)  # Tier catwalk floor
        for c in range(5):
            cx = bx - 6.8 + c * 3.4
            mb.box(cx + 1.65, by + 3.2, cz + 1.45, 0.22, 3.2, 2.9, CONCRETE)  # Cell divider
            # Steel cell bunks + toilet pedestal inside cell
            mb.box(cx - 0.55, by + 4.0, cz + 0.65, 1.4, 0.75, 0.14, STEEL_GREY)
            mb.box(cx - 0.55, by + 4.0, cz + 0.78, 1.2, 0.62, 0.12, CELL_ORANGE)
            # Cell Front Bar Grille (left/right steel mullions!)
            for bar_o in (-1.2, -0.7, -0.2, 0.3, 0.8):
                mb.rod((cx + bar_o, by + 1.65, cz), (cx + bar_o, by + 1.65, cz + 2.85), 0.045, STEEL_DARK, 5)
            # STORYLINE EASTER EGG: Upper Cell #14 (tier=1, c=3) has a breached back wall & dummy head in bunk!!
            if tier == 1 and c == 3:
                mb.oval(cx - 0.85, by + 4.0, cz + 0.94, 0.18, 0.18, 0.20, CONCRETE, n=8, m=4)  # Paper-mache dummy head!
                mb.box(cx + 0.85, by + 4.55, cz + 0.55, 0.72, 0.32, 0.72, STEEL_DARK)          # Open tunnel breach!

    # Central Guard Control Catwalk + Stairway + Mess Hall Tables (front-right of block)
    mb.box(bx + 5.2, by - 2.5, z0 + 0.55, 5.2, 2.2, 0.18, CONCRETE)  # Mess hall table 1
    mb.box(bx - 3.5, by - 2.5, z0 + 0.55, 5.2, 2.2, 0.18, CONCRETE)  # Mess hall table 2
    for step in range(6):
        mb.box(bx - 7.8, by - 0.8 + step * 0.48, z0 + 0.28 + step * 0.50, 1.35, 0.45, 0.20, STEEL_GREY)

    return mb.build_mesh("Prison_Cellblock_Cutaway", coll)


def build_visitation_and_yard(coll):
    """Visitation Glass Booths, Warden Office, Rec Yard w/ Secret Hatch + Coastal Escape Raft Storyline!"""
    mb = MeshBuilder()
    z0 = 1.18

    # North-East Wing: VISITATION & WARDEN INTAKE HALL (X=+10.5, Y=+7.5)
    vx, vy = 10.5, 7.5
    mb.box(vx, vy, z0 + 0.12, 16.5, 10.5, 0.24, CONCRETE)
    mb.box(vx, vy + 4.9, z0 + 3.0, 16.5, 0.65, 6.0, WALL_PRISON)
    mb.box(vx + 7.9, vy, z0 + 3.0, 0.65, 10.5, 6.0, WALL_PRISON)
    # 4 Reinforced Glass Visitation Booths down the center of hall!
    for idx in range(4):
        bx = vx - 5.2 + idx * 2.4
        mb.box(bx, vy + 0.5, z0 + 0.65, 2.1, 0.95, 0.85, CONCRETE_DARK)
        mb.box(bx, vy + 0.5, z0 + 1.55, 2.0, 0.10, 0.95, GLASS_TINT)
        mb.box(bx - 0.98, vy + 0.5, z0 + 1.35, 0.12, 1.4, 2.2, WALL_PRISON)
        # Stools on inmate side (+Y) & visitor side (-Y)
        for sy in (-0.85, 1.85):
            mb.rod((bx, vy + sy, z0 + 0.24), (bx, vy + sy, z0 + 0.68), 0.06, STEEL_DARK, 6)
            mb.oval(bx, vy + sy, z0 + 0.72, 0.24, 0.24, 0.06, CELL_ORANGE if sy > 0 else STEEL_GREY, n=8, m=3)

    # Warden's Command Desk + Security X-Ray Archway (right half of Visitation wing)
    mb.box(vx + 4.8, vy + 2.5, z0 + 0.72, 3.2, 1.2, 0.95, CONCRETE_DARK)
    mb.box(vx + 4.8, vy - 2.2, z0 + 1.45, 2.2, 0.45, 2.4, STEEL_DARK)  # Metal Detector Archway
    mb.box(vx + 4.8, vy - 2.2, z0 + 2.68, 2.3, 0.55, 0.28, GLOW_CYAN)

    # South Rec Yard (Basketball Hoop, Weight Bench, Secret Tunnel Exit Manhole + Hidden Coastal Raft!)
    mb.box(0.0, -7.5, z0 + 0.08, 32.0, 12.0, 0.16, GRASS_YARD)
    mb.box(-7.5, -7.5, z0 + 0.18, 10.5, 7.2, 0.08, CONCRETE_DARK)    # Basketball court
    mb.rod((-12.2, -7.5, z0 + 0.2), (-12.2, -7.5, z0 + 3.2), 0.08, STEEL_GREY, 6)
    mb.box(-11.8, -7.5, z0 + 3.0, 0.10, 1.6, 1.0, FERRY_WHITE)        # Backboard
    # Secret Escape Tunnel Exit Hatch + Shovel beside North rock berm
    mb.tapered_cyl(6.5, -8.5, z0 + 0.16, z0 + 0.34, 0.72, 0.72, STEEL_DARK, segs=10)
    mb.box(7.3, -8.5, z0 + 0.28, 0.85, 0.85, 0.12, STEEL_GREY, tilt_y=radians(28))  # Pried-open hatch lid!
    # Hidden Makeshift Raincoat Raft tucked against the West rocky shoreline!
    mb.oval(-23.2, 3.5, 0.45, 1.45, 0.85, 0.38, RAFT_ORANGE, n=10, m=4, tilt_z=radians(25))

    return mb.build_mesh("Prison_Visitation_And_Intake", coll)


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
                mat = bpy.data.materials.new(f"Prison_Mat_{len(mats)}")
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
    coll = bpy.data.collections.new("IslandPrison")
    bpy.context.scene.collection.children.link(coll)

    objs = [
        build_island_and_perimeter(coll),
        build_cellblock_cutaway(coll),
        build_visitation_and_yard(coll),
    ]
    apply_preview_materials(objs, emissive_hexes=(GLOW_SEARCH, GLOW_RED, GLOW_CYAN))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "IslandPrison_Compound.glb"),
        export_format='GLB',
        export_apply=True,
        export_attributes=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "IslandPrison_Compound.blend"))
    print("Saved IslandPrison_Compound.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
