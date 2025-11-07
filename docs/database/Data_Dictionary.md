# Data Dictionary: Comprehensive Table & Column Specifications

## Abstrak

Kamus data ini mendokumentasikan seluruh entitas, atribut, domain values, constraints, dan data lineage dalam Kolb-FCR Mediator Platform. Dokumen ini berfungsi sebagai single source of truth untuk data semantics yang digunakan oleh developers, data analysts, mediators, dan researchers.

**Hubungan dengan Dokumen Lain**:
- **Data_Model_ERD.md**: Struktur relasional, normalisasi, dan query optimization.
- **Data_Flow_Diagram.md**: Bagaimana data mengalir melalui proses transformasi.
- **State_Machine_Diagram.md**: Lifecycle states untuk entitas kunci (interventions, students).
- **schema.sql**: Implementasi DDL (CREATE TABLE, constraints, indexes).

---

## 1. Tabel: `users`

**Purpose**: Actors dalam sistem (mediators, admins). Mendukung role-based access control (RBAC).

| Column | Type | Constraints | Domain Values | Rationale |
|--------|------|-------------|---------------|-----------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Valid UUID v4 | Universal unique identifier, compatible with distributed systems. |
| `google_id` | TEXT | UNIQUE, NOT NULL | Google OAuth subject ID (e.g., "1234567890") | External identity provider; enables SSO without password management. |
| `email` | TEXT | UNIQUE, NOT NULL | Valid email format (RFC 5322) | Primary contact & login identifier; validated by Google OAuth. |
| `name` | TEXT | NOT NULL | Non-empty string (1-255 chars) | Display name from Google profile; used in UI & audit logs. |
| `role` | TEXT | NOT NULL, CHECK (role IN ('admin', 'mediator')) | `admin`, `mediator` | Access control: admin (full CRUD), mediator (read students, assign interventions). |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | Audit trail: when user first authenticated. |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | Tracks profile updates (name, role changes). |

**Data Lineage**: Sourced from Google OAuth API (`/oauth2/v2/userinfo`). Email & name synced on each login.

**Quality Rules**:
- ✅ **Uniqueness**: No duplicate `google_id` or `email`.
- ✅ **Referential Integrity**: All `interventions.mediator_id` and `notes.user_id` must reference valid `users.id`.
- ⚠️ **Stale Data**: If user's Google profile changes, `name` may become stale until next login (acceptable latency).

---

## 2. Tabel: `cohorts`

**Purpose**: Grouping students by academic term/program. Enables multi-tenancy & cohort-level analytics.

| Column | Type | Constraints | Domain Values | Rationale |
|--------|------|-------------|---------------|-----------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Valid UUID v4 | Partition key for future sharding by cohort. |
| `name` | TEXT | UNIQUE, NOT NULL | Human-readable identifier (e.g., "2025-TA-Informatika") | Display in UI, reports; must be unique across institution. |
| `start_date` | DATE | NOT NULL | Valid ISO 8601 date | Program start; used for temporal queries (e.g., students active in Q1). |
| `end_date` | DATE | NULL | Valid ISO 8601 date or NULL (ongoing) | Program end; NULL indicates active cohort. |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | Audit trail: when cohort was created by admin. |

**Data Lineage**: Manually created by admins via UI (`/cohorts/create`). Start/end dates from academic calendar.

**Quality Rules**:
- ✅ **Temporal Validity**: If `end_date` NOT NULL, must satisfy `end_date >= start_date`.
- ✅ **Active Cohorts**: Use query `SELECT * FROM cohorts WHERE end_date IS NULL OR end_date >= CURRENT_DATE` for filtering.
- ⚠️ **Cascading Deletes**: Deleting cohort cascades to students (destructive; recommend soft-delete pattern in future).

---

## 3. Tabel: `students`

**Purpose**: Learners enrolled in cohorts. Core entity for assessments, interventions, and outcomes.

