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
r=np.geomspace(5e3,1e6,120);z=1/(1/8200+1/1e5+1/r);c=np.geomspace(.2,20,120);zn=1/(1/8200+1/1e5+1/5e4)
line(0,r,z/1000,'RL (Ω)','Z efektif (kΩ) = |Av| pada gm 1 mS',log=True)
line(1,c,1e6/(2*np.pi*zn*c),'CL (pF)','Pole (MHz)',log=True);axes.flat[1].axhline(5,ls=':')
v=np.linspace(.15,.25,101);line(2,v,2e-4/v*zn,'Vov (V), ID tetap 100 µA','|Av| (V/V)');line(2,v,2e-4/v*1000,'Vov (V), ID tetap 100 µA','Nilai','gm (mS)');line(2,v,0*v+.18,'Vov (V), ID tetap 100 µA','Nilai','P (mW)')
gate(3,r,c,(z*.001>=5)&(1/(2*np.pi*c[:,None]*1e-12*z)>=5e6)&(.18<=.25),'RL (Ω)','CL (pF)')

fig.suptitle('Bab 1 · Sensitivitas model analitik',fontsize=15)
fig.savefig(out/'grafik.png',dpi=145)
