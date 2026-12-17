"""Validate environment/actor/prop GLB container contents, texture references and source maps."""
import json,struct,math,ast
from pathlib import Path
root=Path(__file__).resolve().parent
count=0;materials=0;actors=0;texture_materials=0;triangles=0
for group in ("all","fauna"):
    folder=root/"generated"/group
    manifest=json.loads((folder/"manifest.json").read_text())
    for entry in manifest:
        old=None
        for i,record in enumerate(entry["lods"]):
            p=folder/record["file"];data=p.read_bytes()
            magic,ver,length=struct.unpack_from("<4sII",data)
            assert (magic,ver,length)==(b"glTF",2,len(data)),p
            size,tag=struct.unpack_from("<I4s",data,12);assert tag==b"JSON"
            j=json.loads(data[20:20+size]);count+=1
            assert j.get("meshes"),p
            actual=0
            for mesh in j["meshes"]:
                for prim in mesh["primitives"]:
                    assert all(k in prim["attributes"] for k in ["POSITION","NORMAL","TEXCOORD_0"]),p
                    actual+=j["accessors"][prim["indices"]]["count"]//3
            assert actual>0 and (old is None or old>=actual),(p,old,actual)
            old=actual
            if i==0:triangles+=actual
            for mat in j["materials"]:
                materials+=1
                pbr=mat.get("pbrMetallicRoughness",{})
                if "baseColorTexture" in pbr:
                    assert "normalTexture" in mat and "metallicRoughnessTexture" in pbr,p
                    for slot in (pbr["baseColorTexture"],pbr["metallicRoughnessTexture"],mat["normalTexture"]):
                        texture=j["textures"][slot["index"]]
                        assert "bufferView" in j["images"][texture["source"]],p
                    texture_materials+=1
            for acc in j["accessors"]:
                for field in ("min","max"):
                    assert all(math.isfinite(x) for x in acc.get(field,[])),p
            if group=="all" and i==0:
                nodes=[n.get("name","") for n in j["nodes"]]
                assert len([n for n in nodes if n.endswith("-colonly")])==entry["colliders"],p
                assert all(n in nodes for n in entry["mechanisms"]),p
        if group=="fauna":actors+=1
for f in (root/"textures").glob("*.png"):
    assert f.read_bytes()[:8]==b"\x89PNG\r\n\x1a\n",f
    assert struct.unpack_from(">II",f.read_bytes(),16)==(128,128),f
maps=list((root/"textures").glob("*.png"))
for p in (root/"generators").glob("*.py"):
    s=p.read_text();ast.parse(s);assert len(s.splitlines())<=150,p
assert count==168 and actors==18 and len(maps)==51 and texture_materials>0
print("PASS",count,"GLBs;",actors,"reusable wildlife/NPC/prop assets;",len(maps),"source texture maps")
print("PASS",texture_materials,"textured material instances have embedded basecolor, normal and metallic-roughness textures")
print("LOD0 exported indexed triangles (all assets):",triangles)
