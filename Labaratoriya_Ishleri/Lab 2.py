import os
import subprocess
import shlex
from pathlib import Path

def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.strip() or f"Command failed: {' '.join(cmd)}")
    return p.stdout.strip()

def hdfs(*args):
    return run(["hdfs", "dfs", *args])

home = os.environ.get("USER", "user")
hdfs_dir = f"/user/{home}/lab2"
local_file = "sample.txt"

Path(local_file).write_text(
    "id,name,score\n1,Aysel,95\n2,Elvin,88\n3,Nigar,91\n",
    encoding="utf-8"
)

print(hdfs("-mkdir", "-p", hdfs_dir))
print(hdfs("-ls", f"/user/{home}"))

hdfs_path = f"{hdfs_dir}/{local_file}"
print(hdfs("-put", "-f", local_file, hdfs_path))

print(hdfs("-ls", hdfs_dir))
print(hdfs("-cat", hdfs_path))

local_out = "downloaded_sample.txt"
if Path(local_out).exists():
    Path(local_out).unlink()
print(hdfs("-get", hdfs_path, local_out))

print(Path(local_out).read_text(encoding="utf-8"))

print(hdfs("-du", "-h", hdfs_dir))
print(hdfs("-stat", "%n %b bytes %y", hdfs_path))

print(hdfs("-rm", "-f", hdfs_path))
print(hdfs("-rmdir", hdfs_dir))
