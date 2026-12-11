# Revisi Bab 2 — Bias dan startup

**Peserta:** Arraudha Fazya Ramadhani · **Revisi:** Rev01 → Rev02 · **Tanggal:** 9 Desember 2026
**Acuan:** Laporan 03 (Buku Rev01), AG-EQE-02-AFE

> Baseline `Bab_2/` **tidak diubah**. Semua revisi ada di folder ini.
> Kolom "SPICE (run AI)" adalah hasil run AI di ngspice-42 (9 Des, sekitar 14:55), log ada di `log/run_AI_*.log`. **Peserta wajib menjalankan ulang** di iic-osic-tools dan mencentang kolom "Cek peserta".

---

## 0. Atribusi bagian ini

| Bagian | Dikerjakan oleh | Bantuan AI |
|---|---|---|
| Hitungan dan simulasi baseline `Bab_2/` | Tim (paket bersama) | Ya, lihat `Bab_2/Catatan_AI.txt` |
| Prediksi sebelum AI (§1) | Fazya | Tidak. Pertanyaan pemandu dari AI, jawaban dari Fazya |
| Netlist uji ramp, startup baru, redesign Rb (`netlist/`) | Draf AI (Claude) | Ya |
| Run ulang dan putusan AI_record (§7) | Fazya | Tidak |
| Teks penjelasan §3–§6 | Draf AI, diperiksa Fazya | Ya |

---

## 1. Prediksi sebelum AI (asli, tidak diedit)

Tulisan tangan 9 Des 2026 pukul 14:35 WIB (`bukti/prediksi_bab2_2026-12-09_1435_hal1.png`, `..._hal2.png`). AI hanya memberi lima pertanyaan, tanpa jawaban.

| No | Pertanyaan | Jawaban asli (ringkas, kata-kata peserta) |
|---|---|---|
| 1 | Arus total dan daya? | "Itotal = Iref + IA + IB + IC + overhead = 20 + 20 + 40 + 100 + 10 = 100 µA. P = VDD·Itotal = 3,3 × 190 = 627 µW." |
| 2 | Cbias 50 → 150 pF, Rb 50 kΩ. Yang berubah? Lolos 20 µs? | "Waktu startup berubah, arus DC ideal tetap. τ1 = 50 kΩ·50 pF = 2,5 µs; τ2 = 50 kΩ·150 pF = 7,5 µs. Konstanta waktu naik 3 kali lipat, tsettling ≈ 5τ. Arus cabang tidak berubah (steady state), waktu startup bertambah. Batas 20 µs: tidak lolos berdasarkan pendekatan settling 5τ." |
| 3 | Drain C turun mendekati 0,25 V? | "Arus C berisiko turun. Syarat saturasi VDS ≥ VOV. Cabang C membutuhkan VDS min 0,25 V. Jika VDS < 0,25 V, transistor tidak lagi memenuhi kondisi untuk mempertahankan arus mirror: 1) masuk daerah triode, 2) ID tidak lagi konstan, 3) arus C turun dari target 100 µA, 4) rasio current mirror tidak akurat. Ic < 100 µA dapat terjadi kalau compliance tidak dipenuhi." |
| 4 | Supply di-ramp dari 0 V, apa yang bisa salah? | "Berpotensi gagal memulai startup current mirror. Rangkaian dapat terjebak dalam kondisi Iref zero, Vbias belum terbentuk. Walaupun supply akhirnya mencapai 3,3 V, rangkaian mungkin tidak otomatis memulai operasi normal." |
| 5 | Vbias stabil, cabang C belum compliance. BIAS_READY boleh? | "Tidak boleh. Walaupun Vbias sudah stabil, cabang C belum mampu menghasilkan arus 100 µA secara benar. Kalau BIAS_READY dinyalakan, rangkaian bisa menganggap semua arus bias sudah valid, padahal belum." |

## 2. Koreksi prediksi setelah AI

| No | Status | Koreksi |
|---|---|---|
| 1 | Salah tulis | Total tertulis 100 µA, seharusnya **190 µA** (dayanya sudah dihitung dengan 190, jadi 627 µW benar). SPICE: 189,1 µA karena IC = 99,11 µA; daya 0,624 mW. Daya buffer ideal **belum** termasuk (OPEN). |
| 2 | Kesimpulan benar | 5τ hanya menuju sisa ≈ 0,7%. Kriteria soal 0,1% butuh ln(1000)·τ = 6,9τ: nominal 17,27 µs (lolos), Cb 150 pF **51,8 µs (gagal)**. Vonis tetap sama: tidak lolos. |
| 3 | Benar | Ditambah angka: VOV cabang C = 0,250 V, jadi 0,25 V adalah batas konservatif. Dari sweep, IC baru keluar pita (95 µA) di **VC = 0,200 V**. Di 0,25 V arus masih 99,01 µA (dalam pita). |
| 4 | Benar, terbukti | Ramp 100 µs dengan startup asli: referensi terjebak di 0 V, semua cabang 0 A (§4). |
| 5 | Benar | — |

