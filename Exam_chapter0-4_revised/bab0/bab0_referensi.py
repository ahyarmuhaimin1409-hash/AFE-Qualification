#!/usr/bin/env python3
# REFERENSI AI - Bab 0 (AG-EQE-00-AFE). Bukan untuk dikumpulkan. Dibuat dari persamaan, bukan dari SPICE.
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
par=lambda a,b: a*b/(a+b)
VMIN,VMAX=0.2,1.2; RS=1e3; RIN=1e6; CIN=100e-12; CP=100e-12; T=2e-6
LIM_DC=1.0; LIM_ST=0.1; K=np.log(1/(LIM_ST/100))   # ln(1000)

def port(Rs,Rin=RIN,C=CIN+CP,Rf=0.0):
    Rser=Rs+Rf; dc=100*Rser/(Rser+Rin); Rth=par(Rser,Rin); tau=Rth*C; st=100*np.exp(-T/tau)
    return dc,Rth,tau,st
def show(nama,**kw):
    dc,Rth,tau,st=port(**kw)
    print(f"{nama:28s} DC={dc:8.4f}% {'PASS' if dc<=LIM_DC else 'FAIL'} | Rth={Rth:8.1f} ohm  tau={tau*1e9:8.1f} ns | settling={st:9.4f}% {'PASS' if st<=LIM_ST else 'FAIL'}")
print("== Q2 nominal"); show("nominal (Rs 1k)",Rs=RS)
for v in (VMIN,VMAX): print(f"   Vport @ {v} V = {v*RIN/(RS+RIN):.6f} V")
tau_max=T/K; print(f"   tau maks = tACQ/ln1000 = {tau_max*1e9:.1f} ns")
Rs_dc=RIN*LIM_DC/(100-LIM_DC); Rth_max=tau_max/(CIN+CP); Rs_st=1/(1/Rth_max-1/RIN)
print(f"   Rs maks DC = {Rs_dc:.0f} ohm ; Rs maks settling = {Rs_st:.1f} ohm  -> settling {Rs_dc/Rs_st:.1f}x lebih ketat")

print("\n== Fault (gangguan DIPERTAHANKAN)")
show("F0.1 Rs=10k",Rs=10e3); show("F0.2 probe +100p",Rs=RS,C=300e-12)
show("defense: probe +150p",Rs=RS,C=350e-12); show("F0.3 RIN=100k",Rs=RS,Rin=100e3)
C_need=tau_max/par(10e3,RIN); print(f"   F0.1: C maks agar Rs=10k lolos = {C_need*1e12:.1f} pF (< CIN 100 pF -> mustahil tanpa ubah arsitektur)")
Cprobe_max=tau_max/par(RS,RIN)-(CIN+CP); print(f"   F0.2: probe maks = {Cprobe_max*1e12:.1f} pF")
Rs_probe=1/(1/(tau_max/300e-12)-1/RIN); print(f"   F0.2: atau Rs maks dg probe 100p = {Rs_probe:.0f} ohm")
for Rb in (50,100):
    print(f"   Buffer ideal Rout={Rb} ohm (MODEL-ASSUMED): F0.1 settling={100*np.exp(-T/(par(Rb,RIN)*200e-12)):.2e}% ; dg probe 150p={100*np.exp(-T/(par(Rb,RIN)*350e-12)):.2e}%")

print("\n== Q2.5 / Q4: filter DI JALUR (Rs + Rf, Cf di port)")
for Rf,Cf in ((1e3,15.915494e-9),(1e3,1e-9),(0,0),(200,0)):
    Rser=RS+Rf; C=CIN+CP+Cf; fp=1/(2*np.pi*par(Rser,RIN)*C)
    dc,Rth,tau,st=port(Rs=RS,Rf=Rf,C=C)
    a2=-10*np.log10(1+(2e3/fp)**2); a100=-10*np.log10(1+(1e5/fp)**2)
    print(f"   Rf={Rf:5.0f} Cf={Cf*1e9:7.3f}n -> fp={fp/1e3:9.2f} kHz  2kHz={a2:7.3f} dB 100kHz={a100:7.2f} dB  settling={st:8.3f}%  DC={dc:.3f}%")
fp_min_settle=1/(2*np.pi*tau_max); print(f"   syarat settling -> fp >= {fp_min_settle/1e3:.0f} kHz -> redaman 100k maks = {-10*np.log10(1+(1e5/fp_min_settle)**2):.2f} dB")

print("\n== Jendela 1 pole (filter SEBELUM buffer). Target redaman = OPEN")
print("   rugi 2kHz | fp minimum | redaman 100kHz pada fp minimum")
for L in (0.01,0.1,0.5,1.0):   # persen amplitudo
    fp=2e3/np.sqrt(1/(1-L/100)**2-1); a=-10*np.log10(1+(1e5/fp)**2)
    print(f"   {L:5.2f} %  | {fp/1e3:7.1f} kHz | {a:6.2f} dB")

# grafik
fig,ax=plt.subplots(1,2,figsize=(11,4))
Rs=np.geomspace(100,20e3,300)
ax[0].loglog(Rs,100*Rs/(Rs+RIN),label="galat DC"); ax[0].loglog(Rs,100*np.exp(-T/(par(Rs,RIN)*200e-12)),label="settling @2µs (200 pF)")
ax[0].loglog(Rs,100*np.exp(-T/(par(Rs,RIN)*350e-12)),"--",label="settling, probe 150 pF")
ax[0].axhline(1,c="C0",ls=":"); ax[0].axhline(.1,c="C1",ls=":"); ax[0].set_ylim(1e-6,200)
ax[0].set(xlabel="Rs (Ω)",ylabel="galat (%)",title="Settling jebol duluan, DC masih aman"); ax[0].legend(fontsize=8); ax[0].grid(alpha=.3,which="both")
fp=np.geomspace(1e3,2e6,300)
ax[1].semilogx(fp/1e3,-10*np.log10(1+(2e3/fp)**2),label="2 kHz (sinyal)"); ax[1].semilogx(fp/1e3,-10*np.log10(1+(1e5/fp)**2),label="100 kHz (gangguan)")
ax[1].axvline(fp_min_settle/1e3,c="r",ls="--",label="fp minimum agar settling lolos")
ax[1].set(xlabel="pole filter (kHz)",ylabel="dB",title="Filter di jalur ADC: settling memaksa pole ≥ 550 kHz"); ax[1].legend(fontsize=8); ax[1].grid(alpha=.3,which="both")
fig.suptitle("REFERENSI AI — Bab 0 (bukan untuk dikumpulkan)"); fig.tight_layout(); fig.savefig("bab0_referensi.png",dpi=130)
