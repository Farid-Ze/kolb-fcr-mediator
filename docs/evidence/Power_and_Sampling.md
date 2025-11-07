# Daya Statistik & Sampling

Tujuan bagian ini: menetapkan ukuran sampel minimum dan strategi akumulasi data yang memadai untuk (a) pemodelan pengukuran, (b) estimasi reliabilitas, dan (c) evaluasi kebijakan.

## 1) EFA/CFA

- EFA: Stabil untuk loading ~0.60 pada N ≥ 200–300; fase awal dapat dimulai N ≈ 100 dengan interpretasi hati-hati dan rencana akumulasi.
- CFA (DWLS): Parameter relatif hemat; rekomendasi praktis N ≥ 10× jumlah indikator per faktor, atau minimal N ≥ 250.
- Bootstrap 1000× untuk SE dan CI pada parameter utama (loading, korelasi faktor).

## 2) Reliabilitas (ω)

- Estimasi ω stabil dengan N ≥ 200; target interval kepercayaan 95% dengan lebar ≤ 0.10.
- Jika ω < 0.70, kumpulkan sampel tambahan hingga CI menaikkan estimasi melewati ambang atau putuskan revisi item.

## 3) Evaluasi Kebijakan (OPE)

- Estimasi DR yang stabil membutuhkan jumlah peristiwa per aksi ≥ 100–200 per minggu (rule-of-thumb) dengan variasi propensitas memadai.
- Gunakan CI bootstrap strata per aksi; monitor varian bobot (stabilitas SNIPS) untuk mencegah dominasi beberapa sampel.

## 4) Strategi Akumulasi

- Jalankan pengumpulan bertahap (rolling cohorts) hingga tercapai ambang-ambang di atas, sambil mempertahankan kualitas data (lihat `Bias_Control_Plan.md`).
