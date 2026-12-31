from pathlib import Path
from fractions import Fraction
import tempfile,json,subprocess,sys,os
root=Path(__file__).resolve().parent
def execute(*cmd,cwd=root):
 subprocess.run([str(a) for a in cmd],cwd=cwd,check=True,timeout=1500)
def main(video,dest,mode):
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',video]))['streams'][0]
 fps=Fraction(info['avg_frame_rate'])
 if not 1<=fps<=60 or fps!=Fraction(info['r_frame_rate']) or int(info['width'])*int(info['height'])>640*640:
  raise ValueError('CFR 1-60 fps, up to 409600 pixels/frame')
 with tempfile.TemporaryDirectory(dir=root) as tmp:
  base=Path(tmp)
  cur=base/'input';cur.mkdir()
  execute('ffmpeg','-v','error','-i',video,'-frames:v',121,'-fps_mode','passthrough',cur/'%08d.png')
  count=len(list(cur.glob('*.png')))
  if not 2<=count<=120:raise ValueError('Use a single shot, 2 to 120 frames')
  if mode in ['both','smooth']:
   folder=base/'smooth';folder.mkdir()
   d=root/'rife'
   execute(d/'rife-ncnn-vulkan.exe','-i',cur,'-o',folder,'-n',2*count,'-m','rife-v4.6','-g',1,'-j','1:1:1','-f','%08d.png',cwd=d)
   cur=folder;count*=2;fps*=2
   if len(list(cur.glob('*.png')))!=count:raise ValueError('RIFE missing frames')
  if mode in ['both','detail']:
   folder=base/'detail';folder.mkdir()
   d=root/'Real-ESRGAN'
   execute(d/'realesrgan-ncnn-vulkan.exe','-i',cur,'-o',folder,'-n','realesrgan-x4plus','-s',4,'-g',1,'-t',128,'-j','1:1:1','-f','png',cwd=d)
   cur=folder
  frames=sorted(cur.glob('*.png'))
  if len(frames)!=count:raise ValueError('Missing frames')
  with subprocess.Popen(['ffmpeg','-v','error','-f','image2pipe','-framerate',str(fps),'-vcodec','png','-i','pipe:0','-i',video,'-map','0:v:0','-map','1:a:0?','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart','-n',dest],stdin=subprocess.PIPE) as enc:
   for frame in frames:enc.stdin.write(frame.read_bytes())
   enc.stdin.close()
   if enc.wait():raise RuntimeError('FFmpeg failed')
  print('Saved',count,'frames at',fps)
if __name__=='__main__':main(*sys.argv[1:])
