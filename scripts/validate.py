import csv, math,json, hashlib
from pathlib import Path
from collections import defaultdict
import numpy as np
import pandas as pd
p=Path(__file__).resolve().parents[1]/'results';s=json.loads((p/'summary.json').read_text()); raw=next((p.parent/'data/raw').glob('Timeseries*.csv')); groups=defaultdict(list)
with raw.open() as f:
 for line in f:
  if line.startswith('time,P,'):break
 for r in csv.reader(f):
  if r and len(r[0])==13 and r[0][:4].isdigit():groups[int(r[0][:4])].append(float(r[1]))
assert sum(map(len,groups.values()))==166536
avg=math.fsum(math.fsum(v)/116000 for v in groups.values())/19
assert math.isclose(avg,s['mean_yield'],rel_tol=1e-12)
a=math.fsum(116*avg*.995**i*g/1e6 for i,g in enumerate(pd.read_csv(p/'annual_path.csv').grid)); assert math.isclose(a,s['avoided_t'],rel_tol=1e-12)
df=pd.read_csv(p/'draws.csv'); sample=np.load(p/'sampled_yields.npz')['sampled']; grid=pd.read_csv(p/'annual_path.csv').grid.tolist(); av=np.array([math.fsum(116*y*(1-d)**i*g*f/1e6 for i,(y,g) in enumerate(zip(row,grid))) for row,d,f in zip(sample,df.degradation,df.grid_factor)]); assert np.allclose(av,df.avoided_t,rtol=1e-12)
for name,r in s['results'].items():
 c=r['cost']; expected=av*df.uplift-c/2; assert np.allclose(expected,df[name+'_delta']); assert math.isclose(float(np.mean(expected>0)),r['mc']['p_gt']); assert math.isclose(a*r['break_even_pct']/100,c/2); assert np.allclose(df[name+'_S4']-df[name+'_S3'],expected); assert np.allclose(df[name+'_S2'],av-df.embodied_t)
print('PASS: raw count, independent annual sums, deterministic avoided emissions, all 20,000 avoided-emission draws, four paired contrasts, probabilities and break-even identities.')
m=pd.read_csv(p/'material_recovery.csv')
assert len(m)==15 and not m.duplicated(['pathway','material']).any()
assert np.allclose(m.recovered_kg,m.initial_kg*m.recovery_efficiency_pct/100,rtol=1e-12)
for pathway, bulk, critical in [('Mechanical',70.77844,10),('Improved',80.40788,60),('Advanced',85.29112,85.07380)]:
 t=m[m.pathway==pathway]; q=t[t.material.isin(['Silicon','Silver'])]
 assert math.isclose(t.initial_kg.sum(),5611.75,abs_tol=1e-8)
 assert math.isclose(t.recovered_kg.sum()/6250*100,bulk,abs_tol=.00001)
 assert math.isclose(q.recovered_kg.sum()/q.initial_kg.sum()*100,critical,abs_tol=.00001)
print('PASS: material stocks, recovery mass identities and bulk/Si–Ag indicators.')
