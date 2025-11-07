# Spesifikasi Model Pengukuran

Dokumen ini menetapkan blueprint pengukuran untuk LSI (Learning Style Inventory) yang diadaptasi, termasuk set item, teknik analisis, kriteria keputusan, dan prosedur skoring yang digunakan oleh layanan `scoring`.

## 1) Item & Pra-pemrosesan

- 27 item inti + 3 kovariat (opsional untuk analisis eksplorasi).
- Reverse-key: V3, V6, V7, V8, V9, V10, V13, V14, V15, V16, V22, V24.
- Penanganan missing: ≤10% imputasi median per subskala; >20% eksklusi responden.

## 2) EFA (Exploratory Factor Analysis)

- Korelasi: polikorik; ekstraksi: PAF; rotasi: Oblimin (faktor korelatif).
- Keputusan jumlah faktor: Parallel Analysis (PA) > Scree > Eigen>1.
- Retensi indikator: loading ≥ 0.50 pada faktor target; cross-loading > 0.40 dieliminasi.
- Uji Kelayakan: KMO > 0.80; Bartlett p < 0.001.

## 3) CFA (Confirmatory Factor Analysis)

- Spesifikasi: 4 faktor oblique (AC, CE, RO, AE) tanpa faktor higher-order positif bersama (menghormati bipolaritas AC↔CE, AE↔RO).
- Estimator: DWLS/WLSMV; fit target: CFI/TLI ≥ 0.95; RMSEA ≤ 0.06; SRMR ≤ 0.08.
- Reliabilitas: McDonald’s ω per faktor; Validitas: AVE ≥ 0.50; CR ≥ 0.70; HTMT < 0.85.
- Invariance: configural → metric → scalar antar subkelompok utama.

## 4) Skoring Faktor (Regresi)

Misalkan matriks loading L (p×k) dan matriks error/unikness Ψ (p×p). Skor faktor regresi dihitung sebagai:

1. Hitung matriks bobot regresi: W = Ψ⁻¹ L (Lᵀ Ψ⁻¹ L)⁻¹
2. Skor faktor: f = Wᵀ z, dengan z = skor butir terstandar.

Pipeline implementasi (ringkas):

```text
Likert (1–5) → reverse → z-score per item → f̂ (AC, CE, RO, AE) → normalisasi per cohort (Z)
```

## 5) Derivasi 2D & Indikator Turunan

- Grasping = Z(AC) − Z(CE)
- Transforming = Z(AE) − Z(RO)
- Magnitude ketidakseimbangan: |Grasping|, |Transforming|
- Reliabilitas tampak (UI): ω badge per faktor + rata-rata ω

## 6) Aturan Penggunaan Skor untuk Kebijakan

- ω faktor mana pun < 0.60 → gunakan fallback force-cycle (bukan LinTS) hingga reliabilitas membaik.
- Nilai ekstrim (|Z| > 3) ditandai untuk peninjauan (potensi kesalahan input/ekstrem fisiologis instrumen).

## 7) Referensi Silang

- Implementasi layanan: `api/routers/scoring.py`
- Aljabar relasional & desain data: `docs/database/Data_Model_ERD.md`
- Kamus data: `docs/database/Data_Dictionary.md`
