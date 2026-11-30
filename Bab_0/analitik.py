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
r=np.geomspace(100,20000,180);c=np.geomspace(20,1000,150);rt=1/(1/r+1e-6)
line(0,r,100*np.exp(-2e-6/(rt*200e-12)),'Rs (Ω)','Sisa langkah (%)',log=True);axes.flat[0].axhline(.1,ls=':')
gate(1,r,c,np.exp(-2e-6/(c[:,None]*1e-12*rt))<=.001,'Rs (Ω)','C total (pF)')
fc=np.geomspace(1000,100000,120)
for f in (2000,100000):line(2,fc,-10*np.log10(1+(f/fc)**2),'Frekuensi pole (Hz)','Magnitudo (dB)',f'{f/1000:g} kHz',True)
line(3,r,100*r/(1e6+r),'Rs (Ω)','Galat DC (%)',log=True);axes.flat[3].axhline(1,ls=':')

fig.suptitle('Bab 0 · Sensitivitas model analitik',fontsize=15)
fig.savefig(out/'grafik.png',dpi=145)
