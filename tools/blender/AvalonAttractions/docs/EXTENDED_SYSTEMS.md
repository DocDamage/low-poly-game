# Six implemented systems
| System | Implementation | Host integration |
|---|---|---|
| Wildlife | 10 separate procedural species, articulated motion pivots, habitat routes, roam/rest/flee, climate-sensitive speed | Use Wildlife.install with destination root/player/climate; replace paths with city wildlife spawn manager |
| Climate | 8 independent temperature/humidity target profiles, state drift when failed, recovery, local particle precipitation, fan sync, wildlife activity | Call Climate.install; feed host weather/time and map console action C |
| Advanced parkour | collision ray/shape checks for crouch, vault, mantle, wall climbing, wallrun/jump, sprint and stamina | Parkour.setup on existing CharacterBody3D and capsule, call update each physics tick prior to move_and_slide |
| NPC navigation | Physically moving ranger actors, AStar3D paths, alternate concourse route, edge closure/replanning, waypoint patrols | Convert path authored points to NavigationRegion3D or use graph as district routing layer |
| Texture maps | 51 generated seamless PNGs, linked and packed into native Blender and embedded PBR GLBs | Import PBR automatically; source maps are in textures/ |
| Story interactions | 13 objectives (4+4+5), seven original prop meshes, physical proximity, tracked evidence, objective UI, Genesis climate failure/recovery | Connect objective_completed and completed signals; serialize area/progress |

## Story chain
Timberhaven: inspect Meridian access tag → retrieve log at Canopy 01 → recover
radio at Monarch lookout → return to zip-line landing and upload.
Chronos: inspect frozen-hour tag → acquire schematic at 12m → inspect drive
system at 72m → retrieve time capsule at 156m.
Eden: Emerald specimen → Frozen research tablet → Midnight luminous sample →
Genesis fault → repair the climate console, let conditions stabilize and submit.

The player must approach the objective within 4.5m and press F. The floating
models are readable interaction objects; evidence is recorded. Quest progress
is carried per destination while demo runs, including Genesis fault state.
No NPC dialogue voice assets are included.

## Climate and navigation details
Climate zone uses each real dome center and radius. C within 5m of its physical
console toggles operation; fan state and climate state synchronize; if a fault
is active, temperature and RH drift to ambient and wildlife movement slows,
then move toward target when restored. The HUD shows temperature/RH/fault.
The local particle effect follows the visitor inside active dome; the CPU
effect works with Compatibility renderer. Wildlife paths and ranger A* nodes
are local to the destination root. Each NPC moves using CharacterBody3D.
Host can call set_blocked(a,b,true/false) to close/open modeled graph edges.

## Parkour
Queries use collision mask 1 and ignore player RID. Vault/mantle requires
vertical obstacle, verified upward-facing landing and capsule clearance,
then lifts/advances using body physics. Climb while holding Space against
wall; stamina drains. Airborne Shift near side wall triggers wallrun and
Space jumps away; Ctrl changes capsule and stand-up checks overhead clearance.
The existing collision layer convention must match your game. Parkour script
does not change the host InputMap or automatically register actions.
