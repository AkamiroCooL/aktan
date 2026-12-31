"""MuseTalk v1.5 portrait mode. Haar detection + soft lower face mask. No network."""
import sys,os,subprocess
from pathlib import Path
base=Path(__file__).resolve().parent/'MuseTalk'
sys.path.insert(0,str(base))
import cv2,numpy as np,torch
from diffusers import AutoencoderKL,UNet2DConditionModel
from transformers import WhisperModel,WhisperFeatureExtractor
from musetalk.models.unet import PositionalEncoding
from musetalk.utils.audio_processor import AudioProcessor
from accelerate import init_empty_weights
import json, gc
model=base/'models'
def free():
 gc.collect();torch.cuda.empty_cache()
@torch.inference_mode()
def main(photo,speech,dest):
 torch.manual_seed(42)
 rgb=cv2.imread(photo)
 if rgb is None:raise ValueError('Cannot open image')
 H,W=rgb.shape[:2]
 faces=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml').detectMultiScale(cv2.cvtColor(rgb,cv2.COLOR_BGR2GRAY),1.1,6,minSize=(75,75))
 if len(faces)!=1:raise ValueError('Use one unobstructed frontal face')
 x,y,w,h=map(int,faces[0])
 print('face',x,y,w,h,flush=True)
 y2=min(H,y+h+round(.04*h))
 crop=cv2.resize(rgb[y:y2,x:x+w],(256,256),interpolation=cv2.INTER_AREA)
 wave=subprocess.check_output(['ffmpeg','-v','error','-i',speech,'-t','10.05','-ar','16000','-ac','1','-f','f32le','-'])
 samples=np.frombuffer(wave,dtype='<f4').copy()
 if not 1600<=len(samples)<=160000:raise ValueError('Use a WAV lasting 0.1 to 10 seconds')
 dtype=torch.float16
 wdir=str(model/'whisper')
 feat=WhisperFeatureExtractor.from_pretrained(wdir,local_files_only=True)(samples,sampling_rate=16000,return_tensors='pt').input_features
 whisper=WhisperModel.from_pretrained(wdir,local_files_only=True).eval().to(device='cuda',dtype=dtype)
 chunks=AudioProcessor.get_whisper_chunk(None,[feat],'cuda',dtype,whisper,len(samples),fps=25)
 del whisper;free()
 vae=AutoencoderKL.from_pretrained(str(model/'sd-vae'),local_files_only=True,use_safetensors=True).eval().to('cuda')
 img=torch.from_numpy(crop[:,:,::-1].copy()).permute(2,0,1).unsqueeze(0).float().cuda()/127.5-1
 masked=img.clone();masked[:,:,128:]=-1
 latent=vae.encode(torch.cat((masked,img))).latent_dist.sample()*vae.config.scaling_factor
 latent=torch.cat(latent.chunk(2),dim=1).half()
 mdir=model/'musetalkV15'
 config=json.loads((mdir/'musetalk.json').read_text())
 with init_empty_weights():net=UNet2DConditionModel.from_config(config)
 sd=torch.load(mdir/'unet.pth',map_location='cpu',weights_only=True,mmap=True)
 net.load_state_dict(sd,assign=True)
 net=net.eval().to(device='cuda',dtype=dtype)
 del sd;free()
 pe=PositionalEncoding().to('cuda',dtype)
 ts=torch.zeros(1,device='cuda',dtype=torch.long)
 mask=np.zeros((256,256),np.float32)
 cv2.ellipse(mask,(128,184),(85,55),0,0,360,1,-1)
 alpha=cv2.resize(cv2.GaussianBlur(mask,(41,41),10),(w,y2-y))[:,:,None]
 cmd=['ffmpeg','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','25','-i','-','-i',speech,'-vf','pad=ceil(iw/2)*2:ceil(ih/2)*2','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-shortest','-movflags','+faststart',dest]
 enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for chunk in chunks.split(2):
   pred=net(latent.expand(len(chunk),-1,-1,-1),ts,encoder_hidden_states=pe(chunk.half().cuda())).sample
   out=vae.decode(pred.float()/vae.config.scaling_factor).sample
   if not torch.isfinite(out).all() or out[:,:,153:219,70:185].std()<0.025:raise RuntimeError('Invalid face crop')
   for tile in ((out/2+.5).clamp(0,1)*255).permute(0,2,3,1).byte().cpu().numpy():
    frame=rgb.copy()
    frame[y:y2,x:x+w]=(cv2.resize(tile[:,:,::-1],(w,y2-y))*alpha+rgb[y:y2,x:x+w]*(1-alpha)).astype(np.uint8)
    enc.stdin.write(frame.tobytes())
 finally:
  enc.stdin.close();rc=enc.wait()
 if rc:raise RuntimeError('Encoding failed')
 print(len(chunks),'frames, max MB',int(torch.cuda.max_memory_allocated()/1048576))
if __name__=='__main__':main(*sys.argv[1:])
