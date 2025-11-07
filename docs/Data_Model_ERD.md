# Data Model: Entity-Relationship Model → Relational Model

## Abstrak

Dokumen ini menyajikan model data untuk Kolb-FCR Mediator Platform berdasarkan prinsip-prinsip database relational yang sound: normalisasi hingga 3NF, pemisahan concerns antara raw data dan derived analytics, serta event sourcing untuk audit trail kebijakan.

Pendekatan: ERD Konseptual → ERD Logis → Schema Relational → Justifikasi Normalisasi.

---

## 1. Domain Conceptual Model

### 1.1 Entitas Utama & Relasi

```
USERS (Mediator/Admin)
  │
  ├──[assigns]──> INTERVENTIONS
  └──[writes]──> NOTES

COHORTS
  │
  └──[contains]──> STUDENTS
                     │
                     ├──[responds_to]──> INSTRUMENTS via RESPONSES
                     ├──[has]──> FACTOR_SCORES (derived)
                     ├──[receives]──> INTERVENTIONS
                     ├──[generates]──> REWARDS (derived)
                     ├──[logged_in]──> BANDIT_EVENTS (immutable)
                     ├──[predicted_for]──> RESISTANCE_PREDICTIONS
                     ├──[triggers]──> MEDIATOR_TRAININGS
                     └──[documented_in]──> NOTES

INSTRUMENTS
  │
  └──[contains]──> ITEMS
```

### 1.2 Kardinalitas (Crow's Foot Notation)

- **COHORTS (1) ──< STUDENTS (N)**: Satu cohort memiliki banyak students
- **STUDENTS (1) ──< RESPONSES (N)**: Satu student memberikan banyak responses (multi-cycle)
- **INSTRUMENTS (1) ──< ITEMS (N)**: Satu instrumen memiliki banyak item
- **RESPONSES (N) >── (1) ITEMS**: Banyak responses merujuk satu item
- **STUDENTS (1) ──< FACTOR_SCORES (N)**: Satu student memiliki banyak skor (multi-cycle)
- **STUDENTS (1) ──< INTERVENTIONS (N)**: Satu student menerima banyak intervensi
- **INTERVENTIONS (1) ─── (1) REWARDS**: Satu intervensi memiliki maksimal satu reward
- **USERS (1) ──< INTERVENTIONS (N)**: Satu mediator assign banyak intervensi
- **STUDENTS (1) ──< BANDIT_EVENTS (N)**: Event sourcing untuk policy learning
- **STUDENTS (1) ──< RESISTANCE_PREDICTIONS (N)**: Multiple predictions over time

---

## 2. Entitas Detail & Atribut

### 2.1 USERS (Aktor Sistem)

**Purpose**: Mediator dan admin yang berinteraksi dengan sistem.

| Atribut    | Tipe      | Constraint                    | Rationale         |
| ---------- | --------- | ----------------------------- | ----------------- |
| id         | UUID      | PK                            | Identifier global |
| email      | TEXT      | UNIQUE, NOT NULL              | SSO Google OAuth  |
| role       | TEXT      | CHECK IN ('mediator','admin') | RBAC              |
| created_at | TIMESTAMP | NOT NULL, DEFAULT now()       | Audit             |

**Normalisasi**: 1NF (atomic), 2NF (no partial deps), 3NF (no transitive deps). Role adalah atribut langsung, bukan tabel terpisah karena hanya 2 nilai stabil.

---

### 2.2 COHORTS (Unit Analisis)

**Purpose**: Kelompok mahasiswa dalam satu semester/batch.

| Atribut     | Tipe      | Constraint              | Rationale      |
| ----------- | --------- | ----------------------- | -------------- |
| id          | UUID      | PK                      |                |
| code        | TEXT      | UNIQUE, NOT NULL        | e.g., "2025-A" |
| description | TEXT      | NULLABLE                | Metadata       |
| created_at  | TIMESTAMP | NOT NULL, DEFAULT now() | Audit          |

