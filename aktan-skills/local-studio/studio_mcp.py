"""AKTAN Studio / local-only stdio MCP. No external URL or shell arguments."""
from pathlib import Path
from mcp.server.fastmcp import FastMCP
import sys, os, datetime, subprocess, json, uuid, contextlib, msvcrt, shutil
ROOT=Path(__file__).resolve().parent
IN=ROOT/'inbox'
OUT=ROOT/'results'
ENV=ROOT/'env/Scripts/python.exe'
PY=Path.home()/'AppData/Local/Programs/Python/Python312/python.exe'
STUDIO=Path.home()/'.codex/skills/aktan-ai-studio/scripts/studio.py'
WAN=ROOT/'Wan2GP'
mcp=FastMCP('Open Generative AI | AKTAN RTX 4050')
for d in (IN,OUT,ROOT/'logs'):d.mkdir(exist_ok=True)
def unique(suffix):
 return OUT/(datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8]+suffix)
def source(name,extensions):
 if not name or name.startswith('.') or any(c in name for c in '/\\:') or Path(name).suffix.lower() not in extensions:raise ValueError('Use a plain filename in inbox or results')
 for d in (IN,OUT):
  p=(d/name).resolve()
  if p.parent==d and p.is_file():return p
 raise FileNotFoundError(name)
def image(name):return source(name,{'.png','.jpg','.jpeg'})
@contextlib.contextmanager
def device():
 with (ROOT/'device.lock').open('a+b') as f:
  f.seek(0)
  try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
  except OSError:raise RuntimeError('Another AKTAN render is using the GPU')
  try:yield
  finally:f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
def run(args,out,folder=ROOT,seconds=900):
 log=ROOT/'logs'/(out.stem+'.log')
 env={**os.environ,'PYTHONUTF8':'1','HF_HUB_OFFLINE':'1','TRANSFORMERS_OFFLINE':'1','GRADIO_ANALYTICS_ENABLED':'False','CUDA_VISIBLE_DEVICES':'0','OMP_NUM_THREADS':'4','MKL_NUM_THREADS':'4','HF_HUB_DISABLE_TELEMETRY':'1','PIP_NO_INDEX':'1'}
 with device(),log.open('w') as f:
  rc=subprocess.run([str(a) for a in args],cwd=folder,stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,env=env,timeout=seconds).returncode
  if rc!=0 or not out.is_file() or out.stat().st_size<32:raise RuntimeError(f'Check {log}: '+log.read_text(errors='replace')[-650:])
 return str(out)
@mcp.tool()
def studio_status()->dict:
 """Report actual component files and input/output directories. Does not launch a render."""
 import runpy
 api=runpy.run_path(str(STUDIO))
 valid=set(api['inspect'](ROOT.parent,True).values())=={'verified'}
 return {'studio_verified':valid,'inbox':str(IN),'results':str(OUT),'profile':'RTX 4050 6GB, serialized','files':{n:(ROOT/n).is_file() for n in ['voice/irina.onnx','rife/rife-v4.6/flownet.bin','Real-ESRGAN/realesrgan-ncnn-vulkan.exe','MuseTalk/models/musetalkV15/unet.pth','MuseTalk/models/whisper/model.safetensors','MuseTalk/models/sd-vae/diffusion_pytorch_model.safetensors','Wan2GP/ckpts/wan2.1_text2video_1.3B_mbf16.safetensors','Wan2GP/ckpts/umt5-xxl/models_t5_umt5-xxl-enc-quanto_int8.safetensors']},'comfy':(Path.home()/'AI/ComfyUI_windows_portable/ComfyUI/main.py').is_file()}
