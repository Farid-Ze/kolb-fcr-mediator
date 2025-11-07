# Rencana Pengendalian Bias

Tujuan: meminimalkan bias pengukuran dan bias kebijakan/intervensi, serta memastikan keadilan lintas subkelompok.

## 1) Bias Pengukuran

- Randomisasi urutan item (mengurangi order effect).
- Marker variable/latent method factor (opsional) untuk mendeteksi common method bias.
- Uji invariance (configural→metric→scalar) antar subkelompok (gender, program studi, angkatan).

## 2) Bias Mediator & Proses

- MTMM atau multilevel modeling untuk memisahkan varians antar mediator (random intercept per mediator bila relevan).
- Audit override: pantau tingkat override dan arahannya; flag pola yang tidak proporsional.
- Micro-training otomatis dipicu saat deviasi pola terdeteksi (mis. repetisi kuadran > 2×, override tanpa melihat ω).

## 3) Bias Kebijakan (Bandit)

- Logging propensitas π₀(a|x) dan aksi yang diambil pada `bandit_events`.
- Audit distribusi aksi per subkelompok: lakukan uji proporsi/χ² untuk perbedaan yang signifikan.
- Kalibrasi propensitas: hindari area konteks dengan propensity ~0 (violate positivity); gunakan regularisasi/ε-greedy minimal.

## 4) Transparansi & Akuntabilitas

- Simpan rationale otomatis untuk setiap keputusan (system-generated + human override) pada `notes`.
- Dashboard audit menampilkan metrik fairness dan peringatan bias.
- Laporan berkala (bulanan) untuk pemangku kepentingan terkait temuan bias dan tindakan mitigasi.
