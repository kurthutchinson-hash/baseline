"""Reproduce WF-3, preserving all archived files."""
import engine as e
import json,numpy as np
from pathlib import Path
root=Path('/models/bench/WF-3-50000')
dest=root.parent/'EFF-1'
dest.mkdir(exist_ok=True)
e.players()
for k in e.steps:
 train={}
 for y in range(2000,2027):
    cut=e.cutoff(y,k)
    obj=e.frame(y,cut)
    if y>=2007:
        for model,m in [('B','D'),('A','E')]:
            path=dest/f'{y}-{k}-{model}.json'
            if path.exists():continue
            ref=json.loads((root/f'{y}-{k}-{m}.json').read_bytes())
            fit=e.fit(train,y,m)
            assert ref['cut']==cut and ref['n']==50000 and max(train)<y
            v=e.simulate(y,k,cut,50000,ref['seed'],obj,fit)
            assert np.array_equal(v,np.asarray(ref['values'])),(y,k,m)
            e.write(path,dict(ref,variant=model,version='EFF-1',reproduced=True))
            print(y,k,model,flush=True)
    train[y]=e.examples(y,cut,*obj[:2])
