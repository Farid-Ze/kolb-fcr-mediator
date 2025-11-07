# Model Mental Interaksi Manusia–Komputer: Mediator–Mesin Collaborative Decision Making

## Abstrak

Dokumen ini menguraikan model mental interaksi untuk Kolb-FCR Mediator Platform berdasarkan teori HCI yang established: Norman's Action Cycle, Distributed Cognition, Cognitive Load Theory, Information Foraging Theory, dan Activity Theory. Model ini dirancang untuk mendukung mediator dalam membuat keputusan intervensi pembelajaran yang objektif, interpretable, dan accountable.

**Prinsip Kunci**: Mesin menyediakan rekomendasi berbasis data (4D+2D scores, ω, confidence); Mediator memiliki agency penuh untuk menerima, memodifikasi, atau menolak; Sistem mendokumentasi semua keputusan untuk audit trail dan continuous learning.

---

## Ruang Lingkup & Non-Redundansi

Dokumen ini adalah sumber kanonik untuk: (a) model mental interaksi manusia–komputer, (b) arsitektur interaksi dan pola UI, dan (c) implikasi desain yang dapat ditindaklanjuti untuk mediator dan admin.

- Untuk peta teori formal lengkap beserta sitasi akademik dan metrik evaluasi lintas-teori, rujuk `docs/hci/Cognitive_Framework_Map.md` (bukan diulang di sini).
- Untuk hierarki dashboard dan spesifikasi struktur layar, rujuk `docs/hci/Dashboard_Hierarchy_Spec.md` dan `docs/hci/Interaction_Flow.md`.
- Untuk pemetaan data→UI, rujuk `docs/hci/Data_to_UI_Mapping.md`.

Dengan demikian, dokumen ini menghindari pengulangan definisi teori yang telah dikurasi di peta teori dan fokus pada “bagaimana mediator berinteraksi” end-to-end.

## 1. Teori Landasan HCI

### 1.1 Norman's Seven Stages of Action (Norman, 2013)

**Gulf of Execution** (Mediator → Sistem):
1. **Goal**: "Assign intervensi yang optimal untuk student X"
2. **Plan**: "Lihat skor 4D/2D, reliability, rekomendasi sistem"
3. **Specify**: "Klik student card → review recommendation panel"
4. **Perform**: "Klik 'Assign' atau 'Override' dengan rationale"

**Gulf of Evaluation** (Sistem → Mediator):
5. **Perceive**: "Melihat radar chart 4D, bar chart 2D, ω badge, confidence level"
6. **Interpret**: "Imbalance Grasping > Transforming → prioritas Grasping axis"
7. **Compare**: "Apakah rekomendasi sesuai dengan observasi saya?"

**Design Implication**:
- **Meminimalkan Gulf of Execution**: Single-click actions, clear affordances, feedback langsung.
- **Meminimalkan Gulf of Evaluation**: Visualisasi yang self-explanatory, color coding consistency, tooltips untuk ω.

---

### 1.2 Distributed Cognition (Hutchins, 1995)

**Sistem sebagai Cognitive Artifact**:
- **Memory**: Sistem menyimpan history intervensi, scores, rationale → Mediator tidak perlu recall manual.
- **Computation**: Sistem menghitung skor 4D/2D, ω, confidence → Mediator fokus pada interpretasi & decision.
- **Representation**: Radar chart, bar chart, confidence meter → External representations yang mengurangi cognitive load.

**Cognitive Distribution**:
```
[Mediator Mind]       [System Memory]       [Database]
  ↓ Interpret           ↓ Fetch                ↓ Store
[UI Visualization] ←→ [API Logic] ←→ [Schema]
```

**Design Implication**:
- Data harus tersedia in-context (no excessive navigation).
- History harus visible untuk pattern recognition.
- Logging automatic (no manual documentation burden).

---

### 1.3 Cognitive Load Theory (Sweller, 1988)

**Intrinsic Load** (inherent complexity):
- Memahami Kolb's 4D model (AC, CE, RO, AE).
- Memahami bipolar axes (Grasping vs Transforming).
- Menilai reliability (ω) dan confidence.

**Extraneous Load** (design-induced):
- ❌ **AVOID**: Multiple clicks untuk melihat data terkait.
- ❌ **AVOID**: Jargon tanpa explanation.
- ❌ **AVOID**: Overplotting dalam chart.
- ✅ **MINIMIZE**: Progressive disclosure, tooltips, visual hierarchy.

