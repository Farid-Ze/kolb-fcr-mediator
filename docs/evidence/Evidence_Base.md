# Basis Evidens Akademik

Dokumen ini meringkas dasar evidens yang menjustifikasi desain pengukuran, algoritme rekomendasi, serta evaluasi kebijakan pada platform Kolb-FCR. Semua keputusan metodologis mengacu pada standar yang diakui dan kriteria keputusan yang eksplisit.

## 1) Standar & Rujukan Utama

- Standards for Educational and Psychological Testing (AERA/APA/NCME)
- Hu & Bentler (1999) untuk kriteria kelayakan model struktural/pengukuran
- McDonald (1999) untuk reliabilitas ω; Fornell & Larcker (1981) untuk AVE/CR
- Dudík et al. (2014) untuk OPE Doubly Robust; Rosenbaum & Rubin (1983) untuk PS

## 2) Skala & Analisis Faktor

- Skala Likert diperlakukan sebagai ordinal pada fase pemodelan: korelasi polikorik untuk EFA; estimator DWLS/WLSMV untuk CFA.
- EFA: Parallel Analysis > Scree > Eigen>1; target loading final ≥ 0.50; cross-loading > 0.40 dieliminasi.
- CFA: Model 4 faktor oblique (AC, CE, RO, AE) tanpa faktor higher-order positif bersama (menghormati bipolaritas AC↔CE, AE↔RO).

## 3) Kriteria Kecocokan (Fit) & Kualitas

- Fit target ketat: CFI/TLI ≥ 0.95; RMSEA ≤ 0.06; SRMR ≤ 0.08; χ²/df < 3.
- Reliabilitas: McDonald’s ω (target ≥ 0.70; ideal ≥ 0.80).
- Validitas: AVE ≥ 0.50, CR ≥ 0.70, HTMT < 0.85.
- Invariance: configural → metric → scalar antar sub-kelompok (gender, program studi, angkatan).

## 4) Aturan Keputusan (Decision Rules)

- Jika ω salah satu faktor < 0.60 → skor dianggap tidak andal → kebijakan bandit fallback ke force-cycle deterministik.
- Jika fit CFA tidak memenuhi target ketat, iterasi perbaikan item (drop/wording) dilakukan sebelum deployment skor untuk keputusan.
- Jika HTMT ≥ 0.85 antara faktor yang tidak seharusnya berkorelasi tinggi, lakukan revisi konstruk/indikator.

## 5) Evaluasi Kebijakan (Off-Policy Evaluation)

- Estimator utama: Doubly Robust (DR), dilaporkan bersama IPS/SNIPS sebagai pembanding.
- Laporkan nilai kebijakan (V̂) untuk LinTS vs baseline (random/force-cycle) beserta CI bootstrap.
- Audit overlap/positivity: propensitas π₀(a|x) tidak boleh ~0 pada area konteks yang relevan (stabilitas bobot).

## 6) Kualitas Data & Etika

- Eksklusi: duplikat, waktu pengisian implausible, missing > 20% pada instrumen.
- Tidak ada pelabelan “kepribadian”: hasil hanya untuk penentuan intervensi belajar, tidak untuk labeling tetap.
- Audit bias: distribusi aksi per subkelompok, periksa deviasi yang tidak proporsional dan lakukan micro-training saat terdeteksi.

## 7) Referensi Silang

- Rincian model pengukuran: `docs/evidence/Measurement_Model_Spec.md`
- Rencana preregistrasi: `docs/evidence/Preregistration_Plan.md`
- Daya & sampling: `docs/evidence/Power_and_Sampling.md`
- Rencana pengendalian bias: `docs/evidence/Bias_Control_Plan.md`
- Desain data & ERD: `docs/database/Data_Model_ERD.md` dan `docs/database/Data_Dictionary.md`