**Normalisasi**: 3NF. Cohort independent dari students (1:N).

---

### 2.3 STUDENTS (Subjek Penelitian/Intervensi)

**Purpose**: Mahasiswa yang menjadi target intervensi.

| Atribut      | Tipe      | Constraint                 | Rationale             |
| ------------ | --------- | -------------------------- | --------------------- |
| id           | UUID      | PK                         |                       |
| cohort_id    | UUID      | FK → cohorts(id), NOT NULL | Affiliation           |
| external_ref | TEXT      | NULLABLE                   | NIM atau ID eksternal |
| active       | BOOLEAN   | NOT NULL, DEFAULT true     | Soft delete/status    |
| created_at   | TIMESTAMP | NOT NULL, DEFAULT now()    | Audit                 |

**Normalisasi**: 3NF. `cohort_id` adalah FK murni, tidak ada atribut cohort yang di-duplicate.

**Rasional ON DELETE CASCADE**: Jika cohort dihapus (sangat jarang), student juga dihapus karena secara semantik student adalah anggota cohort.

---

### 2.4 INSTRUMENTS (Alat Ukur Psikometrik)

**Purpose**: Versi instrumen Kolb (e.g., v1.0, v2.0).

| Atribut    | Tipe      | Constraint                            | Rationale   |
| ---------- | --------- | ------------------------------------- | ----------- |
| id         | UUID      | PK                                    |             |
| version    | TEXT      | NOT NULL                              | e.g., "2.0" |
| status     | TEXT      | CHECK IN ('active','retired','draft') | Lifecycle   |
| created_at | TIMESTAMP | NOT NULL, DEFAULT now()               | Audit       |

**Normalisasi**: 3NF. Instrument adalah entitas terpisah karena dapat berevolusi (versioning).

---

### 2.5 ITEMS (Item Instrumen)

**Purpose**: Pertanyaan individual dalam instrumen.

| Atribut                     | Tipe    | Constraint                     | Rationale              |
| --------------------------- | ------- | ------------------------------ | ---------------------- |
| id                          | UUID    | PK                             |                        |
| instrument_id               | UUID    | FK → instruments(id), NOT NULL | Ownership              |
| code                        | TEXT    | NOT NULL                       | e.g., "V1", "V2"       |
| text                        | TEXT    | NOT NULL                       | Konten pertanyaan      |
| reversed                    | BOOLEAN | NOT NULL, DEFAULT false        | Reverse-scored         |
| factor_hint                 | TEXT    | NULLABLE                       | AC/CE/RO/AE (metadata) |
| order_index                 | INT     | NULLABLE                       | Randomization control  |
| UNIQUE(instrument_id, code) |         |                                | Business key           |

**Normalisasi**: 3NF. `factor_hint` adalah metadata, bukan FK karena tidak menentukan relasi formal (EFA/CFA menentukan struktur).

**ON DELETE CASCADE**: Jika instrument dihapus, items juga dihapus (composition).

---

### 2.6 RESPONSES (Raw Data)

**Purpose**: Jawaban mentah dari mahasiswa (Likert 1-7).

| Atribut       | Tipe      | Constraint                     | Rationale            |
| ------------- | --------- | ------------------------------ | -------------------- |
| id            | UUID      | PK                             |                      |
| student_id    | UUID      | FK → students(id), NOT NULL    | Responden            |
| instrument_id | UUID      | FK → instruments(id), NOT NULL | Versi instrumen      |
| item_id       | UUID      | FK → items(id), NOT NULL       | Item dijawab         |
| admin_cycle   | INT       | CHECK ≥ 1                      | Pre/Post measurement |
| raw_value     | INT       | CHECK 1-7                      | Likert scale         |
| responded_at  | TIMESTAMP | NOT NULL, DEFAULT now()        | Temporal data        |

**Index**: `(student_id, admin_cycle)` untuk query per-student per-cycle.

**Normalisasi**: 3NF. Tidak ada atribut derived (skor faktor di tabel terpisah).

