# Rencana Kebijakan Intervensi & Evaluasi Off-Policy (OPE)

Dokumen ini menetapkan framework evaluasi kebijakan berbasis Off-Policy Evaluation (OPE) untuk Kolb-FCR Mediator Platform, sesuai standar causal inference (Dudík et al., 2014; Rosenbaum & Rubin, 1983).

## 1) Konteks & State Representation

- **State (S)**: 4D factor scores (AC, CE, RO, AE), 2D derived (Grasping, Transforming), reliability (ω per faktor), history actions (sequence).
- **Action (A)**: Quadrant assignment ∈ {CE, RO, AC, AE}.
- **Reward (R)**: Composite = 2·Δ_target + Δ_Grasping + Δ_Transforming (z-score deltas from pre→post).

## 2) Kebijakan (Policy)

- **LinTS (Thompson Sampling)**: Bayesian posterior sampling untuk action selection (Russo et al., 2018).
- **Safe Constraints**: Block 3rd consecutive same quadrant (Yamazaki, 2005: FCR principle).
- **ω Gating**: If ω < 0.60 → fallback force-cycle deterministik (Evidence_Base.md §4).
- **Rationale**: Auto-generated (axis, magnitude, constraints, ω) untuk mediator interpretability (Norman, 2013).

## 3) Evaluasi Off-Policy (OPE)

### 3.1 Estimator Utama: Doubly Robust (DR)

Formula (Dudík et al., 2014):

$$
\hat{V}_{DR}(\pi) = \frac{1}{n}\sum_{i=1}^{n} \left[\frac{\pi(a_i|x_i)}{\pi_0(a_i|x_i)}(r_i - \hat{r}(x_i, a_i)) + \hat{r}(x_i, a_i)\right]
$$

- $\pi$: target policy (LinTS).
- $\pi_0$: behavior policy (logged propensities).
- $\hat{r}(x,a)$: reward model (fitted from bandit_events).

### 3.2 Estimator Pembanding

- **IPS (Inverse Propensity Scoring)**: Unbiased jika positivity terpenuhi; high variance.
- **SNIPS (Self-Normalized IPS)**: Variance reduction via normalization; biased tapi stable.

### 3.3 Baseline Policies

- **Random**: Uniform sampling over {CE, RO, AC, AE}.
- **Force-Cycle**: Deterministic rotation AC→CE→RO→AE.

## 4) Prosedur Evaluasi Mingguan

1. **Data Collection**: Query `bandit_events` WHERE observed_reward IS NOT NULL AND ts > last_eval_date.
2. **Model Training**: Fit $\hat{r}(x,a)$ using XGBoost/RandomForest on logged data.
3. **OPE Computation**: Calculate $\hat{V}_{DR}(\pi_{LinTS})$, $\hat{V}_{DR}(\pi_{random})$, $\hat{V}_{DR}(\pi_{force-cycle})$.
4. **CI Bootstrap**: 1000× stratified bootstrap untuk confidence intervals (95%).
5. **Decision Rule**: If $\hat{V}_{DR}(\pi_{LinTS}) > \hat{V}_{DR}(\pi_{baseline}) + 0.5$ (effect size) dengan p < 0.05 → deploy LinTS; else fallback.

## 5) Audit & Bias Detection

- **Positivity Check**: Ensure min(π₀(a|x)) > 0.01 across context space; else trim outliers.
- **Distribution Audit**: χ² test untuk fairness distribusi aksi per subkelompok (gender, prodi).
- **Trimming**: Clip propensity weights [0.01, 0.99] untuk stabilitas SNIPS (Swaminathan & Joachims, 2015).
- **Cross-Fitting**: K-fold cross-fitting untuk $\hat{r}$ training (mengurangi overfitting bias).

## 6) Workflow Asinkron

- Reward diukur saat post-mini-check (setelah intervensi selesai).
- Staleness flag: >72 jam tanpa keputusan → alert mediator (Interaction_Flow.md).

## 7) Referensi Akademik

- Dudík, M., Erhan, D., Langford, J., & Li, L. (2014). Doubly robust policy evaluation and optimization. *Statistical Science*, 29(4), 485–511.
- Russo, D. J., Van Roy, B., Kazerouni, A., Osband, I., & Wen, Z. (2018). A tutorial on Thompson Sampling. *Foundations and Trends in Machine Learning*, 11(1), 1–96.
- Swaminathan, A., & Joachims, T. (2015). The self-normalized estimator for counterfactual learning. *NeurIPS*, 28.
- Yamazaki, Y. (2005). Learning styles and typologies of cultural differences. *IJIR*, 29(5), 521–548.

## 8) Referensi Silang

- State machine: `docs/database/State_Machine_Diagram.md`
- Data flow: `docs/database/Data_Flow_Diagram.md`
- Evidence base: `docs/evidence/Evidence_Base.md`
- Bias control: `docs/evidence/Bias_Control_Plan.md`
