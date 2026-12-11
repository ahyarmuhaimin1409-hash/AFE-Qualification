# Revisi Bab 3 — Tiga topologi satu transistor

**Peserta:** Arraudha Fazya Ramadhani · **Revisi:** Rev01 → Rev02 · **Tanggal:** 9 Desember 2026
**Acuan:** Laporan 03 (Buku Rev01), AG-EQE-03-AFE

> Baseline `Bab_3/` **tidak diubah**. Semua revisi ada di folder ini.
> Kolom "SPICE (run AI)" adalah hasil run AI di ngspice-42 (9 Des, sekitar 20:55), log di `log/run_AI_*.log`. **Peserta wajib menjalankan ulang** di iic-osic-tools dan mencentang "Cek peserta".

---

## 0. Atribusi bagian ini

| Bagian | Dikerjakan oleh | Bantuan AI |
|---|---|---|
| Hitungan dan simulasi baseline `Bab_3/` | Tim (paket bersama) | Ya, lihat `Bab_3/Catatan_AI.txt` |
| Prediksi sebelum AI (§1) | Fazya | Tidak. Pertanyaan pemandu dari AI, jawaban dari Fazya |
| Netlist uji transient, body effect, redesign (`netlist/`) | Draf AI (Claude) | Ya |
| Run ulang dan putusan AI_record (§7) | Fazya | Tidak |
| Teks penjelasan §3–§6 | Draf AI, diperiksa Fazya | Ya |

---

## 1. Prediksi sebelum AI (asli, tidak diedit)

Tulisan tangan 9 Des 2026 (`bukti/prediksi_bab3_hal1.png`, `..._hal2.png`). Jam di foto: **[peserta isi jam yang tertulis, harus setelah pertanyaan dikirim ±14:45]**. AI hanya memberi empat pertanyaan, tanpa jawaban.

| No | Pertanyaan | Jawaban asli (kata-kata peserta) |
|---|---|---|
| 1 | Misi C: bias 4 µA, sinyal 10 µA puncak. Apa yang terjadi? | "Current limitation. ID(t) = Ibias + isignal(t) = 4 + 10 sin(ωt) µA. Karena bias current hanya 4 µA sedangkan sinyal membutuhkan perubahan arus 10 µA peak, transistor tidak mampu mengikuti seluruh ayunan sinyal. Pada salah satu setengah siklus, arus yang diprediksi menjadi negatif. Transistor kemudian memasuki cutoff sehingga terjadi clipping dan distorsi." |
| 2 | Misi B: bulk ke ground, gain naik atau turun? Masih ≥ 0,95? | "Body effect terjadi ketika bulk dihubungkan ke GND dan source memiliki tegangan positif, menyebabkan VTH meningkat ketika tegangan source terhadap bulk meningkat. Ini memengaruhi body transconductance yang ikut memengaruhi gain. Akibatnya gain source follower lebih rendah dibandingkan kondisi bulk terhubung ke source." |
| 3 | Misi B, RL 1 kΩ: gm berapa agar gain ≥ 0,95 (tanpa body effect)? | "gmb ≈ 0. Av = gm·RL/(1 + gm·RL) ≥ 0,95 → 1000 gm ≥ 0,95(1 + 1000 gm) → 50 gm ≥ 0,95 → gm ≥ 19 mS. Semakin besar gm, semakin kuat MOSFET merespons perubahan tegangan input dengan perubahan arus." |
| 4 | Kenapa Zin ≈ 1/gm hanya untuk sinyal kecil? | "Pada common gate, gate dibuat AC GND. Ketika tegangan masuk melalui source, perubahan tegangan source menyebabkan perubahan VGS. ΔID ≈ gm·ΔVGS sehingga Zin ≈ ΔVS/ΔID. Hanya berlaku untuk small signal karena gm adalah transconductance pada titik bias tertentu. Model small-signal melinearkan karakteristik MOSFET di sekitar operating point. Jika sinyal terlalu besar, nilai gm berubah dan transistor tidak lagi mengikuti model linear tersebut." |

## 2. Koreksi prediksi setelah AI

