from fit import *
e.players()
root=Path('/models/bench/EFF-1')
for k in e.steps:
 train={}
 for y in range(2000,2027):
    obj=e.frame(y,e.cutoff(y,k))
    if y>=2007:
        for flag,missing in [('own','against'),('opp','own')]:
            path=root/f'{y}-{k}-{flag}.json'
            if path.exists():continue
            e.variants['H']=[c for c in e.variants['D'] if c!=missing]
            model=e.fit(train,y,'H')
            cut=e.cutoff(y,k)
            v=e.simulate(y,k,cut,50000,1000000*y+cut%10000,obj,model)
            e.write(path,dict(values=v.tolist(),n=50000,cut=cut,train=[2000,y-1]))
            print(y,k,flag,flush=True)
    train[y]=e.examples(y,e.cutoff(y,k),*obj[:2])
