> Runtime integration: [New Avalon main Story integration](MAIN_STORY_INTEGRATION.md). The narrative package is now being implemented as the default Story, not a separate campaign.

# New Avalon — The Meridian Conspiracy | production narrative package
Revision 2 • December 16, 2026 • Godot 4.7.2 • Design and production specification (not executable game content).

Serious cinematic story with adult humor and themes, time travel embedded within a wider civic conspiracy, fully customizable adult protagonist with fixed professional history, criminal/legitimate/independent routes, major consequences, scripted relationships, multiple civic and personal endings, life after the story. No imposed duration cap: 56 mission families in 8 chapters (40 backbone plus 16 expansions), starting planning estimate 31h20m, not a production limit. The world comes before the clock.

## Runtime pilot

[Chapter One implementation pilot and local acceptance checklist](IMPLEMENTATION_PILOT.md).

## Where to start
| Area | Source of truth |
|---|---|
| Premise, lore, character agency | [Story bible](canon/STORY_BIBLE.md) |
| Destination use | [Every district and destination](canon/DESTINATION_REUSE.md) |
| Branches, evidence, endings, state, postgame | [Branch and ending specification](canon/BRANCHES_ENDINGS.md) |
| Characters | [Central character bible](characters/CHARACTER_BIBLE.md), [116 additional named resident profiles](characters/RESIDENT_ROSTER.md) |
| Missions | [Machine-readable ordered campaign](missions/CAMPAIGN.json), eight chapter mission specs below |
| Screenplay | [Opening and epilogues](screenplay/OPENING_AND_EPILOGUES.md), [branch/world dialogue](screenplay/BRANCH_AND_WORLD_DIALOGUE.md), [dialogue database](screenplay/DIALOGUE.json), [human voice recording manifest](screenplay/VOICE_RECORDING_MANIFEST.csv) |
| Visual storyboard | [Board guide and provenance](storyboards/README.md), [mesh blocking manifest](storyboards/BLOCKING_MANIFEST.tsv) |
| Asset audit | [206 map IDs](assets/MAP_ASSET_INVENTORY.md), [195 tracked source file references](assets/TRACKED_SOURCE_INVENTORY.tsv), [production checklist](assets/PRODUCTION_CHECKLIST.md) |
| Living world systems | [12 connected design specifications](systems/SYSTEM_BLUEPRINTS.md), [football league/fixtures/53-player roster](systems/FOOTBALL_LEAGUE.md) |
| Offline narrative validation | [manifest validator](../../tools/narrative/validate.py) |

## Chapter production sheets
| Chapter | Mission design | Screenplay | Shot list + visual sheet |
|---|---|---|---|
| 1. A Stranger At Home | [Design](missions/CHAPTER_01.md) | [Script](screenplay/CHAPTER_01.md) | [Storyboard](storyboards/CHAPTER_01.md) · [JPEG](storyboards/chapter_01.jpg) |
| 2. The Man In The Photograph | [Design](missions/CHAPTER_02.md) | [Script](screenplay/CHAPTER_02.md) | [Storyboard](storyboards/CHAPTER_02.md) · [JPEG](storyboards/chapter_02.jpg) |
| 3. The Missing Hour | [Design](missions/CHAPTER_03.md) | [Script](screenplay/CHAPTER_03.md) | [Storyboard](storyboards/CHAPTER_03.md) · [JPEG](storyboards/chapter_03.jpg) |
| 4. Beneath Avalon | [Design](missions/CHAPTER_04.md) | [Script](screenplay/CHAPTER_04.md) | [Storyboard](storyboards/CHAPTER_04.md) · [JPEG](storyboards/chapter_04.jpg) |
| 5. The Price Of Tomorrow | [Design](missions/CHAPTER_05.md) | [Script](screenplay/CHAPTER_05.md) | [Storyboard](storyboards/CHAPTER_05.md) · [JPEG](storyboards/chapter_05.jpg) |
| 6. Yesterday'S City | [Design](missions/CHAPTER_06.md) | [Script](screenplay/CHAPTER_06.md) | [Storyboard](storyboards/CHAPTER_06.md) · [JPEG](storyboards/chapter_06.jpg) |
| 7. Somewhere Between | [Design](missions/CHAPTER_07.md) | [Script](screenplay/CHAPTER_07.md) | [Storyboard](storyboards/CHAPTER_07.md) · [JPEG](storyboards/chapter_07.jpg) |
| 8. The Last Train | [Design](missions/CHAPTER_08.md) | [Script](screenplay/CHAPTER_08.md) | [Storyboard](storyboards/CHAPTER_08.md) · [JPEG](storyboards/chapter_08.jpg) |

## Production sequence
1. Run `python tools/narrative/validate.py` from repo root. This validates manifest structure and checks tracked source files against baseline where present; it is not a Godot test.
2. In the real project, scan all local pack assets, existing scenes/markers/animations and existing save architecture. Do not overwrite world placement or legacy cases. Mark exact scene/asset dependencies and use only approved real assets.
3. Implement the first chapter vertical slice (existing opening, human voice, accessible controls, three objectives per family, recovery and persistent choices). Resolve branch and evidence adapters.
4. Build Critical state systems before later narrative. Parallel High system prototypes should have independent tests and only unlock story gates when ready; Medium follows stable calendar.
5. Stage the remaining seven chapters and follow exact written camera/shot sequences; illustrate candidate framing with eight sheets of 168 rendered source-mesh blocking frames. Visual mockups are not runtime captures, art approval or proof of missing local packs.
6. Test all route choices, five civic endings/four personal possibilities, postgame compatibility, world behavior and conditions. Do not promise every combination until tested. Add material when the story or playtest demands it.

All additional names, teams, businesses/venues, schedules, rewards, dialogue, and systems are proposed unless explicitly sourced from repository. No private audio, licensed source packs, game runtime changes or new external dependencies bundled. Preserve existing assets, casebooks and saves; this is a reviewable design branch first.
