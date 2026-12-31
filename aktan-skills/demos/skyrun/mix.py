import numpy as np,wave,subprocess
R=48000
mix=np.zeros((15*R,2))
rng=np.random.default_rng(222)
def add(start,d,vol,kind,pan=0):
 i=int(start*R);t=np.arange(min(int(d*R),len(mix)-i))/R;u=t/d
 n=rng.normal(size=len(t))
 def noise(k):return np.convolve(n,np.ones(k)/np.sqrt(k),'same')
 def osc(freq):return np.sin(np.cumsum(freq+0*t)*2*np.pi/R)
 if kind=='cat':
  f=460+250*np.sin(np.pi*u**.66)-95*u+10*np.sin(42*t)
  x=(osc(f)+.53*osc(2*f)+.26*osc(3*f)+.18*osc(4*f))*np.sin(np.pi*u)**1.6
 elif kind=='air':x=(noise(38)*.8+noise(5)*.15)*np.sin(np.pi*u)**2
 elif kind=='lava':x=noise(530)*.59+noise(20)*.07
 elif kind=='jump':x=(osc(145+740*u*u)+.27*osc(290+1480*u*u))*np.sin(np.pi*u)**1.7
 elif kind=='hit':x=(osc(46+165*np.exp(-u*24))+.58*noise(16))*np.exp(-6*u)
 else:x=(osc(kind)+.33*osc(kind*2.03))*np.exp(-6*u)
 x*=np.minimum(t*350,1)*np.minimum((d-t)*55,1)*vol
 mix[i:i+len(t)]+=x[:,None]*np.array([1-pan,1+pan])
add(0,15,.13,'lava')
for s in [.25,6.9,13.5]:add(s,.59,.23,'cat')
for s in [1.23,1.51,1.79,2.07,3.79,7.52,7.81]:add(s,.19,.37,'hit')
for s in [2.25,4,8,9.9]:
 add(s-.18,.82,.28,'air',-.21);add(s,.38,.19,'jump');add(s,.5,.51,'hit')
for s in [3.55,5.46,11.8]:
 add(s,.86,.83,'hit');add(s-.25,.65,.22,'air',.24)
for s in [1.04,5.96,7.61,9.4,11.23]:add(s,.72,.21,'air')
for s in [.07,6.78,12.25]:
 add(s,.53,.18,1100);add(s+.09,.67,.16,1650)
for s in rng.uniform(11.89,14.6,55):add(s,.24,.045,rng.uniform(1500,3700),rng.uniform(-.8,.8))
mix[-24000:]*=np.linspace(1,0,24000)[:,None]
with wave.open('fx.wav','wb') as w:
 w.setparams((2,2,R,0,'NONE','NONE'));w.writeframes((np.tanh(mix*1.45)*28400).astype('<i2').tobytes())
subprocess.run('ffmpeg -v error -y -i silent.mp4 -i fx.wav -c:v copy -c:a aac -b:a 192k -movflags +faststart AKTAN-Lava-Run.mp4'.split(),check=True)
