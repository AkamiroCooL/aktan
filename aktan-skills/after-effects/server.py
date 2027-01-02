"""Local Windows After Effects MCP. Local media, JSX bridge and background rendering."""
import ctypes as c, json, os, subprocess, sys, tempfile, time, uuid
from ctypes import wintypes as w
from pathlib import Path

AE = Path(os.environ["ProgramFiles"])/"Adobe/Adobe After Effects 2024/Support Files/AfterFX.exe"
u = c.WinDLL("user32")
k = c.WinDLL("kernel32")
visit = c.WINFUNCTYPE(w.BOOL,w.HWND,w.LPARAM)
u.EnumWindows.argtypes=[visit,w.LPARAM]
u.GetWindowTextW.argtypes=[w.HWND,w.LPWSTR,c.c_int]
u.GetWindowThreadProcessId.argtypes=[w.HWND,c.POINTER(w.DWORD)]
k.OpenProcess.argtypes=[w.DWORD,w.BOOL,w.DWORD]
k.OpenProcess.restype=w.HANDLE
k.QueryFullProcessImageNameW.argtypes=[w.HANDLE,w.DWORD,w.LPWSTR,c.POINTER(w.DWORD)]
k.CloseHandle.argtypes=[w.HANDLE]

def collect(prefix):
    result=[]
    @visit
    def check(hwnd,_):
        text=c.create_unicode_buffer(16000)
        if u.GetWindowTextW(hwnd,text,len(text)) and text.value.startswith(prefix):
            pid=w.DWORD()
            u.GetWindowThreadProcessId(hwnd,c.byref(pid))
            h=k.OpenProcess(4096,False,pid.value)
            if h:
                path=c.create_unicode_buffer(1024)
                size=w.DWORD(len(path))
                try:
                    if k.QueryFullProcessImageNameW(h,0,path,c.byref(size)) and Path(path.value)==AE:
                        result.append(text.value[len(prefix):])
                finally:
                    k.CloseHandle(h)
        return not result
    u.EnumWindows(check,0)
    return result

name={"type":"string","minLength":1,"maxLength":120}
def num(lo,hi,t="number"):
    return {"type":t,"minimum":lo,"maximum":hi}
dim=num(4,8192,"integer")
idx=num(1,999999999,"integer")
tools={
"project_info":("Get After Effects version, item count and first 20 composition IDs.",{}),
"composition_info":("Inspect a composition and up to 25 layers.",dict(comp_id=idx)),
"create_composition":("Add a composition to the current project without saving.",dict(name=name,width=dim,height=dim,duration=num(.1,10800),fps=num(1,99))),
"add_text":("Add a centered paragraph of point text to a composition.",dict(comp_id=idx,text={"type":"string","minLength":1,"maxLength":500},font_size=num(1,1000))),
"fade_in":("Set two opacity keys on an unanimated unlocked layer.",dict(comp_id=idx,layer=idx,seconds=num(.01,600)))}
path_spec={"type":"string","minLength":4,"maxLength":240}
clip=dict(path=path_spec,offset=num(0,86400),duration=num(.034,3600),freeze={"type":"boolean"},
          zoom=num(0,35),shake=num(0,24),blur=num(0,20))
tools.update({
 "import_video":("Import local footage once into the active project.",dict(path=path_spec)),
 "place_clip":("Place a trimmed or frozen clip. Times in seconds.",dict(comp_id=idx,footage_id=idx,start=num(0,10800),**{k:clip[k] for k in ("offset","duration","freeze")})),
 "impact_fx":("Animated punch zoom, shake, roll and blur.",dict(comp_id=idx,layer=idx,**{k:clip[k] for k in ("zoom","shake","blur")})),
 "save_project":("Save current AE project to a NEW .aep.",dict(path=path_spec)),
 "assemble_edit":("Build a timeline from local videos in a new After Effects instance and save a new AEP.",dict(name=name,width=dim,height=dim,fps=num(1,99),path=path_spec,clips={"type":"array","minItems":1,"maxItems":120,"items":dict(type="object",properties=clip,required=list(clip),additionalProperties=False)})),
 "render_mp4":("Start background aerender of a trusted saved AEP. New local MP4 only.",dict(project=path_spec,composition=name,output=path_spec)),
 "render_status":("Read render progress and output validation by job ID.",dict(job={"type":"string","minLength":32,"maxLength":32}))})

