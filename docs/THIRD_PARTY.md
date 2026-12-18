# Third-party tools for the advanced plan

Machine-readable copy: `data/advanced/dependencies.json`. Keep both in step.

Only list something as in use after it has a pinned version, a recorded sha256,
a license, where it came from, and a passing smoke test on the target engine.

| Tool | Milestone | Status | Version / pin | sha256 | License | Smoke test |
|---|---|---|---|---|---|---|
| Jolt Physics | A2 | In use (engine built-in) | Bundled with Godot 4.7.1 | n/a (no download) | MIT | `tests/advanced/test_advanced_foundation.gd` |
| Terrain3D | A5 | Lab-verified; not in the game's `addons/` | v1.1.0-stable, `%USERPROFILE%\bin\terrain3d\v1.1.0-stable\` | zip `51b78bc7…5b243` matches the GitHub digest | MIT | Harbor mirror lab (see IMPLEMENTATION.md) |
| Voxel Tools | A6 | In the game: `addons/zylann.voxel` (Windows x64 DLLs only; editor e7191869…, release cff4fdef…) | v1.7x GDExtension (stock engine), `%USERPROFILE%\bin\voxel\v1.7x\` | zip `60073757…2d8` matches the GitHub digest | MIT | Quarry pit lab, 13/13 |
| EffekseerForGodot4 | A7 | API lab-verified; not in the game's `addons/` | 1.80.5.1 (latest stable; 1.80.7 is a pre-release), `%USERPROFILE%\bin\effekseer\1.80.5.1\` | zip `1a4987f7…cb6` matches the GitHub digest | MIT | Class/property probe + router fallback |
| Material Maker | A3 | Installed; **headless export crashes** | 1.8 (1.7 also tried), `%USERPROFILE%\bin\material_maker\` | 1.8 zip `4dc604a0…ff9`, 1.7 zip `deb4416b…808`, both match | MIT | CLI export segfaults before writing files |
| gltfpack (meshoptimizer) | A4 | Installed offline, owner approved 2026-12-17; not shipped | v1.3, windows-x64, `%USERPROFILE%\bin\gltfpack\v1.3\` | exe `a082a0db…20984`; zip `f6e9c09d…645c0` matches the GitHub digest | MIT | `optimize_static.py` + `roundtrip.gd` |
| Claude Code Game Studios | A1 | Adopted (dev tooling, `.claude/`) | framework 1.3.0, commit `abc0de79` (as the plan pinned) | git commit | MIT, `docs/CCGS-LICENSE.txt` | Hooks run; code root `scripts`, test root `tests` |

Voxel Tools is in the game's `addons/` since 2026-12-17, for the Pump Room diggings. It ships only the Windows x64 DLLs, so other platforms load the game with the diggings sealed. The other native addons were verified in disposable lab projects. They are not copied into the game's `addons/` folder yet, because nothing in the game uses them until authored content and an approved site exist. Copying one in would make every startup and export load the extension, for no gain.

Target engine is Godot 4.7.2-stable, but the receipts so far were recorded on
4.7.1-stable because 4.7.2 is not on the test machine.

## Installing a native addon

1. The owner approves the download.
2. Record the release tag, the sha256 of each binary, the license, the URL, the
   platform, the Godot version and the renderer.
3. Install under `addons/<name>/` on a feature branch.
4. Run the stock-build tests too: no script may use the addon's classes as
   static types, and nothing that loads at startup may reference a class that
   is missing.
