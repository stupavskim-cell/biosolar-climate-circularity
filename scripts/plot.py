"""Recreate numerical figure content; archived PDFs retain publication layout."""
from pathlib import Path
import json,numpy as np,pandas as pd,matplotlib.pyplot as plt
r=Path(__file__).resolve().parents[1]; p=r/'results'; out=r/'generated_figures';out.mkdir(exist_ok=True)
s=json.loads((p/'summary.json').read_text()); c=s['results']['GR-c_EOL']; A=s['avoided_t']
def save(i):
 plt.tight_layout();plt.savefig(out/f'Figure_{i:02}.pdf');plt.close()
y=pd.read_csv(p/'annual_pvgis.csv');plt.plot(y.iloc[:,0],y.iloc[:,1],marker='o');plt.xlabel('Historical PVGIS year');plt.ylabel('Annual specific yield (kWh/kWp)');save(1)
a=pd.read_csv(p/'annual_path.csv');plt.plot(a.year,a.grid);plt.xlabel('Assessment year');plt.ylabel('Illustrative grid intensity (g CO₂/kWh)');save(2)
f,ax=plt.subplots(1,2,figsize=(11,4));ax[0].barh(list(c['det']),list(c['det'].values()));ax[1].barh(['PV uplift','Extra 500 m² GR','Net S4−S3'],[A*.015,-c['cost']/2,c['delta']]);
for x in ax:x.set_xlabel('Net benefit (t CO₂e)');x.axvline(0,color='black',lw=.7)
save(3)
u=np.linspace(-1,4.5,221);g=np.linspace(0,70,141);z=A*u[None,:]/100-g[:,None]/2;plt.contourf(u,g,z,levels=np.linspace(-50,60,23),cmap='RdBu');plt.colorbar(label='S4−S3 (t CO₂e)');plt.contour(u,g,z,levels=[0],colors='black');
for name,v in s['results'].items():plt.scatter(1.5,v['cost']);plt.annotate(name,(1.5,v['cost']))
plt.xlabel('PV uplift (%)');plt.ylabel('Green-roof burden (kg CO₂e/m²)');save(4)
d=pd.read_csv(p/'draws.csv')['GR-c_EOL_delta'];plt.hist(d,bins=np.linspace(-55,50,71),density=True);plt.axvline(0,color='black');plt.axvline(d.median(),color='grey');plt.xlabel('S4−S3 (t CO₂e)');plt.ylabel('Probability density');save(5)
m=pd.read_csv(p/'material_recovery.csv');f,ax=plt.subplots(1,2,figsize=(11,4));names=['Mechanical','Improved','Advanced'];total=[];critical=[]
for n in names:
 t=m[m.pathway==n];total.append(t.recovered_kg.sum()/6250*100);q=t[t.material.isin(['Silicon','Silver'])];critical.append(q.recovered_kg.sum()/q.initial_kg.sum()*100)
x=np.arange(3);ax[0].bar(x-.18,total,.36,label='Total module mass');ax[0].bar(x+.18,critical,.36,label='Si + Ag');ax[0].set_xticks(x,names);ax[0].legend();m.pivot(index='material',columns='pathway',values='recovery_efficiency_pct')[names].plot.bar(ax=ax[1]);
for a in ax:a.set_ylim(0,100);a.set_ylabel('Recovery (%)')
save(6)