| Column | Type | Constraints | Domain Values | Rationale |
|--------|------|-------------|---------------|-----------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Valid UUID v4 | Primary identifier for foreign keys (responses, factor_scores, interventions). |
| `cohort_id` | UUID | FOREIGN KEY REFERENCES cohorts(id) ON DELETE CASCADE, NOT NULL | Must exist in `cohorts` | Cohort membership; cascade ensures no orphan students. |
| `name` | TEXT | NOT NULL | Non-empty string (1-255 chars) | Student name for display in UI, reports. |
| `nim` | TEXT | UNIQUE, NOT NULL | Student ID number (institution-specific format) | Unique identifier across institution; used for external integration (SIS). |
| `email` | TEXT | NULL | Valid email format (RFC 5322) or NULL | Optional contact; used for notifications (future). |
| `enrolled_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | Enrollment date; affects eligibility for interventions (e.g., min 2 weeks enrolled). |
| `graduation_date` | DATE | NULL | Valid ISO 8601 date or NULL (not graduated) | Program completion; NULL indicates active student. |
| `last_admin_cycle` | INTEGER | NOT NULL, DEFAULT 0, CHECK (last_admin_cycle >= 0 AND last_admin_cycle <= 10) | 0–10 | Tracks assessment cycles completed; max 10 per program. |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | Audit trail: when student was added to system. |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | Tracks changes to metadata (name, graduation_date). |

**Data Lineage**: Imported from Student Information System (SIS) via CSV upload or API integration.

**Quality Rules**:
- ✅ **Uniqueness**: `nim` must be unique across all cohorts (global constraint).
- ✅ **Active Students**: Query: `SELECT * FROM students WHERE graduation_date IS NULL` for currently enrolled.
- ⚠️ **Cycle Limit**: `last_admin_cycle` max 10 enforced via CHECK; interventions blocked if exceeded (see `State_Machine_Diagram.md`).
- ⚠️ **Email Optional**: Many students may not provide email; notifications require fallback (in-app alerts).

---

## 4. Tabel: `instruments`

**Purpose**: Kolb's LSI version management. Supports instrument evolution over time (v2.0, v3.0, etc.).

| Column | Type | Constraints | Domain Values | Rationale |
|--------|------|-------------|---------------|-----------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Valid UUID v4 | Version identifier; allows historical comparison (e.g., v2.0 vs v3.0 reliability). |
| `version` | TEXT | UNIQUE, NOT NULL | Semantic versioning (e.g., "2.0", "3.0") | Human-readable version; displayed in UI during assessment. |
| `name` | TEXT | NOT NULL | Descriptive name (e.g., "Kolb LSI v2.0 - Indonesian") | Full name with language/adaptation info. |
| `description` | TEXT | NULL | Optional notes (e.g., "Validated for Indonesian context, N=500") | Metadata for researchers; justifies psychometric properties. |
| `is_active` | BOOLEAN | NOT NULL, DEFAULT TRUE | TRUE (current), FALSE (deprecated) | Only one version should be active at a time (business rule, not enforced by DB). |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | Audit trail: when instrument version was added. |

**Data Lineage**: Manually created by admins during instrument updates. Items referencing this instrument loaded separately.

**Quality Rules**:
- ✅ **Active Instrument**: Application enforces "only one active" via `SELECT * FROM instruments WHERE is_active = TRUE LIMIT 1`.
- ⚠️ **Historical Data**: Deactivating instrument does NOT delete old responses (maintains data integrity for longitudinal analysis).

---

## 5. Tabel: `items`

**Purpose**: Individual questions in Kolb LSI. Mapped to factors (AC, CE, RO, AE) for scoring.

| Column | Type | Constraints | Domain Values | Rationale |
|--------|------|-------------|---------------|-----------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Valid UUID v4 | Item identifier; stable across instrument versions for comparison. |
| `instrument_id` | UUID | FOREIGN KEY REFERENCES instruments(id) ON DELETE CASCADE, NOT NULL | Must exist in `instruments` | Version linkage; cascade ensures no orphan items. |
| `item_number` | INTEGER | NOT NULL, CHECK (item_number >= 1 AND item_number <= 27) | 1–27 | Position in questionnaire (v2.0 has 27 items). |
| `factor` | TEXT | NOT NULL, CHECK (factor IN ('AC', 'CE', 'RO', 'AE')) | `AC`, `CE`, `RO`, `AE` | Target factor for this item; used in factor score computation. |
| `reverse_coded` | BOOLEAN | NOT NULL, DEFAULT FALSE | TRUE (reverse), FALSE (normal) | Indicates if response scale needs inversion (e.g., items V3, V6–V10, V13–V16, V22, V24). |
| `text` | TEXT | NOT NULL | Question text (e.g., "When I learn, I like to think about ideas") | Display text in UI; supports multi-language in future (JSONB). |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | Audit trail: when item was loaded into system. |

**Data Lineage**: Loaded from instrument definition file (e.g., `kolb_v2.0_items.json`). Text from official Kolb LSI.

**Quality Rules**:
- ✅ **Completeness**: Each instrument must have exactly 27 items (v2.0 spec); validated during data load.
- ✅ **Factor Balance**: Each factor must have 6–7 items (v2.0 has AC=7, CE=7, RO=6, AE=7; see `Measurement_Model_Spec.md`).
- ⚠️ **Reverse Coding**: 12 items are reverse-coded (see `scoring.py`); must be applied before factor analysis.

---

## 6. Tabel: `responses`

**Purpose**: Raw student answers to LSI items. Immutable after submission (event sourcing pattern).

| Column | Type | Constraints | Domain Values | Rationale |
|--------|------|-------------|---------------|-----------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Valid UUID v4 | Response record identifier. |
| `student_id` | UUID | FOREIGN KEY REFERENCES students(id) ON DELETE CASCADE, NOT NULL | Must exist in `students` | Links response to student; cascade ensures cleanup. |
| `item_id` | UUID | FOREIGN KEY REFERENCES items(id) ON DELETE CASCADE, NOT NULL | Must exist in `items` | Links response to specific question. |
| `admin_cycle` | INTEGER | NOT NULL, CHECK (admin_cycle >= 1 AND admin_cycle <= 10) | 1–10 | Assessment cycle (pre=1, post-1=2, post-2=3, ..., post-9=10). |
| `raw_value` | INTEGER | NOT NULL, CHECK (raw_value >= 1 AND raw_value <= 4) | 1–4 | Likert scale: 1=least like me, 4=most like me. |
| `answered_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | Timestamp of submission; used for temporal analysis (response time, stale data). |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | System record creation time (usually same as `answered_at`). |