**ON DELETE CASCADE**: Jika student dihapus, responses juga dihapus (ownership).

**Rationale Multi-FK**:

- `instrument_id`: Memastikan responses hanya valid untuk items dalam instrumen yang sama.
- `item_id`: Pointer langsung ke item.
- Trade-off: Redundansi kecil (`instrument_id` bisa di-infer dari `item_id`), tapi mempercepat query agregat per instrumen.

---

### 2.7 FACTOR_SCORES (Derived Analytics)

**Purpose**: Skor faktor hasil EFA/CFA + regression scoring.

| Atribut                                        | Tipe             | Constraint                     | Rationale                     |
| ---------------------------------------------- | ---------------- | ------------------------------ | ----------------------------- |
| id                                             | UUID             | PK                             |                               |
| student_id                                     | UUID             | FK → students(id), NOT NULL    |                               |
| instrument_id                                  | UUID             | FK → instruments(id), NOT NULL |                               |
| admin_cycle                                    | INT              | NOT NULL                       | Sinkronisasi dengan responses |
| ac, ce, ro, ae                                 | DOUBLE PRECISION | NULLABLE                       | 4D scores                     |
| grasping, transforming                         | DOUBLE PRECISION | NULLABLE                       | 2D derived                    |
| omega_ac, omega_ce, omega_ro, omega_ae         | DOUBLE PRECISION | NULLABLE                       | Reliability                   |
| computed_at                                    | TIMESTAMP        | NOT NULL, DEFAULT now()        | Audit                         |
| UNIQUE(student_id, instrument_id, admin_cycle) |                  |                                | Idempotency                   |

**Normalisasi**: 3NF, tapi ini tabel **denormalisasi terkontrol** untuk performa:

- Alternatif murni 3NF: Tabel `factors` + tabel `factor_values` (faktor per baris).
- Trade-off: Denormalisasi ini mempercepat query "berikan semua skor untuk student X cycle Y" yang sangat frequent.
- Computed field: `grasping = ac - ce`, `transforming = ae - ro`. Disimpan untuk menghindari recompute.

**Pemisahan dari RESPONSES**: Crucial untuk **re-scoring**. Jika model faktor berubah (re-EFA), kita bisa recompute tanpa merusak raw data.

---

### 2.8 INTERVENTIONS (Policy Actions)

**Purpose**: Modul learning yang di-assign mediator ke student.

| Atribut        | Tipe      | Constraint                           | Rationale       |
| -------------- | --------- | ------------------------------------ | --------------- |
| id             | UUID      | PK                                   |                 |
| student_id     | UUID      | FK → students(id), NOT NULL          | Target          |
| assigned_by    | UUID      | FK → users(id), ON DELETE SET NULL   | Mediator        |
| quadrant       | TEXT      | CHECK IN ('CE','RO','AC','AE')       | Kolb quadrant   |
| axis           | TEXT      | CHECK IN ('Grasping','Transforming') | Target axis     |
| sequence_index | INT       | NOT NULL, DEFAULT 0                  | Rotasi ke-n     |
| assigned_at    | TIMESTAMP | NOT NULL, DEFAULT now()              | Start time      |
| completed_at   | TIMESTAMP | NULLABLE                             | End time        |
| duration_min   | INT       | NULLABLE                             | Computed/manual |

**Index**:

- `(student_id)`: Query per student.
- Partial index `WHERE completed_at IS NULL`: Query intervensi aktif.

**Normalisasi**: 3NF. `assigned_by` ON DELETE SET NULL karena user bisa dihapus tapi record historis harus tetap.

**Rationale `axis` + `quadrant`**: Redundansi terkontrol untuk query convenience (axis bisa di-infer dari quadrant, tapi sering di-filter independent).

---

### 2.9 REWARDS (Outcome Measurement)

**Purpose**: Delta skor pre-post intervention untuk reinforcement learning.

