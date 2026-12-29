"""Run after rendering all 120 frames and running ambience.py."""
from pathlib import Path
import subprocess

frames = [Path("frames") / f"{i:04d}.png" for i in range(1,121)]
for path in frames+[Path("room.wav")]:
    if not path.is_file() or path.stat().st_size == 0:
        raise FileNotFoundError(path)

effects = "[0:v]format=gbrp,split=2[clean][lit];[lit]lutrgb=r='max(0,val-125)*1.85':g='max(0,val-142)*1.65':b='max(0,val-143)*1.45',split=2[near][wide];[near]gblur=sigma=9[soft];[wide]scale=540:960,gblur=sigma=29,scale=1080:1920,format=gbrp[halo];[clean][soft]blend=all_mode=screen:all_opacity=0.46[a];[a][halo]blend=all_mode=screen:all_opacity=0.38,curves=all='0/0.025 .15/.15 .5/.51 .83/.83 1/.97',format=yuv444p,vignette=angle=PI/7,eq=saturation=0.94,noise=c0s=3:c0f=t+u,format=yuv420p[v]"
subprocess.run([
    "ffmpeg", "-hide_banner", "-loglevel", "error", "-n",
    "-framerate", "24", "-start_number", "1", "-i", "frames/%04d.png",
    "-i", "room.wav", "-filter_complex", effects, "-map", "[v]", "-map", "1:a:0",
    "-af", "volume=4dB", "-c:v", "libx264", "-preset", "slow", "-crf", "15",
    "-pix_fmt", "yuv420p", "-t", "5", "-c:a", "aac", "-b:a", "192k",
    "-movflags", "+faststart", "Luna-Nocturne.mp4"
],check=True)
