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

## 11. Aljabar Relasional: Operasi Dasar

### 11.1 Tiga Kelompok Operasi Dasar

Aljabar relasional adalah bahasa query prosedural yang terdiri dari operasi-operasi pada relasi. Terdapat **tiga kelompok operasi**:

#### Kelompok 1: Operasi Unary (Set Operations)

**1. Selection (σ)**: Memilih baris yang memenuhi kondisi.

```
σ_{role='mediator'}(users)
→ Semua user dengan role mediator

σ_{omega_ac < 0.60}(factor_scores)
→ Semua factor scores dengan reliability AC rendah
```

**Implementasi SQL**:

```sql
SELECT * FROM users WHERE role = 'mediator';
SELECT * FROM factor_scores WHERE omega_ac < 0.60;
```

**2. Projection (π)**: Memilih kolom tertentu.

```
π_{student_id, ac, ce, ro, ae}(factor_scores)
→ Hanya 4D scores tanpa 2D dan ω

π_{quadrant, assigned_at}(interventions)
→ Hanya quadrant dan timestamp
```

**Implementasi SQL**:

```sql
SELECT student_id, ac, ce, ro, ae FROM factor_scores;
SELECT quadrant, assigned_at FROM interventions;
```

**3. Rename (ρ)**: Mengubah nama relasi atau atribut.

```
ρ_{student_scores(sid, abstract_conceptualization, ...)}(factor_scores)
→ Rename tabel dan kolom untuk clarity
```

#### Kelompok 2: Operasi Binary (Set Operations)

**1. Union (∪)**: Gabungan dua relasi (harus union-compatible).

```
π_{student_id}(σ_{quadrant='CE'}(interventions))
  ∪
π_{student_id}(σ_{quadrant='RO'}(interventions))
→ Students yang pernah terima CE atau RO
```

**Implementasi SQL**:

```sql
SELECT student_id FROM interventions WHERE quadrant = 'CE'
UNION
SELECT student_id FROM interventions WHERE quadrant = 'RO';
```

**2. Difference (−)**: Elemen di relasi pertama tapi tidak di kedua.

```
π_{id}(students) − π_{student_id}(interventions)
→ Students yang belum pernah terima intervention
```

**Implementasi SQL**:

```sql
SELECT id FROM students
EXCEPT
SELECT student_id FROM interventions;
```

**3. Cartesian Product (×)**: Semua kombinasi tuple dari dua relasi.

```
students × cohorts
→ Semua pasangan (student, cohort) [biasanya tidak berguna tanpa join condition]
```

#### Kelompok 3: Operasi Join

**1. Natural Join (⋈)**: Join berdasarkan kolom dengan nama sama.

```
students ⋈ cohorts
→ JOIN ON students.cohort_id = cohorts.id
→ Hasilkan students dengan info cohort
```

**Implementasi SQL**:

```sql
SELECT * FROM students NATURAL JOIN cohorts;
-- Atau eksplisit:
SELECT * FROM students s JOIN cohorts c ON s.cohort_id = c.id;
```

**2. Theta Join (⋈_θ)**: Join dengan kondisi arbitrary.

```
factor_scores ⋈_{fs.student_id = i.student_id AND fs.admin_cycle = i.sequence_index} interventions
→ Match scores dengan interventions pada cycle yang sama
```

**Implementasi SQL**:

```sql
SELECT *
FROM factor_scores fs
JOIN interventions i
  ON fs.student_id = i.student_id
  AND fs.admin_cycle = i.sequence_index;
```

**3. Outer Join (⟕, ⟖, ⟗)**: Include unmatched tuples.

```
students ⟕ interventions
→ LEFT OUTER JOIN: Semua students, even tanpa intervention (NULL)
```

### 11.2 Query Contoh: Domain-Specific

**Q1**: "Siapa students yang sudah 3x consecutive quadrant sama?"

```
Aljabar:
  i1 := interventions
  i2 := ρ_{i2}(interventions)
  i3 := ρ_{i3}(interventions)

  σ_{i1.student_id = i2.student_id = i3.student_id
     AND i1.sequence_index = i2.sequence_index - 1
     AND i2.sequence_index = i3.sequence_index - 1
     AND i1.quadrant = i2.quadrant = i3.quadrant}
  (i1 × i2 × i3)
```

**SQL**:

```sql
SELECT DISTINCT i1.student_id, i1.quadrant
FROM interventions i1
JOIN interventions i2 ON i1.student_id = i2.student_id
  AND i2.sequence_index = i1.sequence_index + 1
  AND i2.quadrant = i1.quadrant
JOIN interventions i3 ON i2.student_id = i3.student_id
  AND i3.sequence_index = i2.sequence_index + 1
  AND i3.quadrant = i2.quadrant;
```

**Q2**: "Students dengan avg ω < 0.60 dan belum pernah terima CE?"

```
Aljabar:
  low_omega := π_{student_id}(σ_{AVG(omega_ac, omega_ce, omega_ro, omega_ae) < 0.60}(factor_scores))
  had_ce := π_{student_id}(σ_{quadrant='CE'}(interventions))

  low_omega − had_ce
```

**SQL**:

