# Character animation audit (2026-12-17)

What each character in New Avalon can do, what the game asks it to do, and
where the two don't match. Read from the game's code and data and from every
model file. Nothing was changed.

## How characters move today

There are three systems, and only one of them uses real animation clips:

| System | Who | How it moves | Source |
|---|---|---|---|
| **Built people** | The player, citizens, story cast, shop and park staff | Joints rotated by code (hips, chest, arms, elbows, thighs, shins). No skeleton or clips. | `data/cast/HarborCast.glb` parts, `scripts/world/resident.gd` |
| **Clip animals** | Pets, river-trail wildlife, pasture animals, the opening's goat | Real skinned clips in an AnimationPlayer | `scenes/fauna/*.scn` |
| **Sampled-gait animals** | Zoo and bird garden animals, wild birds, Overdue Island's dinosaurs, Little Elsewhere's aliens | Joints driven by 11 shared clip tables (32 samples each) | `data/locations/Wildlife.json` (`clips`), `Prehistoric.json`, `Elsewhere.json`, `scripts/quad/wildlife/animal.gd` |

## 1. Built people (player and all humans)

**What they have:**
- **Walking and idling:** walk, idle sway, run stride, sit, sit and eat.
- **Gestures**, from `perform()`: wave, reach, water (pour), photo, spell, fish.
- **Parkour:** climb, vault, mantle and air.
- **Activities with their own posing:** swimming, golf swing, skating, basketball, aviation, wall and vertical runs, water-ski, bungee, driving and the paradise-coupe scenes.

Every gesture name the game asks for exists, so no action silently fails.

**Missing, for the player:**

| Animation | Where the game needs it | What happens now |
|---|---|---|
| Aim / shoot (rifle, shotgun) | River trail hunting (`river_trail.gd`, gear "Comet rifle", "Nova shotgun") | Uses the camera "photo" pose for all three tools |
| Dig / pick swing | Pump Room diggings (`dig_wing.gd`) | First person only; no body |
| Any body at all | Expedition cave, the park outings (zoo, Overdue Island and others), ghost train, TV studio | The avatar is hidden (`cam.avatar.hide()`), so a third-person view would show no one |
| Carry / lift | Cargo loading in harvest, fishing and trade (`Actions_Load_Cargo` sound plays) | Sound only; the pose is "reach" at most |
| Pet / play with dog, dog tricks | River-trail companion dog | The dog animates; the person stands still |
| Swim strokes in 3rd person | `swim.gd` | Has a swim pose; check it reads well in third person (not assessed here) |

**Missing, for citizens and the cast:**

| Animation | Why it's needed |
|---|---|
| Talk / converse | Story meetings and encounters use wave, photo, water, fish or reach as stand-ins for talking (`avalon_stage.gd:331`) |
| Work loops by job | `resident.gd` gives chef and medical roles only clothes; staff never cook, serve, sweep or treat anyone |
| Lie down / sleep, dance, cheer, sit on the ground | No such poses exist; crowds at venues and beaches can only stand, walk or sit |
| React / flinch / flee | Sirens, car alarms and accidents play sounds but people don't react |

## 2. Clip animals (`scenes/fauna`)

What each model has:

| Animals | Clips |
|---|---|
| Labrador, Shepherd, Malamute, Pinscher, Bulldog (5 dogs) | 21 each: Attack, Bark, Bite, Bite_Up, Death_Fast, Death_Slow, Idle, Jump, Jump_Running, Lie_Down, Lie_Idle, Look, Play_Bow, Run, Shake, Sit, Sit_Idle, Sniff, Trot, Turn, Walk |
| Deer, Wolf | 9: Attack_1, Attack_2, Eating, Idle, Idle2, Idle3, Idle4, Run, Walk |
| Bear, Cat, Tabby, Cow, Goat, Horse, Kangaroo, Pig, Rat | 5: Eating, Idle, Look, Run, Walk |
| Squirrel | 3: Idle, Run, Walk |

What the game asks for, and the gaps. The river trail falls back to Idle when a clip is missing, so none of these crash. They just look wrong.

