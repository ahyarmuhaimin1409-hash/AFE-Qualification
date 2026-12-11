# Revisi Bab 4 — Differential information

**Peserta:** Arraudha Fazya Ramadhani · **Revisi:** Rev01 → Rev02 · **Tanggal:** 9 Desember 2026
**Acuan:** Laporan 03 (Buku Rev01), AG-EQE-04-AFE

> Baseline `Bab_4/` **tidak diubah**. Semua revisi ada di folder ini.
> Kolom "SPICE (run AI)" adalah hasil run AI di ngspice-42 (9 Des, sekitar 22:15), log di `log/run_AI_*.log`. **Peserta wajib menjalankan ulang** di iic-osic-tools dan mencentang "Cek peserta".

---

## 0. Atribusi bagian ini

| Bagian | Dikerjakan oleh | Bantuan AI |
|---|---|---|
| Hitungan dan simulasi baseline `Bab_4/` | Tim (paket bersama) | Ya, lihat `Bab_4/Catatan_AI.txt` |
| Prediksi sebelum AI (§1) | Fazya | Tidak. Pertanyaan pemandu dari AI, jawaban dari Fazya |
| Netlist uji gabungan, offset, ICMR, tail transistor, level shifter (`netlist/`) | Draf AI (Claude) | Ya |
| Run ulang dan putusan AI_record (§8) | Fazya | Tidak |
| Teks penjelasan §3–§7 | Draf AI, diperiksa Fazya | Ya |

---

## 1. Prediksi sebelum AI (asli, tidak diedit)

Tulisan tangan 9 Des 2026 (`bukti/prediksi_bab4_hal1..3.png`). Jam: **[peserta isi jam yang tertulis di foto; dikirim 22:06]**. AI hanya memberi lima pertanyaan, tanpa jawaban.

| No | Pertanyaan | Jawaban asli (kata-kata peserta) |
|---|---|---|
| 1 | Tail ideal, simetris: CMRR berapa? Kenapa belum bukti? | "CMRR = kemampuan rangkaian membedakan sinyal yang berbeda antara kedua input dan menolak sinyal yang sama pada kedua input. CMRR = \|Ad/Acm\|. Untuk differential pair yang ideal dan simetris, common-mode gain = 0 sehingga CMRR secara teoritis infinite. Namun nilai tersebut belum membuktikan performa rangkaian nyata karena belum memperhatikan ketidaksempurnaan tail current source, transistor mismatch, dan ketidaksamaan resistor beban." |
| 2 | Tail nyata (Rout terbatas): yang berubah Ad, Acm, atau dua-duanya? | "Finite output resistance. Differential gain idealnya tetap. Common-mode gain berubah dan menjadi tidak nol pada pengukuran single-ended. CMRR menurun dari nilai ideal. Kalau output diukur secara differential, perubahan common-mode pada kedua output idealnya saling membatalkan selama rangkaian benar-benar simetris." |
| 3 | VTH beda 5 mV: apa bedanya offset dan common-mode? | "Transistor mismatch. VTH1 ≠ VTH2. Mismatch 5 mV menyebabkan input-referred offset karena kedua transistor tidak membutuhkan tegangan gate-source yang sama untuk menghasilkan arus yang sama. Common-mode problem adalah ketidakmampuan rangkaian menolak perubahan tegangan yang diberikan bersamaan pada kedua input. Offset dan common-mode gain merupakan dua hal yang berbeda." |
| 4 | VCM dinaikkan terus: yang gagal duluan? | "Voltage headroom. Ketika VCM dinaikkan, source node ikut naik. VDS transistor input semakin kecil sehingga transistor input keluar dari saturasi terlebih dahulu. Tail current source di bawah justru mendapat lebih banyak headroom." |
| 5 | \|Ad\| tetap tapi CMRR turun? | "CMRR adalah rasio differential gain dan common-mode gain. Jika differential gain tetap tetapi common-mode gain meningkat, CMRR turun. Penurunan CMRR tidak selalu disebabkan penurunan differential gain." |

## 2. Koreksi prediksi setelah AI

| No | Status | Koreksi / tambahan |
|---|---|---|
| 1 | Benar | SPICE tidak bisa memberi "tak hingga". Yang benar dilaporkan: Δvod di bawah **floor numerik** 1 nV, jadi CMRR > 192 dB (§3). |
| 2 | Benar, satu kalimat perlu dirapikan | Jika simetris, CMRR **differential tidak turun** (tetap di floor, > 192 dB). Yang naik adalah gain CM **single-ended**: 0,95 V/V dengan Rout 10 k. CMRR differential baru turun kalau ada asimetri (§4). |
| 3 | Benar | Ditambah angka: mismatch VTH 5 mV langsung memberi offset input 5 mV. Uji di revisi ini memakai mismatch resistor beban 2%, hasilnya offset input 0,99 mV (§5). |
| 4 | Benar, terbukti | Batas atas ICMR 2,83 V ditentukan transistor input, batas bawah 0,85 V ditentukan tail (§6). |
| 5 | Benar | — |

