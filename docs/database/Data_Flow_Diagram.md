# Data Flow Diagram (DFD): Kolb-FCR Mediator Platform

## Abstrak

Dokumen ini menyajikan Data Flow Diagram (DFD) Level 0, 1, dan 2 untuk menunjukkan bagaimana data mengalir dari instrumen → scoring → policy → intervention → reward → evaluation. DFD menggunakan notasi Yourdon-DeMarco (circles untuk processes, arrows untuk data flows, rectangles untuk external entities, parallel lines untuk data stores).

---

## 1. DFD Level 0: Context Diagram

**Purpose**: Menunjukkan sistem sebagai single process dengan external entities.

```
                        ┌─────────────────┐
                        │   Mahasiswa     │ (External Entity)
                        └────────┬────────┘
                                 │
                         Responses (Likert 1-7)
                                 ↓
         ┌───────────────────────────────────────────────┐
         │                                               │
         │        Kolb-FCR Mediator Platform            │
         │          (Single Process)                     │
         │                                               │
         └───┬──────────────────────────────────────┬───┘
             │                                      │
     Intervention Module            Dashboard + Recommendations
             ↓                                      ↓
     ┌───────────────┐                     ┌───────────────┐
     │  Mahasiswa    │                     │   Mediator    │
     │  (executes)   │                     │  (decision)   │
     └───────────────┘                     └───────────────┘
                                                   ↓
                                          Audit Reports
                                                   ↓
                                          ┌───────────────┐
                                          │    Admin      │
                                          └───────────────┘
```

**Data Flows**:
- **Responses**: Mahasiswa → System (raw Likert scores).
- **Intervention Module**: System → Mahasiswa (assigned learning module).
- **Dashboard + Recommendations**: System → Mediator (4D/2D scores, ω, policy recommendation).
- **Decision**: Mediator → System (accept/override intervention).
- **Audit Reports**: System → Admin (OPE metrics, distributions, alerts).

---

## 2. DFD Level 1: Major Processes

**Purpose**: Decompose sistem menjadi major functional processes.

```
  Mahasiswa
      │
      │ Responses
      ↓
 ┌─────────────────┐
 │  1.0 Collect    │
 │  Responses      │──→ D1: responses
 └─────────────────┘
      │
      │ Responses (validated)
      ↓
 ┌─────────────────┐
 │  2.0 Score      │
 │  Computation    │──→ D2: factor_scores
 └─────────────────┘
      │
      │ 4D + 2D + ω
      ↓
 ┌─────────────────┐        ┌─────────────────┐
 │  3.0 Policy     │←──────→│  D3: bandit_    │
 │  Recommendation │        │      events     │
 └────────┬────────┘        └─────────────────┘
          │
          │ Recommendation (action + confidence + rationale)
          ↓
 ┌─────────────────┐
 │  4.0 Mediator   │←── Mediator (decision)
 │  Decision       │
 └────────┬────────┘
          │
          │ Assigned Intervention
          ├──→ D4: interventions
          │
          ↓
 ┌─────────────────┐
 │  5.0 Execute    │──→ Mahasiswa (module)
 │  Intervention   │
 └─────────────────┘
          │
          │ Post-Assessment Responses
          ↓
 ┌─────────────────┐
 │  6.0 Reward     │
 │  Computation    │──→ D5: rewards
 └────────┬────────┘
          │
          │ Δ scores
          ↓
 ┌─────────────────┐
 │  7.0 Policy     │
 │  Update (RL)    │──→ D3: bandit_events
 └─────────────────┘
          │
          │ OPE Metrics
          ↓
 ┌─────────────────┐
 │  8.0 Audit &    │──→ Admin (reports)
 │  Evaluation     │
 └─────────────────┘
```

**Data Stores**:
- **D1: responses**: Raw Likert responses (students × items × cycles).
- **D2: factor_scores**: Computed 4D/2D/ω scores.
- **D3: bandit_events**: Policy log (context, action, propensity, reward).
- **D4: interventions**: Assigned modules (student, quadrant, mediator, timestamps).
- **D5: rewards**: Pre-post Δ scores (intervention outcomes).

**Processes**:
1. **Collect Responses**: Validate, store raw data.
2. **Score Computation**: EFA/regression scoring → 4D/2D/ω.
3. **Policy Recommendation**: LinTS bandit → action + confidence + rationale.
4. **Mediator Decision**: Accept/override → log propensity.
5. **Execute Intervention**: Deliver module to student.
6. **Reward Computation**: Compute Δ from pre-post scores.
7. **Policy Update**: Update posterior (Thompson Sampling).
8. **Audit & Evaluation**: OPE (SNIPS, DR), bias detection.