**Index**: `CREATE INDEX idx_responses_student_cycle ON responses(student_id, admin_cycle);` (for fast retrieval during scoring).

**Data Lineage**: Submitted via API (`POST /instrument/submit`) from web/mobile UI. Validated against active instrument.

**Quality Rules**:
- ✅ **Completeness**: Each cycle must have 27 responses (one per item); application blocks scoring if incomplete.
- ✅ **Immutability**: No UPDATE allowed after `answered_at > 5 minutes` (prevents tampering); enforced by application.
- ⚠️ **Duplicate Prevention**: UNIQUE constraint on `(student_id, item_id, admin_cycle)` prevents double-submission (future enhancement).
- ⚠️ **Stale Assessments**: If `answered_at` < current intervention assignment, flag as "pre-intervention" vs "post-intervention".

---

## 7. Tabel: `factor_scores`

**Purpose**: Computed Kolb 4D (AC, CE, RO, AE) + 2D (Grasping, Transforming) + reliability (ω). Derived from `responses` via regression scoring.

| Column | Type | Constraints | Domain Values | Rationale |
|--------|------|-------------|---------------|-----------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Valid UUID v4 | Factor score record identifier. |
| `student_id` | UUID | FOREIGN KEY REFERENCES students(id) ON DELETE CASCADE, NOT NULL | Must exist in `students` | Links scores to student. |
| `admin_cycle` | INTEGER | NOT NULL, CHECK (admin_cycle >= 1 AND admin_cycle <= 10) | 1–10 | Assessment cycle; enables pre-post comparison. |
| `ac` | REAL | NOT NULL | Typically ∈ [-3, 3] (z-scores) | Abstract Conceptualization (thinking); standardized factor score. |
| `ce` | REAL | NOT NULL | Typically ∈ [-3, 3] (z-scores) | Concrete Experience (feeling); standardized factor score. |
| `ro` | REAL | NOT NULL | Typically ∈ [-3, 3] (z-scores) | Reflective Observation (watching); standardized factor score. |
| `ae` | REAL | NOT NULL | Typically ∈ [-3, 3] (z-scores) | Active Experimentation (doing); standardized factor score. |
| `grasping` | REAL | NOT NULL | Typically ∈ [-6, 6] | Derived: AC - CE (how student grasps information: abstract vs concrete). |
| `transforming` | REAL | NOT NULL | Typically ∈ [-6, 6] | Derived: AE - RO (how student transforms information: action vs reflection). |
| `omega_ac` | REAL | NOT NULL, CHECK (omega_ac >= 0 AND omega_ac <= 1) | [0, 1] | McDonald's ω reliability for AC factor; ω ≥ 0.70 acceptable, ≥ 0.80 good. |
| `omega_ce` | REAL | NOT NULL, CHECK (omega_ce >= 0 AND omega_ce <= 1) | [0, 1] | McDonald's ω reliability for CE factor. |
| `omega_ro` | REAL | NOT NULL, CHECK (omega_ro >= 0 AND omega_ro <= 1) | [0, 1] | McDonald's ω reliability for RO factor. |
| `omega_ae` | REAL | NOT NULL, CHECK (omega_ae >= 0 AND omega_ae <= 1) | [0, 1] | McDonald's ω reliability for AE factor. |
| `computed_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | When scoring computation was run (may differ from `responses.answered_at` if batch processing). |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | System record creation time. |

**Index**: `CREATE INDEX idx_factor_scores_student ON factor_scores(student_id);` (for history retrieval).

**Data Lineage**: Computed by `scoring.py` service (`compute_factor_scores_advanced()`). Algorithm:
1. Fetch 27 responses for (student, cycle).
2. Apply reverse coding to 12 items.
3. Compute factor scores via regression (loadings matrix L, uniquenesses Ψ).
4. Compute 2D: Grasping = AC - CE, Transforming = AE - RO.
5. Compute ω per factor (see `Measurement_Model_Spec.md` for formula).

**Quality Rules**:
- ✅ **Uniqueness**: Each (student, cycle) should have exactly one factor_scores record (future: UNIQUE constraint).
- ✅ **Reliability Threshold**: If ANY ω < 0.60, flag as "low reliability" in UI (see `policy.py` fallback logic).
- ⚠️ **Standardization**: 4D scores are z-scores (M=0, SD=1) within cohort; enables cross-student comparison.
- ⚠️ **Recomputation**: If scoring algorithm changes, historical scores NOT updated (maintains reproducibility); new cycles use new algorithm.

---

## 8. Tabel: `interventions`

**Purpose**: Recommended/assigned Kolb quadrant interventions. Central entity for policy evaluation (OPE) and mediator audit.

| Column | Type | Constraints | Domain Values | Rationale |
|--------|------|-------------|---------------|-----------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Valid UUID v4 | Intervention record identifier. |
| `student_id` | UUID | FOREIGN KEY REFERENCES students(id) ON DELETE CASCADE, NOT NULL | Must exist in `students` | Links intervention to student. |
| `mediator_id` | UUID | FOREIGN KEY REFERENCES users(id) ON DELETE SET NULL, NULL | NULL (system auto) or valid user | Mediator who assigned (NULL = auto-assigned by policy). |
| `quadrant` | TEXT | NOT NULL, CHECK (quadrant IN ('AC', 'CE', 'RO', 'AE')) | `AC`, `CE`, `RO`, `AE` | Target learning mode; corresponds to intervention module. |
| `axis` | TEXT | NOT NULL, CHECK (axis IN ('Grasping', 'Transforming')) | `Grasping`, `Transforming` | Which axis was prioritized (max imbalance); used in rationale. |
| `sequence_index` | INTEGER | NOT NULL, CHECK (sequence_index >= 1) | 1, 2, 3, ... | Intervention number for this student (1st, 2nd, 3rd, ...); enables safe constraints (no 3x same quadrant). |
| `rationale` | JSONB | NOT NULL | JSON object with keys: `axis`, `magnitude`, `candidates`, `constraints`, `omega` | Machine rationale for recommendation; displayed to mediator for transparency. Example: `{"axis": "Grasping", "magnitude": 1.8, "candidates": ["AC", "CE"], "constraints": ["last_two_not_CE"], "omega": {"AC": 0.82, "CE": 0.75}}`. |
| `confidence` | REAL | NOT NULL, CHECK (confidence >= 0 AND confidence <= 1) | [0, 1] | Policy confidence (from LinTS posterior); high confidence → trusted recommendation. |
| `assigned_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | When intervention was assigned (mediator action or auto). |
| `completed_at` | TIMESTAMPTZ | NULL | Valid timestamp with timezone or NULL (in-progress) | When student completed intervention module (triggers post-assessment). |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | System record creation time. |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | Tracks changes (e.g., mediator override, completion timestamp). |