## 3. CMRR simetris: floor numerik, bukan tak hingga

Rev01 mengosongkan kolom CMRR untuk kasus simetris. Mentor: "CMRR kosong pada simetri ideal bukan bukti tak terbatas."

Cara ukur di revisi ini: Vcm digeser ±0,1 V (ΔVcm = 0,2 V), Vdif = 0, lalu Δvod diukur. Opsi simulasi `reltol=1e-6, abstol=1e-15, vntol=1e-12`. Δvod < **1 nV** dianggap di bawah floor numerik, sehingga CMRR dilaporkan sebagai batas bawah:

CMRR > 20·log10(Ad × 0,2 V / 1 nV) = **> 192 dB**

Angka ini batas kemampuan ukur simulasi, **bukan** sifat fisik rangkaian.

## 4. F4.1 dan F4.2: tail lemah, mismatch, dan gabungannya

| Uji | Tail | R2 | Ad | ΔI tail per ΔVcm 0,2 V | Gain CM single-ended | CMRR differential | Status ≥ 60 dB | Cek peserta |
|---|---|---|---|---|---|---|---|---|
| Nominal | perilaku, Rout 1 M | 20 k | 20,00 | 0,20 µA | 0,010 | > 192 dB (floor) | PASS | [ ] |
| F4.1 | perilaku, **Rout 10 k** | 20 k | 20,00 | **19,05 µA** | **0,952** | > 192 dB (floor) | PASS | [ ] |
| F4.2 | perilaku, Rout 1 M | **20,4 k** | 20,20 | 0,20 µA | 0,010 | 100,1 dB | PASS | [ ] |
| **F4.1 + F4.2** | perilaku, **Rout 10 k** | **20,4 k** | 20,20 | 19,05 µA | 0,952 | **60,5 dB** | **PASS tipis (margin 0,5 dB)** | [ ] |
| Perbaikan 1 | **transistor tunggal** (λ 0,1) | 20,4 k | 20,58 | 1,88 µA | 0,094 | 80,8 dB | PASS | [ ] |
| Perbaikan 2 | **cascode transistor** | 20,4 k | 20,20 | 0,004 µA | 0,0002 | **134,2 dB** | PASS | [ ] |

**Temuan:**
- F4.1 dan F4.2 **masing-masing tidak gagal** batas 60 dB (sesuai catatan mentor: "tidak otomatis gagal"). Tail lemah sendirian mengubah arus total 19 µA tapi tidak menyentuh output differential, karena arusnya terbagi sama ke kedua sisi.
- **Digabung**, CM bocor ke output differential: ΔI tail ÷ 2 × ΔR = 9,5 µA × 400 Ω = 3,8 mV per 0,2 V. CMRR jatuh ke 60,5 dB, hanya 0,5 dB di atas batas. Toleransi tambahan sekecil apa pun akan menggagalkannya.
- **Perbaikan dengan transistor, bukan model perilaku:** tail cascode (dua NMOS bertumpuk, dibias diode stack dari 100 µA). Rout naik sekitar gm·ro, CMRR 134 dB dengan mismatch tetap terpasang. Harga: headroom tail naik, batas bawah ICMR naik dari 0,85 V ke 1,29 V (§6).

## 5. Offset diukur terpisah

Rev01 mencampur offset F4.2 dengan perubahan output akibat CM. Revisi ini memisahkannya:

| Besaran | Cara ukur | Hasil (F4.2) |
|---|---|---|
| Offset output | vod saat Vdif = 0 | 20,0 mV (= 50 µA × 400 Ω) |
| **Offset input** | Vdif yang membuat vod = 0 (sweep 10 µV) | **0,990 mV** (= 20 mV / Ad) |
| Kebocoran CM | Δvod / ΔVcm | 0,0002 V/V (terpisah dari offset) |

Offset adalah nilai **statis** (ada walau Vcm diam). Kebocoran CM adalah **perubahan** vod saat Vcm bergerak. CMRR dihitung dari yang kedua, bukan dari offset.

**Offset-to-shunt translation:** jika pair ini membaca tegangan shunt arus, offset input muncul sebagai galat arus:
I_galat = Vos,in / R_shunt. Contoh: 0,99 mV / 1 mΩ = 0,99 A. Nilai shunt sebenarnya **OPEN**, jadi angka contoh ini bukan klaim desain. Inti pesannya: shunt bernilai kecil membuat offset 1 mV menjadi galat arus yang besar, sehingga offset harus dikalibrasi atau dipangkas (trim).

## 6. Peta ICMR (sweep Vcm 0–3,3 V)

Kriteria: Ad ≥ 15, transistor input saturasi (margin ≥ 0), tail saturasi (margin ≥ 0).

