import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import csv
# Data analitik dihitung langsung dari persamaan. Semua satuan pada judul/sumbu.
out=Path.cwd()
fig,axes=plt.subplots(2,2,figsize=(10,7),layout='constrained')
def line(i,x,y,xlab,ylab,label='',log=False):
 a=axes.flat[i];a.plot(x,y,label=label or ylab);a.set(xlabel=xlab,ylabel=ylab);a.grid(alpha=.22)
 if log:a.set_xscale('log')
 if label:a.legend(fontsize=8)
 with (out/('sweep_'+str(i)+'_'+str(len(a.lines))+'.csv')).open('w') as f:
  w=csv.writer(f);w.writerow([xlab,ylab]);w.writerows(zip(x,y))
def gate(i,x,y,z,xl,yl):
 a=axes.flat[i];a.pcolormesh(x,y,z,shading='auto',cmap='RdYlGn',vmin=0,vmax=1);a.set(xscale='log',yscale='log',xlabel=xl,ylabel=yl,title='Hijau = memenuhi batas model')
 np.savetxt(out/'peta.csv',np.column_stack([np.tile(x,len(y)),np.repeat(y,len(x)),z.ravel()]),delimiter=',',header=xl+','+yl+',lulus',comments='')
r=np.geomspace(5e3,1e6,120)
for ro in [30e3,100e3,1e6]:line(0,r,.001/(1/8200+1/ro+1/r),'RL (Ω)','|Av| (V/V)',f'ro {ro/1000:g} kΩ',True)
x=np.geomspace(.2,100,120);line(1,x,x/(1+x),'gm × RL','Gain follower',log=True);axes.flat[1].axhline(.95,ls=':')
g=np.linspace(.15,2,120);line(2,g,10/g,'gm (mS)','Gerak simpul C (mV)');axes.flat[2].axhline(20,ls=':')
rs=np.linspace(0,1000,150);line(3,rs,6.58/(1+.001*rs),'R degenerasi (Ω)','|Av|, pendekatan ro besar')

fig.suptitle('Bab 3 · Sensitivitas model analitik',fontsize=15)
fig.savefig(out/'grafik.png',dpi=145)
