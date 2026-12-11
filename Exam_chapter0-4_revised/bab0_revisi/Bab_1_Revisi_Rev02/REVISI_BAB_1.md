# Revisi Bab 1 — Transistor gain

**Peserta:** Arraudha Fazya Ramadhani · **Revisi:** Rev01 → Rev02 · **Tanggal:** 9 Desember 2026
**Acuan:** Laporan 03 (Buku Rev01), AG-EQE-01-AFE

> Baseline `Bab_1/` **tidak diubah**. Semua revisi ada di folder ini.
> Kolom "SPICE" berisi hasil run oleh AI di ngspice-42 (9 Des, 14:45). **Peserta wajib menjalankan ulang** di iic-osic-tools, menyimpan log di `log/`, dan mencentang kolom "Cek peserta".

---

## 0. Atribusi bagian ini

| Bagian | Dikerjakan oleh | Bantuan AI |
|---|---|---|
| Hitungan dan simulasi baseline `Bab_1/` | Tim (paket bersama) | Ya, lihat `Bab_1/Catatan_AI.txt` |
| Prediksi sebelum AI (§1) | Fazya | Tidak. Pertanyaan pemandu dari AI, jawaban dari Fazya |
| Hitungan redesign dan netlist (`netlist/`) | Draf AI (Claude) | Ya |
| Menjalankan netlist, mengisi hasil SPICE, putusan AI_record (§7) | Fazya | Tidak |
| Teks penjelasan §3–§6 | Draf AI, diperiksa Fazya | Ya |

---

## 1. Prediksi sebelum AI (asli, tidak diedit)

Tulisan tangan 9 Des 2026 pukul 13:45 WIB (`bukti/prediksi_bab1_2026-12-09_1345.png`). AI hanya memberi empat pertanyaan, tanpa jawaban.

| No | Pertanyaan | Jawaban asli |
|---|---|---|
| 1 | Beban 50 kΩ diganti 5 kΩ, bias (ID) tetap. Yang berubah gm atau gain? | "Gain berubah, gm tetap. Karena bias ID tetap dan transistor diasumsikan bekerja pada kondisi yang sama, maka gm tetap. Sementara RL memengaruhi Zeff, yang memengaruhi Av = −gm·Zeff, sehingga nilai gain menjadi lebih kecil (magnitudonya turun)." |
| 2 | CL 1 pF → 10 pF. Yang berubah gain frekuensi rendah, pole, atau dua-duanya? | "Pole yang berubah, dengan rumus fp = 1/(2π·Zeff·CL)." |
| 3 | VDD 1,8 → 1,5 V, ID tetap 100 µA, RD 8,2 kΩ. VD berapa? Masih saturasi? | "VD = VDD − ID·RD = 1,5 − (100·10⁻⁶)(8200) = 0,68 V. Syarat saturasi: VDS ≥ VGS − VTH atau VDS ≥ VOV." |
| 4 | VTH tidak diberikan. Bagaimana menentukan VG supaya ID = 100 µA? | "ID = 100 µA, VOV = VGS − VTH. Tidak bisa. Kita harus tahu nilai VOV dulu." |

## 2. Koreksi prediksi setelah AI

| No | Status | Koreksi |
|---|---|---|
| 1 | Benar | Zeff 6,581 → 3,012 kΩ, \|Av\| 6,58 → 3,01 (gagal batas ≥ 5). Pole justru naik (24 → 53 MHz) karena Zeff mengecil. |
| 2 | Benar | Ditambah: gain frekuensi rendah tidak berubah (6,58). Pole 24,18 → 2,42 MHz, gagal batas ≥ 5 MHz. |
| 3 | Benar, belum disimpulkan | VOV ≈ 0,203 V (dari OP sweep, §3). VDS = 0,68 V > 0,213 V → **saturasi**. Dengan ayunan output ±65 mV, VDS minimum 0,615 V, masih saturasi. Jadi 1,5 V **belum** menunjukkan kegagalan headroom; batasnya sekitar 1,1 V (§5). |
| 4 | Arah benar | Tanpa VTH memang tidak bisa dihitung di kertas. Jawabannya **eksperimen titik kerja**: sapu VG di SPICE, cari VG saat ID = 100 µA. Itu yang diminta mentor ("temukan gate bias dari OP sweep"). |

## 3. Gate bias dari OP sweep (bukan dari angka teaching)

Baseline memakai VG = 0,7 V langsung dari model teaching. Rev02 mencarinya dengan menyapu VG (`B1_op_sweep.cir`).

