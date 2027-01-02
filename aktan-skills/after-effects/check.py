"""Run with --live to inspect the active After Effects project without modifying it."""
import json
from pathlib import Path
import subprocess
import sys

def check(live=False):
    messages=[
        ("initialize",{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"aktan-check","version":"1"}}),
        ("notifications/initialized",{}),
        ("tools/list",{}),
        ("tools/call",{"name":"fade_in","arguments":{"comp_id":1,"layer":0,"seconds":0.2}}),
        ("tools/call",{"name":"create_composition","arguments":{"name":"invalid","width":False,"height":1080,"duration":3,"fps":30}}),
    ]
    if live:
        messages.append(("tools/call",{"name":"project_info","arguments":{}}))
    lines=[]
    for i,(method,params) in enumerate(messages):
        request=dict(jsonrpc="2.0",method=method,params=params)
        if i!=1:
            request["id"]=i
        lines.append(json.dumps(request))
    run=subprocess.run([sys.executable,"-B",str(Path(__file__).with_name("server.py"))],
                       input="\n".join(lines)+"\n",capture_output=True,text=True,timeout=65,check=True)
    responses=[json.loads(line) for line in run.stdout.splitlines()]
    result={r["id"]:r["result"] for r in responses}
    assert result[0]["serverInfo"]["name"]=="after_effects"
    tools=result[2]["tools"]
    assert {t["name"] for t in tools}=={"project_info","composition_info","create_composition","add_text","fade_in","import_video","place_clip","impact_fx","save_project","assemble_edit","render_mp4","render_status"}
    assert {t["name"] for t in tools if t["annotations"]["readOnlyHint"]}=={"project_info","composition_info","render_status"}
    for i,key in [(3,"layer"),(4,"width")]:
        assert result[i]["isError"] and result[i]["content"][0]["text"]=="Invalid "+key
    if live:
        assert not result[5].get("isError"),result[5]
        print(result[5]["content"][0]["text"].splitlines()[0])
    return tools

if __name__=="__main__":
    print("Verified",len(check("--live" in sys.argv)),"MCP tools")