## 3. Q3 — compliance cabang C (dua angka berbeda, keduanya benar)

Rev01 mencampur dua angka: batas 0,25 V dan titik 95 µA di 0,202 V. Keduanya beda arti.

| Besaran | Nilai | Arti |
|---|---|---|
| VOV cabang C | 0,250 V | Batas saturasi teori (VDS ≥ VOV). Ini **spesifikasi konservatif** |
| VC saat IC turun ke 95 µA | 0,200 V (SPICE, `C_compliance_sweep.cir`) | Titik arus benar-benar keluar pita ±5% |
| IC di VC 0,25 V / 0,30 V | 99,01 / 99,11 µA | Masih dalam pita |
| Margin di titik kerja 0,30 V | 0,05 V terhadap spesifikasi; 0,10 V terhadap titik keluar pita | |

Di level-1, transistor masuk triode di bawah 0,25 V tapi arusnya turun pelan dulu, sehingga baru keluar pita di 0,200 V. Keputusan desain tetap memakai 0,25 V sebagai batas.

## 4. Q4 — startup dengan supply ramp (bukan `.tran uic` + VDD DC)

Rev01 menguji startup dengan VDD langsung 3,3 V. Itu tidak membuktikan startup saat supply naik pelan.

**Perubahan model (MODEL-ASSUMED):**
- Sumber referensi diberi batas headroom 0,2 V: tidak bisa mendorong `ref` di atas VDD − 0,2 V. Tanpa ini, sumber perilaku ideal tetap mengalirkan 20 µA walau VDD = 0, sehingga uji ramp tidak berarti.
- Beban cabang dimodelkan sebagai tegangan tetap ke ground (A, B 0,75 V; C 0,30 V) supaya supply bisa di-ramp. Kesiapan beban saat VDD rendah: OPEN.
- Kesiapan (READY) = semua cabang dalam ±5% **dan** Vbias dalam 0,1%. Waktu dihitung dari VDD mencapai 95% (3,135 V).

**Startup baru:** injeksi 2 µA ke node `ref` selama v(ref) < 0,35 V. Injeksi mati sendiri setelah referensi naik, jadi tidak mengubah IREF di titik kerja. Ini model perilaku. Implementasi transistornya OPEN.

| Uji | Supply | Cb / Rb | Startup | SPICE (run AI): t_siap dari VDD 95% | Status | Cek peserta |
|---|---|---|---|---|---|---|
| N1 | DC | 50p / 50k | asli | 17,27 µs | PASS | [ ] |
| N2 | ramp 10 µs | 50p / 50k | asli | 9,65 µs | PASS | [ ] |
| N3 | ramp 100 µs | 50p / 50k | asli | **tidak pernah siap**: ref = 0 V, semua cabang 0 A, daya hanya 0,033 mW (overhead) | **FAIL** | [ ] |
| N4 | ramp 100 µs | 50p / 50k | **baru** | siap sebelum VDD 95% (t_siap = 42,4 µs absolut, VDD 95% di 95 µs) | PASS | [ ] |

**Kenapa N3 gagal:** pulsa EN hanya 2 µs. Saat itu VDD baru 0,066 V, jadi referensi tidak bisa naik di atas 0,25 V. Begitu EN mati, penahan (hold) tidak pernah aktif. Rangkaian terjebak di titik nol walau VDD akhirnya 3,3 V.

## 5. F2.2 — Cbias 150 pF dipertahankan

Rev01 memperbaiki F2.2 dengan mengembalikan Cb ke 50 pF. Mentor minta Cb 150 pF **tetap**.

- **Besaran pertama yang berubah:** τ bus bias 2,5 → 7,5 µs. Arus DC tidak berubah.
- **Perbaikan:** Rb 50 k → 15 kΩ. τ = 15 k × 150 p = 2,25 µs, sehingga ln(1000)·τ = 15,5 µs ≤ 20 µs.
- **Yang dibayar:** pole filter bus bias 63,7 kHz (nominal lama) → 70,7 kHz. Hampir sama dengan desain asli. Cb yang lebih besar justru membuat node bias lebih tahan gangguan sesaat (kickback). Spesifikasi noise bias: OPEN.
- **Batas Rb:** Rb ≤ 20 µs / (ln(1000) × 150 pF) = 19,3 kΩ.

