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
vd=np.linspace(-120,120,241)
for s in [1,-1]:line(0,vd,50+s*vd/2,'vd (mV)','Arus lokal (µA)',f'Cabang {1 if s==1 else 2}')
for lo,hi in [(-120,-100),(100,120)]:axes.flat[0].axvspan(lo,hi,alpha=.15,color='red')
cm=np.linspace(.4,3.1,201);line(1,cm,cm-.65-.2,'VCM (V)','Margin (V)','Tail');line(1,cm,2.3-(cm-.65)-.1,'VCM (V)','Margin (V)','Input');axes.flat[1].axhline(0,ls=':')
m=np.linspace(-.05,.05,201)
for rt in [1e4,1e6]:line(2,100*m,.2*.001/(1+2*.001*rt)*20e3*m*1000,'Ketidakcocokan beban (%)','|arah bertanda| Δvod (mV)',f'rt {rt/1e3:g} kΩ')
u=np.linspace(-400,400,201);line(3,u,u/200,'Offset (µV)','Galat arus ekuivalen (A)')

fig.suptitle('Bab 4 · Sensitivitas model analitik',fontsize=15)
fig.savefig(out/'grafik.png',dpi=145)
