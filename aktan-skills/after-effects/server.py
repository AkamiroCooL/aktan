"""Local Windows After Effects MCP. No network, arbitrary script input or project saves."""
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
def validate(tool,args):
    spec=tools[tool][1]
    if not isinstance(args,dict) or set(args)!=set(spec): raise ValueError("Check argument names")
    for key,s in spec.items():
        v=args[key]
        if s["type"]=="string":
            ok=isinstance(v,str) and s["minLength"]<=len(v)<=s["maxLength"] and "\0" not in v
        else:
            ok=type(v) in ((int,) if s["type"]=="integer" else (int,float)) and s["minimum"]<=v<=s["maximum"]
        if not ok: raise ValueError("Invalid "+key)

def ae(tool,args):
    from urllib.parse import unquote
    validate(tool,args)
    tag="AKTAN_"+uuid.uuid4().hex+"_"
    jsx=Path(__file__).with_name("bridge.jsx").read_text(encoding="utf8")
    script=jsx.rstrip()+"("+json.dumps(tool)+","+json.dumps(args)+","+json.dumps(tag)+");"
    with tempfile.TemporaryDirectory(prefix="aktan_ae_") as folder:
        path=Path(folder)/"request.jsx"
        path.write_text(script,encoding="utf8")
        subprocess.Popen([str(AE),"-r",str(path)],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        until=time.monotonic()+48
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
        return dict(protocolVersion=version if version in ("2024-11-05","2025-03-26","2025-06-18","2025-11-25") else "2025-06-18",capabilities={"tools":{}},serverInfo=dict(name="after_effects",version="1.0.0"))
    if m=="ping": return {}
    if m=="tools/list":
        return {"tools":[dict(name=n,description=d,inputSchema=dict(type="object",properties=s,required=list(s),additionalProperties=False),annotations=dict(readOnlyHint=n.endswith("_info"))) for n,(d,s) in tools.items()]}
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