**Germane Load** (schema construction):
- ✅ **SUPPORT**: Onboarding tutorial untuk model mental Kolb.
- ✅ **SUPPORT**: Micro-training saat deviasi terdeteksi.
- ✅ **SUPPORT**: Consistent visual metaphors (e.g., ω badge selalu di posisi yang sama).

**Design Implication**:
- **Level 0 (Cohort Overview)**: High-level KPIs only → Low intrinsic load.
- **Level 1 (Individual Profile)**: 4D+2D+ω → Medium intrinsic load.
- **Level 2 (Recommendation)**: Action + Rationale + Confidence → Focused germane load.
- **Level 3 (Audit)**: Historical trends + OPE metrics → For expert review only.

---

### 1.4 Information Foraging Theory (Pirolli & Card, 1999)

**Information Scent**:
- **Strong Scent**: "Student A has low ω (0.55) → Recommendation cautious" → Mediator knows to review carefully.
- **Weak Scent**: "Recommendation: CE" without rationale → Mediator unsure → Requires drilling down.

**Patch Model**:
- **Cohort View** = High-level patch → Quick scan untuk identify students needing attention.
- **Individual View** = Detailed patch → Deep dive untuk specific student.
- **Cost of Navigation**: Harus minimal (single click dari cohort → individual).

**Design Implication**:
- **Scent-rich UI**: Color coding (red = low ω, green = high confidence), badges, alerts.
- **Minimize Patch Switching**: In-place expansion (e.g., accordion) vs new page.
- **Information Diet**: Mediator harus bisa "forage" efficiently tanpa information overload.

---

### 1.5 Activity Theory (Engeström, 1987)

**Activity Structure**:
```
Subject: Mediator
Object: Optimal intervention for student (transform to → successful learning)
Tools: Dashboard UI, 4D/2D scores, recommendations, audit trail
Community: Team mediators, admin
Rules: No personality labeling, ω threshold (0.60), no repetition >2x
Division of Labor: Sistem = recommendation; Mediator = decision; Admin = oversight
```

**Contradictions & Resolutions**:
- **Contradiction 1**: "Sistem rekomendasi CE, tapi observasi saya menunjukkan student butuh RO"
  - **Resolution**: Override capability + mandatory rationale logging.
- **Contradiction 2**: "ω terlalu rendah (0.50), tapi tidak ada waktu untuk re-assess"
  - **Resolution**: Force-cycle fallback (rotasi mekanis) + flag untuk follow-up.

**Design Implication**:
- System harus support **agency** mediator (bukan autopilot).
- Rules harus encoded (safe constraints: no repetition >2x).
- Audit trail untuk **accountability** dan continuous improvement.

---

## 2. Aktor & Model Mental

### 2.1 Mediator (Primary User)

**Mental Model**:
- "Student memiliki profil learning style (4D: AC, CE, RO, AE)."
- "Ketidakseimbangan pada satu axis (Grasping atau Transforming) menunjukkan area prioritas."
- "Reliability (ω) menunjukkan seberapa percaya saya terhadap skor ini."
- "Sistem memberikan rekomendasi berbasis data, tapi saya yang memutuskan."
- "Semua keputusan saya tercatat untuk evaluasi dan pembelajaran."

**Goals**:
1. Assign intervensi yang tepat untuk setiap student (effectiveness).
2. Minimize waktu per decision (efficiency).
3. Maintain fairness dan objectivity (avoid bias).
4. Learn from outcomes untuk improve future decisions.

**Pain Points**:
- Information overload jika terlalu banyak metrics.
- Uncertainty saat ω rendah atau confidence rendah.
- Fear of making wrong decision tanpa rationale yang clear.

**Design Implication**:
- Dashboard harus prioritize **actionable insights**, bukan raw data.
- Uncertainty harus **visible dan explained** (ω badge, confidence level).
- Rationale harus **auto-generated** (mediator hanya review, not compose from scratch).

---

### 2.2 Mahasiswa (Indirect User)

**Mental Model**: N/A (mahasiswa tidak berinteraksi dengan dashboard).

**Touchpoint**:
1. Mengisi instrumen (Google Form atau dedicated app) → generates responses.
2. Menerima module assignment dari mediator → executes intervention.
3. Mengisi post-assessment mini-check → generates reward signal.

**Design Implication**:
- UI instrumen harus mobile-friendly, low cognitive load (clear Likert scale).
- No feedback tentang "kepribadian" atau "profil" ke mahasiswa (ethical consideration).

---

### 2.3 Admin (Secondary User)

**Mental Model**:
- "Saya perlu monitor apakah mediator menggunakan sistem dengan benar."
- "Saya perlu evaluasi apakah policy (LinTS) effective."
- "Saya perlu detect bias atau deviasi dari protocol."