```sql
WITH low_omega AS (
  SELECT student_id
  FROM factor_scores
  GROUP BY student_id
  HAVING AVG((omega_ac + omega_ce + omega_ro + omega_ae) / 4.0) < 0.60
),
had_ce AS (
  SELECT DISTINCT student_id FROM interventions WHERE quadrant = 'CE'
)
SELECT * FROM low_omega
EXCEPT
SELECT * FROM had_ce;
```

---

## 12. Query Optimization: Cost Estimation (Part 1)

### 12.1 Query Processing Pipeline

```
SQL Query → Parser → Query Tree → Optimizer → Execution Plan → Executor → Results
                                     ↓
                              Cost Estimator
                             (pilih plan terbaik)
```

### 12.2 Cost Model Fundamentals

**Cost Factors**:

1. **Disk I/O**: Dominant cost (seek + rotational delay + transfer time).
2. **CPU**: Processing cost (hash, sort, comparison).
3. **Memory**: Buffer pool size (affects I/O).
4. **Network**: Distributed queries.

**PostgreSQL Cost Units**:

- `seq_page_cost = 1.0` (read sequential page from disk).
- `random_page_cost = 4.0` (read random page; seeks lebih mahal).
- `cpu_tuple_cost = 0.01` (process one tuple).
- `cpu_operator_cost = 0.0025` (execute operator like `=`, `+`).

### 12.3 Cost Estimation: Sequential Scan

**Query**: `SELECT * FROM responses WHERE admin_cycle = 2;`

**Plan**: Sequential scan (Seq Scan).

**Cost Formula**:

```
Cost = (pages × seq_page_cost) + (tuples × cpu_tuple_cost)
```

**Example**:

- `responses`: 10,800 tuples, 50 pages, 8 KB per page.
- Cost = (50 × 1.0) + (10,800 × 0.01) = **50 + 108 = 158**.

**EXPLAIN Output**:

```sql
EXPLAIN SELECT * FROM responses WHERE admin_cycle = 2;

Seq Scan on responses  (cost=0.00..158.00 rows=2700 width=64)
  Filter: (admin_cycle = 2)
```

Interpretation:

- `cost=0.00..158.00`: Startup cost = 0, total cost = 158.
- `rows=2700`: Estimated 25% selectivity (10,800 / 4 cycles).
- `width=64`: Avg row size 64 bytes.

### 12.4 Cost Estimation: Index Scan

**Index**: `idx_responses_student_cycle ON responses(student_id, admin_cycle)`.

**Query**: `SELECT * FROM responses WHERE student_id = 'uuid-123' AND admin_cycle = 2;`

**Plan**: Index Scan.

**Cost Formula**:

```
Cost = (index_pages × random_page_cost) + (tuples × cpu_tuple_cost) + (heap_pages × random_page_cost)
```

**Example**:

- Index pages: 5 (B-tree height).
- Matching tuples: 27 (one student, one cycle).
- Heap pages: ~3 (tuples scattered).
- Cost = (5 × 4.0) + (27 × 0.01) + (3 × 4.0) = **20 + 0.27 + 12 = 32.27**.

**EXPLAIN Output**:

```sql
EXPLAIN SELECT * FROM responses WHERE student_id = 'uuid-123' AND admin_cycle = 2;

Index Scan using idx_responses_student_cycle on responses  (cost=0.29..32.27 rows=27 width=64)
  Index Cond: ((student_id = 'uuid-123'::uuid) AND (admin_cycle = 2))
```

**Optimizer Decision**: Index scan (32.27) < Seq scan (158) → **Use Index**.

### 12.5 Selectivity Estimation

**Selectivity** = Fraction of tuples yang match predicate.

**Equality Predicate** (`col = value`):

```
Selectivity = 1 / n_distinct(col)
```

Example:

- `admin_cycle` has 4 distinct values (1, 2, 3, 4).
- Selectivity = 1/4 = **0.25**.
- Rows = 10,800 × 0.25 = **2,700**.

**Range Predicate** (`col > value`):

```
Selectivity = (max(col) - value) / (max(col) - min(col))
```

Example:

- `SELECT * FROM factor_scores WHERE ac > 0.5`.
- Assume `ac` ∈ [-2.0, 2.0] (z-scores).
- Selectivity = (2.0 - 0.5) / (2.0 - (-2.0)) = 1.5 / 4.0 = **0.375**.

**Conjunction** (`A AND B`):

```
Selectivity(A AND B) = Selectivity(A) × Selectivity(B)  [if independent]
```

Example:

- `WHERE quadrant = 'CE' AND admin_cycle = 2`.
- Selectivity = (1/4) × (1/4) = **0.0625**.

### 12.6 Histogram-Based Estimation

PostgreSQL maintains **histograms** (via `ANALYZE`) untuk columns.

**Most Common Values (MCV)**:

```sql
SELECT attname, most_common_vals, most_common_freqs
FROM pg_stats
WHERE tablename = 'interventions' AND attname = 'quadrant';

most_common_vals  | {CE, RO, AC, AE}
most_common_freqs | {0.28, 0.24, 0.26, 0.22}
```

**Histogram Buckets** (for continuous data):

```sql
SELECT attname, histogram_bounds
FROM pg_stats
WHERE tablename = 'factor_scores' AND attname = 'ac';

histogram_bounds | {-2.1, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0}
```

**Range Query** (`ac > 0.5`):

- Identify bucket: [0.5, 1.0].
- Interpolate: Assume uniform distribution within bucket.
- Selectivity ≈ 0.375 (matches previous calculation).

