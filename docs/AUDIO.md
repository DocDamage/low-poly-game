# City audio

Open **Audio** on the game bar (F2 from the editor). Music, Interface, Districts, Weather, World effects and Radio have independent volume controls. Drag a slider to zero to mute that bus. The game saves these preferences locally. The same panel includes the soundtrack credits.

The game plays the full 32-minute **Morning to Midnight** Ogg at normal speed even when city time stops or changes speed. Zoom toward the street to hear nearby traffic. Walking into a restaurant changes the room ambience. Press E to order. A successful sale rings the register. In a storm, the roof softens the rain indoors.

## City Radio Volume 2

The default **Auto** setting switches from Morning to Midnight to Skyline Hits when you drive or enter a radio studio. In a car, use **comma** and **period** to tune and **M** to skip. Auto remembers your car station. Choose a station under **Audio** to keep it playing on foot. Select **Original soundtrack** or **Music and radio off** to override Auto. Night Signal contains horror stories and requires selection from the Audio menu.

The 14 offline stations draw from 850 recordings. Each station remembers its next playlist slot. Sponsor spots, station IDs and host links rotate within the station’s eligible clips. Rain, storms, traffic incidents and selected construction events can interrupt playback with a matching bulletin. Movies pause both the radio and soundtrack.

The original collection credits and speech synthesis notices are in [CityRadioPack/docs](../CityRadioPack/docs/). Run `tests/test_radio.gd` with a temporary test profile to verify the catalog, tuning, interruptions and movie playback.

## Integration

The three CityAudio folders contain the original WAVs, catalogs and recording credits. The game reads each Catalog.json once, keeps separate shuffle bags for all 295 events and caches the interface clips. Godot imports the effects as PCM. Preserve the .import files when moving the project. The release includes the catalogs, Sources.txt files, imported audio and Music/Music_Credits.txt. The music master and loop reference stay outside the export.

Use the existing main.soundscape controller. Call play with the event name and a world position for point cues. Call bed for a persistent stereo mix. Use the moving emitter pool for continuous traffic. [City life](CITY_OPERATIONS.md) connects effects to live events including aircraft takeoffs, crossing barriers, construction stages and emergency dispatch. Keep new cues tied to the simulated action.

## Release check

Run the following in PowerShell from WorldBuilder. The test opens Pier District in an isolated profile, uses the engine mixer without speaker output and quits automatically. It writes seam.wav, mix.wav and voices.wav into that test profile. Compare the seam with Morning_to_Midnight/Loop_Test.wav from the original archive. The captured file can include a short lead before the seek takes effect.

```powershell
$base = (Resolve-Path ..).Path
$oldProfile = $env:APPDATA
try {
    $env:APPDATA = "$env:TEMP/wb-audio-release/user"
    New-Item -ItemType Directory -Force $env:APPDATA | Out-Null
    & ./build/LowpolyWorldBuilder.console.exe --audio-driver Dummy --windowed --max-fps 60 -- --audio-audit --hide-help --asset-root $base --library "$base/_WorldBuilderLibrary" --open "$base/WorldBuilder/build/Examples/PierDistrict.world.json"
} finally {
    $env:APPDATA = $oldProfile
}
```
