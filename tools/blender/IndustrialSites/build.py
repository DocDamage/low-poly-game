"""Entry point. From this folder:
  blender -b --factory-startup --python-exit-code 1 -P build.py -- <textures|assets|world|cast|all> [quarry|dam]"""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
step, sites = args[0], [a for a in args[1:] if a in ("quarry", "dam")] or ["quarry", "dam"]
if step in ("textures", "all"):
    importlib.import_module("kit.textures").paint_all()
if step in ("assets", "all"):
    for s in sites:
        importlib.import_module("kit.assets").build(s, args[2:])
if step in ("cast", "all"):
    importlib.import_module("kit.cast").build()
if step in ("world", "all"):
    for s in sites:
        importlib.import_module(f"{s}.world").build()
