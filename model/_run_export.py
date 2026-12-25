import sys
import numpy, shapely, mapbox_earcut, scipy, PIL, fontTools
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'model'))
sys.path.insert(0,str(root.parent/'TYUT-Grand'/'.work'/'lib'))
sys.path.insert(0,str(root.parent/'TYUT-Grand'/'.work'/'blendlib'))
sys.argv=['web_export.py']+sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['web_export.py','mx']
code=(root/'model'/'web_export.py').read_text(encoding='utf8')
exec(compile(code,str(root/'model'/'web_export.py'),'exec'),globals(),globals())