@mcp.tool()
def studio_open()->str:
 """Open the local Open Generative AI desktop with its shared model folder when requested."""
 import runpy,time
 api=runpy.run_path(str(STUDIO))
 if set(api['inspect'](ROOT.parent,True).values())!={'verified'}:raise RuntimeError('Studio validation failed')
 app=ROOT.parent/'app/Open Generative AI.exe'
 p=subprocess.Popen([str(app)],cwd=app.parent,env={**os.environ,**api['options'](ROOT.parent)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,stdin=subprocess.DEVNULL)
 time.sleep(6)
 if p.poll() is not None:raise RuntimeError('Studio exited at launch. Check if another instance is already open.')
 return f'Desktop process {p.pid} running'
@mcp.tool()
def studio_image(prompt:str,seed:int=17,width:int=512,height:int=512,steps:int=18)->str:
 """Generate a local DreamShaper 8 PNG in Open Generative AI's sd.cpp engine."""
 if width*height>512*768 or not 1<=steps<=40:raise ValueError('6GB profile limit')
 o=unique('.png')
 return run([PY,STUDIO,'render','--prompt='+prompt,'--output',o,'--seed',seed,'--width',width,'--height',height,'--steps',steps],o)
@mcp.tool()
def upscale(filename:str)->str:
 """Local Real-ESRGAN x4. Supply a PNG/JPEG basename."""
 o=unique('.png');d=ROOT/'Real-ESRGAN'
 return run([d/'realesrgan-ncnn-vulkan.exe','-i',image(filename),'-o',o,'-n','realesrgan-x4plus','-t',128,'-g',1,'-j','1:1:1'],o,d)
@mcp.tool()
def interpolate(first:str,second:str)->str:
 """RIFE 4.6 midpoint between two same-size neighboring frames, PNG filenames."""
 from PIL import Image
 a,b=image(first),image(second)
 with Image.open(a) as x,Image.open(b) as y:
  if x.size!=y.size:raise ValueError('Frame sizes differ')
 o=unique('.png');d=ROOT/'rife'
 return run([d/'rife-ncnn-vulkan.exe','-0',a,'-1',b,'-o',o,'-m','rife-v4.6','-g',1,'-j','1:1:1'],o,d)
@mcp.tool()
def comfy_resize(filename:str,width:int=512)->str:
 """Run a local, isolated ComfyUI load/scale/save workflow, then release VRAM."""
 if not 64<=width<=2048:raise ValueError('Width 64..2048')
 o=unique('.png')
 return run([PY,ROOT/'comfy_run.py',image(filename),o,width],o)
@mcp.tool()
def comfy_image(prompt:str,seed:int=17,width:int=512)->str:
 """Run DreamShaper through ComfyUI's local low-VRAM sampler, 12 steps."""
 if width not in (320,384,448,512,576,640) or not prompt.strip() or seed<0:raise ValueError('Invalid size, prompt or seed')
 o=unique('.png')
 return run([PY,ROOT/'comfy_run.py','-',o,width,prompt,seed],o)
@mcp.tool()
def speech_ru(text:str)->str:
 """Piper Russian Irina voice, CPU, WAV output."""
 if not text.strip() or len(text)>1500:raise ValueError('Use 1..1500 characters')
 o=unique('.wav')
 return run([ENV,ROOT/'speak.py',text,o],o)
@mcp.tool()
def lip_sync(portrait:str,wav:str)->str:
 """MuseTalk 1.5, one frontal portrait plus a short local WAV. Maximum 10 seconds."""
 o=unique('.mp4')
 return run([ENV,ROOT/'lips.py',image(portrait),source(wav,{'.wav'}),o],o,seconds=1200)
@mcp.tool()
def wan_video(prompt:str,seed:int=42,frames:int=17,steps:int=12)->str:
 """Wan2GP local Wan 2.1 1.3B text-to-video, 416x240 low memory preview."""
 if frames not in [5,9,13,17,21,25,29,33] or not 2<=steps<=30 or not prompt.strip():raise ValueError('Check frame and step limits')
 o=unique('.mp4')
 return run([ROOT/'wanenv/Scripts/python.exe',ROOT/'wan_run.py',prompt,seed,frames,steps,o],o,WAN,3600)
@mcp.tool()
def enhance_shot(filename:str,mode:str='both')->str:
 """One CFR MP4 shot (2-120 frames, <=640x640). smooth doubles fps, detail enlarges x4, both runs sequentially."""
 if mode not in ('smooth','detail','both'):raise ValueError('Unknown mode')
 o=unique('.mp4')
 return run([PY,ROOT/'enhance.py',source(filename,{'.mp4'}),o,mode],o,seconds=3300)

if __name__=='__main__':mcp.run(transport='stdio')