**Index**: 
- `CREATE INDEX idx_interventions_student ON interventions(student_id);`
- `CREATE INDEX idx_interventions_active ON interventions(student_id) WHERE completed_at IS NULL;` (partial index for open interventions).

**Data Lineage**: 
- **Recommended**: Generated by `policy.py` (`recommend_action()`) via LinTS algorithm.
- **Assigned**: Mediator reviews and assigns via UI (`POST /policy/assign`).
- **Completed**: Student marks module complete via LMS integration (webhook → `PATCH /policy/complete`).

**Quality Rules**:
- ✅ **Uniqueness**: Each student should have at most ONE open intervention (`completed_at IS NULL`); enforced by application logic (no concurrent interventions).
- ✅ **Safe Constraints**: No 3 consecutive same quadrants (see `policy.py`); enforced before recommendation.
- ⚠️ **Rationale Completeness**: `rationale` must include all required keys (validated via Pydantic schema).
- ⚠️ **Stale Assignments**: If `assigned_at` > 72 hours and `completed_at IS NULL`, flag as "stale" in UI (see `Dashboard_Hierarchy_Spec.md`).

---

## 9. Tabel: `rewards`

**Purpose**: Computed outcome (Δ scores) after intervention. Used for policy update (bandit learning) and OPE.

