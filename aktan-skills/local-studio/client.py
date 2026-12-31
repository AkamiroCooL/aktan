"""AKTAN Director command line fallback for sessions without refreshed MCP discovery."""
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
from datetime import timedelta
from pathlib import Path
import sys,asyncio,json,tomllib
async def main():
 cfg=tomllib.loads((Path.home()/'.codex/config.toml').read_text(encoding='utf-8-sig'))['mcp_servers']['open_generative_ai']
 if not cfg.get('enabled',True):raise RuntimeError('Server disabled')
 params=StdioServerParameters(command=cfg['command'],args=cfg['args'])
 async with stdio_client(params) as (r,w):
  async with ClientSession(r,w) as s:
   await s.initialize()
   if len(sys.argv)==1:
    print([t.name for t in (await s.list_tools()).tools]);return True
   kw=json.loads(sys.stdin.read()) if len(sys.argv)>2 and sys.argv[2]=='-' else json.loads(sys.argv[2]) if len(sys.argv)>2 else {}
   result=await s.call_tool(sys.argv[1],kw,read_timeout_seconds=timedelta(seconds=cfg['tool_timeout_sec']))
   print(result.content[0].text,flush=True)
   if sys.argv[1]=='studio_open' and not result.isError:
    import psutil
    pid=int(result.content[0].text.split()[2])
    proc=psutil.Process(pid)
    while proc.is_running():await asyncio.sleep(2)
   return not result.isError
if __name__=='__main__':sys.exit(0 if asyncio.run(main()) else 1)
