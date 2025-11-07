# Alur Interaksi (Norman Cycle + MDP Alignment)

Dokumen ini merangkum urutan transisi inti tanpa mengulang penjelasan teoretis (lihat `Mental_Model_HCI.md` untuk narasi lengkap). Setiap langkah disejajarkan dengan tahapan Norman dan state MDP konseptual (S, A, R, S').

| Langkah | Deskripsi | Norman Stage Dominan | MDP Elemen | Catatan Reliability / Safety |
|---------|-----------|----------------------|-----------|------------------------------|
| 1 | Mahasiswa isi instrumen → sistem validasi & skor 4D/2D | Perceive / Interpret (sistem) | S (initial context) | Validasi item, ω dihitung per faktor |
| 2 | Axis selection: bandingkan |AC−CE| vs |AE−RO| | Plan | Feature extraction | Pilih axis dengan magnitude terbesar |
| 3 | Policy LinTS pilih quadrant dengan safe constraints | Specify / Perform | A (action) | Cegah repetisi >2x; fallback jika ω rendah |
| 4 | Rationale packaging (imbalance, history, ω, risk) | Perceive / Interpret (mediator) | S (augmented) | SHAP top features untuk resistensi |
| 5 | Mediator review asinkron → Accept / Override / Defer | Goal → Perform | A (final) | Override wajib rationale; audit trail append-only |
| 6 | Post mini-check → Reward Δ (Δ target + Δ axis) | Compare | R (reward) | Hitung composite reward; log di `bandit_events` |
| 7 | Update posterior LinTS; recalibrate resistensi | Interpret (sistem) | Policy update | Bayesian posterior + model resistensi retrain ringan |
| 8 | OPE mingguan & bias audit | Compare / Goal (meta) | Off-policy eval | DR vs baseline; fairness distribusi aksi |

Fail-safe: ω < 0.60 pada faktor kritis → jalur kebijakan dialihkan ke force-cycle deterministik (AC→CE→RO→AE) hingga reliabilitas pulih.

State Invariants:
- Tidak boleh ada tiga tindakan berurutan pada quadrant sama.
- Reward tidak dihitung sebelum post mini-check lengkap.
- Rationale tidak boleh kosong ketika terjadi override.

Audit Hooks:
- Override event → catat `notes` + flag untuk sampling review.
- Repetisi kuadran kedua → soft warning; ketiga → blok.
- Staleness >72 jam → status “Pending Review (Stale)”.

Referensi silang: Data flow rinci di `docs/database/Data_Flow_Diagram.md`; state machine formal di `docs/database/State_Machine_Diagram.md`.
