# AdaBFM — Speaker Notes (Strict 12-Minute Oral)

> **Target pace:** **11:30** spoken delivery across 16 slides (**0:30 buffer** under a strict **12:00** cutoff, ~1,400 spoken words at ~130–135 wpm plus video pauses).
> **Hard pacing gates:** Hit **Slide 7 (Method)** by **3:25** · Hit **Slide 12 (Results)** by **7:15** · Wrap up by **11:30**.
> *(Notes live strictly here — nothing pops up on the slides.)*

| Slide | Section | Clicks | Time | Cumul. |
|---:|---|---:|---:|---:|
| 1 | Title | 0 | 0:20 | 0:20 |
| 2 | Motivation · Novel dynamics | 4 | 0:45 | 1:05 |
| 3 | Overview · We propose AdaBFM | 3 | 0:30 | 1:35 |
| 4 | Preliminaries · BFMs | 3 | 0:35 | 2:10 |
| 5 | Preliminaries · TD-JEPA | 2 | 0:45 | 2:55 |
| 6 | Motivation · The unlearning problem | 1 | 0:30 | **3:25** |
| 7 | Method · Pretraining to adaptation (A–D) | 5 | 0:55 | 4:20 |
| 8 | Method · Context & successor beliefs | 3 | 0:55 | 5:15 |
| 9 | Method · Belief-weighted critic & CT | 3 | 0:40 | 5:55 |
| 10 | Method · Task-compatible exploration | 3 | 0:50 | 6:45 |
| 11 | Qualitative · Belief ER vs. disagreement | 2 | 0:30 | **7:15** |
| 12 | Results · Overview (30/38 · ODRL & LAFAN1) | 1 | 0:40 | 7:55 |
| 13 | Results · Navigation (quant + geometry) | 3 | 0:55 | 8:50 |
| 14 | Results · Locomotion & G1 Humanoid | 1 | 1:00 | 9:50 |
| 15 | Results · Continually changing dynamics | 1 | 0:40 | 10:30 |
| 16 | Takeaways & Open directions | 3 | 0:40 | **11:10–11:30** |

> **Emergency trim rule (if behind schedule):** Shorten Slides 4–5 by 15s (skip reciting Bellman terms aloud), move briskly through Slide 7 Scenes B–D (10s saved), and summarize Slide 16's 4 directions in one sentence (15s saved).

---

### Slide 1 · Title (`0:20` · cumul. `0:20` · 0 clicks)
- Hi everyone, I'm Akash Karthikeyan from Mila and Université de Montréal, presenting **AdaBFM**, joint work with Tianwei Ni and Pierre-Luc Bacon.
- Behavioral Foundation Models promise zero-shot RL for any reward, but fail when deployment dynamics shift.
- Today I'll show how treating a BFM as an **adaptive dynamics prior** enables both zero-shot adaptation and fast, reward-free continual training.

---

### Slide 2 · Motivation (`0:45` · cumul. `1:05` · 4 clicks)
- BFMs separate *what to do* from *how the world moves*. Under training dynamics, zero-shot rollout works cleanly — but watch what happens when dynamics shift:
- `[Click 1 · Maze]` Deployed in an unseen maze, a frozen policy runs into a novel wall and gets stuck.
- `[Click 2 · Humanoid]` Trained on flat terrain, on a 5-degree slope the humanoid loses balance and falls.
- `[Click 3 · Hand]` With broken finger joints, a nominal hand policy drops the pen.
- At test time we have **no offline buffer**, **no online rewards**, and a **small interaction budget**.
- `[Click 4 · Question]` Can pretrained BFMs adapt to unseen dynamics without online reward feedback?

---

### Slide 3 · Overview (`0:30` · cumul. `1:35` · 3 clicks)
- Our core idea: treat a pretrained BFM as an **adaptive dynamics prior**, operating across two timescales.
- `[Click 1]` **Zero-shot adaptation**: combine causal context with recursive successor beliefs to adapt immediately with frozen weights.
- `[Click 2]` **Task-compatible exploration**: select behaviors that reduce dynamics uncertainty without drifting off task.
- `[Click 3]` **Reward-free continual training**: refine the successor model and policy from those online transitions within a tight budget.

---

### Slide 4 · Preliminaries · BFMs (`0:35` · cumul. `2:10` · 3 clicks)
- Briefly, standard BFMs work in three stages. First, pretrain a policy family $\{\pi_z\}$ from reward-free offline data, where each $z$ represents a linear reward $R_z(s) = \psi(s)^\top z$.
- `[Click 1]` Second, infer the task coordinate $z^*$ offline from reward-labeled samples via least squares.
- `[Click 2]` Third, retrieve $\pi_{z^*}$ and deploy it zero-shot with frozen parameters.
- `[Click 3]` That assumes dynamics stay fixed — it doesn't handle unseen deployment dynamics.

---