| Column | Type | Constraints | Domain Values | Rationale |
|--------|------|-------------|---------------|-----------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Valid UUID v4 | Reward record identifier. |
| `intervention_id` | UUID | FOREIGN KEY REFERENCES interventions(id) ON DELETE CASCADE, UNIQUE, NOT NULL | Must exist in `interventions` | 1:1 relationship with intervention; UNIQUE ensures one reward per intervention. |
| `delta_target` | REAL | NOT NULL | Typically ∈ [-6, 6] | Change in target factor (e.g., if quadrant=AC, delta_target = AC_post - AC_pre). |
| `delta_grasping` | REAL | NOT NULL | Typically ∈ [-6, 6] | Change in Grasping axis (AC-CE)_post - (AC-CE)_pre. |
| `delta_transforming` | REAL | NOT NULL | Typically ∈ [-6, 6] | Change in Transforming axis (AE-RO)_post - (AE-RO)_pre. |
| `composite_reward` | REAL | NOT NULL | Weighted sum, typically ∈ [-10, 10] | Formula: `2 * delta_target + delta_grasping + delta_transforming` (prioritizes target factor improvement). |
| `pre_scores` | JSONB | NOT NULL | JSON object: `{"ac": 1.2, "ce": -0.5, "ro": 0.3, "ae": 0.8, "grasping": 1.7, "transforming": 0.5}` | Pre-intervention 4D+2D scores (from `factor_scores` at cycle N). |
| `post_scores` | JSONB | NOT NULL | JSON object: same structure as `pre_scores` | Post-intervention 4D+2D scores (from `factor_scores` at cycle N+1). |
| `computed_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | When reward was computed (after post-assessment scoring). |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | System record creation time. |

**Index**: `CREATE INDEX idx_rewards_intervention ON rewards(intervention_id);` (for fast lookup during OPE).

**Data Lineage**: Computed by batch job (`compute_rewards.py`) triggered after post-assessment completion. Algorithm:
1. Fetch pre-scores (cycle N) and post-scores (cycle N+1) from `factor_scores`.
2. Compute deltas: Δ_target = post[quadrant] - pre[quadrant], etc.
3. Compute composite_reward = 2 * Δ_target + Δ_grasping + Δ_transforming.
4. Store in `rewards` table.

**Quality Rules**:
- ✅ **Uniqueness**: UNIQUE constraint on `intervention_id` ensures one reward per intervention.
- ✅ **Temporal Validity**: `computed_at` must be > `interventions.completed_at` (enforced by workflow).
- ⚠️ **Missing Rewards**: If post-assessment not completed, reward cannot be computed (intervention remains in "awaiting outcome" state).
- ⚠️ **Composite Formula**: Current formula (2×target + grasping + transforming) may evolve; historical rewards NOT recalculated (reproducibility).

---

## 10. Tabel: `bandit_events`

**Purpose**: Immutable event log for contextual bandit (LinTS). Each intervention generates one event for policy learning.

| Column | Type | Constraints | Domain Values | Rationale |
|--------|------|-------------|---------------|-----------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Valid UUID v4 | Event identifier. |
| `student_id` | UUID | FOREIGN KEY REFERENCES students(id) ON DELETE CASCADE, NOT NULL | Must exist in `students` | Links event to student. |
| `intervention_id` | UUID | FOREIGN KEY REFERENCES interventions(id) ON DELETE CASCADE, NOT NULL | Must exist in `interventions` | Links event to specific intervention (action taken). |
| `action` | TEXT | NOT NULL, CHECK (action IN ('AC', 'CE', 'RO', 'AE')) | `AC`, `CE`, `RO`, `AE` | Quadrant assigned (LinTS action). |
| `context_vec` | JSONB | NOT NULL | JSON array: `[ac_pre, ce_pre, ro_pre, ae_pre, grasping_pre, transforming_pre, omega_avg, sequence_idx, ...]` | Feature vector at decision time; flexible schema (JSONB) supports feature engineering evolution. |
| `propensity` | REAL | NOT NULL, CHECK (propensity > 0 AND propensity <= 1) | (0, 1] | Probability of selecting this action under policy π (for OPE importance weighting). |
| `predicted_reward` | REAL | NOT NULL | Real number | LinTS expected reward at decision time (posterior mean). |
| `observed_reward` | REAL | NULL | Real number or NULL (not yet observed) | Actual composite_reward from `rewards` table; NULL until post-assessment. |
| `logged_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | Event timestamp (should match `interventions.assigned_at`). |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | System record creation time. |

