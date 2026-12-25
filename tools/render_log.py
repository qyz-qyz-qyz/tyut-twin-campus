import sys,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1]
with (root/'output'/'cycles.log').open('w',encoding='utf8') as f:
    subprocess.run([sys.executable,'-X','utf8','-u','tools/final_render.py'],cwd=root,stdout=f,stderr=subprocess.STDOUT,check=True)
