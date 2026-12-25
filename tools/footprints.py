"""Report overlapping building and street footprints in plan coordinates."""
from pathlib import Path
import json,sys
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE.parent/'TYUT-Grand'/'.work'/'lib'))
from shapely.geometry import Polygon
from shapely.ops import unary_union

def xy(p):return [round(610+p[0]/1.045,2),round(690-p[1]/1.045,2)]
def analyze(scene,out='before'):
    blocks=[Polygon(coords,holes).buffer(0) for k,coords,*holes in scene['polys'] if k=='house']
    roads=unary_union([Polygon(coords,holes).buffer(0) for k,coords,*holes in scene['polys'] if k=='road'])
    trouble=[];overlaps=[]
    for i,poly in enumerate(blocks):
        p=xy(poly.centroid.coords[0])
        hit=poly.intersection(roads).area
        if hit>.1:trouble.append({'id':i,'center':p,'m2':round(hit,2)})
        for j,other in enumerate(blocks[:i]):
            hit=poly.intersection(other).area
            if hit>.1:overlaps.append({'centers':[p,xy(other.centroid.coords[0])],'m2':round(hit,2)})
    result=dict(count=len(blocks),intersections=trouble,overlap=overlaps)
    print('road overlap',trouble,'house overlap',overlaps,flush=True)
    (BASE/'output'/'导览校核'/('overlaps-'+out+'.json')).write_text(json.dumps(result,indent=2),'utf8')
    return result
if __name__=='__main__':
    if '--draft' in sys.argv:
        sys.path.insert(0,str(BASE/'model'))
        from mx_site import main
        draft=main().meta()
        (BASE/'output/导览校核/draft.json').write_text(json.dumps(draft,ensure_ascii=False),'utf8')
        analyze(draft,'draft')
    else:analyze(json.loads((BASE/'generated/mx.json').read_text('utf8')),sys.argv[1] if len(sys.argv)>1 else 'before')
