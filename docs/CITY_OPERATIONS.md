# City life and the railway

Open [Launch Railway](../Launch%20Railway.cmd) to start Pier District at West Quay at noon. The regular [Pier District launcher](../Launch%20Pier%20District.cmd) starts in town. Press Play to run the timetable. Choose **City life → Services** from the game bar to return to the station controls.

## Catch a train

1. Select **West Quay**. **Map** takes you to the station. The panel shows the direction, boarding time, passenger queue, transfers, departures and freight.
2. Use **Walk** to approach the platform. Press **E** while a passenger train is boarding. A ticket generates $3 for the station. You can also use **Ride** beside the passenger train in Services to see the cab immediately.
3. Press **V** to switch between the cab and the outside view. Watch the speed, signal status and load on the dashboard. Press **E** at a stop to step onto the platform.
4. Watch the crossing east of High Street Central. The barriers lower as trains approach. Try **Hold at depot** to divert freight at a station. The passenger hold is separate.
5. Switch to Quay Underground to see the metro. Passengers can walk between nearby stations. Train demand comes from population, visitors and transfers. Riders are counted in groups. A particular named citizen does not have a persistent rail itinerary.

[West Quay](../build/Examples/Railway-station.png) · [Cab](../build/Examples/Railway-cab.png) · [Metro](../build/Examples/Railway-site-Metro.png)

## Extend a city

Open **City life → Build**. Move the map center to the proposed site. The preview checks the footprint and reports placement problems. Place two stations of the same type on level land to start trains. The first fixes the east–west alignment. Later stops snap to that line. Leave room for 80 × 38 metre stations and a clear corridor. The road crossing is 31 metres east of a surface station's center. A metro station within 62 metres of a rail station creates a transfer. The metro uses a visible cutaway. Each type currently supports one straight corridor.

Existing saves can add facilities through Build. The example already has 16 facilities across 13 types. Save a copy to keep your changes. Construction costs apply when managing a city. Closing a site can be undone.

## Run the other services

- **Cargo pier** unloads cargo for freight trains and warehouses. Switch to ferry service to carry passengers. At the **regional airport**, follow an aircraft, hold departures and watch operations change during storms.
- **Utility plant** adds 15% to water and power while running. The **building yard** constructs a property in stages and salvages material for reuse.
- **Dispatch** lets you start seven incidents and follow the response. Damage and response cost money. Crews cost $150 from an emergency depot or $500 through mutual aid. Disable automatic incidents and dispatch for manual control. A burst main limits water, a grid shutdown cuts power and a flash flood reduces waste capacity.
- **Basketball arena**, **community park**, **gallery & theater** and **cycle boulevard** offer fireworks, mowing, changing exhibits and pedestrian priority. Visit the **lake sanctuary** and **waterfall trail** at different hours to see and hear wildlife.

## Blender source

Open [Pier_Railway.blend](../RailSource/Pier_Railway.blend) in Blender 5.3. The scene includes the assembled sample and all 16 parts. The project loads GLBs from scenes/rail. The command below regenerates the source scene and those GLBs from the Python model definitions. Save hand edits separately before running it. Reimport in Godot before exporting the game.

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P RailSource/build_rail.py
```
