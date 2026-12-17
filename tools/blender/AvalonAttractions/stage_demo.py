from pathlib import Path
import shutil
root=Path(__file__).resolve().parent
data=root/"godot"/"data";data.mkdir(exist_ok=True)
for group in ("all","fauna"):
    for f in (root/"generated"/group).glob("*.glb"):
        if "_LOD" not in f.stem:shutil.copy2(f,data/f.name)
print("Staged",len(list(data.glob("*.glb"))),"GLBs")
