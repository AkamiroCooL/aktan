from pathlib import Path
import tomllib,sys,json,shutil
root=Path(__file__).resolve().parent
home=Path.home()/'.codex'
config=home/'config.toml'
old=config.read_text('utf-8-sig')
name='open_generative_ai'
src=tomllib.loads(old)
server=root/'studio_mcp.py'
cmd=Path(sys.argv[1])
assert server.exists() and cmd.exists()
if name not in src.get('mcp_servers',{}):
    updated=old.rstrip()+f"""

[mcp_servers.{name}]
command = "{cmd.as_posix()}"
args = ["-B", "-X", "utf8", "{server.as_posix()}"]
startup_timeout_sec = 90
tool_timeout_sec = 3700
enabled = true
"""
    parsed=tomllib.loads(updated)
    assert parsed['mcp_servers'].pop(name)['command']==cmd.as_posix() and parsed==src
    bak=home/'config.before-aktan-local-studio.toml'
    if not bak.exists():shutil.copy2(config,bak)
    assert config.read_text('utf-8-sig')==old
    temp=config.with_suffix('.aktan.tmp')
    temp.write_text(updated,encoding='utf8')
    temp.replace(config)
print(tomllib.loads(config.read_text('utf-8-sig'))['mcp_servers'][name])
