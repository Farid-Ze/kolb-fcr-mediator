# State Machine Diagram: Student Intervention Lifecycle

## Abstrak

Dokumen ini menyajikan State Machine (Finite State Automaton) untuk lifecycle intervensi mahasiswa dalam Kolb-FCR Mediator Platform. State machine ini critical untuk memastikan workflow integrity, prevent invalid transitions, dan enable audit trail yang complete.

Notasi: UML State Machine Diagram (circles untuk states, arrows untuk transitions, labels untuk events/guards/actions).

---

## 1. High-Level State Machine: Student Intervention Lifecycle

```
                    ┌──────────────┐
                    │  (Initial)   │
                    │  Not Assessed│
                    └──────┬───────┘
                           │
                           │ [assessment completed]
                           ↓
                    ┌──────────────┐
               ┌───→│   Assessed   │←───┐
               │    │  (has scores)│    │
               │    └──────┬───────┘    │
               │           │            │
               │           │ [mediator assigns intervention]
               │           ↓            │
               │    ┌──────────────┐   │
               │    │ Intervention │   │
               │    │   Assigned   │   │
               │    └──────┬───────┘   │
               │           │            │
               │           │ [student completes module]
               │           ↓            │
               │    ┌──────────────┐   │
               │    │ Intervention │   │
               │    │  Completed   │   │
               │    └──────┬───────┘   │
               │           │            │
               │           │ [post-assessment completed]
               │           ↓            │
               │    ┌──────────────┐   │
               │    │  Rewarded    │   │
               │    │ (Δ computed) │   │
               │    └──────┬───────┘   │
               │           │            │
               │           │ [cycle++]  │
               │           ↓            │
               └───────────┴────────────┘
                   [continue or complete]
                           ↓
                    ┌──────────────┐
                    │  (Terminal)  │
                    │  Completed   │
                    └──────────────┘
```

**States**:
1. **Not Assessed**: Initial state; student belum mengisi instrumen.
2. **Assessed**: Student has factor scores (4D+2D+ω).
3. **Intervention Assigned**: Mediator has assigned a module (quadrant).
4. **Intervention Completed**: Student finished module execution.
5. **Rewarded**: Post-assessment done, Δ computed, bandit updated.
6. **Completed**: Terminal state (all cycles done).

**Transitions**:
- `[assessment completed]`: Instrumen diisi → scores computed.
- `[mediator assigns intervention]`: Policy recommendation accepted/overridden.
- `[student completes module]`: Module marked as done (timestamp).
- `[post-assessment completed]`: Post-test scores available.
- `[cycle++]`: Reward computed → loop back to Assessed for next cycle.
- `[continue or complete]`: Decision point (continue rotasi vs graduate).

---

## 2. Detailed State Machine: Intervention Assignment Sub-Process

**Focus**: State machine untuk proses mediator decision-making (Level 2 dalam hierarki UI).

```
                    ┌──────────────┐
                    │   Assessed   │
                    └──────┬───────┘
                           │
                           │ [mediator clicks student]
                           ↓
                    ┌──────────────┐
                    │  Reviewing   │
                    │   Profile    │
                    └──────┬───────┘
                           │
                           │ [clicks "View Recommendation"]
                           ↓
                    ┌──────────────┐
                    │ Recommendation│
                    │   Pending    │
                    └──────┬───────┘
                           │
           ┌───────────────┼───────────────┐
           │               │               │
    [accept]        [override]        [cancel]
           │               │               │
           ↓               ↓               ↓
    ┌──────────┐   ┌──────────────┐ ┌──────────────┐
    │ Assigning│   │  Overriding  │ │  Cancelled   │
    │ (logging)│   │ (input req.) │ │ (back to     │
    └────┬─────┘   └──────┬───────┘ │  Reviewing)  │
         │                │         └──────────────┘
         │ [log success]  │ [rationale entered]
         │                │
         ↓                ↓
    ┌─────────────────────────┐
    │   Intervention Assigned │
    │  (state persisted in DB)│
    └─────────────────────────┘
```

**States**:
- **Reviewing Profile**: Mediator melihat 4D/2D/ω (Level 1 UI).
- **Recommendation Pending**: Sistem menampilkan recommendation panel (Level 2 UI).
- **Assigning**: Accepting sistem recommendation → log ke DB.
- **Overriding**: Mediator input custom quadrant + rationale.
- **Cancelled**: Mediator membatalkan → back to profile.
- **Intervention Assigned**: Final state → student moves to "Intervention Assigned" dalam main lifecycle.