**Index**: 
- `CREATE INDEX idx_bandit_student ON bandit_events(student_id);`
- `CREATE INDEX idx_bandit_intervention ON bandit_events(intervention_id);`

**Data Lineage**: Created by `policy.py` (`recommend_action()`) at intervention recommendation time. `observed_reward` populated by batch job after reward computation.

**Quality Rules**:
- ✅ **Immutability**: No UPDATE allowed after `logged_at > 5 minutes` (event sourcing pattern); only `observed_reward` can be set once.
- ✅ **Propensity Validity**: Must satisfy `propensity > 0` (denominator in importance sampling; zero causes division error).
- ⚠️ **Context Vector Schema**: No enforced schema (JSONB flexibility); application must document feature order (see `Policy_Evaluation_Plan.md`).
- ⚠️ **Missing Observations**: If student drops out, `observed_reward` remains NULL (handled by OPE as censored data).

---

## 11. Tabel: `resistance_predictions`

**Purpose**: Predicted student resistance to intervention (SHAP-based XAI). Used for micro-training triggers.

| Column | Type | Constraints | Domain Values | Rationale |
|--------|------|-------------|---------------|-----------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Valid UUID v4 | Prediction identifier. |
| `student_id` | UUID | FOREIGN KEY REFERENCES students(id) ON DELETE CASCADE, NOT NULL | Must exist in `students` | Links prediction to student. |
| `quadrant` | TEXT | NOT NULL, CHECK (quadrant IN ('AC', 'CE', 'RO', 'AE')) | `AC`, `CE`, `RO`, `AE` | Target quadrant for resistance prediction (if assigned). |
| `risk_score` | REAL | NOT NULL, CHECK (risk_score >= 0 AND risk_score <= 1) | [0, 1] | Predicted probability of resistance (0=low risk, 1=high risk). |
| `shap_values` | JSONB | NOT NULL | JSON object: `{"ac_pre": 0.12, "ce_pre": -0.05, "omega_ac": 0.03, ...}` | Feature importances (SHAP values) explaining prediction; displayed to mediator. |
| `predicted_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | When prediction was made (should be before intervention assignment). |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | System record creation time. |

**Index**: `CREATE INDEX idx_resistance_student ON resistance_predictions(student_id);`

**Data Lineage**: Generated by `resistance.py` (`predict_resistance()`) via trained ML model (scikit-learn RandomForest + SHAP). Model retrained weekly on historical (intervention, reward) pairs.

**Quality Rules**:
- ✅ **Risk Threshold**: If `risk_score > 0.70`, trigger micro-training (see `mediator_trainings` table).
- ⚠️ **Model Staleness**: Model retrained weekly; predictions older than 7 days flagged as "stale" (future: auto-refresh).
- ⚠️ **SHAP Validity**: Sum of SHAP values should approximate `risk_score - baseline` (model explainability check).

---

## 12. Tabel: `mediator_trainings`

**Purpose**: Micro-training events for mediators (triggered by low ω, high resistance, or policy deviation). Logs training completion.

| Column | Type | Constraints | Domain Values | Rationale |
|--------|------|-------------|---------------|-----------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Valid UUID v4 | Training event identifier. |
| `mediator_id` | UUID | FOREIGN KEY REFERENCES users(id) ON DELETE CASCADE, NOT NULL | Must exist in `users` where `role='mediator'` | Links training to mediator. |
| `trigger` | TEXT | NOT NULL, CHECK (trigger IN ('low_omega', 'high_resistance', 'policy_deviation', 'manual')) | `low_omega`, `high_resistance`, `policy_deviation`, `manual` | Reason for training trigger (enables analytics on common issues). |
| `content` | TEXT | NOT NULL | Markdown or HTML snippet | Training content (e.g., "Why ω matters: ω < 0.60 indicates unreliable scores..."). |
| `completed` | BOOLEAN | NOT NULL, DEFAULT FALSE | TRUE (completed), FALSE (pending) | Whether mediator has completed training (watched video, passed quiz). |
| `triggered_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | When training was triggered (auto or manual). |
| `completed_at` | TIMESTAMPTZ | NULL | Valid timestamp with timezone or NULL (not completed) | When mediator completed training. |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | System record creation time. |

