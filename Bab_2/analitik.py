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
n=np.arange(1,11);line(0,n,20*n,'Rasio cabang C','Arus (µA)','Cabang C');line(0,n,90+20*n,'Rasio cabang C','Arus (µA)','Total');line(0,n,(90+20*n)*3.3,'Rasio cabang C','Arus (µA) / daya (µW)','Daya (µW)')
v=np.linspace(0,1,250);x=np.minimum(v/.25,1);cur=100*(2*x-x*x)*(1+.02*v)/(1+.02*.75)
line(1,v,cur,'Vout C (V)','Arus C (µA)');axes.flat[1].axhspan(95,105,alpha=.2);axes.flat[1].axvline(.25,ls=':')
c=np.linspace(10,300,200);line(2,c,np.log(1000)*50e3*c*1e-6,'Cbias (pF)','Waktu ke 0,1% (µs)');axes.flat[2].axhline(20,ls=':')
v=np.linspace(.1,.35,120);line(3,v,100*.01/v,'Vov (V)','|ΔI/I| (%) untuk |ΔVth| 5 mV')

fig.suptitle('Bab 2 · Sensitivitas model analitik',fontsize=15)
fig.savefig(out/'grafik.png',dpi=145)