### Slide 5 · Preliminaries · TD-JEPA (`0:45` · cumul. `2:55` · 2 clicks)
- We build on **TD-JEPA**, which learns state encoder $\phi$, task encoder $\psi$, and a latent predictor $T_\phi(\phi(s),a,z)$ approximating **successor features** — discounted future task features under $\pi_z$.
- `[Click 1]` We train $T_\phi$ off-policy with a feature-space Bellman target using EMA target networks $\bar\psi, \bar T_\phi$, plus the reciprocal loss — completely reward-free.
- `[Click 2]` The critic is a linear dot product $T_\phi^\top z$, cleanly decoupling **dynamics** ($T_\phi$) from **task** ($z$).
- Because TD-JEPA is memoryless, shifting or mixed dynamics cause representation interference.

---

### Slide 6 · Motivation · The unlearning problem (`0:30` · cumul. `3:25` · 1 click)
- Why not just run online RL fine-tuning?
- Across six locomotion shifts under a tight budget, direct online RL (**initialized TD3**, red) drops early — undoing pretrained behavior.
- Constrained latent search avoids collapse, and **reward-free continual training** (green) improves steadily from the start without any online rewards.
- `[Click 1]` So we **freeze the task $(\psi, z^*)$** and adapt only the successor representation and policy.
- *(Pacing check: entering Method around **3:25**.)*

---

### Slide 7 · Method · Pretraining to adaptation (`0:55` · cumul. `4:20` · 5 clicks)
- Here is the full AdaBFM pipeline across four stages:
- **Scene A (Pretraining)**: First, a causal context encoder **LCL** compresses history $H_t$ into $c_t$ via self-supervised dynamics losses.
- `[Click 1]` Second, we train a **$K$-head bootstrapped successor ensemble** $\{T_{\phi,k}\}$, detaching context $\bar c_t$.
- `[Click 2]` Third, a **belief-conditioned policy** $\pi_\theta$ maximizes the belief-weighted critic with Flow-BC regularization.
- `[Click 3 · Scene B]` **Task inference**: infer $z^*$ offline as usual.
- `[Click 4 · Scene C]` **Zero-shot**: update $c_t$ and belief $b_t$ online from transitions with frozen weights.
- `[Click 5 · Scene D]` **Continual training**: refine LCL, the successor ensemble, and $\pi_\theta$ from reward-free transitions while keeping $\psi$ and $z^*$ frozen.

---

### Slide 8 · Method · Causal context & successor beliefs (`0:55` · cumul. `5:15` · 3 clicks)
- How do we update dynamics beliefs without a generative world model?
- `[Click 1]` First, we form the **belief-weighted critic** $Q_b$ by weighting the $K$ successor heads with $b_t$.
- `[Click 2]` On each transition, every head $k$ produces a feature-space Bellman residual $\delta_{k,t}$ against its target $y_{k,t}$, weighted by $C_\psi$ along value-relevant directions.
- `[Click 3]` We recursively reweight $b_{t,k}$ exponentially by this residual — heads consistent with observed transitions gain mass, **reward-free and without gradient updates**.
- Notably, even removing LCL (**$\mathrm{AdaBFM}_{-\mathrm{LCL}}$**) still retains history-dependent control through this recursive belief.

---

### Slide 9 · Method · Belief-weighted critic & CT (`0:40` · cumul. `5:55` · 3 clicks)
- During continual training, the same belief-weighted critic $Q_b$ drives parameter updates.
- `[Click 1]` The actor $\pi_\theta$ maximizes $Q_b$ conditioned on both context $c_t$ and belief $b_t$.
- `[Click 2]` Each successor head's Bellman loss is weighted by its detached belief $\bar b_{t,k}$, while the actor updates with Flow-BC regularization to prevent drift.
- `[Click 3]` Both **$\psi$ and $z^*$ remain frozen**, focusing all online updates strictly on dynamics and control.

---

### Slide 10 · Method · Task-compatible exploration (`0:50` · cumul. `6:45` · 3 clicks)
- Under a tight budget, *which* transitions we collect is critical.
- `[Click 1]` We sample candidate skills $z_i^E$ and filter to the **task-compatible set** $\mathcal{Z}_\epsilon$ — behaviors within $\epsilon$ of the best predicted task value under $z^*$. Uniform sampling here is our **random-feasible** baseline.
- `[Click 2]` Within $\mathcal{Z}_\epsilon$, we score candidates by **predicted successor-belief entropy reduction** $\Delta \mathcal{H}_{\mathrm{succ}}$: each ensemble head supplies a hypothetical outcome, and we measure the expected drop in counterfactual belief entropy.
- `[Click 3]` We execute the top skill $z_t^E$, observe the transition, and update both belief and model — completely reward-free.

---