**Index**: `CREATE INDEX idx_trainings_mediator ON mediator_trainings(mediator_id) WHERE completed = FALSE;` (partial index for pending trainings).

**Data Lineage**: Auto-created by `mediator_training.py` service when triggers detected (e.g., ω < 0.60 in `factor_scores`). Completed via UI (`PATCH /trainings/:id/complete`).

**Quality Rules**:
- ✅ **Trigger Analytics**: COUNT by `trigger` type identifies common mediator issues (guides future training content).
- ⚠️ **Completion Rate**: If completion rate < 50% within 7 days, escalate to admin (future: reminder emails).

---

## 13. Tabel: `notes`

**Purpose**: Free-text notes by mediators (observations, rationale for overrides, student context). Enriches audit trail.

| Column | Type | Constraints | Domain Values | Rationale |
|--------|------|-------------|---------------|-----------|
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Valid UUID v4 | Note identifier. |
| `student_id` | UUID | FOREIGN KEY REFERENCES students(id) ON DELETE CASCADE, NOT NULL | Must exist in `students` | Links note to student. |
| `user_id` | UUID | FOREIGN KEY REFERENCES users(id) ON DELETE SET NULL, NULL | NULL (system) or valid user | Author of note (NULL = auto-generated by system). |
| `content` | TEXT | NOT NULL | Non-empty string (1-5000 chars) | Note text; supports Markdown for formatting. |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT now() | Valid timestamp with timezone | When note was created. |

**Index**: `CREATE INDEX idx_notes_student ON notes(student_id);`

**Data Lineage**: Created by mediators via UI (`POST /notes`) during student review. Auto-notes generated by system for key events (e.g., "Low reliability detected: ω_AC = 0.55").

**Quality Rules**:
- ✅ **Search**: Full-text search on `content` (via `tsvector` in future) enables finding students by keywords.
- ⚠️ **Privacy**: Notes may contain sensitive info; access restricted to mediators & admins (RBAC enforced by API).

---

## 14. Data Quality Summary