| Animal | Asked for but missing | What happens |
|---|---|---|
| **Squirrel** | Eating (foraging, feeding, drinking), Idle2 (watching), Idle3 (resting) | Stands in Idle while "eating" and sleeping |
| **Bear, Kangaroo, Rat** (trail ids 13–15 use the wild AI) | Idle2, Idle3, Attack_1 | Idle when resting or watching |
| **Deer, Wolf** | Death or hit reaction when hunted | A flash and a counter; the animal carries on |
| **Cat, Tabby** (pets) | Sit, Lie_Down, Sleep, Sniff, Play | Pets only walk and idle; dogs have the full set |
| **Goat, Cow, Horse, Pig** | Lie / rest | Pasture animals never lie down |
| **All five dogs** | — | Complete. Death_Fast, Death_Slow, Attack and Bite are present but unused |

## 3. Sampled-gait animals (zoo, birds, dinosaurs, aliens)

All of them share one set of 11 clip tables: walk, run, rest, look, graze, peck, fly, glide, land, deliver, beg. Every clip the code asks for is present, so nothing breaks. The problem is that every species moves the same way:

| Group | Species | Missing |
|---|---|---|
| Big cats, wolf, fox | Tiger, Jaguar, Lion, SnowLeopard, Wolf, Fox | Stalk, pounce, roar; "look" stands in for feeding |
| Grazers and giants | Zebra, Giraffe, Elephant, Rhino, Hippo, Bison, Camel, Llama, Okapi, Gazelle, Tapir, Boar, Capybara | Drink, lie down, tail flick, elephant trunk spray, hippo yawn |
| Climbers | Lemur, Howler, RedPanda, Panda, Anteater | Climb and hang (they only walk the ground) |
| Reptiles | Tortoise, Caiman | Swim and bask (the caiman walks like a mammal) |
| Birds (18 species) | Cardinal … Ibis | Swim and float for gull, tern, pelican, cormorant and puffin; dive for pelican, cormorant and puffin; wade for ibis |
| **Dinosaurs** | Tyrannosaurus, Deinonychus, Struthiomimus, Parasaurolophus, Triceratops, Stegosaurus, Ankylosaurus, Brachiosaurus, Pteranodon | Roar, attack and charge, tail swing for stegosaurus and ankylosaurus, rear up for brachiosaurus. The ride's "tension" moments have no matching motion |
| **Aliens** | Stiltling, Tablehead, Lanternback, Mossling, Chorister, Skitter, Shellhome, Prism | Each needs a signature move (Chorister sing, Lanternback glow pulse, Shellhome retract, Prism shimmer, Skitter scuttle). Today they all use the animal gait |

## 4. Character kits that are not in the game

These Blender kits have characters, but they are **static meshes**: no skeleton (0 skins) and no clips. None of them is loaded by the game. Each needs rigging and the basic set (idle, walk, talk, plus its signature action) before it can be used:

- Avalon1928_Cast
- CityLife: MoreNPCs_32, MorePerformers_32, HollywoodPerformers
- DesertGhostTown_Encounters_Cast
- EmberfallIsland_Expedition_Cast
- ForgottenUnderground_Dwellers_Cast
- HorizonObservatory_Crew_Cast
- IslandPrison_Cast_And_Story
- MonsterTruckArena_Trucks_And_Cast
- MusicPerformers: Bands, Rappers (need play-instrument, sing and dance)
- PoliceForce_Cast (needs patrol, direct traffic and arrest)
- ReclamationDistrict_Crew_Cast
- RenaissanceCastleHotel_Knights_Guests_Cast (needs sword, joust and bow)
- RobotBattleArena_Bots_And_Cast
- UndergroundShoppingDistrict_Performers_Cast
- BostonAquarium_MarineAnimals (needs swim cycles)
- AlienTanks (vehicles; no character motion needed)

The aquarium animals and the performers would need a new swim or performance system; the built-people joints cannot hold instruments or swim fins as they stand.

## Suggested order

1. **Cheap fixes inside the current systems** (code poses or clip-table entries, no new art):
   - aim for the rifle and shotgun
   - talk, cheer, dance and lie down for people
   - a squirrel eating stand-in
   - a hit reaction for hunted deer and wolves
2. **New clip-table entries in `Wildlife.json`:** drink, lie down and swim shared by all species; roar and attack for predators and dinosaurs; signature moves for the eight aliens.
3. **New clips for the fauna models:** squirrel eating and rest; sit, lie and sleep for the cats; lie down for the farm animals.
4. **Rig the cast kits** you want in Story mode, starting with whichever kit you hook up next.
