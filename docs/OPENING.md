# New Avalon opening

Use **Launch Story.cmd** to see the opening on a new game. On an existing save, use **P → Story → Replay opening**. Esc skips the film. The first viewing grants the pier photograph even if skipped. Replays return to the same place without duplicating the clue.

The camera starts inside Ruth’s 1928 viewfinder, follows the waterfront broadcast and the cab, then cuts from the photograph to the moment it was taken. Film grain, split color, tape tracking, bloom and the chrome title run inside the opening overlay. The effect leaves captions and controls readable and ends when the film closes.

## Full song cut

Copy the audio pack’s `data` folder alongside `project.godot`, merging folders. The track belongs at `data/story/opening/start_over.ogg`. Open the project in Godot 4.7.2 and wait for the import. Keep looping off. Re-export to include it in a local Windows build. The source repository excludes this recording.

**Replay opening** automatically picks the 105-shot version when the 5 min 47.60 sec track is installed. **Replay short cut** still plays the 18-shot version. To return to the short version by default, move the long track outside the project. If its duration differs by more than 0.20 seconds, the game logs a warning and uses the short cut.

| Song time | Scene |
| --- | --- |
| 0:00–0:30 | Ruth raises her camera. A broadcast and a visitor bring the player back to Fairhaven. |
| 0:30–1:50 | An earlier morning in a powder-blue coupe. A paper map points to Paradise Hotel, room 309. |
| 1:50–2:21 | The third-floor corridor, a pair of heels, a fire escape, spilled oranges and a slide across the hood. |
| 2:21–3:10 | The coupe races through dusk. A plane banks and a parachute opens over Avalon. |
| 3:10–3:40 | The engine idles at the county line. The map changes hands. |
| 3:40–4:52 | A roll, a second jump and a break in the clouds. The memories give way to sunrise. |
| 4:52–5:22 | A jet ski spins off a ramp in the harbor. The map flies away on the road back to the cab. |
| 5:22–5:47.60 | Frankie hands over a print from 1928. The chrome title appears over the last bars. |

The long version follows the audio playhead, with a frame clock for silent playback. The first five recorded cues run during the instrumental introduction. The cab exchange stays subtitled under the vocals. The short version uses all nine cues.

## Recording human voices

The source checkout plays the score and shows the dialogue in subtitles. It includes no actor recordings. The opening never substitutes the old synthesized radio clips. Each performer can record separately.

1. On Windows, open **Launch Opening Recorder.cmd** from the project folder with Python 3 and Tk installed. The command-line equivalent is `py -3 tools/record_opening.py`. For a printable cue list use `py -3 tools/record_opening.py --list`.
2. Pick a cue and press **Record**. After a two-second count-in, speak into the default Windows microphone. For a two-line cue, use the indicated time for the second line. The booth stops at the end of the window. Leave a little space at each end.
3. Use **Play take**, then **Save take** or record again. The booth saves a mono PCM WAV at 48 kHz and 16 bits. Save confirms replacements and archives the previous WAV in the hidden `.previous` folder. Unsaved drafts stay in memory.
4. Return to the Godot editor and let it import the takes before launching. Re-export the game for a standalone build. Try a full viewing and a skip. Check the music comes back and the player can move.

For studio sessions, put separate takes in `data/story/opening/`. Godot checks WAV, Ogg Vorbis then MP3 for each base name. Disable looping. Missing lines stay subtitled. Oversized takes are cut at the end of their window. **Radio** controls the voice volume and **Music** controls the score. The radio preference **Music and radio off** silences both. These files are excluded from the public source tree except for the bundled instrumental.

| Window in seconds | File | Performance |
| --- | --- | --- |
| 2.4–7.6 | `morning.wav` | Host, local morning show. “Good morning, New Avalon!” At 4.6, “Traffic’s backed up on the waterfront.” |
| 7.6–13.9 | `goat.wav` | Host, trying to keep a straight face. “Somebody’s lost a goat on Route Six.” At 10.5, “For once, the traffic report has a scapegoat.” |
| 13.9–17.5 | `vote.wav` | Host, dry. “And apparently we’re voting on another parking garage.” |
| 17.5–22.6 | `june.wav` | June, all business until the last beat. “Your rent is due in seven days. I take cash.” At 20.7, “And occasionally cake.” |
| 22.6–26.1 | `lost.wav` | Player, half awake. “Where am I? And why do I owe somebody money?” |
| 30.3–33.0 | `driver.wav` | Frankie, casual. “You left this in my cab last night.” |
| 34.6–37.4 | `denial.wav` | Player, certain. “I’ve never been in your cab.” |
| 37.4–40.8 | `again.wav` | Frankie, a little tired of this routine. “Yeah, that’s what you said last time.” |
| 40.8–46.7 | `print.wav` | Player, recognizing the face. “That’s me. On the pier.” At 44.1, quietly, “In 1928.” |

## Short cut and sound settings

The bundled instrumental, `data/story/opening/bwv847.ogg`, is a synth adaptation of the opening four bars of J. S. Bach’s Prelude in C minor, BWV 847. It uses the [1866 Bach-Gesellschaft score, edited by Franz Kroll, volume XIV, page 6](https://s9.imslp.org/files/imglnks/usimg/5/52/IMSLP02207-BWV0847.pdf). The edit repeats and revoices the figures over a synth bass, electronic drums and stereo pads. All sounds in the render are synthesized, with no sampled recordings. The composition is Bach’s.

The 51.9-second stereo edit follows the opening shot, apartment cut, cab arrival, photograph and title. To rebuild it, install NumPy, SciPy and ffmpeg with Vorbis support, then run `py -3 tools/render_opening.py`. This overwrites only the bundled render. To use your own recording, put a 51.9-second `score.wav` or `score.ogg` in the opening folder. The local mix takes precedence. Update the opening credit in `story_view.gd` if you ship your own score.

Normal soundtrack and station playback pause for the film. A voice lowers the score by up to 7 dB, with the score recovering between takes. Vehicle and street effects use the installed city packs. The other in-world bulletins still use their existing audio path.