| No | Status | Koreksi |
|---|---|---|
| 1 | Benar, terbukti | SPICE transient: node C bergerak ±999 mV (batas 20 mV), naik sampai 2,32 V, melewati VDD. Arus transistor sempat −6 µA: transistor mati lalu terminal drain/source-nya bertukar. |
| 2 | Benar, belum menjawab "≥ 0,95?" | Dengan GAMMA 0,45 (MODEL-ASSUMED), η = gmb/gm = 0,21. Plafon gain = 1/(1+η) = **0,825**. Jadi bulk ke ground **tidak pernah bisa** ≥ 0,95, gm berapa pun. |
| 3 | Benar | — |
| 4 | Benar, perlu ditajamkan | Masalah utamanya bukan gm sedikit berubah, tapi gm **jatuh ke nol** saat arus sinyal melebihi bias. Zin → tak hingga, node input lari. Analisis AC tetap memberi Zin 5 kΩ (gerak 50 mV) karena AC selalu linear. Transient memberi ~1000 mV. |

## 3. Misi C — F3.3: bias 4 µA (transient, bukan AC)

Rev01 menilai F3.3 dari analisis AC (Zin 5 kΩ, gerak 49,99 mV), lalu memperbaikinya dengan mengembalikan bias ke 100 µA. Mentor: "1/gm tidak menjamin respons terhadap arus yang melampaui bias".

| Uji | Bias | W | Zin AC | Gerak node C (transient) | Arus transistor minimum | Status | Cek peserta |
|---|---|---|---|---|---|---|---|
| Nominal | 100 µA | 1u | 1,000 kΩ | 10,0 mV | 90,0 µA | PASS | [ ] |
| F3.3 | 4 µA | 1u | 5,000 kΩ | **998,8 mV** (node C 0,33 → 2,32 V) | **−6,0 µA** | **FAIL** | [ ] |
| F3.3 + W/L dinaikkan | 4 µA | 6,25u | **2,000 kΩ** (AC lolos) | **976,4 mV** | −6,0 µA | **FAIL** | [ ] |
| R3 redesign | **20 µA** | **5u** | 1,000 kΩ | 10,35 mV | 10,0 µA | PASS | [ ] |

**Baris ketiga adalah bukti kuncinya:** W/L dinaikkan sampai gm kembali 0,5 mS, Zin AC tepat di batas (2 kΩ). AC bilang lolos, transient bilang gagal 49×. Memperbesar transistor tidak menolong, karena arus sinyal −6 µA tetap tidak bisa dialirkan oleh transistor yang hanya diberi 4 µA.

**Keputusan:**
- **Dengan bias 4 µA: INFEASIBLE** untuk common gate kelas-A satu transistor. Syarat dasarnya: Ibias > î_sinyal.
- **Redesign:** bias 20 µA (2× puncak sinyal), W/L = 5 supaya gm tetap 1 mS (gm = √(2·KP·W/L·ID) = √(2 × 0,005 × 5 × 20 µ) = 1 mS). Arus transistor mengayun 10–30 µA, tidak pernah mati.
- **Alternatif kalau bias harus tetap rendah:** topologi kelas-AB (push-pull) yang bisa menarik dan mendorong arus. Implementasi: OPEN.
- Batas compliance sumber arus sensor: OPEN.

## 4. Misi B — body effect dan F3.2 (RL 1 kΩ)

Rev01 memakai model `ideal` tanpa GAMMA dengan bulk diikat ke source, jadi body effect hilang dari model. Revisi ini menjalankan dua follower identik berdampingan: bulk ke source dan bulk ke ground, model diberi GAMMA 0,45 V^0,5 dan PHI 0,8 V (**MODEL-ASSUMED**, nilai PDK OPEN).

| Uji | RL | W | η terukur | Plafon 1/(1+η) | Gain, bulk ke source | Gain, bulk ke ground | Status | Cek peserta |
|---|---|---|---|---|---|---|---|---|
| Nominal | 5 kΩ | 5u | 0,212 | 0,825 | 0,9616 | **0,7987** | Lolos **hanya** jika bulk ke source | [ ] |
| F3.2 | 1 kΩ | 5u | 0,212 | 0,825 | **0,8365** | **0,7105** | **FAIL** keduanya | [ ] |
| R2 redesign | 1 kΩ | **120u** | 0,201 | 0,833 | **0,9617** | 0,8061 | PASS jika bulk ke source | [ ] |

**Temuan:** Misi B nominal di Rev01 (0,9615) hanya benar dengan syarat bulk diikat ke source. NMOS biasa di p-substrate (bulk ke ground) sudah **gagal di kondisi nominal** (0,80).

**Perbaikan F3.2 (RL 1 kΩ tetap), dua langkah, keduanya wajib:**
1. **Bulk ke source** (NMOS dalam deep nwell, atau ganti PMOS follower di nwell sendiri). Ini menghapus plafon 0,825.
2. **gm ≥ 19 mS** (sesuai hitungan §1 no.3). W 5u → 120u pada ID 500 µA: gm ≈ 24,5 mS, VOV ≈ 0,04 V. Gain 0,9617.

