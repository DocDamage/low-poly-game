"""Workers and visitors, assembled from the game's own resident parts so they match New Avalon."""
import json
import sys
from pathlib import Path
import bpy
from .assets import OUT

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import story_kit as sk  # noqa: E402
from story_works import hardhat  # noqa: E402

VEST = dict(Shirt=1, Outer=1, OuterColor="f08a2c", Coat="3f5f86", Pants="34445e", Shoe=4)
CAST = dict(
    player=dict(crest=hardhat("f2c14e"), **VEST, Skin="d88e61", Hair="462e27"),
    foreman=dict(crest=hardhat("f7f1dc"), **{**VEST, "Coat": "f4eee1"}, Skin="73432f", Hair="302428"),
    worker_a=dict(crest=hardhat("f2c14e"), **VEST, Skin="935940", Hair="302428", Cut=2),
    worker_b=dict(crest=hardhat("f2c14e"), **VEST, Skin="ad6849", beard=1, Hair="352c32"),
    worker_c=dict(crest=hardhat("447873"), **{**VEST, "OuterColor": "e8c23a"}, Skin="f2b98f", Specs=1, Hair="a34a28"),
    worker_d=dict(crest=hardhat("bd3f2d"), **{**VEST, "OuterColor": "e8c23a"}, Skin="ffc99c", beard=1, Hair="e1ae5e", scale=1.08),
    worker_e=dict(crest=hardhat("f08a2c", True), **{**VEST, "Coat": "6d5a4a", "Pants": "4c3d43"}, Skin="e7a777"),
    miner_lost=dict(crest=hardhat("f2c14e", True), **{**VEST, "Coat": "81513c", "Pants": "664633"}, Skin="bf7651"),
    surveyor=dict(crest=hardhat("f7f1dc"), Coat="5fa08f", Pants="594538", Shirt=2, Skin="f2b98f", Specs=6, Hair="61372b"),
    engineer=dict(crest=hardhat("f7f1dc"), Coat="f4eee1", Outer=2, OuterColor="1a3958", Pants="344662", Shirt=4, Skin="73432f", Specs=1),
    operator=dict(Coat="455da1", Shirt=4, Pants="24334c", Skin="e7a777", Cut=13, Hair="302428"),
    clerk=dict(Coat="df9030", Shirt=2, Outer=2, OuterColor="447873", Pants="354651", Skin="d88e61", Cut=20, Hair="a34a28", Specs=1),
    scientist=dict(Coat="f7f1dc", Outer=2, OuterColor="f4eee1", Shirt=4, Pants="4c3d43", Skin="935940", Specs=6, Cut=6, Hair="a8a2a1"),
    diver=dict(Coat="1f4a54", Pants="1f4a54", Shirt=3, Trim="f2c14e", Skin="ad6849", Cut=2, Hair="241f28", ShoeColor="f2c14e"),
    rescuer=dict(crest=hardhat("bd3f2d"), Coat="bd3f2d", Pants="24334c", Outer=1, OuterColor="bd3f2d", Skin="d88e61", Hair="302428"),
    ranger=dict(Hat=2, HatColor="664633", Coat="5c7a45", Pants="594538", Shirt=4, Skin="ffc99c", Cut=4, Hair="e1ae5e"),
    guard=dict(Hat=1, HatColor="1a3958", Coat="1a3958", Pants="1a3958", Shirt=4, Skin="bf7651", Trim="f4c668"),
    mechanic=dict(Coat="c84936", Pants="345784", Shirt=2, Skin="f2b98f", Cut=3, Hair="352c32", gloves="4c3d43"),
    cook=dict(chefhat=True, apron="f7f1dc", Coat="f7f1dc", Shirt=4, Pants="354651", Skin="e7a777", beard=2, Hair="462e27"),
    guide=dict(Coat="447873", Shirt=3, Neck=3, Pants="1a3958", Skin="935940", Cut=11, Hair="302428", Trim="f4c668"),
    visitor_a=dict(Coat="99547d", Shirt=9, Pants="354651", Skin="ffc99c", Cut=7, Hair="61372b"),
    visitor_b=dict(Coat="5c7a45", Shirt=14, Pants="594538", Hat=3, HatColor="e6d5ad", Skin="f2b98f", beard=2, Hair="a8a2a1"),
    visitor_c=dict(Coat="369981", Shirt=2, Pants="24334c", Skin="73432f", Cut=24, Hair="241f28"),
    visitor_d=dict(Coat="df9030", Shirt=1, Pants="4c3d43", Skin="d88e61", Cut=23, Hair="a34a28", skirt=(.5, .08, "1c7684")),
    child=dict(Coat="c84936", Shirt=1, Pants="455da1", Skin="ad6849", Cut=1, Hair="302428", scale=.68))


def build():
    w = sk.World("workers", OUT)
    for k, (n, look) in enumerate(CAST.items()):
        sk.person(w, n, (k * 1.2, 0, 0), talk=False, solid=False, **look)
    made = {}
    for nd in w.nodes:
        ob = bpy.data.objects.new(nd["name"], nd["mesh"])
        w.coll.objects.link(ob)
        made[nd["name"]] = ob
        if nd["parent"]:
            ob.parent = made[nd["parent"]]
        ob.matrix_local = nd["mat"]
    for m in bpy.data.materials:                           # the streamer gives every figure one shared material
        m.name = "cast"
    bpy.ops.export_scene.gltf(filepath=str(OUT / "workers.glb"), export_format="GLB", export_yup=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
    (OUT / "workers.json").write_text(json.dumps(list(CAST)))
    print(f"DONE cast: {len(CAST)} people, {len(made)} parts")