| Desain | Batas bawah (penyebab) | Batas atas (penyebab) | ICMR | Cek peserta |
|---|---|---|---|---|
| Baseline (tail perilaku) | 0,85 V (tail) | 2,83 V (input keluar saturasi) | **0,85–2,83 V** | [ ] |
| Tail cascode transistor | **1,29 V** (tail cascode) | 2,84 V (input) | 1,29–2,84 V | [ ] |
| Level shifter PMOS + tail cascode + mismatch | **0,42 V** (tail) | 1,97 V (input) | **0,42–1,97 V** | [ ] |

Ad ≥ 15 di seluruh rentang di atas. Batas Ad 15 sendiri dilewati di luar batas saturasi, jadi yang membatasi selalu saturasi.

## 7. F4.3: Vcm 0,6 V

| Uji | Ad | Margin tail | CMRR | Status | Cek peserta |
|---|---|---|---|---|---|
| F4.3 baseline (tail perilaku) | **6,16** | **−0,181 V** | — | **FAIL** headroom | [ ] |
| R3 versi 1: PMOS follower W 10u L 1u, 20 µA + cascode + mismatch | 20,13 | **−0,105 V** | 82,3 dB | **FAIL**: geseran cuma ~0,58 V, kurang | [ ] |
| **R3 versi 2:** PMOS follower W 1u L 4u, **50 µA** + cascode + mismatch | **20,20** | **+0,179 V** | **133,9 dB** | **PASS** | [ ] |

**Perbaikan dengan transistor (bukan model teaching):** PMOS source follower di tiap input menggeser Vcm naik sebesar |VGS| ≈ 0,87 V, sehingga pair melihat Vcm ≈ 1,47 V, di atas batas cascode 1,29 V. Bulk PMOS diikat ke source (nwell sendiri). Harga: daya tambah 2 × 50 µA × 3,3 V = 0,33 mW, dan batas atas ICMR turun ke 1,97 V. Mismatch antar-follower: OPEN.

## 8. Defense: kenapa finite tail ro bisa mengubah arus total tanpa mengubah output differential?

Saat Vcm naik, node source ikut naik, sehingga tegangan di tail naik dan arusnya bertambah lewat Rout (19 µA per 0,2 V pada Rout 10 k). Pada pair simetris, tambahan arus itu terbagi **sama rata** ke kedua sisi. Kedua drain turun dengan besar yang sama (gain CM single-ended 0,95), jadi selisihnya tetap nol. Output differential baru berubah kalau kedua sisi tidak sama, misalnya resistor beban berbeda 2%: CMRR langsung turun dari > 192 dB ke 60,5 dB.

## 9. AI_record Bab 4 (Rev02)

| # | Waktu | Prediksi sebelum AI | Pertanyaan ke AI | Klaim AI | Cek independen | Putusan |
|---|---|---|---|---|---|---|
| 1 | 9 Des, 22:10 | — | Mengukur CMRR dan ICMR | Netlist versi pertama | Error: arus device tidak tersimpan di DC sweep, variabel dirujuk lintas plot, Ad bertanda negatif sehingga batas Ad 15 tidak ditemukan, margin tail cascode memakai batas 0,2 V (salah untuk transistor) | **KOREKSI** semua. Bug AI |
| 2 | 9 Des, 22:15 | — | Level shifter untuk Vcm 0,6 V | Versi 1 (W 10u, 20 µA) cukup | Run: margin tail −0,105 V, gagal | **TOLAK** versi 1; versi 2 (W 1u L 4u, 50 µA) lolos |
| 3 | 9 Des, 22:06 | §1 no.2 | Apakah CMRR differential turun saat tail lemah? | Tidak, selama simetris; yang naik gain CM single-ended | Run `F1_tail_Rout10k.cir` dan `F12_gabungan.cir` | [isi setelah run] |

## 10. Pertanyaan untuk mentor

1. "Kondisi ditetapkan" untuk CMRR ≥ 60 dB: mismatch berapa persen dan Rout tail berapa yang harus diasumsikan?
2. Apakah floor numerik 1 nV (CMRR > 192 dB) diterima sebagai cara melaporkan kasus simetris?
3. Berapa nilai shunt untuk offset-to-shunt translation?

## 11. Isi folder dan cara reproduksi

```
Bab_4_Revisi_Rev02/
├── REVISI_BAB_4.md
├── netlist/
│   ├── N1_nominal.cir, F1_tail_Rout10k.cir, F2_mismatch_R2_20k4.cir, F12_gabungan.cir
│   ├── R12_tail_transistor_tunggal.cir, R12_tail_cascode.cir
│   ├── F3_vcm06.cir, R3_vcm06_levelshift_cascode.cir, R3_versi1_gagal.cir
│   ├── ICMR_nominal.cir, ICMR_cascode.cir, ICMR_final_levelshift_cascode.cir
│   └── generator_netlist_AI.py
├── log/run_AI_*.log
└── bukti/prediksi_bab4_hal1..3.png
```

```bash
cd netlist
for f in *.cir; do ngspice -b "$f" -o "../log/hasil_${f%.cir}.log"; done
grep -E "^ad =|vos_in|marg_tail =|cmrr_db|dit_ua|acm_se|vcm_" ../log/hasil_*.log
```
