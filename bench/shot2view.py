from pathlib import Path
import pandas as pd
root=Path('SHOT-2')
html=Path('bench/shot2.html').read_text(encoding='utf8')
for name in ['summary','teams','persistence']:
    data=pd.read_csv(root/(name+'.csv'),dtype={'stage':str})
    html=html.replace('@@'+name+'@@',data.to_json(orient='records',double_precision=7))
(root/'shooting.html').write_text(html,encoding='utf8')