---

## 13. Query Optimization: Cost Estimation (Part 2)

### 13.1 Join Cost Estimation

**Join Methods**:

1. **Nested Loop Join**: For each tuple in R, scan S.
2. **Hash Join**: Build hash table on R, probe with S.
3. **Merge Join**: Sort R and S, merge.

#### 13.1.1 Nested Loop Join

**Query**:

```sql
SELECT * FROM students s JOIN cohorts c ON s.cohort_id = c.id;
```

**Cost Formula**:

```
Cost = Cost(scan R) + |R| × Cost(scan S)
```

**Example**:

- `students` (R): 100 tuples, 5 pages.
- `cohorts` (S): 10 tuples, 1 page.
- Cost = (5 × 1.0) + (100 × 1 × 1.0) = **5 + 100 = 105**.

**With Index on S** (cohorts.id):

```
Cost = Cost(scan R) + |R| × Cost(index lookup S)
Cost = 5 + (100 × 4.0) = 5 + 400 = **405** [worse! Index lookup lebih mahal daripada seq scan untuk small table]
```

**Optimizer Decision**: Nested loop with seq scan on small table.

#### 13.1.2 Hash Join

**Steps**:

1. Build hash table dari smaller table (cohorts).
2. Probe dengan larger table (students).

**Cost Formula**:

```
Cost = Cost(scan R) + Cost(build hash) + Cost(scan S) + Cost(probe hash)
Cost ≈ 3 × (|R_pages| + |S_pages|)  [rule of thumb]
```

**Example**:

- Cost = 3 × (5 + 1) = **18**.

**Memory Requirement**:

- Hash table size: `|R| × row_size × 1.2` (overhead).
- Cohorts: 10 × 64 bytes × 1.2 = **768 bytes** (fits in memory).

**EXPLAIN Output**:

```sql
EXPLAIN SELECT * FROM students s JOIN cohorts c ON s.cohort_id = c.id;

Hash Join  (cost=1.15..18.35 rows=100 width=128)
  Hash Cond: (s.cohort_id = c.id)
  ->  Seq Scan on students s  (cost=0.00..5.00 rows=100 width=64)
  ->  Hash  (cost=1.10..1.10 rows=10 width=64)
        ->  Seq Scan on cohorts c  (cost=0.00..1.10 rows=10 width=64)
```

**Optimizer Decision**: Hash join (18.35) < Nested loop (105) → **Use Hash Join**.

#### 13.1.3 Merge Join

**Precondition**: Both inputs sorted on join key.

**Steps**:

1. Sort R on `cohort_id` (if not already).
2. Sort S on `id` (if not already).
3. Merge (linear scan).

**Cost Formula**:

```
Cost = Cost(sort R) + Cost(sort S) + Cost(merge)
Cost(sort) ≈ |pages| × log2(|pages|) × 2  [external merge sort]
Cost(merge) = |R_pages| + |S_pages|
```

**Example**:

- Sort students: 5 × log2(5) × 2 ≈ 5 × 2.32 × 2 = **23.2**.
- Sort cohorts: 1 × log2(1) × 2 = **0** (already small).
- Merge: 5 + 1 = **6**.
- Total: 23.2 + 0 + 6 = **29.2**.

**If Index Exists** (`cohorts.id PRIMARY KEY` → already sorted):

- Skip sort cohorts.
- Sort students only: **29.2**.

**Optimizer Decision**: Hash join (18.35) < Merge join (29.2) → **Use Hash Join** (unless inputs already sorted).

### 13.2 Multi-Join Optimization

**Query**:

```sql
SELECT s.id, i.quadrant, r.composite_reward
FROM students s
JOIN interventions i ON s.id = i.student_id
JOIN rewards r ON i.id = r.intervention_id
WHERE s.cohort_id = 'cohort-2025-A';
```

**Join Order Possibilities**:

1. `(students ⋈ interventions) ⋈ rewards`.
2. `(students ⋈ rewards) ⋈ interventions` [invalid: no direct FK].
3. `(interventions ⋈ rewards) ⋈ students`.

**Cost Comparison** (simplified):

| Join Order  | Intermediate Size                       | Total Cost |
| ----------- | --------------------------------------- | ---------- |
| (S ⋈ I) ⋈ R | Small (filtered students) → ~20 tuples  | **Low**    |
| (I ⋈ R) ⋈ S | Large (all interventions) → ~400 tuples | **High**   |

**Optimizer Decision**:

- Apply selection (`cohort_id = '...'`) **early** (push-down).
- Join students (filtered) ⋈ interventions **first**.
- Join with rewards **last**.

**Dynamic Programming** (PostgreSQL optimizer):

- Enumerate all valid join orders.
- Compute cost for each.
- Pick minimum cost plan.
- Complexity: O(3^n) for n tables (pruned via heuristics).

### 13.3 Query Rewriting: Subquery Optimization

**Original**:

```sql
SELECT * FROM students
WHERE id IN (SELECT student_id FROM interventions WHERE quadrant = 'CE');
```

**Rewritten** (by optimizer):

```sql
SELECT DISTINCT s.*
FROM students s
JOIN interventions i ON s.id = i.student_id
WHERE i.quadrant = 'CE';
```

**Why?** Join typically faster than nested subquery (correlated subquery = O(n²), join = O(n log n)).