def local(value,ext,output=False):
    p=Path(value)
    if not p.is_absolute() or len(p.drive)!=2 or ":" in value[2:] or p.suffix.lower() not in ext or p.is_reserved():
        raise ValueError("Use an absolute local path with a supported extension")
    if output:
        if p.exists() or p.is_symlink() or not p.parent.is_dir(): raise ValueError("Choose a new output file in an existing folder")
    elif not p.is_file(): raise ValueError("Input missing")
    return str(p)

def fields(spec,args):
    if not isinstance(args,dict) or set(args)!=set(spec): raise ValueError("Check argument names")
    for key,s in spec.items():
        v=args[key]
        if s["type"]=="string": ok=isinstance(v,str) and s["minLength"]<=len(v)<=s["maxLength"] and "\0" not in v
        elif s["type"]=="boolean": ok=type(v)==bool
        elif s["type"]=="array":
            ok=isinstance(v,list) and s["minItems"]<=len(v)<=s["maxItems"]
            if ok:
                for row in v: fields(s["items"]["properties"],row)
        else:
            ok=type(v) in ((int,) if s["type"]=="integer" else (int,float)) and s["minimum"]<=v<=s["maximum"]
        if not ok: raise ValueError("Invalid "+key)

def validate(tool,args):
    fields(tools[tool][1],args)
    for row in args.get("clips",[args] if tool=="import_video" else []):
        row["path"]=local(row["path"],{".mov",".mp4",".avi",".mxf",".m4v"})
    if tool in ("save_project","assemble_edit"):
        args["path"]=local(args["path"],{".aep"},True)
    if tool=="assemble_edit" and sum(x["duration"] for x in args["clips"])>10800:raise ValueError("Timeline too long")
    if tool=="render_mp4":
        args["project"]=local(args["project"],{".aep"})
        args["output"]=local(args["output"],{".mp4"},True)
    if tool=="render_status" and any(c not in "0123456789abcdef" for c in args["job"]): raise ValueError("Invalid job")


def ae(tool,args):
    from urllib.parse import unquote
    validate(tool,args)
    if tool.startswith("render_"):
        from render import dispatch
        return dispatch(tool,args)
    tag="AKTAN_"+uuid.uuid4().hex+"_"
    jsx=Path(__file__).with_name("bridge.jsx").read_text(encoding="utf8")
    script=jsx.rstrip()+"("+json.dumps(tool)+","+json.dumps(args)+","+json.dumps(tag)+");"
    with tempfile.TemporaryDirectory(prefix="aktan_ae_",ignore_cleanup_errors=True) as folder:
        path=Path(folder)/"request.jsx"
        path.write_text(script,encoding="utf8")
        subprocess.Popen([str(AE)]+(["-m"] if tool=="assemble_edit" else [])+["-r",str(path)],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        until=time.monotonic()+(600 if tool=="assemble_edit" else 48)
        while time.monotonic()<until:
            data=collect(tag)
            if data:
                time.sleep(.8)  # Let AfterFX release its JSX working directory.
                msg=unquote(data[0])
                if msg.startswith("ERROR "): raise ValueError(msg)
                return msg
            time.sleep(.08)
    raise TimeoutError("No reply. Check Adobe dialogs and inspect project before retrying any changes.")

def call(m,p):
    if m=="initialize":
        version=p.get("protocolVersion")
        return dict(protocolVersion=version if version in ("2024-11-05","2025-03-26","2025-06-18","2025-11-25") else "2025-06-18",capabilities={"tools":{}},serverInfo=dict(name="after_effects",version="2.0.0"))
    if m=="ping": return {}
    if m=="tools/list":
        return {"tools":[dict(name=n,description=d,inputSchema=dict(type="object",properties=s,required=list(s),additionalProperties=False),annotations=dict(readOnlyHint=n.endswith("_info") or n=="render_status")) for n,(d,s) in tools.items()]}
    if m=="tools/call":
        try: return dict(content=[dict(type="text",text=ae(p["name"],p.get("arguments",{})))])
        except Exception as e: return dict(content=[dict(type="text",text=str(e))],isError=True)
    raise KeyError(m)

if __name__=="__main__":
    for line in sys.stdin.buffer:
        try: req=json.loads(line)
        except ValueError: continue
        if "id" not in req: continue
        reply=dict(jsonrpc="2.0",id=req["id"])
        try: reply["result"]=call(req["method"],req.get("params",{}))
        except Exception as e: reply["error"]=dict(code=-32601,message=str(e))
        print(json.dumps(reply),flush=True)