| VDD | VG untuk ID = 100 µA, prediksi model | SPICE (run AI) | Cek peserta |
|---|---|---|---|
| 1,8 V | 0,700000 V | 0,700000 V | [ ] |
| 1,5 V | 0,703069 V | 0,703069 V | [ ] |

VG di 1,5 V sedikit lebih tinggi karena VDS turun. Dengan λ ≈ 0,111 V⁻¹, arus pada VG tetap turun ke 97,23 µA (ini F3 baseline), jadi VG harus dinaikkan supaya ID kembali 100 µA.

## 4. F1.1 dan F1.2: beban dipertahankan, desain diubah

Rev01 memperbaiki F1.1 dan F1.2 dengan mengembalikan RL ke 50 kΩ dan CL ke 1 pF. Itu membatalkan gangguan. Di Rev02 beban **tetap**, yang diubah desainnya.

### F1.1 — RL 5 kΩ

- **Besaran pertama yang berubah:** Zeff (6,58 → 3,01 kΩ). gm tidak berubah karena Q-point tidak bergerak (beban AC-coupled).
- **Ide perbaikan:** gain = gm·Zeff. Zeff ditentukan beban, jadi yang dinaikkan **gm**, tanpa menambah arus. gm = 2·ID/VOV, maka VOV diturunkan 0,2 → 0,1 V dengan W/L 1 → 4. ID tetap 100 µA, daya tetap 0,18 mW.
- **Alternatif:** buffer (source follower) antara drain dan RL. Tidak dipilih karena menambah daya dan ayunan headroom.

### F1.2 — CL 10 pF

- **Besaran pertama yang berubah:** pole (24,18 → 2,42 MHz). Gain frekuensi rendah tetap.
- **Batas yang saling bertabrakan:** gain ≥ 5 butuh gm·Zeff ≥ 5. Bandwidth ≥ 5 MHz butuh Zeff·CL ≤ 31,8 ns, jadi Zeff ≤ 3,18 kΩ. Digabung: **gm ≥ 2π·CL·(5 × 5 MHz) = 1,57 mS**. Dengan ID 100 µA, VOV harus ≤ 0,127 V.
- **Perbaikan:** W/L = 4 (VOV ≈ 0,1 V, gm ≈ 2,05 mS) dan RD 8,2 k → 3 kΩ supaya Zeff turun ke 2,76 kΩ.

| Kasus | Desain | Prediksi \|Av\| | Prediksi pole | Daya | SPICE (run AI): \|Av\| / rasio 5 MHz / vo puncak | Status | Cek peserta |
|---|---|---|---|---|---|---|---|
| F1.1 asli | W/L 1, RD 8,2k, RL 5k | 3,01 | 52,8 MHz | 0,18 mW | 3,014 / 0,995 / 30,1 mV | **FAIL** gain | [ ] |
| R1 Rev02 | **W/L 4**, RD 8,2k, RL 5k | 6,03 | 52,8 MHz | 0,18 mW | 6,028 / 0,995 / 60,2 mV | **PASS** | [ ] |
| F1.2 asli | W/L 1, RD 8,2k, CL 10p | 6,58 | 2,42 MHz | 0,18 mW | 6,581 / **0,435** / 65,7 mV | **FAIL** bandwidth | [ ] |
| R2 Rev02 | **W/L 4, RD 3k**, CL 10p | 5,65 | 5,77 MHz | 0,18 mW | 5,654 / **0,756** / 56,5 mV | **PASS** | [ ] |

Kriteria lulus di netlist: `av_lf ≥ 5` dan `rasio_5m ≥ 0,7071` (artinya pole ≥ 5 MHz), daya ≤ 0,25 mW.

**Batas model:** model level-1 teaching tidak punya kapasitansi device (Cgd, Cdb). Margin bandwidth R2 hanya sekitar 15%, jadi kapasitansi device bisa menghapusnya. Status: **OPEN** sampai diuji dengan model PDK. VOV 0,1 V di silikon nyata kemungkinan masuk moderate inversion, sehingga gm/ID tidak sebesar rumus square-law (MODEL-ASSUMED).

## 5. F1.3 — supply turun, ID dijaga, cari batas headroom

Baseline F3 (VDD 1,5 V, VG tetap 0,7 V) tidak menjaga ID (turun ke 97,23 µA) dan tidak menunjukkan kegagalan headroom. Rev02 menjaga ID = 100 µA di setiap VDD dengan VG dari OP sweep, lalu menurunkan VDD sampai transistor keluar dari saturasi saat sinyal berjalan.

Syarat saturasi selama sinyal: VDS minimum = VD − vo,puncak harus > VOV + 10 mV (ayunan gate).

