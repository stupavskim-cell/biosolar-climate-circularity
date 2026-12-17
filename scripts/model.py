from pathlib import Path
import csv,json,hashlib,platform
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]/"results"
RAW=next((ROOT.parent/'data/raw').glob('Timeseries*.csv'))
SEED=20261109; N=20000; K=116; years=np.arange(2026,2056); age=years-2026
# Source: Tams Appendix B, kg per 218 m2; water once, fertilisation and maintenance over 40 years.
roofs={'GR-c_EOL':(5939,666,4990),'GR-c_no_EOL':(5939,666,0),'GR-a_EOL':(-735,130,8272),'GR-a_no_EOL':(-735,130,0)}
grid=np.interp(years,[2026,2030,2040,2050,2056],[650,20146493/38334,12855223/46627.8,100,70])
def annual():
    rows=[]
    with RAW.open(encoding='utf-8-sig') as f:
        for line in f:
            if line.startswith('time,P,'):break
        for r in csv.reader(f):
            if r and len(r[0])==13 and r[0][:4].isdigit(): rows.append((int(r[0][:4]),float(r[1])))
    df=pd.DataFrame(rows,columns=['year','W']); counts=df.groupby('year').size(); assert len(df)==166536 and len(counts)==19
    assert all(n==(8784 if y%4==0 else 8760) for y,n in counts.items())
    return df.groupby('year').W.sum()/1000/K

def cost(r):return (sum(r)+30*(1820+276)/40+18)/218

def benefits(a,e,u,c,q=0):
    g=(c-30*q)/2
    return np.stack([np.zeros_like(a),-2*g+np.zeros_like(a),a-e,a-e-g,a*(1+u)-e-2*g],axis=-1)
def stats(x):return dict(mean=float(np.mean(x)),median=float(np.median(x)),p05=float(np.quantile(x,.05)),p95=float(np.quantile(x,.95)))
def main():
    annual_y=annual(); avg=annual_y.mean(); gen=K*avg*(1-.005)**age; a=sum(gen*grid)/1e6
    rng=np.random.default_rng(SEED); sampled=rng.choice(annual_y.to_numpy(),(N,30)); d=rng.triangular(.0025,.005,.01,N); e=K*rng.triangular(750,850,950,N)/1000; u=rng.triangular(-.01,.015,.045,N); f=rng.triangular(.8,1,1.2,N)
    av=np.sum(K*sampled*(1-d[:,None])**age*grid*f[:,None],axis=1)/1e6
    draws=pd.DataFrame(dict(simulation=np.arange(1,N+1),degradation=d,embodied_t=e,uplift=u,grid_factor=f,avoided_t=av)); results={}; boundary=[]
    for name,r in roofs.items():
        c=cost(r); b=benefits(np.array(a),98.6,.015,c); m=benefits(av,e,u,c); delta=m[:,4]-m[:,3]; assert np.allclose(delta,av*u-c/2)
        for j in range(5):draws[f'{name}_S{j}']=m[:,j]
        draws[name+'_delta']=delta
        results[name]=dict(cost=c,det=dict(zip([f'S{i}' for i in range(5)],b.tolist())),delta=float(b[4]-b[3]),delta42=float(b[4]-b[2]),mc={**{f'S{i}':stats(m[:,i]) for i in range(5)},'delta':stats(delta),'p_gt':float(np.mean(delta>0)),'p_gt_S2':float(np.mean(m[:,4]>m[:,2]))},break_even_pct=100*c/2/a)
        for q in [0,.313,.5174,.693,.783]:
            for factor in [.8,1,1.2]:
                boundary.append(dict(case=name,uptake=q,grid_factor=factor,break_even_pct=100*(c-30*q)/2/(a*factor),delta_at_1_5_pct=.015*a*factor-(c-30*q)/2))
    annual_y.to_csv(ROOT/'annual_pvgis.csv'); pd.DataFrame({'year':years,'grid':grid,'generation_kWh':gen}).to_csv(ROOT/'annual_path.csv',index=False); draws.to_csv(ROOT/'draws.csv',index=False); pd.DataFrame(boundary).to_csv(ROOT/'break_even.csv',index=False)
    np.savez_compressed(ROOT/'sampled_yields.npz',sampled=sampled)
    out=dict(seed=SEED,n=N,mean_yield=avg,generation_MWh=sum(gen)/1000,avoided_t=a,results=results,raw_sha256=hashlib.sha256(RAW.read_bytes()).hexdigest(),versions=dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__))
    (ROOT/'summary.json').write_text(json.dumps(out,indent=2)); print(json.dumps(out,indent=2))
if __name__=='__main__':main()
