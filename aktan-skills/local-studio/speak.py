import sys,wave
from pathlib import Path
here=Path(__file__).resolve().parent
if (here/'piperlocal/piper').exists():sys.path.insert(0,str(here/'piperlocal'))
from piper import PiperVoice
voice=PiperVoice.load(here/'voice/irina.onnx',use_cuda=False)
with wave.open(sys.argv[2],'wb') as wav:voice.synthesize_wav(sys.argv[1],wav)
