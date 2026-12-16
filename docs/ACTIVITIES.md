# Things to do in World Exhibition

Use **Town → Places** and select a building name to visit. Press **X** inside any of the 78 sites. The sign at the entrance names its activity. The shortcut also works away from the sign. Use **X** or **Esc** to return to your spot, **R** for a new round. Tours still use **E**. Finish an activity to record it in **Town → Life** and save the world to keep your progress.

## Deep Time Museum

Find **Deep Time Museum** in Town → Places, or build it from City landmarks. The three floors contain eight dinosaur mounts, four marine reptile mounts and six prehistoric mammal mounts. Compare the 3D models with the historical plates along the side walls. The mounts are stylized Blender reconstructions scaled to the gallery. Proportions, poses, bone counts and older scientific illustrations are interpretive. The plates come from [W. D. Matthew](https://www.gutenberg.org/ebooks/19302) and [H. N. Hutchinson](https://www.gutenberg.org/ebooks/42584).

Press **X** near a skeleton to open its field journal. Use left and right to browse, up and down to choose a group and Space to log your answer. Six correct specimens complete the activity. You can keep identifying the rest.

## Civic library

Use **L** inside a building, or **X** at the library, university or courthouse. Use up and down to select a title, left and right to jump shelves and Enter to read. Turn pages with the arrow keys, skip ten with Page Up or Page Down and jump to an illustration with **I**. Use +/− for type size or illustration zoom. Move the mouse to pan enlarged illustrations. Tab returns to the shelves and X closes the reader. The game saves your place locally. Three page turns complete the reading activity.

The collection contains 76 editions including 28 selections on the 1930 shelf. The game reflows the text and places illustrations on their own pages. Historical material can include outdated language, imagery and scientific claims. The source files in `build/Collections/Originals` preserve the source formatting. Keep the Collections folder with the executable. The reader uses Reading.zip, with precomputed layouts in Pages for quicker opening.

## Blender sources

The editable models are in `tools/blender/StreetSource`. The floors in `Interiors.blend` include sculptures, optical instruments and reef colonies. `Fixtures.blend` holds the separate station, frame, stair and sports meshes. `Observatory.blend` renders the sky behind the NASA photographs. Preserve edits in these files before rerunning the corresponding Blender Python builds, which regenerate the source scenes. Export the meshes at the origin as GLB with modifiers applied and run `tools/import_fixtures.gd` or `tools/import_floors.gd` in Godot to refresh game resources.

## Aquarium and gardens

Blue Lagoon Aquarium uses the same Low Poly Fish Pack 40 and Ocean Animals models as outdoor water. Visit the Oceanarium for the tide pools and swimming schools, or go upstairs to the marine lab. Press **X** to feed the five animals.

Royal Conservatory, Hanging Gardens Hotel and Joint Venture share HanX Park flower beds, flowering bushes and tulips with their watering activities. The models come from the shared WorldBuilder asset library. Keep that library alongside the game.

## Gallery visit

At **Louvre Courtyard**, go to the painting salons on level 3. At **Forma Modern Art Centre**, go to the studios on level 2. Approach a picture and face it before pressing X to see the nearest work up close. The visiting collection comes from The Met. Both venues can browse all 90 images. The Louvre rooms have 24 physical displays and Forma has 12.

- Use left and right to browse, the wheel or +/− to magnify, and the mouse to pan when magnified.
- Press Space on three favourites. Close the viewer to see them at the start of the exhibition. Press Space on a selected work to remove it before adding a replacement. Each gallery stores its own selection.

## Sky watch

Go to the **Meridian Planetarium** observing terrace or the **Orbital Research Institute** observatory. Choose a telescope and press X. Move the mouse to pan. Follow the gold arrow, then use the wheel or +/− to reach 2× or greater. Centre the target in the gold circle and press Space. Record three targets for a completed survey. You can keep looking around after the survey.

The telescope shows a Blender-rendered star field and NASA images. The positions, apparent sizes and orientations are designed for play. It is an offline experience.

Press **Tab** at the telescope to enter the Hubble archive. The first image is the 6,200 × 6,200 [Hubble Ultra Deep Field](https://esahubble.org/images/heic0406a/). Use the wheel to zoom, move the mouse to pan, and press R to fit the image. Up and down jump between 20 areas of the original exposure. Magnification above native resolution enlarges existing pixels. Left and right browse 12 photographs. Tab returns to the telescope.

## Other activities

| Activity | How to play |
| --- | --- |
| Photography | Use 1–3 to change viewpoints, move the mouse to orbit, zoom and press Space for each of three postcards. On Windows the images are in `%APPDATA%\Godot\app_userdata\Lowpoly World Builder\Postcards`. |
| Restoration | Select tiles with the arrows and press Space twice to swap them. Reconstruct the building image. Small numbers identify areas of empty sky. |
| Music | Listen to a five-note phrase. Play it back with 1–5. H repeats it. Keep playing after completion. |
| Routing | Use the arrows to move and Space to rotate each connection. Link both ends through all nine tiles. |
| Allocation | Select a resource with left and right, adjust it with up and down and press Space to submit. These are practice challenges separate from city policies. |
| Deliveries | Choose the item that matches each request with left and right, then press Space to deliver it. |
| Reading | Choose an illustrated publication and turn three pages to complete a visit. |
| Sports and flight | Press Space when the moving marker enters the highlighted zone. Hit three targets. |
| Gardening | Choose plants with left and right. Water each in the green zone until it reaches its quota. |
| Aquarium | Move the mouse to each swimming animal and press Space to feed it. A green ring marks each fed animal. |

## Collection credits

Art reproductions and catalog information come from [The Metropolitan Museum of Art Open Access initiative](https://www.metmuseum.org/hubs/open-access). The source records marked these works public domain. Some display titles are shortened.
- [Wheat Field with Cypresses](https://www.metmuseum.org/art/collection/search/436535) — Vincent van Gogh, 1889
- [Self-Portrait with a Straw Hat](https://www.metmuseum.org/art/collection/search/436532) — Vincent van Gogh, 1887
- [Roses](https://www.metmuseum.org/art/collection/search/436534) — Vincent van Gogh, 1890
- [Shoes](https://www.metmuseum.org/art/collection/search/436533) — Vincent van Gogh, 1888
- [Irises](https://www.metmuseum.org/art/collection/search/436528) — Vincent van Gogh, 1890
- [L’Arlésienne](https://www.metmuseum.org/art/collection/search/436529) — Vincent van Gogh, 1888–89
- [A Woman Seated beside a Vase of Flowers](https://www.metmuseum.org/art/collection/search/436121) — Edgar Degas, 1865
- [The Death of Socrates](https://www.metmuseum.org/art/collection/search/436105) — Jacques Louis David, 1787
- [Antoine Laurent and Marie Anne Lavoisier](https://www.metmuseum.org/art/collection/search/436106) — Jacques Louis David, 1788
- [James-Jacques-Joseph Tissot](https://www.metmuseum.org/art/collection/search/436144) — Edgar Degas, ca. 1867–68
- [Self-Portrait with Two Pupils](https://www.metmuseum.org/art/collection/search/436840) — Adélaïde Labille-Guiard, 1785
- [La Berceuse](https://www.metmuseum.org/art/collection/search/437984) — Vincent van Gogh, 1889
- [The Great Wave off Kanagawa](https://www.metmuseum.org/art/collection/search/45434) — Katsushika Hokusai, ca. 1830–32
- [Sunflowers](https://www.metmuseum.org/art/collection/search/436524) — Vincent van Gogh, 1887
- [The Flowering Orchard](https://www.metmuseum.org/art/collection/search/436527) — Vincent van Gogh, 1888
- [Oleanders](https://www.metmuseum.org/art/collection/search/436530) — Vincent van Gogh, 1888
- [Peasant Woman Cooking by a Fireplace](https://www.metmuseum.org/art/collection/search/436531) — Vincent van Gogh, 1885
- [Bouquet of Flowers in a Vase](https://www.metmuseum.org/art/collection/search/436525) — Vincent van Gogh, 1890
- [Venice, from the Porch of Madonna della Salute](https://www.metmuseum.org/art/collection/search/437853) — Joseph Mallord William Turner, ca. 1835
- [Circus Sideshow (Parade de cirque)](https://www.metmuseum.org/art/collection/search/437654) — Georges Seurat, 1887–88
- [Study for "A Sunday on La Grande Jatte"](https://www.metmuseum.org/art/collection/search/437658) — Georges Seurat, 1884
- [View of the Seine](https://www.metmuseum.org/art/collection/search/437659) — Georges Seurat, 1882–83
- [Merry Company on a Terrace](https://www.metmuseum.org/art/collection/search/437749) — Jan Steen, ca. 1670
- [Madame Manet at Bellevue](https://www.metmuseum.org/art/collection/search/438002) — Edouard Manet, 1880

### Space images

NASA / JPL imagery from the NASA Image and Video Library. See [NASA media usage guidance](https://www.nasa.gov/nasa-brand-center/images-and-media/). The game has no NASA affiliation.

- [Saturn, Voyager 2](https://images.nasa.gov/details/PIA01364)
- [Global color views of Mars](https://images.nasa.gov/details/PIA00407)
- [Neptune, Voyager 2](https://images.nasa.gov/details/PIA01492)
- [Jupiter, Voyager, processed by USGS](https://images.nasa.gov/details/PIA00343)
- [Io, Voyager 1](https://images.nasa.gov/details/PIA00010)
- [Earth and Moon composite, Galileo](https://images.nasa.gov/details/PIA00342)

## Site directory

- **Deep Time Museum** — Deep Time field journal

- **Eiffel Tower** — Paris from above
- **Great Pyramid of Giza** — Rebuild the pyramid
- **Colosseum** — Arena discus throw
- **Taj Mahal** — Reassemble the marble facade
- **Palace of Westminster** — Commons spending vote
- **Leaning Tower of Pisa** — Ring the tower bells
- **Arc de Triomphe** — Repair the triumphal arch
- **Parthenon** — Rebuild the colonnade
- **Temple of Kukulcán** — Reconstruct the terraces
- **Stonehenge** — Raise the stone circle
- **Burj Khalifa** — Above the clouds
- **Sydney Opera House** — Opera rehearsal
- **Grand City Hall** — Set the city budget
- **Lyric Concert Hall** — Play the evening recital
- **Central Terminal** — Route the express
- **Founders University** — Campus reading room
- **Harbour Medical Centre** — Supply the wards
- **Civic Library** — Rare books desk
- **Orbital Research Institute** — Observatory survey
- **Metropolitan Stadium** — Penalty shootout
- **Regent Grand Hotel** — Concierge requests
- **Beacon Observation Tower** — Panorama postcards
- **Royal Conservatory** — Tend the conservatory
- **Blue Lagoon Aquarium** — Feed the reef
- **Pantheon of Rome** — Rebuild the rotunda
- **Petra Treasury** — Restore the Treasury
- **Hagia Sophia** — Restore the great dome
- **Florence Cathedral** — Cathedral carillon
- **Hall of Prayer for Good Harvests** — Ceremonial chimes
- **Himeji Castle** — Repair the white keep
- **Great Wall • Mountain Pass** — Link the watchtowers
- **Taipei 101** — Skyline study
- **Empire State Building** — Deco photo essay
- **Louvre Courtyard** — Curate a visiting collection
- **Brandenburg Gate** — Rebuild the city gate
- **Five Storey Pagoda** — Pagoda wind chimes
- **Meridian Planetarium** — Planetarium telescope
- **Azure Thermal Baths** — Balance the baths
- **Old Exchange Market** — Pack the market orders
- **National Railway Museum** — Museum railway shunting
- **Forma Modern Art Centre** — Build a colour exhibition
- **Riverside Maker Foundry** — Start the workshop
- **Helix Residences** — Furnish an apartment
- **Sunflower Palace** — Palace ballroom waltz
- **High Court of Justice** — Read the case files
- **Glacier Ice Arena** — Shoot the puck
- **Pioneer Aviation Hall** — Touchdown challenge
- **Hanging Gardens Hotel** — Plant the roof terrace
- **Watt a Steal • Steam Station** — Supply the evening peak
- **Gas You Later • Combined Cycle** — Cover the morning ramp
- **Nucleus of Attention • Atomic Energy** — Power a district
- **Deep Heat • Geothermal Works** — Share the heat
- **Ray of Pay • Solar Farm** — Store the midday surplus
- **Park & Spark • Solar Carports** — Wire the charging bays
- **Fan Club • Wind Farm** — Catch the afternoon wind
- **Twist & Shout • Wind Works** — Link the wind garden
- **Dam Good • Hydroelectric Station** — Share the river flow
- **Current Affairs • Tidal Array** — Harvest a tidal cycle
- **Cache Me Outside • Cloud Campus** — Patch the cloud racks
- **Byte Me • Compute Centre** — Distribute a compute job
- **Cold Storage • Data Vault** — Keep the vault cool
- **Pear Park • The Fruit Loop** — Compose a launch jingle
- **Gaggleplex • Search Labs** — Sort search results
- **MacroHard • Window Works** — Connect the window network
- **Mehta • Infinite Scroll Labs** — Set up the virtual studio
- **Amazing • Same Day Spheres** — Direct the parcel conveyor
- **EnvyDia • Silicon Valley** — Assemble a tiled render
- **Test La • Giga Workshop** — Connect the assembly line
- **Heart & Sole • Cardiac Institute** — Pulse rhythm workshop
- **Small Wonders • Children’s Hospital** — Prepare the playroom
- **Brain Trust • Neuroscience Campus** — Auditory memory lab
- **Joint Venture • Rehab Gardens** — Grow the therapy garden

## After hours

In World Exhibition, open **Town → Places** and search for the following sites. Choose **Map** to see the exterior or click the name to go inside. The five new venues stand along the east extension of the central avenue. Look for them under **City landmarks** when building your own district.

- **Mirage Mile** has a light canopy and side displays. Approach from the street to see two dancers and a juggler. Press X inside for a musical activity.
- **The Neon Pearl** has a spherical exterior display. Visit the second level to walk under the projection ceiling.
- **Paradice Palace** has a free reel timing game. Press X and use Space when each reel matches its target. There are no wagers or payouts.
- **Royal Flush Club** has a card suit matching game. **Lucky Succulent** has a revue budgeting challenge. The roulette tables are furnishings.
- At the **planetarium**, go to the second level, Star theatre, and look up. The rotating sky show is artistic. The separate X activity has the telescope and deep field viewer.

## Film programme

Visit a cinema in Pier District or enter your home. Use **comma** and **period** to browse alphabetically. Hold **Shift** while browsing to skip ten titles at a time. Use **M** to play, pause or resume. Browsing stops playback. Leaving the room unloads the video. Features include horror and historical shorts include period stereotypes. Playback starts only by choice.

The optional Movies folder goes beside the executable. The player scans local .ogv files when entering the room. To save space, move any titles you do not want out of Movies. See Movies/Sources.txt for source links. The small-screen editions use Theora video up to 320 × 240 at 18 frames per second and mono Vorbis sound where present. Playback starts at the beginning on each visit.

The reading room opens with **L**. Press End on the shelves to jump to the new collection. Some archival editions use optical character recognition and may contain transcription errors. The original 1930 Elson pre-primer is absent.