---

## 3. DFD Level 2: Detailed Processes

### 3.1 Process 2.0: Score Computation (Decomposed)

```
D1: responses
      │
      │ Raw responses
      ↓
 ┌─────────────────┐
 │  2.1 Validate   │
 │  & Reverse      │
 └────────┬────────┘
          │
          │ Reversed scores
          ↓
 ┌─────────────────┐
 │  2.2 Factor     │
 │  Scoring        │
 │  (Regression)   │
 └────────┬────────┘
          │
          │ 4D raw scores
          ↓
 ┌─────────────────┐
 │  2.3 Compute    │
 │  2D (Grasping,  │
 │  Transforming)  │
 └────────┬────────┘
          │
          │ 4D + 2D
          ↓
 ┌─────────────────┐
 │  2.4 Compute    │
 │  Reliability    │
 │  (ω)            │
 └────────┬────────┘
          │
          │ 4D + 2D + ω
          ↓
     D2: factor_scores
```

**Sub-Processes**:
- **2.1 Validate & Reverse**: Check constraints (1-7), reverse-score items (V3, V6, etc.).
- **2.2 Factor Scoring**: Regression scoring dengan loadings matrix L dan uniquenesses Ψ.
- **2.3 Compute 2D**: `Grasping = z(AC) - z(CE)`, `Transforming = z(AE) - z(RO)`.
- **2.4 Compute ω**: McDonald's omega per faktor untuk reliability.

---

### 3.2 Process 3.0: Policy Recommendation (Decomposed)

```
D2: factor_scores
      │
      │ 4D + 2D + ω
      ↓
 ┌─────────────────┐
 │  3.1 Select     │
 │  Target Axis    │
 │  (|AC-CE| vs    │
 │  |AE-RO|)       │
 └────────┬────────┘
          │
          │ Axis (Grasping/Transforming)
          ↓
 ┌─────────────────┐        D4: interventions (history)
 │  3.2 Apply      │←────────────────┐
 │  Safe           │                 │
 │  Constraints    │                 │
 └────────┬────────┘                 │
          │                          │
          │ Candidate actions (CE/RO or AC/AE)
          ↓
 ┌─────────────────┐        D3: bandit_events (posterior)
 │  3.3 LinTS      │←────────────────┐
 │  Sampling       │                 │
 └────────┬────────┘                 │
          │
          │ Selected action (quadrant)
          ↓
 ┌─────────────────┐
 │  3.4 Generate   │
 │  Rationale      │
 │  (XAI)          │
 └────────┬────────┘
          │
          │ Recommendation (action + confidence + rationale)
          ↓
     To Mediator Dashboard
```

**Sub-Processes**:
- **3.1 Select Target Axis**: `|Grasping|` vs `|Transforming|` → pilih yang lebih besar.
- **3.2 Apply Safe Constraints**: Exclude quadrant jika repetition ≥2x consecutive.
- **3.3 LinTS Sampling**: Thompson Sampling dari posterior Gaussian → sample action scores → pick max.
- **3.4 Generate Rationale**: Package (axis, magnitude, candidates, constraints, ω) → natural language.

---

### 3.3 Process 6.0: Reward Computation (Decomposed)

```
D2: factor_scores (pre + post)
      │
      │ Pre scores (cycle N)
      ↓
 ┌─────────────────┐
 │  6.1 Fetch      │
 │  Pre-Post       │
 │  Scores         │
 └────────┬────────┘
          │
          │ Pre: 4D/2D, Post: 4D/2D
          ↓
 ┌─────────────────┐
 │  6.2 Compute    │
 │  Deltas         │
 │  (Δ AC, CE,     │
 │  RO, AE, G, T)  │
 └────────┬────────┘
          │
          │ Δ vectors
          ↓
 ┌─────────────────┐
 │  6.3 Compute    │
 │  Composite      │
 │  Reward         │
 │  (Target Axis)  │
 └────────┬────────┘
          │
          │ Composite reward (e.g., Δ_Grasping if axis=Grasping)
          ↓
     D5: rewards
     D3: bandit_events (observed_reward updated)
```

**Sub-Processes**:
- **6.1 Fetch Pre-Post**: Join `factor_scores` untuk cycle N dan N+1.
- **6.2 Compute Deltas**: `Δ_AC = post_AC - pre_AC`, etc.
- **6.3 Compute Composite**: Jika axis=Grasping → reward = `Δ_Grasping`; jika axis=Transforming → reward = `Δ_Transforming`.

---

