import pandas as pd
a=pd.read_csv('eff/scores.csv')
a=a[a.model.isin(['A','B','C'])]
r=[]
for y in range(2012,2027):
    for k in [10,25,41,60]:
        s=a[a.stage==k]
        model=s[s.year<y].groupby('model').brier.mean().idxmin()
        z=s[s.year==y].set_index('model')
        r.append([y,k,model,z.loc[model,'brier'],z.loc['B','brier'],z.loc[model,'loss'],z.loc['B','loss']])
pd.DataFrame(r,columns='year stage choice brier base loss base_loss'.split()).to_csv('web/public/eff/strategy.csv',index=False)