**Correlated Subquery** (avoid!):

```sql
SELECT * FROM students s
WHERE (SELECT COUNT(*) FROM interventions i WHERE i.student_id = s.id) > 3;
```

**Better** (join + group by):

```sql
SELECT s.*
FROM students s
JOIN interventions i ON s.id = i.student_id
GROUP BY s.id
HAVING COUNT(*) > 3;
```

### 13.4 Index Selection Impact

**Scenario**: `SELECT * FROM responses WHERE student_id = 'uuid-123';`

**Index Options**:

1. `idx_responses_student` (student_id only).
2. `idx_responses_student_cycle` (student_id, admin_cycle).
3. No index (seq scan).

**Cost Comparison**:

| Method   | Cost | Notes                            |
| -------- | ---- | -------------------------------- |
| Seq Scan | 158  | Scan all tuples                  |
| Index #1 | 35   | Single-column B-tree             |
| Index #2 | 32   | Composite index (more selective) |

**Optimizer Choice**: Index #2 (lowest cost).

**Covering Index** (index-only scan):

```sql
CREATE INDEX idx_responses_covering ON responses(student_id, admin_cycle, raw_value);

SELECT student_id, admin_cycle, raw_value
FROM responses
WHERE student_id = 'uuid-123';
```

**Benefit**: No heap fetch (all data in index) → Cost reduced by ~30%.

---

## 14. Manajemen Transaksi

### 14.1 Konsep ACID

**Atomicity**: Transaksi all-or-nothing.

```sql
BEGIN;
  INSERT INTO interventions (...) VALUES (...);
  INSERT INTO bandit_events (...) VALUES (...);
  UPDATE factor_scores SET ... WHERE ...;
COMMIT;  -- Semua sukses
-- Atau:
ROLLBACK;  -- Semua dibatalkan jika error
```

**Consistency**: Transaksi membawa DB dari state konsisten → state konsisten.

```sql
-- Constraint: interventions.student_id harus exist di students.id
BEGIN;
  INSERT INTO interventions (student_id, ...)
  VALUES ('non-existent-uuid', ...);
  -- FK constraint violation → ROLLBACK otomatis
COMMIT;  -- Gagal, DB tetap konsisten
```

**Isolation**: Transaksi tidak saling interfere.

```sql
-- Transaction T1:
BEGIN;
SELECT omega_ac FROM factor_scores WHERE student_id = 'uuid-1';  -- 0.75
-- ... computation ...
COMMIT;

-- Transaction T2 (concurrent):
BEGIN;
UPDATE factor_scores SET omega_ac = 0.60 WHERE student_id = 'uuid-1';
COMMIT;

-- T1 harus tetap lihat 0.75 (isolation), bukan 0.60.
```

**Durability**: Committed changes persist (survive crash).

```sql
BEGIN;
  INSERT INTO rewards (...) VALUES (...);
COMMIT;  -- Dijamin disimpan ke disk (WAL).

-- Server crash → Data tetap ada setelah restart.
```

### 14.2 Isolation Levels (ANSI SQL)

| Level            | Dirty Read | Non-Repeatable Read | Phantom Read |
| ---------------- | ---------- | ------------------- | ------------ |
| Read Uncommitted | ✓          | ✓                   | ✓            |
| Read Committed   | ✗          | ✓                   | ✓            |
| Repeatable Read  | ✗          | ✗                   | ✓            |
| Serializable     | ✗          | ✗                   | ✗            |

**PostgreSQL Default**: **Read Committed**.

**Use Case: Kolb-FCR Platform**:

- **Mediator dashboard**: Read Committed (cukup untuk OLTP).
- **OPE batch job**: Serializable (ensure snapshot consistency).

```sql
-- Batch job:
BEGIN ISOLATION LEVEL SERIALIZABLE;
  SELECT ... FROM bandit_events WHERE ...;  -- Snapshot at T0
  -- ... computation ...
  INSERT INTO ope_results (...) VALUES (...);
COMMIT;
```

### 14.3 Write-Ahead Logging (WAL)

**Principle**: Log changes **before** modifying data pages.

**Steps**:

1. Transaction writes: `UPDATE factor_scores SET ac = 1.2 WHERE id = 'uuid-1'`.
2. PostgreSQL writes WAL record: `<LSN=100, UPDATE, table=factor_scores, id=uuid-1, old=1.0, new=1.2>`.
3. WAL flushed to disk (fsync).
4. COMMIT returned to client.
5. Data page modified in memory (async write to disk).

**Benefits**:

- **Durability**: WAL on disk → can replay after crash.
- **Performance**: Sequential writes (WAL) faster than random writes (data pages).

**Checkpoint**: Periodically flush dirty pages to disk.

```sql
CHECKPOINT;  -- Force flush (admin command)
```

### 14.4 Transaction Log Anatomy

**WAL Record**:

```
<LSN=12345, XID=678, Type=INSERT, Table=interventions,
 Data={student_id: uuid-1, quadrant: CE, assigned_at: 2025-11-07 20:00:00}>
```

**Fields**:

- **LSN** (Log Sequence Number): Unique position in WAL.
- **XID** (Transaction ID): Which transaction.
- **Type**: INSERT/UPDATE/DELETE/COMMIT/ABORT.
- **Data**: Old/new values (for undo/redo).

**Recovery Process** (after crash):

