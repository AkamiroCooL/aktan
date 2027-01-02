"""Background render worker for trusted local After Effects projects."""
import json, os, subprocess, sys, tempfile, uuid
from pathlib import Path

BASE = Path(os.environ["LOCALAPPDATA"])/"AKTAN"/"renders"
RENDER = Path(os.environ["ProgramFiles"])/"Adobe/Adobe After Effects 2024/Support Files/aerender.exe"

def status(folder, state, **kw):
    temp=folder/"writing.json"
    temp.write_text(json.dumps(dict(state=state,**kw)),encoding="utf8")
    temp.replace(folder/"status.json")

def dispatch(tool,args):
    if tool=="render_status":
        return (BASE/args["job"]/"status.json").read_text(encoding="utf8")
    job=uuid.uuid4().hex
    folder=BASE/job
    folder.mkdir(parents=True)
    status(folder,"starting")
    with (folder/"job.log").open("wb") as log:
        subprocess.Popen([sys.executable,"-B",str(Path(__file__).resolve()),job,args["project"],args["composition"],args["output"]],
                         stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    return job

def worker(folder,project,composition,output):
    try:
        with tempfile.TemporaryDirectory(dir=output.parent,prefix="ae_render_") as td:
            src=Path(td)/"source.mp4"
            dst=Path(td)/"delivery.mp4"
            status(folder,"rendering")
            subprocess.run([str(RENDER),"-project",project,"-comp",composition,"-output",str(src)],
                           check=True,timeout=7200)
            status(folder,"encoding")
            if not src.is_file():
                files=list(Path(td).glob("source.*"))
                if len(files)!=1:raise RuntimeError("Select a video output module in AE")
                src=files[0]
            subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(src),
                            "-map","0:v:0","-map","0:a:0?","-c:v","libx264","-preset","fast",
                            "-crf","16","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",str(dst)],
                            check=True,timeout=7200)
            probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries",
                "stream=codec_name,width,height,nb_frames:format=duration","-of","json",str(dst)]))
            if not probe["streams"] or float(probe["format"]["duration"])<=0:raise RuntimeError("Empty render")
            dst.rename(output)  # Windows refuses to replace an existing target.
            status(folder,"complete",path=str(output),probe=probe)
    except Exception as exc:
        status(folder,"failed",error=str(exc),log=str(folder/"job.log"))
        raise

if __name__=="__main__":
    _,job,project,composition,output=sys.argv
    worker(BASE/job,project,composition,Path(output))
