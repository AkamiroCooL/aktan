"""Wan2GP (WanGP) local video backend, profile 5 for 6GB VRAM/16GB RAM."""
from pathlib import Path
import sys,shutil,os
root=Path(__file__).resolve().parent/'Wan2GP'
prompt,seed,frames,steps,dest=sys.argv[1:]
os.chdir(root)
sys.path.insert(0,str(root))
sys.argv=[str(root/'wgp.py')]
from shared.api import init
session=init(root=root,cli_args=['--offline','--attention','sdpa','--profile','5','--fp16','--preload','0'])
settings=dict(model_type='t2v_1.3B',prompt=prompt,resolution='416x240',num_inference_steps=int(steps),video_length=int(frames),seed=int(seed),force_fps=16)
job=session.submit_task(settings)
for event in job.events.iter(timeout=.5):
 if event.kind=='progress':print(event.data.phase,event.data.progress,flush=True)
result=job.result()
if not result.success:raise RuntimeError([e.message for e in result.errors])
shutil.copyfile(next(p for p in result.generated_files if str(p).lower().endswith('.mp4')),dest)