1. Read WAL from last checkpoint.
2. **Redo**: Replay committed transactions.
3. **Undo**: Rollback uncommitted transactions.

---

## 15. Penjadwalan, Locking, dan Konkurensi

### 15.1 Conflict Serializability

**Serial Schedule**: T1 → T2 (no overlap).

```
T1: R(A), W(A), COMMIT
T2: R(B), W(B), COMMIT
```

**Concurrent Schedule** (conflict-serializable jika equivalent to some serial schedule):

```
T1: R(A)
T2:       R(B)
T1: W(A)
T2:       W(B)
T1: COMMIT
T2:       COMMIT
```

**Precedence Graph**:

- Nodes: T1, T2.
- Edges: T1 → T2 jika T1 conflicts dengan T2 (R-W, W-R, or W-W on same item).
- Serializability: **Acyclic** graph.

**Example Conflict**:

```
T1: R(A)
T2: W(A)  -- Conflict! T1 reads before T2 writes → T1 must come first.
```

### 15.2 Locking Protocols

#### 15.2.1 Two-Phase Locking (2PL)

**Rules**:

1. **Growing Phase**: Acquire locks only.
2. **Shrinking Phase**: Release locks only.

**Guarantee**: Conflict serializability.

**Example**:

```
T1:
  LOCK(A)           -- Growing
  R(A)
  LOCK(B)           -- Still growing
  W(B)
  UNLOCK(A)         -- Shrinking begins
  UNLOCK(B)
  COMMIT
```

**Strict 2PL**: Release locks only **at COMMIT** (avoid cascading aborts).

#### 15.2.2 Lock Types

**Shared Lock (S)**: Read-only. Multiple transactions can hold S-lock simultaneously.

```sql
SELECT * FROM factor_scores WHERE student_id = 'uuid-1';
-- PostgreSQL acquires S-lock on matching rows (implicit).
```

**Exclusive Lock (X)**: Write. Only one transaction can hold X-lock.

```sql
UPDATE factor_scores SET ac = 1.2 WHERE student_id = 'uuid-1';
-- PostgreSQL acquires X-lock on matching rows.
```

**Lock Compatibility Matrix**:

|       | S   | X   |
| ----- | --- | --- |
| **S** | ✓   | ✗   |
| **X** | ✗   | ✗   |

#### 15.2.3 PostgreSQL Row-Level Locking

**Explicit Locking**:

```sql
BEGIN;
SELECT * FROM interventions WHERE student_id = 'uuid-1' FOR UPDATE;
-- Acquires X-lock on rows → blocks other transactions from reading (with FOR UPDATE) or writing.
-- ... logic ...
UPDATE interventions SET completed_at = now() WHERE ...;
COMMIT;  -- Release locks
```

**Lock Modes**:

- `FOR UPDATE`: X-lock (strongest).
- `FOR NO KEY UPDATE`: X-lock (allows concurrent FK checks).
- `FOR SHARE`: S-lock (allows concurrent reads).
- `FOR KEY SHARE`: Weak S-lock (allows concurrent updates on non-key columns).

**Use Case**:

```sql
-- Mediator assigns intervention (prevent double-assignment):
BEGIN;
SELECT * FROM students WHERE id = 'uuid-1' FOR UPDATE;
-- Check if intervention already open:
SELECT COUNT(*) FROM interventions WHERE student_id = 'uuid-1' AND completed_at IS NULL;
-- If 0, proceed:
INSERT INTO interventions (...) VALUES (...);
COMMIT;
```

### 15.3 Deadlock

**Definition**: Circular wait for locks.

**Example**:

```
T1: LOCK(A)
T2: LOCK(B)
T1: LOCK(B)  -- Wait for T2 to release B
T2: LOCK(A)  -- Wait for T1 to release A
→ Deadlock!
```

**Deadlock Detection** (PostgreSQL):

- **Timeout**: `deadlock_timeout = 1s` (default).
- After timeout, check for cycle in wait-for graph.
- **Victim Selection**: Abort transaction with least work done (rollback cost).

**Deadlock Resolution**:

```
ERROR:  deadlock detected
DETAIL:  Process 1234 waits for ShareLock on transaction 5678;
         blocked by process 5678.
         Process 5678 waits for ShareLock on transaction 1234;
         blocked by process 1234.
HINT:  See server log for query details.
```

**Victim**: T2 aborted → T1 proceeds.

**Deadlock Prevention Strategies**:

1. **Lock Ordering**: Always acquire locks in same order.

   ```sql
   -- Always lock students before interventions:
   BEGIN;
   SELECT * FROM students WHERE id = 'uuid-1' FOR UPDATE;
   SELECT * FROM interventions WHERE student_id = 'uuid-1' FOR UPDATE;
   COMMIT;
   ```

2. **Timeout**: Set statement timeout.

   ```sql
   SET statement_timeout = '5s';
   ```

3. **Retry Logic** (application-level):
   ```python
   for attempt in range(3):
       try:
           execute_transaction()
           break
       except DeadlockDetected:
           time.sleep(0.1 * 2**attempt)  # Exponential backoff
   ```

### 15.4 Multiversion Concurrency Control (MVCC)

**PostgreSQL Implementation**:

- Each row has multiple versions (tagged with XID).
- Readers see snapshot (consistent view) without blocking writers.
- Writers create new version without overwriting old (until vacuum).

