from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
import sys,asyncio,json
from pathlib import Path
from datetime import timedelta
root=Path(__file__).resolve().parent
async def main():
 params=StdioServerParameters(command=sys.executable,args=['-B','-X','utf8',str(root/'studio_mcp.py')])
 async with stdio_client(params) as (r,w):
  async with ClientSession(r,w) as s:
   await s.initialize()
   print([x.name for x in (await s.list_tools()).tools],flush=True)
   for name in sys.argv[1:]:
    args=dict(studio_status={},speech_ru=dict(text='Привет, Актан! Студия работает.'),studio_image=dict(prompt='a ceramic cup on an oak counter, soft window light, food photography',width=320,height=320,steps=8),comfy_resize=dict(filename='bowl.png',width=384),interpolate=dict(first='a.png',second='b.png'),upscale=dict(filename='a.png'),lip_sync=dict(portrait='chef.png',wav='voice.wav'),wan_video=dict(prompt='A blue ceramic bowl sitting on a wooden kitchen table, warm sunlight, a gentle camera push in, cinematic still life',frames=9,steps=6))[name]
    result=await s.call_tool(name,args,read_timeout_seconds=timedelta(hours=1))
    print(name,result.isError,result.content[0].text,flush=True)
    if not result.isError and name=='speech_ru':
     import shutil
     shutil.copyfile(result.content[0].text,root/'inbox/voice.wav')
if __name__=='__main__':asyncio.run(main())