| Atribut                                | Tipe             | Constraint                     | Rationale    |
| -------------------------------------- | ---------------- | ------------------------------ | ------------ |
| id                                     | UUID             | PK                             |              |
| student_id                             | UUID             | FK → students(id), NOT NULL    |              |
| intervention_id                        | UUID             | FK → interventions(id), UNIQUE | 1:1          |
| pre_factor_score_id                    | UUID             | FK → factor_scores(id)         | Pre state    |
| post_factor_score_id                   | UUID             | FK → factor_scores(id)         | Post state   |
| delta_ac, delta_ce, delta_ro, delta_ae | DOUBLE PRECISION | NULLABLE                       | Δ per faktor |
| delta_grasping, delta_transforming     | DOUBLE PRECISION | NULLABLE                       | Δ 2D         |
| composite_reward                       | DOUBLE PRECISION | NULLABLE                       | Weighted sum |
| computed_at                            | TIMESTAMP        | NOT NULL, DEFAULT now()        |              |

**Normalisasi**: 3NF, dengan **referential integrity** ke factor_scores untuk traceability.

**Pemisahan dari INTERVENTIONS**:

- Intervensi bisa assigned tapi belum completed (reward NULL).
- Reward adalah derived entity (butuh pre + post scores).
- Memisahkan memungkinkan meta-analisis: "reward distribution per quadrant".

---

### 2.10 BANDIT_EVENTS (Event Sourcing untuk OPE)

**Purpose**: Immutable log untuk off-policy evaluation.

| Atribut          | Tipe             | Constraint                     | Rationale            |
| ---------------- | ---------------- | ------------------------------ | -------------------- |
| id               | UUID             | PK                             |                      |
| student_id       | UUID             | FK → students(id), NOT NULL    | Context              |
| action           | TEXT             | CHECK IN ('CE','RO','AC','AE') | Taken action         |
| context_vec      | JSONB            | NOT NULL                       | Features (4D, 2D, ω) |
| propensity       | DOUBLE PRECISION | NOT NULL                       | π(a\|x)              |
| predicted_reward | DOUBLE PRECISION | NULLABLE                       | μ(x,a)               |
| observed_reward  | DOUBLE PRECISION | NULLABLE                       | r (filled later)     |
| ts               | TIMESTAMP        | NOT NULL, DEFAULT now()        | Time                 |

**Index**: `(student_id, ts)` untuk temporal queries.

**Normalisasi**: 3NF. JSONB untuk context_vec karena flexible (features bisa evolve).

**Immutable**: Tidak ada UPDATE; hanya INSERT. Ini **event sourcing** untuk audit trail dan OPE (SNIPS, DR).

**Rationale**:

- Propensity logging crucial untuk unbiased OPE.
- `observed_reward` NULL hingga post-measurement tersedia.
- Terpisah dari REWARDS karena ini log granular, bukan aggregated outcome.

---

### 2.11 RESISTANCE_PREDICTIONS (ML Auxiliary)

**Purpose**: Prediksi resistensi student terhadap intervensi.

| Atribut              | Tipe             | Constraint                     | Rationale  |
| -------------------- | ---------------- | ------------------------------ | ---------- |
| id                   | UUID             | PK                             |            |
| student_id           | UUID             | FK → students(id), NOT NULL    |            |
| predicted_for_action | TEXT             | CHECK IN ('CE','RO','AC','AE') |            |
| prob                 | DOUBLE PRECISION | NOT NULL                       | P(resist)  |
| top_features         | JSONB            | NULLABLE                       | XAI (SHAP) |
| predicted_at         | TIMESTAMP        | NOT NULL, DEFAULT now()        |            |

**Index**: `(student_id, predicted_at DESC)` untuk latest predictions.

**Normalisasi**: 3NF. JSONB untuk top_features (flexible untuk SHAP values).

---

### 2.12 MEDIATOR_TRAININGS (Micro-Learning Logs)

**Purpose**: Auto-generated training untuk mediator saat deviasi terdeteksi.