| Table | Completeness | Consistency | Timeliness | Accuracy |
|-------|--------------|-------------|-----------|----------|
| `users` | 100% (Google OAuth required) | UNIQUE(email, google_id) | Real-time | High (synced from Google) |
| `cohorts` | 100% (manual admin entry) | UNIQUE(name) | Manual updates | Medium (depends on admin diligence) |
| `students` | 100% (CSV import validated) | UNIQUE(nim) | Import frequency (weekly) | High (from SIS) |
| `instruments` | 100% (version control) | UNIQUE(version) | Manual updates | High (official Kolb LSI) |
| `items` | 100% (27 items per instrument) | FK integrity | Static (per version) | High (validated at load) |
| `responses` | 90% (some students skip) | CHECK(raw_value 1-4) | Real-time | High (user input validated) |
| `factor_scores` | 85% (requires complete responses) | Derived from responses | Batch (5 min after assessment) | Medium (depends on scoring algorithm) |
| `interventions` | 95% (auto-assigned or manual) | At most 1 open per student | Real-time | High (policy-driven) |
| `rewards` | 80% (requires post-assessment) | 1:1 with interventions | Batch (after post-assessment) | Medium (derived) |
| `bandit_events` | 95% (logged at intervention) | Immutable event log | Real-time | High (event sourcing) |
| `resistance_predictions` | 75% (model availability) | Predicted before assignment | Batch (weekly model update) | Low-Medium (ML model uncertainty) |
| `mediator_trainings` | 100% (auto-triggered) | Trigger rules enforced | Real-time | High (system-generated) |
| `notes` | Optional (user-driven) | No constraints | Real-time | Subjective (user input) |

---

## 15. Data Governance

**Owner**: Data Engineering Team (API & Database maintenance).

**Steward**: Research Team (Measurement model validation, policy evaluation).

**Consumers**:
- **Mediators**: Read students, interventions, recommendations, notes.
- **Admins**: Full CRUD on all tables except immutable logs (responses, bandit_events).
- **Researchers**: Read-only access for OPE, psychometric validation.
- **Students**: Read-only access to own factor_scores, interventions (future: student portal).

**Access Control**:
- PostgreSQL roles: `app_admin`, `app_mediator`, `app_readonly`.
- Row-Level Security (RLS) planned for multi-tenancy (cohort isolation).

**Retention Policy**:
- **Active Data**: Retained while student enrolled (graduation_date IS NULL).
- **Historical Data**: Retained 5 years post-graduation for longitudinal research.
- **Anonymization**: After 5 years, PII (name, email, nim) replaced with hashed IDs.
- **Audit Logs**: bandit_events, mediator_trainings retained indefinitely (research archive).

---

## 16. Kesimpulan

Kamus data ini mendokumentasikan **13 tabel dengan 150+ kolom**, mencakup:

1. ✅ **Domain Values**: Explicit enumerations (quadrant ∈ {AC, CE, RO, AE}, role ∈ {admin, mediator}).
2. ✅ **Constraints**: CHECK, UNIQUE, FK dengan ON DELETE semantics.
3. ✅ **Rationale**: Justifikasi design choices (UUID for distributed systems, JSONB for flexibility).
4. ✅ **Data Lineage**: Source systems (Google OAuth, SIS, ML models) dan transformation logic.
5. ✅ **Quality Rules**: Completeness checks, timeliness thresholds, accuracy expectations.
6. ✅ **Governance**: Ownership, access control, retention policies.

**Cross-References**:
- **schema.sql**: DDL implementation of this specification.
- **Data_Model_ERD.md**: Relational structure, normalization (3NF), query optimization.
- **Measurement_Model_Spec.md**: Psychometric properties (ω, factor loadings, validity).
- **Policy_Evaluation_Plan.md**: How bandit_events enable OPE.

**Untuk Audiens**:
- **Mahasiswa Sistem Basis Data**: Study domain values, constraints, normalization rationale.
- **Mahasiswa Machine Learning**: Study context_vec, SHAP values, propensity scores.
- **Mediator & HRD**: Understand what data is collected, why, and how it's used (transparency).
- **Rektor & Ketua Prodi**: Assurance bahwa data governance dan quality controls in place.

---

**Referensi**:
- Codd, E. F. (1970). *A Relational Model of Data for Large Shared Data Banks*. Communications of the ACM.
- Silberschatz, A., et al. (2019). *Database System Concepts* (7th ed.). McGraw-Hill.
- ISO/IEC 11179: *Metadata Registries (MDR) Standard*.
