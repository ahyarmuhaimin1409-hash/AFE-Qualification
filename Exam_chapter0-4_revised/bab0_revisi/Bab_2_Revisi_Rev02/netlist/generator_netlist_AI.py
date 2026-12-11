import sys
H="* Revisi Bab 2 Rev02 - netlist draf AI (Claude), 9 Des 2026. Wajib dijalankan dan dicek peserta."
def deck(name,title,tr,cb,rb,start,ic=""):
    vdd = "Vdd dd 0 dc 3.3" if tr==0 else f"Vdd dd 0 PWL(0 0 {tr} 3.3)"
    hr="min(1,max(0,(v(dd)-v(ref)-0.2)/0.1))"
    hold="min(1,max(0,(v(ref)-.25)/.1))"
    if start=="asli":
        b=f"Bref dd ref I=20u*max(v(en),{hold})*{hr}"
        sdesc="startup asli: pulsa EN 2 us saja"
    else:
        b=f"Bref dd ref I=(20u*{hold} + 2u*min(1,max(0,(0.35-v(ref))/0.1)))*{hr}"
        sdesc="startup baru: injeksi 2 uA selama v(ref) < 0.35 V, mati sendiri setelah referensi naik"
    tv = "let tvdd = 0" if tr==0 else "meas tran tvdd when v(dd)=3.135 rise=1"
    s=f"""Bab 2 - {title}
{H}
* Supply: {'DC 3.3 V' if tr==0 else f'ramp 0 -> 3.3 V dalam {tr}'} | Cb {cb} | Rb {rb} | {sdesc}
* Sumber referensi diberi batas headroom 0.2 V (tidak bisa mendorong ref di atas VDD-0.2): MODEL-ASSUMED.
* Beban cabang dimodelkan sebagai tegangan tetap ke ground (A,B 0.75 V; C 0.30 V) supaya supply bisa di-ramp.
{vdd}
Ven en 0 dc 0 pulse(0 1 1n 1n 1n 2u 400u)
{b}
Mref ref ref 0 0 base W=1u L=1u
.model base nmos(level=1 vto=.5 kp=.00062992126 lambda=.02)
Ebuf drive 0 ref 0 1
Rb drive bias {rb}
Cb bias 0 {cb}
Va a 0 0.75
Vb b 0 0.75
Vc c 0 0.30
Ma a bias 0 0 base W=1u L=1u
Mb b bias 0 0 base W=2u L=1u
Mc c bias 0 0 base W=5u L=1u
Iaux dd 0 10u
Rleak ref 0 1T
{ic}
.control
tran 20n 200u uic
let ia = abs(i(va))
let ib = abs(i(vb))
let ic = abs(i(vc))
{tv}
meas tran ia_akhir find ia at=190u
meas tran ib_akhir find ib at=190u
meas tran ic_akhir find ic at=190u
meas tran vbias_akhir find v(bias) at=190u
meas tran vref_akhir find v(ref) at=190u
meas tran idd_akhir find i(vdd) at=190u
let p_mw = 3.3*(abs(idd_akhir)+ia_akhir+ib_akhir+ic_akhir)*1000
print ia_akhir ib_akhir ic_akhir vref_akhir vbias_akhir p_mw
if vbias_akhir < 0.1
echo "STARTUP GAGAL: referensi terjebak di nol, semua cabang tidak pernah siap"
else
let err = abs(v(bias)-vbias_akhir)/vbias_akhir
let erra = abs(ia-20u)/20u
let errb = abs(ib-40u)/40u
let errc = abs(ic-100u)/100u
meas tran t_bias when err=0.001 fall=last
meas tran t_a when erra=0.05 fall=last
meas tran t_b when errb=0.05 fall=last
meas tran t_c when errc=0.05 fall=last
let m1 = (t_a+t_b+abs(t_a-t_b))/2
let m2 = (t_c+t_bias+abs(t_c-t_bias))/2
let t_siap = (m1+m2+abs(m1-m2))/2
let t_siap_abs_us = t_siap*1e6
let tvdd_us = tvdd*1e6
let t_siap_us = (t_siap - tvdd)*1e6
print t_siap_abs_us tvdd_us t_siap_us
echo "LULUS jika t_siap_us <= 20 (dihitung dari VDD mencapai 95 %; negatif = sudah siap sebelum VDD 95 %)"
end
wrdata {name}_tran.dat v(dd) v(ref) v(bias) ia ib ic
.endc
.end
"""
    open(name+".cir","w").write(s)
cases=[
("N1_DC_Cb50_asli","nominal pembanding: supply DC, Cb 50p, startup asli",0,"50p","50k","asli"),
("N2_ramp10u_Cb50_asli","ramp 10 us, Cb 50p, startup asli",'10u',"50p","50k","asli"),
("N3_ramp100u_Cb50_asli","ramp 100 us, Cb 50p, startup asli",'100u',"50p","50k","asli"),
("N4_ramp100u_Cb50_baru","ramp 100 us, Cb 50p, startup baru",'100u',"50p","50k","baru"),
("F2_ramp10u_Cb150_Rb50k_baru","F2.2 Cb 150p tetap, Rb 50k",'10u',"150p","50k","baru"),
("R2_ramp10u_Cb150_Rb15k_baru","R2 redesign: Cb 150p TETAP, Rb 50k -> 15k",'10u',"150p","15k","baru"),
("R2_ramp100u_Cb150_Rb15k_baru","R2 redesign, ramp lambat 100 us",'100u',"150p","15k","baru"),
("F2_DC_Cb150_Rb50k_baru","F2.2 Cb 150p, supply DC",0,"150p","50k","baru"),
("R2_DC_Cb150_Rb15k_baru","R2 redesign, supply DC, mulai dari nol",0,"150p","15k","baru"),
("R2_DC_ic_bias_tinggi","R2 redesign, kondisi awal bias 1.5 V (di atas nilai akhir)",0,"150p","15k","baru",".ic v(bias)=1.5"),
]
for c in cases: deck(*c)
open("C_compliance_sweep.cir","w").write(f"""Bab 2 - Q3 compliance cabang C: sweep VC, cari titik IC keluar pita 95 uA
{H}
Vdd dd 0 dc 3.3
Ven en 0 dc 1
Bref dd ref I=20u*max(v(en),min(1,max(0,(v(ref)-.25)/.1)))
Mref ref ref 0 0 base W=1u L=1u
.model base nmos(level=1 vto=.5 kp=.00062992126 lambda=.02)
Ebuf drive 0 ref 0 1
Rb drive bias 50k
Cb bias 0 50p
Vc c 0 0.30
Mc c bias 0 0 base W=5u L=1u
.control
op
print v(ref) v(bias) @mc[id]
let vov_c = v(bias)-0.5
print vov_c
dc Vc 0 1 1m
let ic = abs(i(vc))
meas dc vc_95 when ic=95u rise=1
meas dc ic_025 find ic at=0.25
meas dc ic_030 find ic at=0.30
print vc_95 ic_025 ic_030
echo "spesifikasi compliance 0.25 V vs titik keluar pita (95 uA) dari sweep"
.endc
.end
""")