| Atribut      | Tipe      | Constraint                  | Rationale               |
| ------------ | --------- | --------------------------- | ----------------------- |
| id           | UUID      | PK                          |                         |
| student_id   | UUID      | FK → students(id), NOT NULL | Context                 |
| theme        | TEXT      | NOT NULL                    | e.g., "repetition-bias" |
| content_md   | TEXT      | NOT NULL                    | Markdown content        |
| triggered_at | TIMESTAMP | NOT NULL, DEFAULT now()     |                         |

**Normalisasi**: 3NF.

**Rationale**: Terpisah dari NOTES karena ini auto-generated, bukan manual.

---

### 2.13 NOTES (Free-Text Observations)

**Purpose**: Catatan manual mediator (observasi kualitatif).

| Atribut         | Tipe      | Constraint                       | Rationale        |
| --------------- | --------- | -------------------------------- | ---------------- |
| id              | UUID      | PK                               |                  |
| student_id      | UUID      | FK → students(id), NOT NULL      | Subject          |
| intervention_id | UUID      | FK → interventions(id), NULLABLE | Context          |
| user_id         | UUID      | FK → users(id), NOT NULL         | Author           |
| note_md         | TEXT      | NOT NULL                         | Markdown content |
| created_at      | TIMESTAMP | NOT NULL, DEFAULT now()          |                  |

**Normalisasi**: 3NF. `intervention_id` nullable karena notes bisa general (tidak terkait intervensi spesifik).

---

## 3. Functional Dependencies & Normalisasi

### 3.1 Contoh Analisis: RESPONSES

**FDs**:

- `id → student_id, instrument_id, item_id, admin_cycle, raw_value, responded_at` (PK)
- `item_id → instrument_id` (partial, tapi tidak violated 2NF karena non-key attributes tidak depend on `item_id` only)

**1NF**: ✅ Semua atribut atomic.  
**2NF**: ✅ Tidak ada partial dependency (PK hanya `id`).  
**3NF**: ✅ Tidak ada transitive dependency (semua non-key attributes depend langsung pada PK).

### 3.2 Contoh Analisis: FACTOR_SCORES

**Potential Violation**: `grasping` dan `transforming` adalah computed dari `ac, ce, ro, ae`.

**Justifikasi Denormalisasi**:

- **Query frequency**: Sangat tinggi (setiap recommendation butuh 2D scores).
- **Stability**: Computation rule stabil (`grasping = ac - ce`).
- **Trade-off**: Redundansi kecil (~16 bytes per row) vs menghindari compute overhead.
- **Mitigation**: Trigger/aplikasi logic memastikan consistency.

---

## 4. Referential Integrity & Cascades

| Parent        | Child                     | ON DELETE | Rationale                             |
| ------------- | ------------------------- | --------- | ------------------------------------- |
| cohorts       | students                  | CASCADE   | Student tidak exist tanpa cohort      |
| students      | responses                 | CASCADE   | Responses ownership                   |
| students      | factor_scores             | CASCADE   | Scores ownership                      |
| students      | interventions             | CASCADE   | Interventions ownership               |
| students      | bandit_events             | CASCADE   | Events ownership                      |
| students      | resistance_predictions    | CASCADE   | Predictions ownership                 |
| students      | mediator_trainings        | CASCADE   | Trainings ownership                   |
| students      | notes                     | CASCADE   | Notes ownership                       |
| users         | interventions.assigned_by | SET NULL  | Preserve history                      |
| users         | notes.user_id             | CASCADE   | Notes by deleted user dihapus         |
| instruments   | items                     | CASCADE   | Items are part-of instrument          |
| instruments   | responses.instrument_id   | CASCADE   | Orphaned responses invalid            |
| items         | responses.item_id         | CASCADE   | Orphaned responses invalid            |
| interventions | rewards                   | CASCADE   | Reward tidak exist tanpa intervention |
| factor_scores | rewards.pre/post          | RESTRICT  | Tidak boleh hapus scores yang dirujuk |

**Rationale SET NULL vs CASCADE**:

