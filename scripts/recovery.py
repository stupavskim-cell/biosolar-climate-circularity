"""Reconstruct tracked TOPCon material stocks and illustrative recovery pathways."""
from pathlib import Path
import csv
ROOT = Path(__file__).resolve().parents[1]
AREA = 500
LAMINATE = AREA * 11.5
TOTAL = AREA * 12.5
STOCK = {'Glass': LAMINATE * .8503, 'Metal frame': TOTAL-LAMINATE,
         'Copper': LAMINATE * .0116, 'Silicon': LAMINATE * .0269,
         'Silver': LAMINATE * .0002}
EFF = {'Mechanical': (80,90,70,10,10), 'Improved': (90,95,85,60,60),
       'Advanced': (95,98,95,85,95)}
def main():
    with (ROOT/'results/material_recovery.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['pathway','material','initial_kg','recovered_kg','recovery_efficiency_pct'])
        for pathway, efficiencies in EFF.items():
            for (material,mass), efficiency in zip(STOCK.items(),efficiencies):
                w.writerow([pathway,material,mass,mass* (efficiency/100),float(efficiency)])
if __name__=='__main__': main()
