H="* Revisi Bab 4 Rev02 - netlist draf AI (Claude), 9 Des 2026. Wajib dijalankan dan dicek peserta."
PAIR=".model pair nmos(level=1 vto=.55 kp=.01)"
TAILM=".model tailn nmos(level=1 vto=.55 kp=.01 lambda=.1)\n.model lsp pmos(level=1 vto=-.55 kp=.004)"
def tail(kind,rout="1000000"):
    if kind=="beh": return f"Btail s 0 I=(100u+(v(s)-1)/{rout})*min(1,max(0,v(s)/.2))"
    if kind=="tunggal": return "Iref dd r1 100u\nMr1 r1 r1 0 0 tailn W=10u L=1u\nMt s r1 0 0 tailn W=10u L=1u"
    if kind=="cascode": return "Iref dd r2 100u\nMr2 r2 r2 r1 0 tailn W=10u L=1u\nMr1 r1 r1 0 0 tailn W=10u L=1u\nMt1 m r1 0 0 tailn W=10u L=1u\nMt2 s r2 m 0 tailn W=10u L=1u"
def mtail(kind):
    if kind=="beh": return "v(s)-0.2"
    if kind=="tunggal": return "v(s)-v(r1)+0.55"
    return "((v(s)-v(r2)+0.55)+(v(m)-v(r1)+0.55)-abs((v(s)-v(r2)+0.55)-(v(m)-v(r1)+0.55)))/2"
def rval(r2): return r2.replace("k","e3")
def inputs(ls):
    if not ls: return "Bp p 0 V=v(cm)+v(dif)/2\nBn n 0 V=v(cm)-v(dif)/2"
    # level shifter transistor: PMOS source follower naik |VGS| (bulk ke source, nwell sendiri)
    return ("Bp pi 0 V=v(cm)+v(dif)/2\nBn ni 0 V=v(cm)-v(dif)/2\n"
            "Ilp dd p 50u\nMlp 0 pi p p lsp W=1u L=4u\n"
            "Iln dd n 50u\nMln 0 ni n n lsp W=1u L=4u")
def core(r2,tk,ls,rout="1000000",vcm="1.65"):
    return f"""Vdd dd 0 3.3
Vcm cm 0 {vcm}
Vdif dif 0 0
{inputs(ls)}
M1 d1 p s s pair W=1u L=1u
M2 d2 n s s pair W=1u L=1u
{PAIR}
{TAILM}
R1 dd d1 20k
R2 dd d2 {r2}
{tail(tk,rout)}
.options reltol=1e-6 abstol=1e-15 vntol=1e-12
"""
def uji(name,title,r2="20k",tk="beh",ls=False,rout="1000000",vcm=1.65):
    lo,hi=vcm-0.1,vcm+0.1
    MT=mtail(tk); RV=rval(r2)
    s=f"""Bab 4 - {title}
{H}
{core(r2,tk,ls,rout,vcm)}
.control
op
print v(s) v(d1) v(d2) @m1[id] @m2[id]
let vos_out = v(d1)-v(d2)
let marg_tail = {MT}
let marg_m1 = v(d1)-v(s)-(v(p)-v(s)-0.55)
print vos_out marg_tail marg_m1
* --- Ad: sweep Vdif +-1 mV
dc Vdif -1m 1m 2m
let vod = v(d1)-v(d2)
let ad = abs(vod[1]-vod[0])/2m
print ad
* --- offset input terpisah: Vdif yang membuat vod = 0
dc Vdif -20m 20m 10u
let vodx = v(d1)-v(d2)
meas dc vos_in when vodx=0 cross=1
* --- common mode: Vcm {lo} -> {hi} (dVcm 0.2 V), Vdif = 0
dc Vcm {lo:.3f} {hi:.3f} 0.2
let vodc = v(d1)-v(d2)
let itail = (3.3-v(d1))/20e3 + (3.3-v(d2))/{RV}
let dvod_dcm = abs(vodc[1]-vodc[0])/0.2
let dit_ua = (itail[1]-itail[0])*1e6
let acm_se = abs(v(d1)[1]-v(d1)[0])/0.2
print dvod_dcm dit_ua acm_se
* floor numerik: perubahan vod di bawah 1 nV untuk dVcm 0.2 V dianggap nol
if dvod_dcm*0.2 < 1e-9
  let cmrr_db_min = 20*log10(dc1.ad*0.2/1e-9)
  echo "CMRR di bawah floor numerik (dvod < 1 nV). Laporkan: CMRR > nilai berikut (dB):"
  print cmrr_db_min
else
  let cmrr_db = 20*log10(dc1.ad/dvod_dcm)
  print cmrr_db
end
echo "LULUS jika ad >= 15, CMRR >= 60 dB, marg_tail >= 0, marg_m1 >= 0"
.endc
.end
"""
    open(name+".cir","w").write(s)
def icmr(name,title,r2="20k",tk="beh",ls=False):
    MT=mtail(tk)
    s=f"""Bab 4 - ICMR map - {title}
{H}
{core(r2,tk,ls)}
.control
dc Vcm 0 3.3 5m
let vod0 = v(d1)-v(d2)
let mtail = {MT}
let min1 = v(d1)-v(p)+0.55
alter Vdif dc=1m
dc Vcm 0 3.3 5m
let vod1 = v(d1)-v(d2)
let ad = abs(vod1 - dc1.vod0)/1m
let mtail = {MT}
let min1 = v(d1)-v(p)+0.55
meas dc vcm_ad15_naik when ad=15 rise=1
meas dc vcm_ad15_turun when ad=15 fall=1
meas dc vcm_tail_ok when mtail=0 rise=1
meas dc vcm_input_batas when min1=0 fall=1
wrdata {name}.dat ad mtail min1
echo "ICMR = rentang Vcm di mana ad >= 15 DAN mtail >= 0 DAN min1 >= 0"
.endc
.end
"""
    open(name+".cir","w").write(s)
uji("N1_nominal","nominal (tail perilaku Rout 1M, simetris)")
uji("F1_tail_Rout10k","F4.1: tail lemah Rout 10k, simetris",rout="10000")
uji("F2_mismatch_R2_20k4","F4.2: mismatch R2 20.4k, tail Rout 1M",r2="20400")
uji("F12_gabungan","F4.1+F4.2 gabungan: tail Rout 10k + mismatch R2 20.4k",r2="20400",rout="10000")
uji("R12_tail_transistor_tunggal","perbaikan tahap 1: tail transistor tunggal (bukan perilaku) + mismatch",r2="20400",tk="tunggal")
uji("R12_tail_cascode","perbaikan: tail cascode transistor + mismatch",r2="20400",tk="cascode")
uji("F3_vcm06","F4.3: Vcm 0.6 V, tail perilaku",vcm=0.6)
uji("R3_vcm06_levelshift_cascode","perbaikan F4.3: level shifter PMOS transistor + tail cascode + mismatch, Vcm 0.6 V",r2="20400",tk="cascode",ls=True,vcm=0.6)
icmr("ICMR_nominal","tail perilaku (baseline)")
icmr("ICMR_cascode","tail cascode transistor",tk="cascode")
icmr("ICMR_final_levelshift_cascode","level shifter PMOS + tail cascode + mismatch",r2="20400",tk="cascode",ls=True)
