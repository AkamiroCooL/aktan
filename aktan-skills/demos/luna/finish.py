"""Run after rendering all 120 frames and running ambience.py."""
from pathlib import Path
import subprocess

frames = [Path("frames") / f"{i:04d}.png" for i in range(1,121)]
for path in frames+[Path("room.wav")]:
    if not path.is_file() or path.stat().st_size == 0:
        raise FileNotFoundError(path)

effects = "[0:v]format=gbrp,split=2[base][src];[src]lutrgb=r='max(0,val-155)*1.8':g='max(0,val-155)*1.8':b='max(0,val-155)*1.8',gblur=sigma=12[glow];[base][glow]blend=all_mode=screen:all_opacity=0.28,format=yuv444p,vignette=angle=PI/6,format=yuv420p[v]"
subprocess.run([
    "ffmpeg", "-hide_banner", "-loglevel", "error", "-n",
    "-framerate", "24", "-start_number", "1", "-i", "frames/%04d.png",
    "-i", "room.wav", "-filter_complex", effects, "-map", "[v]", "-map", "1:a:0",
    "-af", "volume=4dB", "-c:v", "libx264", "-preset", "slow", "-crf", "15",
    "-pix_fmt", "yuv420p", "-t", "5", "-c:a", "aac", "-b:a", "192k",
    "-movflags", "+faststart", "Luna.mp4"
],check=True)
