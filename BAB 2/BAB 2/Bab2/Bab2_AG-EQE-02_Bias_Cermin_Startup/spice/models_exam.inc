* models_exam.inc - MODEL TRANSISTOR PEMBELAJARAN (MODEL-ASSUMED, BUKAN PDK)
* Level-1 (square-law, kanal panjang). VTO, KP, LAMBDA dipilih agar konsisten dengan nilai
* pembelajaran soal (gm = 1 mS @ ID = 100 uA, VOV = 0.2 V; ro ~ 100 kohm @ 100 uA).
* VTH/mobilitas/kapasitansi/PVT yang sebenarnya = OPEN (harus dari PDK).
* Kapasitansi perangkat TIDAK dimodelkan (CGSO=CGDO=CJ=0) -> CL eksternal mendominasi.
* Body effect dimatikan (GAMMA=0) kecuali NMOS_TB (varian sensitivitas body effect).
.model NMOS_T  nmos level=1 vto=0.45  kp=200u lambda=0.1 gamma=0   phi=0.7
.model PMOS_T  pmos level=1 vto=-0.45 kp=80u  lambda=0.1 gamma=0   phi=0.7
.model NMOS_TB nmos level=1 vto=0.45  kp=200u lambda=0.1 gamma=0.4 phi=0.7
* Varian DETERMINISTIK untuk uji sensitivitas mismatch (BUKAN statistik): VTH digeser +5 mV
.model NMOS_T_DVT nmos level=1 vto=0.455 kp=200u lambda=0.1 gamma=0 phi=0.7
