import sys,json,subprocess,time,urllib.request,shutil,socket,os
from pathlib import Path
root=Path(__file__).resolve().parent
c=Path.home()/'AI/ComfyUI_windows_portable'
data=root/'comfydata'
for folder in ('input','output','user','temp'):
 (data/folder).mkdir(parents=True,exist_ok=True)
def call(route,payload=None):
 req=urllib.request.Request('http://127.0.0.1:8196/'+route, None if payload is None else json.dumps(payload).encode(),{'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=15) as r:return json.load(r)
def run(src,out,width,prompt=None,seed=17):
 with socket.socket() as s:s.bind(('127.0.0.1',8196))
 if prompt is None:shutil.copyfile(src,data/'input/source.png')
 cmd=[str(c/'python_embeded/python.exe'),'-s',str(c/'ComfyUI/main.py'),'--listen','127.0.0.1','--port','8196','--lowvram','--reserve-vram','1.2','--disable-all-custom-nodes','--disable-auto-launch','--offline','--disable-metadata','--base-directory',str(data),'--user-directory',str(data/'user'),'--extra-model-paths-config',str(root/'models.yaml')]
 with (root/'comfy.log').open('w') as log:
  proc=subprocess.Popen(cmd,cwd=c,stdout=log,stderr=subprocess.STDOUT)
  try:
   for _ in range(150):
    if proc.poll() is not None:raise RuntimeError('ComfyUI stopped, check comfy.log')
    try:stats=call('system_stats');break
    except OSError:time.sleep(1)
   else:raise TimeoutError('ComfyUI')
   print(stats['devices'][0]['name'],flush=True)
   print(call('object_info/CheckpointLoaderSimple')['CheckpointLoaderSimple']['input']['required']['ckpt_name'][0][:4],flush=True)
   graph={'1':dict(class_type='LoadImage',inputs=dict(image='source.png')),'2':dict(class_type='ImageScale',inputs=dict(image=['1',0],upscale_method='lanczos',width=int(width),height=0,crop='disabled')),'3':dict(class_type='SaveImage',inputs=dict(images=['2',0],filename_prefix='aktan'))}
   if prompt is not None:
    def node(kind,**inputs):return {'class_type':kind,'inputs':inputs}
    graph={
     '1':node('CheckpointLoaderSimple',ckpt_name='DreamShaper_8_pruned.safetensors'),
     '2':node('CLIPTextEncode',clip=['1',1],text=prompt),
     '3':node('SaveImage',images=['7',0],filename_prefix='aktan'),
     '4':node('CLIPTextEncode',clip=['1',1],text='distorted, blurry, watermark'),
     '5':node('EmptyLatentImage',width=int(width),height=int(width),batch_size=1),
     '6':node('KSampler',model=['1',0],positive=['2',0],negative=['4',0],latent_image=['5',0],steps=12,cfg=6.5,seed=int(seed),sampler_name='euler',scheduler='normal',denoise=1.0),
     '7':node('VAEDecode',samples=['6',0],vae=['1',2])}
   pid=call('prompt',{'prompt':graph})['prompt_id']
   for _ in range(600):
    h=call('history/'+pid)
    if pid in h:
     name=h[pid]['outputs']['3']['images'][0]['filename']
     shutil.copyfile(data/'output'/Path(name).name,out);return
    time.sleep(.5)
   raise TimeoutError('ComfyUI graph')
  finally:
   if proc.poll() is None:proc.terminate();proc.wait(timeout=15)
if __name__=='__main__':run(*sys.argv[1:])
