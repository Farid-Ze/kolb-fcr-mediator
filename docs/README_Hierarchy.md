# README Hierarki (Entry Point Terarah)

Dokumen ini memandu 4 audiens berbeda untuk membaca artefak sistem secara efisien tanpa duplikasi atau kebingungan.

## 1) Ringkas Tujuan Sistem

Platform ini menghasilkan rekomendasi intervensi Kolb yang objektif untuk mediator guna meningkatkan retensi dan efisiensi coaching, dengan prinsip: interpretabilitas, reliabilitas (ω), rotasi paksa (FCR), dan evaluasi kebijakan berbasis OPE.

## 2) Hierarki Konseptual (Model Mental HCI)

Alur interaksi tinggi: Cohort Overview → Profil Individu → Panel Rekomendasi → Audit & Evaluasi.
Rasional kognitif: Norman Cycle + Cognitive Load (progressive disclosure) + Distributed Cognition (external memory).

## 3) Jalur Bacaan per Audiens

### A. Rektor & Ketua Prodi (Strategic Oversight)
1. `docs/hci/Mental_Model_HCI.md` (bagian Abstrak & Kesimpulan)
2. `docs/database/Data_Model_ERD.md` (ringkas ERD + normalisasi)
3. `docs/hci/Cognitive_Framework_Map.md` (Synthesis Matrix)
4. `docs/evidence/Evidence_Base.md` (bagian Standar & Decision Rules)

Outcome: Memahami legitimasi akademik & mekanisme akuntabilitas.

### B. Dosen/Peneliti / Learning Analytics
1. `docs/evidence/Measurement_Model_Spec.md`
2. `docs/database/Data_Dictionary.md`
3. `docs/database/Data_Model_ERD.md` (Relational Algebra & Cost Estimation)
4. `docs/evidence/Preregistration_Plan.md`
5. `docs/evidence/Bias_Control_Plan.md`

Outcome: Dapat mereplikasi pipeline analitik & menilai validitas.

### C. HRD & Psikologi Terapan
1. `docs/hci/Cognitive_Framework_Map.md` (Kolb ELT, Reliability, SRL)
2. `docs/hci/Mental_Model_HCI.md` (Level Interaksi & Aturan Non-Negosiasi)
3. `docs/evidence/Evidence_Base.md` (Etika & Kualitas Data)

Outcome: Memahami rasional intervensi & batasan etis.

### D. Mahasiswa / Contributor Teknik
1. `docs/hci/Data_to_UI_Mapping.md`
2. `api/` (lihat `main.py` & `routers/*`)
3. `docs/database/State_Machine_Diagram.md`
4. `docs/database/Data_Flow_Diagram.md`

Outcome: Memahami aliran data end-to-end & integrasi UI ↔ API.

## 4) Pipeline Data (Ringkas)

```text
Raw Likert → Reverse → (EFA/CFA) → Faktor 4D (regresi) → Normalisasi cohort → 2D (Grasping/Transforming) → Kebijakan LinTS / Fallback → Rekomendasi + Resistensi (SHAP) → Reward (Δ) → OPE (IPS/SNIPS/DR)
```

## 5) Evaluasi & Monitoring

- Reliabilitas: ω per faktor (threshold tindakan <0.60)
- Policy Value: DR estimator vs baseline
- Rotasi: Distribusi kuadran (tidak ada 3x berturut)
- Resistensi: Kalibrasi probabilitas, SHAP top features
- Bias: Distribusi aksi per subkelompok + override audit

## 6) Non-Redundansi

Setiap topik hanya memiliki satu sumber kanonik; jika ditemukan inkonsistensi, UPDATE file kanonik, bukan menambah file baru.

## 7) Ringkasan API & Kontrak Singkat

- Base: `api/main.py`; semua endpoint mengembalikan JSON; error diformat sebagai Problem Details (RFC 7807).
- Health: `GET /health` → `{status:"ok"}`
- Scoring: `POST /scoring/run` → body: `{answers:[{code,value}]}` → hasil: skor 4D/2D + ω (jika dihitung)
- Policy: `POST /policy/recommend` → body: `{student_id, scores4d, scores2d, context?}` → `{action, confidence, rationale}`
- Resistance: `POST /resistance/predict` → body: `{scores4d, scores2d, history[]}` → `{prob, top_features[]}`
- Mediator Training: `POST /mediator/training/trigger` → body: `{theme, context?}` → `{content_md}`
- Auth (stub): `POST /auth/google/callback` → domain allowlist via env `ALLOWED_EMAIL_DOMAIN`

Error format (contoh 422):

```json
{
	"type": "https://datatracker.ietf.org/doc/html/rfc4918",
	"title": "Unprocessable Entity",
	"status": 422,
	"detail": "See `errors` for details.",
	"instance": "http://host/policy/recommend",
	"errors": [ {"loc": ["body","scores4d"], "msg": "field required", "type": "value_error.missing"} ]
}
```
