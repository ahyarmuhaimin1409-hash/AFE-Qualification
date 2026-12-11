H="* Revisi Bab 3 Rev02 - netlist draf AI (Claude), 9 Des 2026. Wajib dijalankan dan dicek peserta."
MT=".model teach nmos(level=1 vto=.5 kp=.00451 lambda=.110864745)"
MI=".model ideal nmos(level=1 vto=.5 kp=.005)"
MG="* body effect: GAMMA 0.45 V^0.5, PHI 0.8 V = MODEL-ASSUMED (nilai PDK OPEN)\n.model idealg nmos(level=1 vto=.5 kp=.005 gamma=.45 phi=.8)"
def w(n,s): open(n,"w").write(s)
# ---------- Mission C
def misi_c(n,title,ib,W):
    w(n,f"""Bab 3 - Misi C (common gate) - {title}
{H}
Vdd dd 0 1.8
Vgc gc 0 .9
Mc dd gc c c ideal W={W} L=1u
{MI}
Ic c 0 dc {ib} ac 10u sin({ib} 10u 100k)
Rst c 0 1G
.control
op
print v(c) @mc[gm] @mc[id]
save all @mc[id]
ac dec 50 100 1Meg
meas ac zin_ohm find vm(c) at=1k
let zin = zin_ohm/10u
print zin
tran 20n 40u
meas tran vc_maks MAX v(c) from=10u to=40u
meas tran vc_min MIN v(c) from=10u to=40u
meas tran id_min MIN @mc[id] from=10u to=40u
let gerak_mv = (vc_maks - vc_min)/2*1000
print gerak_mv id_min
echo "LULUS jika gerak_mv <= 20 DAN id_min > 0 (transistor tidak pernah cutoff)"
.endc
.end
""")
misi_c("C_nominal_bias100u.cir","nominal: bias 100 uA, W 1u","100u","1u")
misi_c("C_F3_bias4u.cir","F3.3: bias 4 uA, sinyal 10 uA puncak (transient sebenarnya)","4u","1u")
misi_c("C_F3_bias4u_W6.cir","F3.3 + W dinaikkan ke 6.25u (gm kembali 0.5 mS) - bias tetap 4 uA","4u","6.25u")
misi_c("C_R3_bias20u_W5.cir","R3 redesign: bias 20 uA (2x puncak sinyal), W 5u (gm 1 mS)","20u","5u")
# ---------- Mission B
def misi_b(n,title,RL,W,vgb="1.1"):
    w(n,f"""Bab 3 - Misi B (follower) - {title}
{H}
* Dua follower identik berdampingan:
*   Mb1: bulk ke source (butuh well terisolasi: deep nwell / PMOS di nwell sendiri)
*   Mb2: bulk ke ground (NMOS biasa di p-substrate) -> ada body effect
Vdd dd 0 1.8
Vgb gb 0 dc {vgb} ac 1 sin({vgb} .01 100k)
Mb1 dd gb b1 b1 idealg W={W} L=1u
Ib1 b1 0 500u
Cb1 b1 bl1 1u
Rlb1 bl1 0 {RL}
Mb2 dd gb b2 0 idealg W={W} L=1u
Ib2 b2 0 500u
Cb2 b2 bl2 1u
Rlb2 bl2 0 {RL}
{MG}
.control
op
print v(b1) v(b2) @mb1[gm] @mb2[gm] @mb2[gmbs]
let eta = @mb2[gmbs]/@mb2[gm]
let plafon = 1/(1+eta)
print eta plafon
ac dec 50 100 1Meg
meas ac av_bulk_source find vm(b1) at=1k
meas ac av_bulk_ground find vm(b2) at=1k
print av_bulk_source av_bulk_ground
echo "LULUS jika av >= 0.95"
.endc
.end
""")
misi_b("B_nominal_RL5k.cir","nominal RL 5k, W 5u","5000","5u")
misi_b("B_F2_RL1k.cir","F3.2: RL 1k, W 5u","1000","5u")
misi_b("B_R2_RL1k_W120.cir","R2 redesign: RL 1k TETAP, W 5u -> 120u","1000","120u")
# ---------- Mission A
w("A_R1_RL5k_W4.cir",f"""Bab 3 - Misi A (common source) - R1 redesign: RL 5k TETAP, W 1u -> 4u, VG 0.6 V dari OP sweep Bab 1
{H}
Vdd dd 0 1.8
Vg g 0 dc .6 ac 1 sin(.6 .01 100k)
Ma a g 0 0 teach W=4u L=1u
{MT}
Ra dd a 8200
Ca a al 1u
Rla al 0 5000
.control
op
print v(a) @ma[id] @ma[gm]
ac dec 50 100 1Meg
meas ac av_a find vm(a) at=1k
print av_a
tran 20n 40u
meas tran vo_pp PP v(a) from=10u to=40u
let vo_pk_mv = vo_pp/2*1000
print vo_pk_mv
echo "LULUS jika vo_pk_mv >= 50"
.endc
.end
""")