**Example**:

```
Initial: factor_scores(student_id=uuid-1, ac=1.0) [XID=100]

T1 (XID=200):
  UPDATE factor_scores SET ac = 1.2 WHERE student_id = 'uuid-1';
  -- New version: (student_id=uuid-1, ac=1.2) [XID=200, xmin=200, xmax=∞]
  -- Old version: (student_id=uuid-1, ac=1.0) [XID=100, xmax=200]

T2 (XID=201, concurrent):
  SELECT ac FROM factor_scores WHERE student_id = 'uuid-1';
  -- Sees old version (1.0) if T2 started before T1 committed.
  -- Sees new version (1.2) if T2 started after T1 committed.
```

**Benefits**:

- **No Read Locks**: Readers don't block writers, writers don't block readers.
- **Snapshot Isolation**: Consistent view of DB at transaction start.

**Trade-off**:

- **Bloat**: Old versions accumulate → need `VACUUM`.
- **Overhead**: Tuple visibility checks (xmin/xmax comparison).

---

## 16. Recovery dan Backup Database

### 16.1 Failure Types

1. **Transaction Failure**: Logic error, constraint violation → ROLLBACK.
2. **System Crash**: Power outage, OS crash → need REDO/UNDO from WAL.
3. **Disk Failure**: Hardware failure → need backup restore.

### 16.2 Recovery Mechanisms

#### 16.2.1 ARIES Algorithm (Simplified)

**Phases**:

1. **Analysis**: Scan WAL to identify dirty pages & uncommitted transactions.
2. **Redo**: Replay all operations (committed or not) from last checkpoint.
3. **Undo**: Rollback uncommitted transactions.

**PostgreSQL Recovery**:

```
1. Server crashed at LSN=5000.
2. Last checkpoint at LSN=3000.
3. Scan WAL from 3000 to 5000:
   - T1 (XID=100): INSERT at LSN=3100, COMMIT at LSN=4000 → REDO.
   - T2 (XID=101): UPDATE at LSN=3500, no COMMIT → UNDO.
4. Redo:
   - Re-apply INSERT from T1 (idempotent).
5. Undo:
   - Rollback UPDATE from T2 (compensating log record).
6. Database consistent.
```

#### 16.2.2 Point-in-Time Recovery (PITR)

**Use Case**: "Oops, I dropped interventions table at 10:00 AM. Restore to 9:59 AM."

**Steps**:

1. **Base Backup**: Full backup at 00:00 (daily).

   ```bash
   pg_basebackup -D /backup/base -Ft -z -P
   ```

2. **Continuous WAL Archiving**:

   ```sql
   -- postgresql.conf:
   wal_level = replica
   archive_mode = on
   archive_command = 'cp %p /backup/wal/%f'
   ```

3. **Restore** to 09:59:

   ```bash
   # Stop server
   pg_ctl stop

   # Restore base backup
   rm -rf /data/*
   tar -xzf /backup/base/base.tar.gz -C /data/

   # Create recovery.signal
   touch /data/recovery.signal

   # Configure recovery target
   echo "recovery_target_time = '2025-11-07 09:59:00'" >> /data/postgresql.auto.conf

   # Start server (enters recovery mode)
   pg_ctl start
   # Server replays WAL until 09:59, then enters read-only mode.

   # Promote to normal operation
   pg_ctl promote
   ```

### 16.3 Backup Strategies

#### 16.3.1 Logical Backup (pg_dump)

**Full Database**:

```bash
pg_dump -U app -h localhost kolb > kolb_backup_2025-11-07.sql
```

**Single Table**:

```bash
pg_dump -U app -h localhost -t bandit_events kolb > bandit_events_backup.sql
```

**Restore**:

```bash
psql -U app -h localhost kolb < kolb_backup_2025-11-07.sql
```

**Pros**:

- Human-readable SQL.
- Portable across PostgreSQL versions.

**Cons**:

- Slow for large databases (serialize all data).
- Not suitable for PITR.

#### 16.3.2 Physical Backup (pg_basebackup)

**Backup**:

```bash
pg_basebackup -D /backup/physical -Fp -Xs -P
```

**Restore**: Copy files to data directory, start server.

**Pros**:

- Fast (file-level copy).
- Supports PITR (with WAL archiving).

**Cons**:

- Binary format (not human-readable).
- Version-specific.

#### 16.3.3 Backup Schedule (Production)

| Type          | Frequency   | Retention | Tool                  |
| ------------- | ----------- | --------- | --------------------- |
| Full Physical | Daily 00:00 | 7 days    | pg_basebackup + cron  |
| WAL Archive   | Continuous  | 7 days    | archive_command       |
| Logical Dump  | Weekly      | 4 weeks   | pg_dump               |
| Schema-only   | After DDL   | Forever   | pg_dump --schema-only |

**Disaster Recovery Plan**:

1. **RTO** (Recovery Time Objective): <1 hour.
2. **RPO** (Recovery Point Objective): <5 minutes (with WAL).

### 16.4 Replication (HA & DR)

**Streaming Replication**:

```
Primary ──WAL stream──> Standby (read-only replica)
```

**Setup** (postgresql.conf on primary):

```sql
wal_level = replica
max_wal_senders = 3
```

**Setup** (standby):

```bash
pg_basebackup -h primary -D /data -U replicator -P -R
# -R creates standby.signal + replication config
pg_ctl start
```

