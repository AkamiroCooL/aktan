from pathlib import Path
import requests,hashlib,time,concurrent.futures as cf,sys
def get(spec):
 repo,file,dst=spec.split()
 p=Path(dst)
 if p.is_file():return
 p.parent.mkdir(exist_ok=True,parents=True)
 u=f'https://huggingface.co/{repo}/resolve/main/{file}'
 r=requests.head(u,timeout=35)
 r.raise_for_status()
 size=int(r.headers.get('x-linked-size',0))
 digest=r.headers.get('x-linked-etag','').strip('"')
 tmp=p.with_suffix(p.suffix+'.part')
 if size<32000000:
  r=requests.get(u,timeout=90);r.raise_for_status();tmp.write_bytes(r.content)
 else:
  with tmp.open('wb') as f:f.truncate(size)
  def part(i):
   end=min(size,i+16777216)-1
   for a in range(5):
    try:
     r=requests.get(u,headers={'Range':f'bytes={i}-{end}'},timeout=100)
     assert r.status_code==206 and len(r.content)==end-i+1,(r.status_code,i)
     with tmp.open('r+b') as f:f.seek(i);f.write(r.content)
     return
    except Exception as e:
     if a==4:raise
     time.sleep(3+a)
  with cf.ThreadPoolExecutor(7) as pool:list(pool.map(part,range(0,size,16777216)))
 if len(digest)==64:
  with tmp.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==digest
 tmp.rename(p);print('ready',p,p.stat().st_size,flush=True)
for line in Path(sys.argv[1]).read_text().splitlines():
 if line.strip():
  try:get(line)
  except Exception as e:print(line,str(e).split('?')[0][:160],flush=True)