**Guards** (conditions untuk transitions):
- `[ω ≥ 0.60]`: Accept transition allowed only if reliability acceptable.
- `[ω < 0.60]`: Warning displayed; override required atau force-cycle suggested.
- `[repetition <2x]`: Safe constraint; 3rd consecutive blocked.

---

## 3. State Invariants (Constraints)

### 3.1 Invariant 1: No Intervention Without Assessment

**Formal**:
```
∀ student s, ∀ time t:
  state(s, t) = "Intervention Assigned" ⇒ ∃ t' < t: state(s, t') = "Assessed"
```

**Implementation**: FK constraint `interventions.student_id` → `factor_scores.student_id` (must exist).

---

### 3.2 Invariant 2: No Reward Without Completed Intervention

**Formal**:
```
∀ intervention i:
  reward(i) ≠ NULL ⇒ completed_at(i) ≠ NULL
```

**Implementation**: Application logic checks `completed_at` before computing reward; DB trigger optional.

---

### 3.3 Invariant 3: Cycle Increment Only After Reward

**Formal**:
```
∀ student s, ∀ cycle n:
  factor_scores(s, cycle=n+1) exists ⇒ ∃ reward(s, cycle=n)
```

**Implementation**: Workflow logic; UI disables "Start Next Cycle" until reward computed.

---

### 3.4 Invariant 4: Monotonic Timestamps

**Formal**:
```
assigned_at ≤ completed_at ≤ post_assessment_at ≤ reward_computed_at
```

**Implementation**: DB CHECK constraints on timestamps; application validation.

---

## 4. Event-Driven Transitions (Triggers)

### 4.1 Event: `assessment_completed`

**Trigger**: Student submits last item of instrumen.

**Actions**:
1. Validate responses (all items answered).
2. Compute factor scores (async job or sync if <2s).
3. Insert into `factor_scores` table.
4. Update student state: `Not Assessed` → `Assessed`.
5. Notify mediator dashboard (new student available).

**Rollback**: If scoring fails (e.g., >20% missing), revert to `Not Assessed`, flag student.

---

### 4.2 Event: `intervention_assigned`

**Trigger**: Mediator clicks "Accept" or submits "Override".

**Actions**:
1. Validate constraints (safe rotation: no 3x repetition).
2. Insert into `interventions` table (student_id, quadrant, axis, assigned_by, assigned_at).
3. Insert into `bandit_events` (action, context_vec, propensity, predicted_reward).
4. Update student state: `Assessed` → `Intervention Assigned`.
5. Trigger email/notification ke student (module link).

**Rollback**: If constraint violation, show error toast, remain in `Recommendation Pending`.

---

### 4.3 Event: `intervention_completed`

**Trigger**: Student marks module as done (or instructor confirms).

**Actions**:
1. Update `interventions.completed_at = now()`.
2. Optionally compute `duration_min`.
3. Update student state: `Intervention Assigned` → `Intervention Completed`.
4. Trigger post-assessment notification (email/SMS).

---

### 4.4 Event: `post_assessment_completed`

**Trigger**: Student submits post-test.

**Actions**:
1. Validate responses.
2. Compute factor scores (cycle+1).
3. Insert into `factor_scores` (cycle = previous + 1).
4. Trigger reward computation (async batch or immediate if critical path).

---

### 4.5 Event: `reward_computed`

**Trigger**: Batch job computes Δ from pre-post scores.

**Actions**:
1. Fetch pre (cycle N) and post (cycle N+1) scores.
2. Compute deltas (Δ_AC, Δ_CE, Δ_RO, Δ_AE, Δ_Grasping, Δ_Transforming).
3. Insert into `rewards` table.
4. Update `bandit_events.observed_reward`.
5. Update student state: `Intervention Completed` → `Rewarded`.
6. Trigger policy update (Thompson Sampling posterior update).

---

### 4.6 Event: `cycle_increment`

**Trigger**: Mediator or system decides to continue (cycle < max_cycles).

**Actions**:
1. Update cycle counter (application logic, not DB field).
2. Re-compute policy recommendation (new context from cycle N+1 scores).
3. Update student state: `Rewarded` → `Assessed` (loop back).

---

### 4.7 Event: `graduation`

**Trigger**: All cycles completed (e.g., 4 cycles done).

**Actions**:
1. Mark student as `active = false` (soft delete).
2. Update state: `Rewarded` → `Completed` (terminal).
3. Generate final report (summary of all interventions + outcomes).

---

## 5. Concurrent States (Orthogonal Regions)

**Scenario**: Student bisa memiliki multiple interventions concurrent (misal, 2 modules paralel).

