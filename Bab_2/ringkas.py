from pathlib import Path
import numpy as np, csv
def read(k):return np.loadtxt(d/f'{s}_{k}.dat',skiprows=1,ndmin=2)
def at(a,x,j):return np.interp(x,a[:,0],a[:,j])
def cross(a,y,j):return np.interp(y,a[:,j],a[:,0])
def get(c,case):
 global d,s
 d=Path('.');s=case
 if c==0:
  a=read('dc');b=read('tran');h=read('ac');lo=a[0,1];hi=a[-1,1]
  return {'Vport min (V)':lo,'Vport maks (V)':hi,'Galat DC (%)':100*(1-hi/1.2),'τ (µs)':(cross(b,hi-(hi-lo)/np.e,2)-1e-6)*1e6,'Sisa di 2 µs (%)':100*(hi-at(b,3e-6,2))/(hi-lo),'Pole filter (kHz)':cross(h[::-1],-10*np.log10(2),1)/1e3}
 if c==1:
  op=read('op')[0];a=read('ac');b=read('tran');g=10**(at(a,1e4,1)/20);mid=b[b[:,0]>=1e-5,2];return {'ID (µA)':op[2]*1e6,'VDQ (V)':op[1],'gm (mS)':op[3]*1000,'ro (kΩ)':1/op[4]/1e3,'Zeff (kΩ)':g/op[3]/1e3,'|Av| (V/V)':g,'Pole (MHz)':cross(a[::-1],at(a,1e4,1)-10*np.log10(2),1)/1e6,'Margin DC (V)':op[1]-(.203069 if s=='R3_low' else .2),'Daya (mW)':op[0]*op[2]*1e3,'vo puncak (mV)':np.ptp(mid)*500}
 if c==2:
  o=read('op')[0];t=read('tran');a=read('dc');cur=a[:,2];j=np.where(cur>=95e-6)[0];b=o[2];return {'Iref (µA)':o[4]*1e6,'IA (µA)':o[5]*1e6,'IB (µA)':o[6]*1e6,'IC (µA)':o[7]*1e6,'Isuplai (µA)':-o[8]*1e6,'Daya (mW)':-o[8]*3300,'Vref (V)':o[1],'Vbias di 20 µs (V)':at(t,20e-6,2),'t 0,1% (µs)':cross(t,.999*b,2)*1e6 if b>.1 else None,'V pertama ≥95 µA (V)':a[j[0],1] if len(j) else None,'ro lokal C (kΩ)':(.1/(np.interp(.4,a[:,1],cur)-np.interp(.3,a[:,1],cur)))/1000 if b>.1 else None}
 if c==3:
  a=read('ac');o=read('op')[0];return {'|Av A| (V/V)':at(a,1e5,1),'vo A (mV pk)':10*at(a,1e5,1),'Av B (V/V)':at(a,1e5,2),'Zin C (kΩ)':at(a,1e5,3)*100,'Gerak C (mV)':at(a,1e5,3)*1000,'gm C (mS)':o[6]*1000,'Q A (V)':o[1],'Q B (V)':o[2],'Q C (V)':o[3]}
 if c==4:
  o=read('op')[0];a=read('diff');b=read('cm');cm=.6 if s in ('F3','R3_low') else 1.65
  def dv(arr,x):return at(arr,x,2)-at(arr,x,1)
  ad=(dv(a,.001)-dv(a,-.001))/.002;e=dv(b,cm+.2)-dv(b,cm);i=(3.3-at(b,cm+.2,1))/2e4+(3.3-at(b,cm+.2,2))/(20400 if s=='F2' else 20000)
  return {'I1 Q (µA)':o[4]*1e6,'I2 Q (µA)':o[5]*1e6,'Vs Q (V)':o[1],'Ad (V/V)':ad,'vod di +10 mV (mV)':dv(a,.01)*1000,'vod Q (mV)':(o[3]-o[2])*1000,'ΔIt pada ΔCM (µA)':(i-o[4]-o[5])*1e6,'Δvod pada ΔCM (mV)':e*1000,'CMRR (dB)':20*np.log10(abs(ad*.2/e)) if abs(e)>1e-10 else None,'Margin tail Q (V)':o[1]-.2}
if __name__=='__main__':
 import sys
 c=int(sys.argv[1]);cases=['nominal','F1','R1','F2','R2','F3','R3']+(['R3_low'] if c in [1,4] else [])
 rows=[get(c,k) for k in cases]
 with open('ringkasan.csv','w') as f:
  w=csv.writer(f);w.writerow(['Kasus',*rows[0]]);w.writerows([[k,*r.values()] for k,r in zip(cases,rows)])
