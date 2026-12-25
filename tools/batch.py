from pathlib import Path
from subprocess import run
import sys
root=Path(__file__).resolve().parents[1]
def batch(code,shots,stage='clay',width=1280,samples=5):
    def native(*args):
        run([sys.executable,'-X','utf8','-u','model/native.py',*args],check=True,cwd=root)
    if stage=='clay':native('model',code)
    if stage=='paint':native('paint',code)
    native('render',code,*shots.split(),'--width',str(width),'--samples',str(samples),*(['--color'] if stage in ('color','paint') else []))
if __name__=='__main__':
    for code in ['mx','yx']:
        shots=sys.argv[4 if code=='mx' else 5]
        if shots!='-':batch(code,shots,sys.argv[1],sys.argv[2],sys.argv[3])