**Goals**:
1. Oversight: Apakah mediator follow best practices?
2. Evaluation: Apakah intervensi effective (OPE metrics)?
3. Improvement: Identifikasi bottlenecks atau systematic biases.

**Design Implication**:
- Audit dashboard: Distribusi aksi per mediator, per quadrant, per axis.
- OPE metrics: SNIPS, DR estimates untuk policy comparison.
- Alert system: Auto-detect repetition >2x, ω trend drop, staleness >72h.

---

## 3. Hierarki Interaksi (Information Architecture)

### 3.1 Level 0: Cohort Overview (Scanning)

**Purpose**: Quick scan untuk identify students needing attention.

**Layout** (inspired by Tufte's data-ink ratio):
```
┌─────────────────────────────────────────────────────────────┐
│ Cohort: 2025-A (N=35)                        [Filter] [Sort]│
├─────────────────────────────────────────────────────────────┤
│ KPI Summary:                                                 │
│  • Avg ω: 0.72  • Low ω (< 0.60): 3 students               │
│  • Open Interventions: 5  • Completed This Week: 12         │
├─────────────────────────────────────────────────────────────┤
│ Student Cards (Grid View):                                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │ Student A   │  │ Student B   │  │ Student C   │        │
│  │ ω: 0.75 🟢 │  │ ω: 0.55 🔴 │  │ ω: 0.68 🟡 │        │
│  │ 2D: G↑ T→  │  │ 2D: G→ T↓  │  │ 2D: G↓ T↑  │        │
│  │ [Open Int.] │  │ [New Rec.]  │  │ [Completed] │        │
│  └─────────────┘  └─────────────┘  └─────────────┘        │
└─────────────────────────────────────────────────────────────┘
```

**Visual Encoding**:
- **Color**: ω badge (green ≥0.70, yellow 0.60–0.69, red <0.60).
- **Arrow**: 2D direction (↑ positive imbalance, ↓ negative, → balanced).
- **Status**: Tag (Open, New Rec., Completed, Flagged).

**Interaction**:
- Hover: Tooltip dengan latest score details.
- Click: Drill-down ke Level 1 (Individual Profile).
- Filter: By ω, by status, by axis imbalance.
- Sort: By ω (ascending), by intervention date, by name.

**Cognitive Load**: **Low** (gestalt principles, pre-attentive processing via color).

---

### 3.2 Level 1: Individual Profile (Understanding)

**Purpose**: Deep understanding of student's learning style profile.

**Layout**:
```
┌─────────────────────────────────────────────────────────────┐
│ Student: A (ID: xxx-xxx)                    ω: 0.75 🟢      │
├─────────────────────────────────────────────────────────────┤
│ 4D Profile (Radar Chart):        2D Summary (Bar Chart):    │
│        AC                                                    │
│       /  \                         Grasping:  ████████ +1.2 │
│      /    \                        Transforming: ██ +0.3    │
│    CE──────AE                                               │
│      \    /                       ω Components:              │
│       \  /                         AC: 0.78  CE: 0.72       │
│        RO                          RO: 0.74  AE: 0.76       │
│                                                              │
├─────────────────────────────────────────────────────────────┤
│ History (Timeline):                                          │
│  Cycle 1 → Intervention (CE) → Cycle 2 (+Δ Grasping: 0.8)  │
│  Cycle 2 → Intervention (RO) → Cycle 3 (+Δ Transforming: 0.5)│
├─────────────────────────────────────────────────────────────┤
│ [View Recommendation] [Add Note] [View Full History]        │
└─────────────────────────────────────────────────────────────┘
```

**Visual Encoding**:
- **Radar Chart**: Standard 4D representation (familiar to Kolb users).
- **Bar Chart**: 2D imbalance dengan directionality (+ = higher, - = lower).
- **Timeline**: Chronological dengan outcome indicators (green = positive Δ).

**Interaction**:
- Hover pada chart: Show exact values.
- Click timeline entry: Expand details (pre/post scores, rationale).
- Click "View Recommendation": Navigate ke Level 2.

**Cognitive Load**: **Medium** (requires interpretation of 4D model, but visual aids support).

---

### 3.3 Level 2: Recommendation & Decision (Acting)

**Purpose**: Review sistem recommendation dan make decision.

**Layout**:
```
┌─────────────────────────────────────────────────────────────┐
│ Recommendation for Student A                                │
├─────────────────────────────────────────────────────────────┤
│ Suggested Intervention: [AC] (Grasping Axis)               │
│ Confidence: ████████░░ 82%                                  │
│                                                              │
│ Rationale:                                                   │
│  1. Axis targeted: Grasping (imbalance magnitude: 1.2)      │
│  2. AC quadrant selected (LinTS posterior favors AC)        │
│  3. Safe constraint: No repetition detected                 │
│  4. Reliability: ω = 0.75 (acceptable threshold)            │
│                                                              │
│ Predicted Resistance: Low (18%)                             │
│  Top Features: Recent positive Δ, No repetition pattern     │
│                                                              │
├─────────────────────────────────────────────────────────────┤
│ [✓ Accept] [✎ Override] [? Request Alt. Recommendation]    │
│                                                              │
│ If Override:                                                 │
│  Select Quadrant: [CE] [RO] [AC] [AE]                       │
│  Rationale (required): [Text input]                         │
└─────────────────────────────────────────────────────────────┘
```

**Visual Encoding**:
- **Confidence Meter**: Progress bar dengan percentage (clear affordance).
- **Rationale List**: Numbered, clear hierarchy (1 = most important).
- **Resistance Badge**: Color-coded (green = low, red = high).

**Interaction**:
- **Accept**: Single click → Assign intervention → Confirmation toast.
- **Override**: Dropdown quadrant + mandatory text input → Confirmation dialog.
- **Request Alt**: Re-run policy with different constraints (advanced feature).

**Cognitive Load**: **Medium-High** (decision-critical, but rationale reduces uncertainty).

---

### 3.4 Level 3: Audit & Evaluation (Reflecting)

**Purpose**: Retrospective analysis untuk learning & accountability.

**Layout**:
```
┌─────────────────────────────────────────────────────────────┐
│ Audit Dashboard (Admin View)                                │
├─────────────────────────────────────────────────────────────┤
│ Policy Performance (OPE Metrics):                            │
│  • SNIPS Estimate: 0.68 ± 0.12                              │
│  • DR Estimate: 0.71 ± 0.09                                 │
│  • Baseline (Random): 0.45                                   │
│                                                              │
│ Action Distribution:                                         │
│  CE: 28%  RO: 24%  AC: 26%  AE: 22% (balanced ✓)           │
│                                                              │
│ Mediator Activity:                                           │
│  Override Rate: 12% (within acceptable range)                │
│  Avg Decision Time: 3.2 min                                  │
│                                                              │
│ Alerts:                                                      │
│  🔴 3 students with staleness >72h                          │
│  🟡 1 student with repetition flag (2x CE consecutive)      │
├─────────────────────────────────────────────────────────────┤
│ [Export Report] [Trigger Micro-Training] [View Details]     │
└─────────────────────────────────────────────────────────────┘
```

**Visual Encoding**:
- **Metrics**: With confidence intervals (uncertainty quantification).
- **Distribution**: Bar chart atau pie chart (Gestalt: closure).
- **Alerts**: Icon + color + count (pre-attentive attention grabbing).

**Interaction**:
- Click metric: Drill-down ke individual student contributions.
- Click alert: Navigate ke flagged students.
- Export: CSV/PDF untuk external analysis.

**Cognitive Load**: **High** (expert-level analytics, but for admin only).

---

## 4. Prinsip UX Non-Negotiable

### 4.1 Progressive Disclosure (Miller, 1956)

**Rationale**: Working memory capacity ~7±2 chunks.

**Implementation**:
- Level 0: 5–7 KPIs only.
- Level 1: 4D+2D+ω (total ~10 data points).
- Level 2: Recommendation + 4-item rationale.
- Level 3: Expandable sections (collapse by default).

---

### 4.2 Reliability Salience (Trust Calibration)

**Rationale**: Mediator harus know when to trust system (Lee & See, 2004).

**Implementation**:
- ω badge always visible (Level 0, 1, 2).
- Color coding: Red (<0.60) → "Caution: Low reliability" tooltip.
- Fallback: ω <0.60 → "Consider force-cycle (rotation) instead" suggestion.

---

### 4.3 Interpretability (Explainable AI)

**Rationale**: Black-box recommendations → low trust → low adoption (Ribeiro et al., 2016).

**Implementation**:
- Rationale list: Feature-based explanation (axis, magnitude, constraints, ω).
- Resistance prediction: SHAP top-3 features shown.
- No jargon: "Imbalance magnitude: 1.2" instead of "||Δ||: 1.2".

---

### 4.4 Asynchronous Workflow (Attention Budget)

**Rationale**: Mediator tidak harus assign segera (interruption = cognitive cost).

**Implementation**:
- Recommendations persisted (not ephemeral).
- Staleness flag: >72h → yellow alert (but not blocking).
- Batch mode: Select multiple students → assign same intervention (if appropriate).

---

### 4.5 Error Prevention (Safe Constraints)

**Rationale**: Repetition >2x = lock-in risk (violates FCR principle).

**Implementation**:
- UI blocks selection of repeated quadrant (grayed out).
- Override requires explicit rationale (forcing function).
- Confirmation dialog: "This is 3rd consecutive CE. Are you sure?"

---

### 4.6 Audit Trail (Accountability + Learning)

**Rationale**: Every decision documented for OPE & bias detection.

**Implementation**:
- Auto-logging: No manual effort from mediator.
- Timestamped: Who, what, when, why (rationale).
- Immutable: bandit_events table (append-only).

---

## 5. Interaction Patterns (Design Patterns)

### 5.1 Drill-Down Navigation

**Pattern**: Overview → Detail → Decision.

**Rationale**: Shneiderman's Visual Information Seeking Mantra: "Overview first, zoom and filter, then details on demand."

**Implementation**:
- Cohort cards → Click → Individual profile → Click recommendation → Decision panel.
- Breadcrumb: "Cohort 2025-A > Student A > Recommendation".

---

### 5.2 In-Place Expansion (Accordion)

**Pattern**: Expandable sections untuk optional details.

**Rationale**: Minimize navigation cost (Information Foraging).

**Implementation**:
- History timeline: Click entry → Expand pre/post scores inline.
- Rationale: Click "Show more" → Expand full context (4–8 items).

---

### 5.3 Confirmation Dialog (Critical Actions)

**Pattern**: Two-step commit untuk irreversible actions.

**Rationale**: Error prevention (Norman, 2013).

**Implementation**:
- Assign intervention: "Confirm assignment of AC to Student A?" → [Yes] [Cancel].
- Override: "You are overriding system recommendation. Confirm?" → [Yes] [Cancel].

---

### 5.4 Toast Notifications (Feedback)

**Pattern**: Non-blocking, temporary feedback.

**Rationale**: Gulf of Evaluation (immediate feedback).

**Implementation**:
- Success: "Intervention assigned successfully" (green, 3s).
- Warning: "Low ω detected. Review scores carefully" (yellow, 5s).
- Error: "Failed to assign. Retry?" (red, persistent until dismissed).

---

## 6. Non-Negotiable Rules (Encoded in UI)

| Rule | UI Enforcement | Rationale |
|------|----------------|-----------|
| Tidak label kepribadian | No "You are a Diverger" language | Ethical: Avoid trait attribution |
| ω harus terlihat | Badge di Level 0, 1, 2 | Trust calibration |
| Rekomendasi punya alasan | Rationale list mandatory | Interpretability |
| Tidak repetisi >2x | UI blocks 3rd consecutive | Safe rotation (FCR principle) |
| Semua tindakan tercatat | Auto-logging (no opt-out) | Accountability + OPE |

---

## 7. Mapping Mental Model → UI Components

| Mental Model Concept | UI Component | Visual Encoding |
|---------------------|--------------|-----------------|
| "4D profile" | Radar chart | Geometric shape (quadrants visible) |
| "2D imbalance" | Bar chart (bidirectional) | Length + direction (+ / -) |
| "Reliability ω" | Badge + color | Green/Yellow/Red (traffic light metaphor) |
| "Confidence" | Progress bar + % | Filled proportion (analog) |
| "History" | Timeline (chronological) | Left-to-right, icons for events |
| "Recommendation" | Card with CTA buttons | Primary action prominent (Accept = green) |
| "Rationale" | Ordered list | Hierarchy (1, 2, 3, 4) |
| "Resistance" | Badge + top features | Color + expandable details |

---

## 8. Kesimpulan

Model mental HCI ini memastikan:
1. ✅ **Gulf minimized**: Clear mappings antara intention → action → feedback.
2. ✅ **Cognitive load optimized**: Progressive disclosure, visual hierarchy, interpretability.
3. ✅ **Trust calibrated**: ω salience, rationale, confidence metrics.
4. ✅ **Agency preserved**: Mediator has final decision authority; sistem = advisory.
5. ✅ **Accountability**: Audit trail automatic; no manual documentation burden.
6. ✅ **Ethical**: No personality labeling; students not exposed to profiles.

**Next Steps**:
- Wireframe prototypes untuk Level 0, 1, 2.
- Usability testing dengan actual mediators (think-aloud protocol).
- Iterate based on feedback (Norman Cycle: perception → interpretation → comparison).
