# Baseline v1 (HCI + Evidence + Data Model)

Dokumen Baseline (Non-Debatable)
- Mental_Model_HCI.md
- Interaction_Flow.md
- Cognitive_Framework_Map.md
- UX_Rationale_Checklist.md
- Risk_Model_HCI.md
- Data_to_UI_Mapping.md
- Evidence_Base.md
- Preregistration_Plan.md
- Measurement_Model_Spec.md
- Policy_Evaluation_Plan.md
- Bias_Control_Plan.md
- Power_and_Sampling.md
- Dashboard_Hierarchy_Spec.md
- Data_Model_ERD.md
- Data_Dictionary.md

Prinsip Data:
- 3NF, event sourcing untuk keputusan kebijakan (bandit_events).
- Factor scores terpisah dari responses → repeatable re-scoring.

Acceptance Criteria Minggu-1 (dikonfirmasi):
1. Skor 4D (AC, CE, RO, AE) + 2D (Grasping, Transforming) dengan ω.
2. Rekomendasi Axis→Quadrant (LinTS) + alasan & confidence.
3. Prediksi resistensi + micro-training mediator.
4. Workflow asinkron (assign tidak harus realtime).

Langkah Berikut:
- Terapkan db/schema.sql ke PostgreSQL.
- Jalankan docker-compose untuk API & Web.
- Isi Google OAuth di .env (CLIENT_ID, CLIENT_SECRET, domain).