- SET NULL: Data historis tetap (audit trail).
- CASCADE: Data ownership yang strict (tidak ada orphan data).

---

## 5. Indexes Strategy

### 5.1 Query Patterns

1. **Mediator Dashboard**: "Show all students in cohort X with latest scores"
   - Index: `factor_scores(student_id, admin_cycle)`
2. **Intervention History**: "Show all interventions for student Y"
   - Index: `interventions(student_id)`
3. **OPE Analysis**: "Get all bandit events for student Z in time range"
   - Index: `bandit_events(student_id, ts)`
4. **Resistance Lookup**: "Get latest resistance prediction for student W"
   - Index: `resistance_predictions(student_id, predicted_at DESC)`

### 5.2 Partial Indexes

- `interventions(student_id) WHERE completed_at IS NULL`: Open interventions (hot data).

---

## 6. Temporal Considerations

Semua entitas memiliki `created_at` atau `*_at` timestamps untuk:

- **Audit trail**: Siapa melakukan apa kapan.
- **Temporal queries**: "Intervensi dalam bulan terakhir".
- **Staleness detection**: "Scores lebih dari 72 jam → flag".

---

## 7. JSON/JSONB Usage Rationale

| Tabel                  | Kolom        | Rationale                             |
| ---------------------- | ------------ | ------------------------------------- |
| bandit_events          | context_vec  | Features evolve (4D, 2D, ω, metadata) |
| resistance_predictions | top_features | SHAP values vary per model            |

**Trade-off**:

- ✅ Flexibility untuk ML features.
- ✅ Menghindari CREATE COLUMN untuk setiap feature baru.
- ❌ Kehilangan strong typing dan FK constraints pada nested data.
- ✅ PostgreSQL JSONB memiliki indexes dan query performance baik.

---

## 8. Schema Evolution Plan

| Scenario                        | Strategy                                                  |
| ------------------------------- | --------------------------------------------------------- |
| Instrumen baru (v3.0)           | INSERT into `instruments`; items terpisah                 |
| Faktor model berubah (5-factor) | Re-compute `factor_scores`; raw `responses` tidak berubah |
| Tambah quadrant baru            | ALTER TABLE CHECK constraint; migration script            |
| Tambah feature untuk bandit     | Update `context_vec` JSONB; backward compatible           |

---

## 9. Mapping ERD → Relational Schema

**ERD Entity** → **SQL Table**  
**ERD Relationship** → **Foreign Key**  
**ERD Attribute** → **SQL Column**  
**ERD Cardinality (1:N)** → **FK pada sisi N**  
**ERD Cardinality (1:1)** → **FK + UNIQUE constraint**  
**ERD Weak Entity** → N/A (semua entities independent dengan UUID PK)

---

## 10. Non-Functional Properties

- **Atomicity**: Semua FK constraints enforce via transactions.
- **Consistency**: CHECK constraints + triggers (e.g., `grasping` consistency).
- **Isolation**: PostgreSQL default READ COMMITTED adequate untuk workflow ini.
- **Durability**: PostgreSQL WAL + backup strategy.
- **Scalability**:
  - Sharding by `cohort_id` jika multi-tenant.
  - Read replicas untuk analytics queries.

---

## 11. Kesimpulan

Model data ini:

1. ✅ **3NF** dengan justifikasi denormalisasi terkontrol.
2. ✅ **Event sourcing** untuk `bandit_events` (immutable audit trail).
3. ✅ **Separation of concerns**: Raw data (responses) vs derived analytics (factor_scores, rewards).
4. ✅ **Referential integrity** dengan cascades yang semantically sound.
5. ✅ **Temporal audit trail** untuk semua entitas kunci.
6. ✅ **Extensibility** via JSONB untuk ML features yang evolve.

**Next Steps**:

- Implementasi triggers untuk computed fields (jika diperlukan).
- Data seeding script untuk instrumen v2.0.
- Backup & recovery strategy.
- Monitoring query performance (pg_stat_statements).