### 3.4 Process 8.0: Audit & Evaluation (Decomposed)

```
D3: bandit_events
D5: rewards
      │
      │ Historical logs
      ↓
 ┌─────────────────┐
 │  8.1 Compute    │
 │  OPE Estimators │
 │  (SNIPS, DR)    │
 └────────┬────────┘
          │
          │ Policy value estimates
          ↓
 ┌─────────────────┐
 │  8.2 Analyze    │
 │  Distributions  │
 │  (actions,      │
 │  mediators)     │
 └────────┬────────┘
          │
          │ Distribution stats
          ↓
 ┌─────────────────┐
 │  8.3 Detect     │
 │  Anomalies      │
 │  (repetition,   │
 │  staleness, ω)  │
 └────────┬────────┘
          │
          │ Alerts
          ↓
 ┌─────────────────┐
 │  8.4 Generate   │
 │  Reports &      │
 │  Micro-Training │
 └────────┬────────┘
          │
          │ Reports + Micro-Training Content
          ↓
     Admin Dashboard
     Mediator Notifications
```

**Sub-Processes**:
- **8.1 Compute OPE**: SNIPS = `Σ (π*/π) r / n`, DR = `Σ [r π*/π - q(x,a)(π*/π - 1)]`.
- **8.2 Analyze Distributions**: Action frequency per quadrant, per mediator, per cohort.
- **8.3 Detect Anomalies**: Rule-based checks (repetition >2x, staleness >72h, ω drop >0.1).
- **8.4 Generate Reports**: Markdown reports, trigger micro-training emails.

---

## 4. Data Flow Dependencies

### 4.1 Critical Path (Latency-Sensitive)

```
Responses → Score Computation → Policy Recommendation → Mediator Decision
```

**Latency Target**: 
- Score Computation: <2s (synchronous).
- Policy Recommendation: <1s (pre-computed posteriors).
- Mediator Decision: Asynchronous (no hard deadline).

---

### 4.2 Batch Path (Analytics)

```
Rewards → Policy Update → Audit & Evaluation
```

**Frequency**: 
- Policy Update: Daily (overnight batch).
- Audit & Evaluation: Weekly (scheduled report).

---

## 5. Data Transformation Rules

### 5.1 Responses → Factor Scores

**Input**: `responses(student_id, item_id, admin_cycle, raw_value)`  
**Output**: `factor_scores(student_id, admin_cycle, ac, ce, ro, ae, grasping, transforming, omega_*)`

**Transformation**:
1. Group by `(student_id, admin_cycle)`.
2. Reverse-score items where `items.reversed = true`.
3. Apply regression scoring: `F = (L^T Ψ^-1 L)^-1 L^T Ψ^-1 Z`.
4. Compute 2D: `grasping = z(ac) - z(ce)`, `transforming = z(ae) - z(ro)`.
5. Compute ω per factor.

**Constraints**:
- Missing <20% → subject-mean imputation.
- ≥20% missing → flag, no score computed.

---

### 5.2 Factor Scores → Policy Recommendation

**Input**: `factor_scores(ac, ce, ro, ae, grasping, transforming, omega_*)`  
**Output**: `recommendation(action, confidence, rationale[])`

**Transformation**:
1. Select axis: `argmax(|grasping|, |transforming|)`.
2. Filter candidates: If axis=Grasping → {AC, CE}; else {AE, RO}.
3. Apply safe constraints: Exclude if last 2 interventions = same quadrant.
4. Sample from LinTS posterior: `θ_a ~ N(μ_a, σ_a^2)`.
5. Pick action: `argmax_a (θ_a * context_magnitude)`.
6. Compute confidence: `min(0.95, 0.5 + 0.5 * tanh(|imbalance|))`.
7. Generate rationale: Template + variable substitution.

---

### 5.3 Pre/Post Factor Scores → Rewards

**Input**: `factor_scores(pre), factor_scores(post)`  
**Output**: `rewards(delta_*, composite_reward)`

**Transformation**:
1. Fetch pre (cycle N) and post (cycle N+1) for same student.
2. Compute deltas: `Δ_* = post_* - pre_*`.
3. Compute composite: If intervention.axis = Grasping → `composite = Δ_grasping`; else `composite = Δ_transforming`.

**Constraints**:
- Reward NULL if post not yet available.
- Δ standardized (z-score) untuk comparability.

---

## 6. Error Handling & Edge Cases

### 6.1 Missing Data

| Scenario | Handling |
|----------|----------|
| Responses <80% complete | Subject-mean imputation |
| Responses <20% complete | Flag, no score computed, notify mediator |
| Post-assessment missing | Reward NULL, asynchronous update later |
| Historical interventions empty | Default to balanced rotation (force-cycle) |

