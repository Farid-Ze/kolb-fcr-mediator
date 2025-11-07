# Data Dictionary (Ringkas)

Lihat db/schema.sql untuk tipe & indeks.
Tabel utama: users, cohorts, students, instruments, items, responses, factor_scores, interventions, rewards, bandit_events, resistance_predictions, mediator_trainings, notes.
Kolom kunci:
- factor_scores: ac,ce,ro,ae, grasping, transforming, omega_*.
- interventions: quadrant, axis, sequence_index, assigned/completed_at.
- rewards: delta_*, composite_reward.
- bandit_events: context_vec, propensity, predicted/observed_reward.