**Use Case**:

- **Read Scaling**: OPE queries hit standby.
- **Failover**: Promote standby if primary fails.

---

## 17. Arsitektur Sistem Basis Data

### 17.1 Layered Architecture (PostgreSQL)

```
┌─────────────────────────────────────────┐
│  Application Layer (API, Web)           │
└───────────────┬─────────────────────────┘
                │ SQL over TCP/IP
┌───────────────▼─────────────────────────┐
│  Client Interface (libpq, JDBC, psycopg)│
└───────────────┬─────────────────────────┘
                │
┌───────────────▼─────────────────────────┐
│  SQL Parser & Rewriter                  │  ← Parse SQL, check syntax
│  (Query Processor)                      │
└───────────────┬─────────────────────────┘
                │
┌───────────────▼─────────────────────────┐
│  Query Optimizer (Planner)              │  ← Generate execution plan
│  - Cost Estimator                       │
│  - Plan Enumeration                     │
└───────────────┬─────────────────────────┘
                │
┌───────────────▼─────────────────────────┐
│  Executor                               │  ← Execute plan
│  - Scan, Join, Aggregate, Sort         │
└───────────────┬─────────────────────────┘
                │
┌───────────────▼─────────────────────────┐
│  Access Methods                         │  ← Index scan, seq scan
│  - Heap, B-tree, Hash, GiST, GIN       │
└───────────────┬─────────────────────────┘
                │
┌───────────────▼─────────────────────────┐
│  Buffer Manager                         │  ← Cache data pages
│  - LRU eviction, pin/unpin             │
└───────────────┬─────────────────────────┘
                │
┌───────────────▼─────────────────────────┐
│  Lock Manager                           │  ← 2PL, deadlock detection
│  - Lock table, wait-for graph          │
└───────────────┬─────────────────────────┘
                │
┌───────────────▼─────────────────────────┐
│  Transaction Manager                    │  ← ACID, MVCC, WAL
│  - XID assignment, commit/abort        │
└───────────────┬─────────────────────────┘
                │
┌───────────────▼─────────────────────────┐
│  Storage Manager                        │  ← Disk I/O
│  - File layout, page format            │
└───────────────┬─────────────────────────┘
                │
┌───────────────▼─────────────────────────┐
│  OS / Filesystem (ext4, ZFS)            │
└─────────────────────────────────────────┘
```

### 17.2 Process Model

**PostgreSQL** (multi-process):

```
postmaster (main process)
  ├─ Backend Process 1 (client connection 1)
  ├─ Backend Process 2 (client connection 2)
  ├─ ...
  ├─ Autovacuum Worker
  ├─ WAL Writer
  ├─ Checkpointer
  └─ Stats Collector
```

**Isolation**: Each backend process has own memory space (no shared state except shared buffers).

**Trade-off**:

- Pro: Crash in one backend doesn't affect others.
- Con: IPC overhead (vs multi-threaded DBMS).

### 17.3 Memory Architecture

```
┌────────────────────────────────────────┐
│  Shared Memory                         │
│  ┌──────────────────────────────────┐ │
│  │ Shared Buffers (cache)           │ │  ← Default 128MB (tunable)
│  │ - Data pages, index pages        │ │
│  └──────────────────────────────────┘ │
│  ┌──────────────────────────────────┐ │
│  │ WAL Buffers                      │ │  ← Default 16MB
│  └──────────────────────────────────┘ │
│  ┌──────────────────────────────────┐ │
│  │ Lock Tables                      │ │
│  └──────────────────────────────────┘ │
└────────────────────────────────────────┘
┌────────────────────────────────────────┐
│  Per-Backend Memory                    │
│  ┌──────────────────────────────────┐ │
│  │ Work Mem (sort, hash join)       │ │  ← Default 4MB per operation
│  └──────────────────────────────────┘ │
│  ┌──────────────────────────────────┐ │
│  │ Maintenance Work Mem (vacuum)    │ │  ← Default 64MB
│  └──────────────────────────────────┘ │
└────────────────────────────────────────┘
```

**Tuning** (for Kolb-FCR Platform, 8GB RAM server):

```sql
-- postgresql.conf:
shared_buffers = 2GB                -- 25% of RAM
effective_cache_size = 6GB          -- 75% of RAM (hint for optimizer)
work_mem = 16MB                     -- For complex joins
maintenance_work_mem = 512MB        -- For CREATE INDEX, VACUUM
```

### 17.4 Disk Layout

**Data Directory** (`/var/lib/postgresql/15/main/`):

```
base/               ← Database files (one subdirectory per DB)
  └─ 16384/         ← OID of 'kolb' database
      ├─ 16385      ← File for 'students' table (8KB pages)
      ├─ 16386      ← File for 'responses' table
      └─ ...
global/             ← Cluster-wide tables (pg_database, etc.)
pg_wal/             ← WAL files (16MB segments)
  ├─ 000000010000000000000001
  ├─ 000000010000000000000002
  └─ ...
pg_xact/            ← Transaction status (CLOG)
pg_stat/            ← Statistics collector data
```

**Page Format** (8KB block):