Harga: area transistor 24× lebih besar dan kapasitansi gate ikut naik (bandwidth: OPEN). Daya tetap 0,9 mW, budget daya Misi B: OPEN. VOV 0,04 V di silikon nyata masuk weak/moderate inversion, jadi gm sebenarnya lebih kecil dari square-law (MODEL-ASSUMED).

## 5. Misi A — F3.1 (RL 5 kΩ)

Rev01 mengembalikan RL ke 50 kΩ. Revisi ini memakai redesign yang sama dengan Bab 1: W 1u → 4u, VG 0,6 V dari OP sweep. ID tetap 100 µA, gm naik ke 2 mS.

| Uji | SPICE (run AI) | Status | Cek peserta |
|---|---|---|---|
| R1: RL 5k tetap, W 4u | \|Av\| 6,028, vo 60,2 mV puncak | PASS | [ ] |

Alternatif yang sesuai tema Bab 3: pasang **Misi B (follower) di antara drain Misi A dan RL**. Tidak dipilih karena menambah 0,9 mW.

## 6. Defense: kenapa 1/gm tidak menjamin respons terhadap arus yang melampaui bias?

1/gm adalah kemiringan kurva I–V di satu titik kerja. Itu hanya berlaku selama arus transistor tetap di sekitar titik kerja. Kalau arus sinyal yang diminta lebih besar dari arus bias, di setengah siklus arus transistor harus negatif. NMOS tidak bisa mengalirkan arus negatif, jadi transistor mati, gm = 0, dan Zin menjadi sangat besar. Analisis AC tidak bisa melihat ini karena AC selalu menganggap rangkaian linear. Buktinya harus transient: di revisi ini, Zin AC 2 kΩ (lolos) tetapi node C bergerak 976 mV (gagal).

## 7. AI_record Bab 3 (Rev02)

| # | Waktu | Prediksi sebelum AI | Pertanyaan ke AI | Klaim AI | Cek independen | Putusan |
|---|---|---|---|---|---|---|
| 1 | 9 Des, 20:48 | §1 no.1 (cutoff, clipping) | Uji transient F3.3 | Node C bergerak ~1 V, W/L tidak menolong | Run `C_F3_bias4u.cir` dan `C_F3_bias4u_W6.cir` | [isi setelah run] |
| 2 | 9 Des, 20:55 | — | Mengukur arus transistor minimum | `meas ... @mc[id]` di transient | Versi pertama memberi 0 untuk semua kasus karena arus device tidak disimpan saat transient | **KOREKSI**: ditambah `save all @mc[id]`. Bug AI |
| 3 | 9 Des, 20:48 | §1 no.2 (gain turun) | Apakah bulk ke ground bisa ≥ 0,95? | Tidak, plafon 0,825 | Hitung tangan 1/(1+0,212); run `B_*.cir`. Catatan: GAMMA 0,45 dari AI, bukan dari PDK | [isi setelah run] |

## 8. Pertanyaan untuk mentor

1. Untuk Misi B, apakah bulk ke source (deep nwell) boleh dianggap tersedia, atau harus NMOS biasa?
2. Nilai GAMMA/PHI dari PDK sky130 apa yang harus dipakai sebagai pengganti 0,45/0,8?
3. Untuk Misi C, apakah bias rendah 4 µA adalah batasan tetap (sehingga jawabannya INFEASIBLE / kelas-AB), atau boleh dinaikkan?

## 9. Isi folder dan cara reproduksi

```
Bab_3_Revisi_Rev02/
├── REVISI_BAB_3.md
├── netlist/
│   ├── C_nominal_bias100u.cir, C_F3_bias4u.cir, C_F3_bias4u_W6.cir, C_R3_bias20u_W5.cir
│   ├── B_nominal_RL5k.cir, B_F2_RL1k.cir, B_R2_RL1k_W120.cir
│   ├── A_R1_RL5k_W4.cir
│   └── generator_netlist_AI.py
├── log/run_AI_*.log
└── bukti/prediksi_bab3_hal1.png, prediksi_bab3_hal2.png
```

```bash
cd netlist
for f in *.cir; do ngspice -b "$f" -o "../log/hasil_${f%.cir}.log"; done
grep -E "zin =|gerak_mv|id_min =|eta =|plafon|av_bulk|av_a =|vo_pk_mv" ../log/hasil_*.log
```
