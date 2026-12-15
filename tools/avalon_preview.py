"""Render a shareable copy after running test_avalon_movie.gd -- --full."""
from pathlib import Path
from struct import unpack
from subprocess import run

durations = [10,12,12,12,12,12,12,8]
cmd = ["ffmpeg","-hide_banner","-loglevel","error","-y"]
filters = []
for i,duration in enumerate(durations):
    source = Path(f"build/avalon-shot{i+1}.png")
    width,height=unpack(">II",source.read_bytes()[16:24])
    if width<1000:
        raise RuntimeError(f"Refresh the full-size captures first ({source})")
    cmd.extend(["-loop","1","-framerate","24","-t",str(duration),"-i",str(source)])
    filters.append(f"[{i}:v]scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p,fade=in:d=0.6,fade=out:st={duration-.6}:d=0.6[v{i}]")
cmd.extend(["-i","Music/Morning_to_Midnight.ogg"])
filters.append("".join(f"[v{i}]" for i in range(8))+"concat=n=8:v=1:a=0[v]")
cmd.extend(["-filter_complex",";".join(filters),"-map","[v]","-map","8:a","-af","afade=out:st=85:d=5","-t","90","-c:a","aac","-b:a","192k","-c:v","libx264","-preset","veryfast","-crf","17","-movflags","+faststart","-metadata","title=Welcome to New Avalon","-metadata","comment="+Path("Music/Music_Credits.txt").read_text(encoding="utf8").split("Keep the piano")[0],"build/Welcome to New Avalon.mp4"])
run(cmd,check=True)
