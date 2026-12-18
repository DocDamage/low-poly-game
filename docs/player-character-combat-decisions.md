# Player animation, character creator and combat: owner decisions (2026-12-17)

Answers from the owner's Q&A. Nothing here is built yet.

## Player animation
- All move groups get full clips: locomotion, parkour and swim, actions and jobs, combat and aiming.
- Feel: mixed. Controls respond instantly; landings, sprint stops and heavy carries have weight.
- The body is shown everywhere:
  - **Cave:** third person over the shoulder, with crouch-walk, a headlamp and climbing.
  - **Rides and outings** (ghost train, parks): seated and visible, reacting with flinch, cheer, hold-on and look-around.
  - **TV studio:** full performance on set and on the monitors (presenting, talking, dancing, bowing).
- Walk style: picked in the creator from the 30 gaits.
- Emote wheel: built from the clip library. The player picks favourites in the creator.

## Character creator
- The starting look is the current player look.
- Every part from every character in the game is in the creator, including the non-human ones: ghost, skeleton, robot and alien.
- Slots:
  - Head shape, face, hair, facial hair, hat, glasses.
  - Top, jacket, sleeves, gloves, legs, shoes, back item.
  - Held prop as a separate gear slot. It swaps automatically when an action needs a tool.
- Unlocks: a starter set from the beginning. The rest unlock through Story mode, jobs and secrets.
- Anything goes: no part is blocked, and fit is adjusted automatically so parts don't overlap badly.
- Body sliders: height, build, head size, arm and leg length. The animations adapt to the body.
- Colours: curated swatches for each slot plus a free colour picker. The full human skin range plus fantasy tones.
- Faces:
  - Eye styles and iris colours.
  - Brows, mouths and blush.
  - Facial hair.
  - Face paint and masks.
- Changing looks: quick outfit swaps anywhere. Full face and body edits only at specific places (home, shops, the barber).
- Many saved, named outfits.
- The preview animates, and the player can try walks, emotes and actions on it.
- Clothing has gameplay effects:
  - **Uniforms work as disguises with risk.** Staff who look closely can see through them, and the Story still gates key areas.
  - **Gear stats** (shown as small icons; hover for the numbers):
    - Movement: swim, grip, sprint.
    - Environment: warmth, heat, lamp light, hazmat.
    - Protection: armour.
    - Social: how people react, and tips at performances.
- The player's look shows up in phone photos and selfies, on the studio monitors, in characters' comments and in save thumbnails.

## Combat (a new system)
- **Kinds of fighting:** unarmed melee, melee weapons, ranged and non-lethal.
- **Opponents:** hostile people, creatures, the supernatural, and arena contests.
- **Tone:** action movie. Hit effects and knockdowns, little or no blood.
- **Losing a fight:** the player wakes up nearby (clinic or home) and loses a little money.
- **Aiming:** over the shoulder with soft lock. The body twists toward the aim point.
- **Melee:** light and heavy combos, plus a timed block that counters.
- **Defence:** dodge roll, block and parry, cover, sidestep, sidestep into a throw, grappling, Wing Chun.
- **Hit reactions:** full ragdoll, then a blended face-up or face-down get-up clip.
- **Fighting styles** (switch instantly mid-fight, with a short stance clip):
  - Wing Chun and kung fu.
  - Boxing and street fighting.
  - Wrestling and lucha.
  - Police defensive tactics.
  - Anime-inspired sword fighting with single and dual swords: regular moves plus many over-the-top specials (aerial combos, dash slashes, energy waves, cinematic finishers).
- **Learning styles:** from trainers in the world, through optional side missions.
- **Weapons:** a move set for each weapon class (blunt, blade, baton, polearm, improvised).
- **Specials** are free to use, with no limits. Enemies scale up instead.
- **Enemies** use moves that fit their role: police grapple and cuff, martial artists use their styles, and creatures have their own attacks.
- **Health:** food and medkit pickups, plus constant regeneration.
- **Swords** can be used anywhere. Police react when one is drawn in public.
- **Ninja kit:**
  - Stealth takedowns and executions.
  - Throwing stars and kunai.
  - Smoke bombs.
  - Wall run and grapple hook.

## New location: a lost Edo-period district across the southern keys
- Samurai and ninja masters (the ninja is hidden) teach swords through side missions.
- Every building can be explored and used inside.
- Gardens, rice paddies, fields, training dummies, and villagers including old-timers.

## Combat build status (2026-12-18)
Phase 1 built: scripts/combat (combat_rules.gd, fighter.gd, combat_ai.gd, arena.gd), tuning in data/combat/combat_styles.json.
- Four unarmed styles (Boxing & Street, Wing Chun & Kung Fu, Wrestling & Lucha, Police Tactics), instant switching with a stance clip.
- Light/heavy combos, guard, late-guard parry then counter, dodge roll, sidesteps, grabs and throws, sidestep-to-throw.
- Knockdowns use a procedural ragdoll (tip over, limp spring limbs, face up/down) and blend into the get-up clips. Not a physics-body ragdoll yet.
- Health regenerates after a pause. No pickups yet.
- Enemy roles: street brawler, club boxer, masked luchador, off-duty officer, Wing Chun senior.
- The Iron Rope Gym (phone outings page): a five-bout ladder with entry fee and prizes; losing wakes you in the corner for a fee.
  Trainers (Sifu Mei, El Gran Abuelo, Sergeant Okafor) teach Wing Chun, Wrestling and Police tactics through tasks. Names are placeholders, not yet confirmed.
Throws (fixed 2026-12-18): paired. The victim is caught early, carried along a keyed path in the thrower's frame (lift, flip, slam), lands flat with no jump and takes the damage on landing. Turning throws turn the thrower's root.

Phase 2 built (2026-12-18): swords and anime specials.
- Two sword styles: Katana (4-cut light chain, overhead and spin heavies) and Twin Blades (fast alternating cuts, cross cut, whirlwind). Blades are primitive-mesh props in the fists (scripts/combat/weapon.gd).
- Specials are free, one button (R / R3), picked from the situation: launcher (foe flies up), aerial combo (light presses or special while the foe is airborne, ending in a slam), dash slash (when moving; cuts through and ends past the foe), energy wave (when the foe is far; a glowing projectile), cinematic finisher (foe under 25% health and close; slow motion).
- Sword enemies on the ladder: Wandering Ronin, Twin Blade Duelist (rungs 6-7).
- Sword trainers in the gym stand in for the Edo masters until that district exists: Sensei Hoshino (katana: land 3 specials) and Master Vey (twin blades: 2 air hits). A practice blade is lent for the lesson. Names are placeholders.
Not yet built: weapon classes, ranged and aiming, non-lethal tools, cover, Wing Chun sticky hands, creatures and supernatural enemies, street fights in the city (waking at a clinic or home), police reacting to drawn swords, health pickups, the ninja kit, and the Edo district.