**Design Decision**: **NOT SUPPORTED** dalam v1 baseline. Rationale:
- Complexity: Reward attribution ambiguous (which module caused Δ?).
- Cognitive load: Mediator confusion (which intervention active?).
- Sequential safer: Clear causality (intervention_i → reward_i → intervention_i+1).

**Future**: If multi-module needed, decompose ke sub-states dengan dependency DAG.

---

## 6. Timeout & Error States

### 6.1 Timeout State: `Intervention_Stale`

**Condition**: `assigned_at + 72 hours < now() AND completed_at IS NULL`.

**Actions**:
1. Flag intervention as stale (yellow badge in UI).
2. Notify mediator: "Student A has not completed module for 3 days."
3. Optional: Auto-escalate to admin if >7 days.

**Recovery**:
- Mediator follows up with student → intervention completed → normal flow.
- Mediator cancels intervention → INSERT new intervention (reset).

---

### 6.2 Error State: `Assessment_Invalid`

**Condition**: Responses validation fails (e.g., all same value = straight-lining).

**Actions**:
1. Mark assessment as invalid (flag in `responses` metadata).
2. Do NOT compute factor scores.
3. Notify mediator: "Student B's assessment flagged for review."
4. Mediator reviews manually → accepts or requests re-assessment.

**Recovery**:
- Accept: Override flag → compute scores (with caveat).
- Re-assess: Student re-takes instrumen → new responses.

---

### 6.3 Error State: `Reward_Computation_Failed`

**Condition**: Post-assessment missing or corrupt after 14 days.

**Actions**:
1. Mark reward as `NULL` permanently (do NOT retry indefinitely).
2. Log error to audit trail.
3. Notify admin: "Reward computation failed for Intervention X."
4. Exclude from OPE analysis (propensity logged but reward missing).

---

## 7. State Persistence (Database Mapping)

| State | DB Representation |
|-------|-------------------|
| Not Assessed | `factor_scores` WHERE `student_id = X` → 0 rows |
| Assessed | `factor_scores` WHERE `student_id = X AND cycle = N` → 1 row |
| Intervention Assigned | `interventions` WHERE `student_id = X AND completed_at IS NULL` → 1 row |
| Intervention Completed | `interventions` WHERE `completed_at IS NOT NULL` → 1 row |
| Rewarded | `rewards` WHERE `student_id = X AND cycle = N` → 1 row |
| Completed | `students.active = false` |

**Query untuk Current State**:
```sql
SELECT 
  CASE 
    WHEN NOT EXISTS (SELECT 1 FROM factor_scores WHERE student_id = :sid) 
      THEN 'Not Assessed'
    WHEN EXISTS (SELECT 1 FROM interventions WHERE student_id = :sid AND completed_at IS NULL)
      THEN 'Intervention Assigned'
    WHEN EXISTS (SELECT 1 FROM interventions WHERE student_id = :sid AND completed_at IS NOT NULL 
                  AND NOT EXISTS (SELECT 1 FROM rewards WHERE intervention_id = interventions.id))
      THEN 'Intervention Completed'
    WHEN EXISTS (SELECT 1 FROM rewards WHERE student_id = :sid)
      THEN 'Rewarded'
    WHEN students.active = false
      THEN 'Completed'
    ELSE 'Assessed'
  END AS current_state
FROM students WHERE id = :sid;
```

---

## 8. State Machine Verification (Formal Methods)

### 8.1 Liveness Property

**Property**: "Every student eventually reaches terminal state (Completed) or error state."

**Verification**:
- All paths in FSM lead to terminal (Completed) or timeout/error states.
- No infinite loops without exit condition.
- Timeouts prevent indefinite waiting (staleness → escalation → resolution).

**Tool**: Model checker (e.g., TLA+ spec; future work).

---

### 8.2 Safety Property

**Property**: "Student never in two incompatible states simultaneously."

**Verification**:
- States mutually exclusive (no concurrent Assessed + Intervention Assigned).
- DB constraints enforce uniqueness (e.g., 1 active intervention per student per cycle).

---

### 8.3 Reachability Property

**Property**: "All valid states reachable from initial state."

**Verification**:
- Not Assessed → Assessed → Intervention Assigned → Completed (happy path).
- Error states reachable via timeout/validation failures (unhappy path).
- No orphaned states (all states have incoming edges).

---

## 9. Example State Trace (Scenario)

**Scenario**: Student A completes 2 cycles.