| VDD | VG | VD | VDS minimum (prediksi) | VOV maks | Prediksi | SPICE (run AI): vo puncak / vds_min / \|Av\| | Cek peserta |
|---|---|---|---|---|---|---|---|
| 1,5 V | 0,703069 | 0,680 V | 0,615 V | 0,213 V | saturasi | 64,7 mV / 0,614 V / 6,47 | [ ] |
| 1,2 V | 0,706284 | 0,380 V | 0,316 V | 0,216 V | saturasi | 63,5 mV / 0,315 V / 6,35 | [ ] |
| 1,1 V | 0,707390 | 0,280 V | 0,217 V | 0,217 V | **batas** | 63,1 mV / 0,216 V / 6,32 | [ ] |
| 1,0 V | 0,708514 | 0,180 V | 0,117 V | 0,219 V | **triode, FAIL** | **39,8 mV** / 0,163 V / **3,47** | [ ] |

Di 1,0 V, VD (0,18 V) sudah di bawah VOV bahkan tanpa sinyal, jadi transistor triode di titik kerja. Gain anjlok ke 3,47 dan vo hanya 39,8 mV (batas 50 mV): **FAIL**.

**Kesimpulan:** pada 1,5 V desain masih lulus (gain 6,47, daya 0,15 mW). Batas headroom sekitar **VDD ≈ 1,1 V**. Di bawah itu, puncak bawah sinyal mendorong transistor ke triode: gain turun dan gelombang terpotong di satu sisi. Gain dari rumus small-signal di tabel tidak berlaku lagi di daerah triode, jadi buktinya harus dari transient.

## 6. Pertanyaan defense: kenapa gain bisa turun walau gm tetap?

Gain = gm × Zeff. gm hanya ditentukan titik kerja (ID, VOV). Zeff ditentukan semua yang tersambung ke drain: RD, ro, dan beban. Beban yang lebih berat (RL 5 kΩ) menurunkan Zeff, sehingga arus sinyal yang sama menghasilkan tegangan lebih kecil. Cara membedakannya di SPICE: cek `@m1[gm]` dan `@m1[id]` di `.op`. Kalau keduanya tidak berubah tapi gain turun, penyebabnya beban, bukan transistor.

## 7. AI_record Bab 1 (Rev02)

| # | Waktu | Prediksi sebelum AI | Pertanyaan ke AI | Klaim AI | Cek independen (isi) | Putusan (isi) |
|---|---|---|---|---|---|---|
| 1 | 9 Des, 14:03 | §1 no.3 dan no.4 | Mengecek empat jawaban prediksi | VG harus dicari dari OP sweep; di 1,5 V transistor masih saturasi | Jalankan `B1_op_sweep.cir` dan `F3_VDD_1.5.cir` | [isi setelah run] |
| 2 | 9 Des, 14:45 | — | Menjalankan netlist redesign | Netlist siap dijalankan | Versi pertama gagal: `meas ... mag(v(out))` tidak dikenali ngspice, dan `print vgq_18` setelah `alter` kehilangan vektor | **KOREKSI**: diganti `vm(out)`, print dipindah. Dicatat sebagai bug AI |
| 3 | 9 Des, 14:03 | — | Redesign F1.1/F1.2 dan batas headroom | R1 \|Av\| 6,03; R2 \|Av\| 5,65 dan pole 5,77 MHz; headroom gagal sekitar 1,1 V | Run ulang semua `netlist/*.cir` di iic-osic-tools, bandingkan dengan tabel §4–§5 | [isi setelah run] |

## 8. Isi folder dan cara reproduksi

```
Bab_1_Revisi_Rev02/
├── REVISI_BAB_1.md
├── netlist/
│   ├── B1_op_sweep.cir            ← cari VG untuk ID = 100 uA (VDD 1,8 dan 1,5)
│   ├── F1_asli_RL5k_cek.cir       ← pembanding desain lama
│   ├── R1_redesign_RL5k.cir       ← RL 5k tetap, W/L 4
│   ├── F2_asli_CL10p_cek.cir      ← pembanding desain lama
│   ├── R2_redesign_CL10p.cir      ← CL 10p tetap, W/L 4, RD 3k
│   └── F3_VDD_1.5 / 1.2 / 1.1 / 1.0.cir
├── log/
└── bukti/prediksi_bab1_2026-12-09_1345.png
```

```bash
cd netlist
for f in *.cir; do ngspice -b "$f" -o "../log/hasil_${f%.cir}.log"; done
grep -E "vgq|av_lf|rasio_5m|vo_pk|vds_min|vov" ../log/*.log
```