### Slide 11 · Qualitative · Belief ER vs. disagreement (`0:30` · cumul. `7:15` · 2 clicks)
- Why does belief entropy reduction outperform raw ensemble disagreement? Look at this maze across episodes 0, 3, and 5.
- `[Click 1 · Belief ER]` Entropy reduction peaks right at the blocking wall to resolve ambiguity, then subsides by episode 5 once the layout is identified.
- `[Click 2 · SF disagreement]` Raw successor disagreement stays high everywhere, continually distracting the agent off task.
- *(Pacing check: entering Results around **7:15**.)*

---

### Slide 12 · Results · Overview (`0:40` · cumul. `7:55` · 1 click)
- We evaluate across **38 unseen-dynamics configurations** — PointMaze, **ODRL** off-dynamics benchmarks (AntMaze, locomotion, manipulation), and G1 humanoid tracking on **LAFAN1** walking motions.
- AdaBFM (or $\mathrm{AdaBFM}_{-\mathrm{LCL}}$) achieves the highest mean in **28/38 zero-shot** and **30/38 after CT**, gaining **+28%** over zero-shot (vs. +20% MetaBFM, +10% GRU-TD-JEPA).
- `[Click 1]` Two headlines: task-compatible continual training helps BFM baselines broadly improve, and **AdaBFM** achieves the strongest post-CT performance.

---

### Slide 13 · Results · Navigation (`0:55` · cumul. `8:50` · 3 clicks)
- **Scene 1 (Quantitative)**: Memoryless TD-JEPA fails on unseen mazes, while AdaBFM reaches **78.9%** on PointMaze (up from 44.1%) and nearly **doubles** AntMaze-Large (**20.8% → 40.8%**) with zero target offline data.
- `[Click 1 · Ablation]` On Hard PointMaze with matched initialization and budget, **Belief ER** reaches **56.7%** — **+10% over SF disagreement** and **+9.2% over random-feasible**.
- `[Click 2 · Callout]` The exploration rule matters whenever mistakes affect future reachability.
- `[Click 3 · Scene 2: Qualitative geometry]` To see *why*, here is the cosine similarity between successor predictions and the goal feature on an unseen maze after CT, plus final rollouts. Intuitively, it reflects goal reachability and horizon distance. Baselines average across dynamics — either collapsing away from the goal or predicting overly optimistic flat reachability (sending MetaBFM into a dead end). **AdaBFM** reweights hypotheses by observed transitions, resolving corridor structure and reaching the goal.

---

### Slide 14 · Results · Locomotion & G1 Humanoid (`1:00` · cumul. `9:50` · 1 click)
- **Scene 1 (Locomotion)**: Across all 12 HalfCheetah and Ant shifts (morphology and friction), AdaBFM / $\mathrm{AdaBFM}_{-\mathrm{LCL}}$ lead in **9/12 zero-shot** and **8/12 after CT**. Full AdaBFM excels on harder morphology changes, while $\mathrm{AdaBFM}_{-\mathrm{LCL}}$ shines on friction shifts.
- `[Click 1 · Scene 2: G1 Humanoid]` On the Unitree G1 across **14 unseen shifts** (proprioception only), **$\mathrm{AdaBFM}_{-\mathrm{LCL}}$ wins 13 / 14** in both zero-shot and CT, reaching **74.5%** (**+35% over TD-JEPA**).
- Notice the clean design rule: explicit LCL context helps under spatial or structural changes, while **recursive successor beliefs alone** avoid history overfitting in humanoid control. *(Gesture to the 5 visible-shift clips on the right: slope, friction, crosswind, headwind, roughness.)*

---

### Slide 15 · Results · Continually changing dynamics (`0:40` · cumul. `10:30` · 1 click)
- What if dynamics keep changing online? Here PointMaze gates alternate every 1,000 interactions.
- **Scene 1**: Top trajectories reroute cleanly whenever gates G and H flip, while the belief heatmap below shifts posterior mass across ensemble heads without rewards.
- `[Click 1 · Scene 2]` Across 20 held-out layouts, reward-free CT boosts **AdaBFM from 33.3% to 50.8%** — **+12.5% over MetaBFM**, while memoryless TD-JEPA stays at **0%**.

---

### Slide 16 · Takeaways & Open directions (`0:40` · cumul. `11:10–11:30` · 3 clicks)
- Main message: **fast reward-free continual training enables dynamics adaptation** when we treat a pretrained BFM as an adaptive dynamics prior.
- Four quick open directions:
  - **Offline goal coverage**: pair frozen $z^*$ with sparse online rewards when goal coverage is thin.
  - `[Click 1]` **Posterior approximation**: scale beyond finite ensembles to parameter-efficient posteriors.
  - `[Click 2]` **Visual domains**: scale from proprioception to pixels and real hardware.
  - `[Click 3]` **Hard failure cases**: severe shifts with narrow pretraining diversity (like Ant 2× friction or broken joints) remain open.
- Thank you — happy to take questions!