| Uji | Supply | Cb / Rb | SPICE (run AI): t_siap | Status | Cek peserta |
|---|---|---|---|---|---|
| F2 | DC | 150p / 50k | **51,81 µs** | **FAIL** | [ ] |
| F2 | ramp 10 µs | 150p / 50k | **44,12 µs** | **FAIL** | [ ] |
| R2 | DC, mulai dari 0 | 150p / **15k** | 15,54 µs | PASS | [ ] |
| R2 | ramp 10 µs | 150p / **15k** | 7,93 µs | PASS | [ ] |
| R2 | ramp 100 µs | 150p / **15k** | siap sebelum VDD 95% | PASS | [ ] |
| R2 | DC, kondisi awal Vbias = 1,5 V | 150p / **15k** | 15,54 µs | PASS | [ ] |

Semua kasus yang lolos: IA 20,00 µA, IB 40,00 µA, IC 99,11 µA (dalam ±5%), Vref 0,750 V, daya 0,624 mW tanpa buffer.

## 6. F2.3 dan defense

**F2.3 (EN tidak pernah aktif):** Rev01 mengembalikan EN. Dengan startup baru, rangkaian tidak bergantung pada EN sama sekali, jadi kegagalan ini tertutup oleh desain, bukan dibatalkan. Kasus terburuknya adalah N3 (EN aktif tapi terlalu awal), dan itu juga lolos dengan startup baru (N4).

**Defense: Vbias stabil tapi cabang C tidak memenuhi compliance, boleh BIAS_READY aktif?**
Tidak. Vbias stabil hanya membuktikan tegangan referensi sudah sampai. Yang dibutuhkan blok berikutnya adalah **arus** di tiap cabang. Kalau drain C di bawah compliance, IC bisa keluar pita walau Vbias benar. Karena itu definisi READY di revisi ini memeriksa **keempatnya**: IA, IB, IC dalam ±5% **dan** Vbias dalam 0,1%.

## 7. AI_record Bab 2 (Rev02)

| # | Waktu | Prediksi sebelum AI | Pertanyaan ke AI | Klaim AI | Cek independen | Putusan |
|---|---|---|---|---|---|---|
| 1 | 9 Des, 14:37 | §1 no.4 (startup bisa terjebak nol) | Uji startup dengan ramp | Ramp 100 µs dengan pulsa EN 2 µs akan terjebak nol | Run `N3_ramp100u_Cb50_asli.cir`: semua arus 0 | [isi setelah run] |
| 2 | 9 Des, 14:55 | — | Mengukur waktu siap | Pengukuran pertama `rise=last` pada arus | Gagal di kasus Vbias awal 1,5 V (arus turun dari atas, tidak pernah "naik"), dan pembagian nol saat startup gagal | **KOREKSI**: diganti galat relatif `fall=last` dan cek `if` startup gagal. Bug AI |
| 3 | 9 Des, 14:37 | §1 no.2 (5τ) | Kriteria settling Cb 150 pF | Pakai ln(1000)·τ, bukan 5τ | Hitung tangan: 6,9 × 7,5 µs = 51,8 µs; bandingkan dengan log F2 DC | [isi setelah run] |

## 8. Pertanyaan untuk mentor

1. Waktu siap 20 µs dihitung dari kapan: VDD mulai naik, VDD mencapai 95%, atau EN aktif?
2. Apakah model startup perilaku (injeksi saat ref rendah) diterima di tahap model pendidikan, dengan implementasi transistor dicatat OPEN?

## 9. Isi folder dan cara reproduksi

```
Bab_2_Revisi_Rev02/
├── REVISI_BAB_2.md
├── netlist/
│   ├── C_compliance_sweep.cir
│   ├── N1..N4_*.cir                 ← startup: DC, ramp 10 us, ramp 100 us, startup baru
│   ├── F2_*.cir                     ← Cb 150p, Rb 50k (gagal)
│   ├── R2_*.cir                     ← Cb 150p, Rb 15k (redesign)
│   └── generator_netlist_AI.py      ← pembuat netlist (AI)
├── log/run_AI_*.log                 ← hasil run AI; tambahkan hasil_*.log milik peserta
└── bukti/prediksi_bab2_*.png
```

```bash
cd netlist
for f in *.cir; do ngspice -b "$f" -o "../log/hasil_${f%.cir}.log"; done
grep -E "t_siap_us|GAGAL|ic_akhir|p_mw|vc_95" ../log/hasil_*.log
```