---

### 6.2 ω Below Threshold

| Threshold | Action |
|-----------|--------|
| ω <0.60 | Flag (yellow badge), suggest caution in recommendation |
| ω <0.50 | Hard block: "Force-cycle recommended (rotate mechanically)" |

---

### 6.3 Staleness

| Condition | Action |
|-----------|--------|
| Scores >72h old | Yellow flag, "Data stale, recommend re-assessment" |
| Scores >7 days old | Red flag, block recommendation until refresh |

---

## 7. Temporal Sequence Diagram

**Scenario**: Mahasiswa completes pre-assessment → Mediator assigns intervention → Mahasiswa completes post-assessment → Reward computed.

```
Student        System (API)       DB             Mediator       System (Batch)
  │                │               │                 │                │
  │ Fill Likert    │               │                 │                │
  ├───────────────→│ POST /scoring │                 │                │
  │                ├──────────────→│ INSERT responses│                │
  │                │               │                 │                │
  │                │ Compute 4D+2D+ω                 │                │
  │                ├──────────────→│ INSERT factor_scores            │
  │                │               │                 │                │
  │                │               │ Mediator views dashboard        │
  │                │               │←────────────────┤                │
  │                │               │ GET /policy/rec.│                │
  │                │               │                 │                │
  │                │ Policy (LinTS) + Rationale      │                │
  │                │───────────────────────────────→│                │
  │                │               │                 │                │
  │                │               │ Mediator assigns│                │
  │                │               │←────────────────┤ POST /intervention
  │                │               │                 │                │
  │                ├──────────────→│ INSERT intervention             │
  │                ├──────────────→│ INSERT bandit_event             │
  │                │               │                 │                │
  │ Execute Module │               │                 │                │
  │←───────────────┤               │                 │                │
  │                │               │                 │                │
  │ Fill Post-test │               │                 │                │
  ├───────────────→│ POST /scoring │                 │                │
  │                ├──────────────→│ INSERT responses (cycle+1)      │
  │                │ Compute 4D+2D+ω (post)          │                │
  │                ├──────────────→│ INSERT factor_scores (cycle+1)  │
  │                │               │                 │                │
  │                │               │ (Daily Batch)   │                │
  │                │               │                 │←───────────────┤
  │                │               │                 │ Compute Rewards│
  │                │               │←────────────────┤ SELECT pre+post│
  │                │               │                 │ Compute Δ      │
  │                │               │←────────────────┤ INSERT rewards │
  │                │               │←────────────────┤ UPDATE bandit_event.observed_reward
  │                │               │                 │                │
  │                │               │                 │ Policy Update  │
  │                │               │                 │←───────────────┤
  │                │               │                 │ Update posterior (LinTS)
  │                │               │                 │                │
  │                │               │                 │ (Weekly)       │
  │                │               │                 │←───────────────┤
  │                │               │                 │ Compute OPE    │
  │                │               │←────────────────┤ SELECT bandit_events
  │                │               │                 │ SNIPS, DR      │
  │                │               │                 │ Generate Report│
```

---

## 8. Data Volume Estimates (Scalability Planning)

| Data Store | Row per Student per Cycle | Total (N=100, 4 cycles) | Storage |
|------------|---------------------------|-------------------------|---------|
| responses | ~27 items | 10,800 rows | ~500 KB |
| factor_scores | 1 row | 400 rows | ~20 KB |
| interventions | 1 row | 400 rows | ~30 KB |
| rewards | 1 row | 400 rows | ~40 KB |
| bandit_events | 1 row | 400 rows | ~50 KB (JSONB) |
| resistance_predictions | 1 row | 400 rows | ~60 KB (JSONB) |

**Total**: ~700 KB for pilot (N=100, 4 cycles).  
**Scaling**: Linear O(N × cycles). At N=1000, ~7 MB per cohort.

---

## 9. Kesimpulan

DFD ini menunjukkan:
1. ✅ **Data flows** dari raw responses → analytics → decision → outcome → evaluation.
2. ✅ **Processes** decomposed hingga level 2 untuk clarity.
3. ✅ **Data stores** sesuai dengan schema relational (D1–D5 map ke tables).
4. ✅ **Transformations** explicit dengan constraints dan error handling.
5. ✅ **Temporal sequence** untuk workflow end-to-end.

**Next Steps**:
- Implementasi ETL pipelines untuk batch processes (6.0, 7.0, 8.0).
- Monitoring data flow latencies (APM tools).
- Logging data lineage untuk reproducibility.