```
┌─────────────────────────────────────────┐
│ Page Header (24 bytes)                  │
│  - LSN, checksums, free space pointers  │
├─────────────────────────────────────────┤
│ Item Pointers (4 bytes each)            │  ← Offsets to tuples
├─────────────────────────────────────────┤
│ Free Space                              │
├─────────────────────────────────────────┤
│ Tuple 1 (xmin, xmax, data)              │
│ Tuple 2 (xmin, xmax, data)              │
│ ...                                     │
└─────────────────────────────────────────┘
```

### 17.5 Distributed Architecture (Future: Multi-Cohort Scale)

**Current** (Single-node PostgreSQL):

```
API ──> PostgreSQL (Single Instance)
```

**Scale-Out** (Sharding by Cohort):

```
API ──> PgBouncer (Connection Pool)
         ├─> Shard 1 (Cohorts A-M)
         ├─> Shard 2 (Cohorts N-Z)
         └─> Coordinator (metadata)
```

**Partitioning Strategy**:

```sql
-- Declarative partitioning (PostgreSQL 10+):
CREATE TABLE students (
  id UUID PRIMARY KEY,
  cohort_id UUID NOT NULL,
  ...
) PARTITION BY HASH (cohort_id);

CREATE TABLE students_p0 PARTITION OF students FOR VALUES WITH (MODULUS 4, REMAINDER 0);
CREATE TABLE students_p1 PARTITION OF students FOR VALUES WITH (MODULUS 4, REMAINDER 1);
CREATE TABLE students_p2 PARTITION OF students FOR VALUES WITH (MODULUS 4, REMAINDER 2);
CREATE TABLE students_p3 PARTITION OF students FOR VALUES WITH (MODULUS 4, REMAINDER 3);
```

**Benefits**:

- **Parallelism**: Queries hit multiple partitions concurrently.
- **Maintenance**: VACUUM per partition (faster).
- **Scalability**: Add partitions for new cohorts.

---

## 18. Kesimpulan & Implementasi Checklist

Model data dan arsitektur sistem ini:

1. ✅ **ERD Konseptual & Logis** (Section 1–2): Entitas, relasi, kardinalitas dengan Crow's Foot notation.
2. ✅ **Normalisasi hingga 3NF** (Section 3): Analisis FD, justifikasi denormalisasi terkontrol.
3. ✅ **Referential Integrity** (Section 4): ON DELETE CASCADE/SET NULL dengan rasional.
4. ✅ **Aljabar Relasional** (Section 11): Tiga kelompok operasi dasar (selection, projection, join, etc.).
5. ✅ **Basic Query** (Section 11): Query contoh domain-specific dengan SQL & aljabar.
6. ✅ **Cost Estimation (Part 1)** (Section 12): Sequential scan, index scan, selectivity, histograms.
7. ✅ **Cost Estimation (Part 2)** (Section 13): Join cost (nested loop, hash, merge), multi-join optimization.
8. ✅ **Manajemen Transaksi** (Section 14): ACID, isolation levels, WAL, transaction log.
9. ✅ **Locking & Konkurensi** (Section 15): 2PL, lock types, row-level locking, MVCC.
10. ✅ **Deadlock** (Section 15.3): Detection, resolution, prevention strategies.
11. ✅ **Recovery & Backup** (Section 16): ARIES, PITR, pg_dump, pg_basebackup, replication.
12. ✅ **Arsitektur SBD** (Section 17): Layered architecture, process model, memory, disk layout, distributed.

**Checklist Implementasi**:

- [ ] Apply schema: `psql -U app kolb < db/schema.sql`.
- [ ] Create indexes: Verify `idx_responses_student_cycle`, etc.
- [ ] Configure WAL archiving: `archive_mode = on`.
- [ ] Schedule daily backup: `pg_basebackup` via cron.
- [ ] Set isolation level: `BEGIN ISOLATION LEVEL READ COMMITTED;` (default).
- [ ] Monitor locks: Query `pg_locks` untuk detect contention.
- [ ] Tune memory: Adjust `shared_buffers`, `work_mem` per workload.
- [ ] VACUUM schedule: Autovacuum tuning (`autovacuum_naptime = 1min`).
- [ ] Replication setup: Standby untuk HA (if production).
- [ ] Query performance: `EXPLAIN ANALYZE` untuk critical queries, optimize via indexes.

**Dokumentasi Cross-References**:

- **DFD** (Data_Flow_Diagram.md): Bagaimana data mengalir melalui proses query & update.
- **State Machine** (State_Machine_Diagram.md): Bagaimana transactions map to state transitions.
- **HCI** (Mental_Model_HCI.md): Bagaimana UI query database (read-heavy vs write-heavy).
- **Evidence** (Evidence_Base.md): Justifikasi measurement model yang inform schema design.

---

**Referensi Akademik**:

- Silberschatz, A., Korth, H. F., & Sudarshan, S. (2019). _Database System Concepts_ (7th ed.). McGraw-Hill.
- Ramakrishnan, R., & Gehrke, J. (2003). _Database Management Systems_ (3rd ed.). McGraw-Hill.
- PostgreSQL Documentation (2024). _PostgreSQL 15 Official Documentation_. https://www.postgresql.org/docs/15/
- Garcia-Molina, H., Ullman, J. D., & Widom, J. (2008). _Database Systems: The Complete Book_ (2nd ed.). Pearson.
- Hellerstein, J. M., & Stonebraker, M. (2005). _Readings in Database Systems_ (4th ed.). MIT Press.
