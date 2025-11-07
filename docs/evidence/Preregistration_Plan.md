# Preregistrasi Rencana Analisis

Dokumen ini mendeklarasikan hipotesis, prosedur analisis, dan kriteria keputusan sebelum melihat hasil utama (preregistered) untuk memitigasi bias peneliti.

## Hipotesis

- H1: KMO > 0.80 dan Bartlett p < 0.001 (kelayakan faktor).
- H2: Parallel Analysis menunjukkan 4 faktor dominan (AC, CE, RO, AE).
- H3: Loading item sesuai blueprint (≥ 0.50 pada faktor target; tidak ada cross-loading > 0.40).
- H4: Korelasi bipolar kuat negatif (r(AC,CE) < 0; r(AE,RO) < 0) dengan |r| ≥ 0.40.
- H5: Fit CFA memenuhi kriteria ketat (CFI/TLI ≥ 0.95; RMSEA ≤ 0.06; SRMR ≤ 0.08).
- H6: Reliabilitas ω ≥ 0.70 setiap faktor; AVE ≥ 0.50; CR ≥ 0.70; HTMT < 0.85.

## Prosedur Analisis

1) Pra-pemrosesan: reverse-key, deteksi duplikat, waktu pengisian implausible, penanganan missing.
2) Korelasi polikorik → EFA (PAF+Oblimin) → seleksi indikator final.
3) CFA (DWLS/WLSMV) → evaluasi fit, ω/AVE/CR/HTMT → uji invariance.
4) Skoring regresi 4D → normalisasi per cohort → derivasi 2D (Grasping/Transforming).
5) Kebijakan: LinTS dengan safe constraints vs baseline (random/force-cycle).
6) Evaluasi: Off-Policy (IPS/SNIPS/DR) mingguan dengan CI bootstrap.

## Aturan Eksklusi

- Duplikat respon, waktu pengisian implausible (< 90 detik), missing > 20% item.
- Outlier ekstrim |Z| > 3 ditinjau manual (tidak otomatis dihapus kecuali terbukti error).

## Preregistration Governance

- Tanggal pembekuan skema analisis dicatat; perubahan setelahnya harus direkam sebagai amendemen beserta alasan.
- Dataset analitik di-freeze (versi) sebelum menjalankan kebijakan dan evaluasi.