| Time | Event | State Before | State After | DB Action |
|------|-------|--------------|-------------|-----------|
| T0 | Student created | - | Not Assessed | INSERT students |
| T1 | Pre-assessment completed | Not Assessed | Assessed | INSERT factor_scores (cycle=1) |
| T2 | Mediator assigns CE | Assessed | Intervention Assigned | INSERT interventions, bandit_events |
| T3 | Student completes CE module | Intervention Assigned | Intervention Completed | UPDATE interventions.completed_at |
| T4 | Post-assessment completed | Intervention Completed | (transitioning) | INSERT factor_scores (cycle=2) |
| T5 | Reward computed | (transitioning) | Rewarded | INSERT rewards, UPDATE bandit_events |
| T6 | Cycle increment | Rewarded | Assessed | (logical cycle++) |
| T7 | Mediator assigns RO | Assessed | Intervention Assigned | INSERT interventions, bandit_events |
| T8 | Student completes RO module | Intervention Assigned | Intervention Completed | UPDATE interventions.completed_at |
| T9 | Post-assessment completed | Intervention Completed | (transitioning) | INSERT factor_scores (cycle=3) |
| T10 | Reward computed | (transitioning) | Rewarded | INSERT rewards, UPDATE bandit_events |
| T11 | Graduation (2 cycles done) | Rewarded | Completed | UPDATE students.active = false |

---

## 10. State Diagram for Mediator UI (Client-Side)

**Purpose**: UI state management (React/Vue state machine).

```
    ┌─────────────┐
    │   Idle      │ (no student selected)
    └──────┬──────┘
           │
           │ [user clicks student card]
           ↓
    ┌─────────────┐
    │  Loading    │ (fetch student data)
    └──────┬──────┘
           │
           │ [data fetched]
           ↓
    ┌─────────────┐
    │  Viewing    │ (show 4D/2D/ω)
    │   Profile   │
    └──────┬──────┘
           │
           │ [user clicks "View Recommendation"]
           ↓
    ┌─────────────┐
    │  Showing    │ (recommendation panel visible)
    │Recommendation│
    └──────┬──────┘
           │
    ┌──────┼──────┐
    │      │      │
[Accept] [Override] [Cancel]
    │      │      │
    ↓      ↓      ↓
┌───────┐┌──────┐┌──────────┐
│Confirm││Input ││ Viewing  │
│Dialog ││Form  ││ Profile  │
└───┬───┘└───┬──┘└──────────┘
    │        │
    │ [confirm] [submit]
    ↓        ↓
┌──────────────┐
│  Submitting  │ (POST /intervention)
└──────┬───────┘
       │
       │ [success/error]
       ↓
┌──────────────┐
│  Feedback    │ (toast notification)
│  → Idle      │
└──────────────┘
```

**Implementation**: XState (TypeScript) atau similar state machine library.

---

## 11. State Machine Testing Strategy

### 11.1 Unit Tests (State Transitions)

```python
def test_assessment_to_assigned():
    student = create_student(state="Assessed")
    intervention = assign_intervention(student, quadrant="CE")
    assert student.state == "Intervention Assigned"
    assert intervention.quadrant == "CE"
    assert bandit_event_exists(student, action="CE")
```

---

### 11.2 Integration Tests (E2E Workflow)

```python
def test_full_cycle():
    student = create_student()
    # Pre-assessment
    submit_responses(student, cycle=1)
    assert student.state == "Assessed"
    # Assign intervention
    assign_intervention(student, quadrant="CE")
    assert student.state == "Intervention Assigned"
    # Complete module
    complete_intervention(student)
    assert student.state == "Intervention Completed"
    # Post-assessment
    submit_responses(student, cycle=2)
    # Compute reward (async)
    compute_reward(student)
    assert student.state == "Rewarded"
    assert reward_exists(student)
```

---

### 11.3 Property-Based Tests (Invariants)

```python
@given(st.student_states())
def test_no_reward_without_completion(student):
    if has_reward(student):
        assert has_completed_intervention(student)
```

---

## 12. Kesimpulan

State machine ini:
1. ✅ **Formalizes** lifecycle intervensi dengan states, transitions, guards, actions.
2. ✅ **Enforces** invariants (no intervention without assessment, etc.).
3. ✅ **Handles** timeouts & errors (staleness, invalid data).
4. ✅ **Maps** cleanly ke DB schema (`interventions.completed_at`, `students.active`).
5. ✅ **Testable** via unit, integration, property-based tests.
6. ✅ **Traceable** via audit trail (state changes logged in bandit_events, notes).

**Next Steps**:
- Implement state machine library (backend: Python `transitions`, frontend: XState).
- Add state guards to API endpoints (prevent invalid transitions).
- Monitoring state distribution (dashboard: N students per state).
- Formal verification (TLA+ spec; PhD-level rigor).
