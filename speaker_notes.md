# AdaBFM — Speaker Notes (12-Minute Oral Presentation)

> **Target duration:** **12:00 exact** across 16 slides (comfortable buffer for Q&A). Notes live strictly here — the in-deck notes drawer is disabled so nothing pops up on screen.

| Slide | Section | Time | Cumulative |
|---:|---|---:|---:|
| 1 | Title | 0:25 | 0:25 |
| 2 | Motivation · Novel dynamics | 0:50 | 1:15 |
| 3 | Overview · We propose AdaBFM | 0:35 | 1:50 |
| 4 | Preliminaries · Behavioral foundation models | 0:40 | 2:30 |
| 5 | Preliminaries · TD-JEPA backbone | 0:50 | 3:20 |
| 6 | Motivation · The unlearning problem | 0:35 | 3:55 |
| 7 | Method · Pretraining to adaptation (A–D) | 1:05 | 5:00 |
| 8 | Method · Causal context & successor beliefs | 1:00 | 6:00 |
| 9 | Method · Belief-weighted critic & CT updates | 0:45 | 6:45 |
| 10 | Method · Task-compatible exploration (Belief ER) | 0:55 | 7:40 |
| 11 | Qualitative · Entropy reduction vs. SF disagreement | 0:35 | 8:15 |
| 12 | Results · Overview (30 / 38) | 0:40 | 8:55 |
| 13 | Results · Navigation (quant + qualitative) | 0:50 | 9:45 |
| 14 | Results · Locomotion & G1 Humanoid | 1:00 | 10:45 |
| 15 | Results · Continually changing dynamics | 0:40 | 11:25 |
| 16 | Takeaways & Open directions | 0:35 | 12:00 |

---

### Slide 1 · Title (`0:25` · cumulative `0:25`)
**Adaptive Behavioral Foundation Models: Continual Training from Reward-Free Experience**
- Hello everyone, I'm Akash Karthikeyan from Mila and Université de Montréal, presenting joint work with Tianwei Ni and Pierre-Luc Bacon.
- Behavioral Foundation Models promise zero-shot RL for any downstream reward, but they often break when deployment dynamics shift away from pretraining.
- Today I'll present **AdaBFM**, which reframes a pretrained BFM as an **adaptive dynamics prior** that adapts both zero-shot and through fast, reward-free continual training.

---

### Slide 2 · Motivation (`0:50` · cumulative `1:15`)
**Pretrained agents may fail under novel dynamics**
- BFMs separate *what to do* (the task $z^*$) from *how the world moves*. Under nominal training dynamics, zero-shot execution works cleanly.
- Reveal the three failures one by one:
  1. **Navigation**: Pretrained on offline trajectories from training layouts, then deployed in an unseen maze — the frozen agent runs into a novel wall and gets stuck.
  2. **Humanoid tracking**: Pretrained on nominal flat terrain, then deployed on a 5-degree slope — it loses balance and falls.
  3. **Dexterous manipulation**: Pretrained on a nominal hand, then deployed with broken finger joints — it drops the pen.
- At deployment we have **no access to the pretraining buffer**, **no online reward feedback**, and only a **tight interaction budget**.
- *(Reveal question)* So the core question is: **can pretrained BFMs adapt to unseen dynamics without online reward feedback?**

---

### Slide 3 · Overview (`0:35` · cumulative `1:50`)
**We propose AdaBFM**
- Our core idea is simple: stop treating a pretrained BFM as a static zero-shot policy — treat it as an **adaptive dynamics prior**.
- Three mechanisms work together across two timescales:
  1. **Zero-shot adaptation**: Combine causal interaction context with recursive successor beliefs to adapt behavior immediately with frozen weights.
  2. **Task-compatible exploration**: Actively pick behaviors that reduce uncertainty over which dynamics hypothesis is right — without wandering off task.
  3. **Reward-free continual training**: Use those online reward-free transitions to refine the successor model and policy under a small budget.

---

### Slide 4 · Preliminaries (`0:40` · cumulative `2:30`)
**Behavioral foundation models**
- Briefly, how do BFMs work? Like foundation models in vision and language, pretraining is task-agnostic.
- *(Stage 1)* From reward-free offline data, we pretrain a policy family $\{\pi_z\}$ indexed by latent coordinates $z$, where each $z$ represents a linear reward $R_z(s) = \psi(s)^\top z$.
- *(Stage 2)* At test time, a small set of reward-labeled offline samples specifies the downstream task coordinate $z^*$ via simple least squares.
- *(Stage 3)* Standard zero-shot RL simply retrieves $\pi_{z^*}$ and deploys it with frozen parameters.
- *(Reveal takeaway)* That paradigm assumes dynamics stay fixed — it doesn't tell us how to adapt when deployment dynamics shift.

---

### Slide 5 · Preliminaries (`0:50` · cumulative `3:20`)
**TD-JEPA: our BFM backbone**
- AdaBFM builds on **TD-JEPA** (Bagatella et al., 2025).
- It learns a state encoder $\phi$, a task encoder $\psi$, and a policy-conditioned latent predictor $T_\phi(\phi(s), a, z)$ that approximates **successor features** — discounted future task features under $\pi_z$.
- *(Reveal TD loss)* We fit $T_\phi$ off-policy with a bootstrapped feature-space Bellman target using EMA target networks $\bar\psi$ and $\bar T_\phi$ (plus a symmetric reciprocal loss swapping $\phi$ and $\psi$). Notice this needs **no rewards**.
- *(Reveal critic & actor)* Because rewards are linear in $\psi$, the scalar critic is just a dot product $Q_{\mathrm{SF}} = T_\phi^\top z$, cleanly decoupling **dynamics** ($T_\phi$) from **task** ($z$).
- However, TD-JEPA is memoryless — when dynamics shift or multiple layouts are mixed, its representations interfere.

---

### Slide 6 · Motivation (`0:35` · cumulative `3:55`)
**The unlearning problem**
- You might ask: why not just run standard online RL fine-tuning on the target environment?
- On this 6-shift locomotion benchmark under a tight interaction budget, direct online RL fine-tuning (**initialized TD3**, red) actually drops early — undoing pretrained skills (the **unlearning problem**).
- Constrained reward-based latent search (blue) avoids collapse, and **reward-free continual training** (green) improves steadily from the start without needing any online reward signal at all.
- *(Reveal takeaway)* So our design principle is: **keep the task $(\psi, z^*)$ fixed, and adapt only the successor representation and policy.**

---

### Slide 7 · Method Overview (`1:05` · cumulative `5:00`)
**AdaBFM, from pretraining to adaptation**
- Walk briskly through the four scenes (A → B → C → D):
  - **Scene A (Pretraining)**: Add two pieces to TD-JEPA. First, a causal context encoder **LCL** (orange) compresses interaction history $H_t$ into $c_t$ via self-supervised dynamics losses. *(Reveal)* Second, we train a **$K$-head bootstrapped successor ensemble** $\{T_{\phi,k}\}$ (purple), with gradients stopped at context $\bar c_t$. *(Reveal)* Third, we train a **belief-conditioned policy** $\pi_\theta$ (blue) maximizing the belief-weighted critic, regularized with Flow-BC.
  - **Scene B (Task inference)**: Exactly as in standard BFMs, infer $z^*$ offline from reward-labeled samples.
  - **Scene C (Zero-shot deployment)**: At test time, update $c_t$ and belief $b_t$ online from observed transitions with frozen weights.
  - **Scene D (Continual training)**: When zero-shot isn't enough, collect task-compatible reward-free transitions and jointly update LCL, the successor ensemble, and the policy — keeping $\psi$ and $z^*$ completely frozen.

---

### Slide 8 · Method · Zero-shot adaptation (`1:00` · cumulative `6:00`)
**Causal context and successor beliefs**
- How do we maintain a belief over dynamics **without** learning a heavy generative transition model?
- Look at the left architecture: context $c_t$, the $K$ successor predictors $\{T_{\phi,k}\}$, belief weights $b_t$, and policy $\pi_\theta$.
- *(Reveal 1 — Belief-weighted critic)* We combine the $K$ successor predictions linearly using the current belief $b_t$.
- *(Reveal 2 — Bellman consistency)* On each new transition, every head $k$ produces a feature-space Bellman residual $\delta_{k,t}$ against its EMA target $y_{k,t}$. Weighting by $C_\psi$ measures how much that residual matters in task-value space.
- *(Reveal 3 — Recursive belief update)* We exponentially reweight $b_{t,k}$ using $D_{k,t}$ — heads consistent with observed transitions gain posterior mass, completely **reward-free** and with **no gradient step**.
- One key insight: even if we remove the LCL encoder (**$\mathrm{AdaBFM}_{-\mathrm{LCL}}$**), this recursive belief still gives history-dependent control.

---

### Slide 9 · Method · Continual training (`0:45` · cumulative `6:45`)
**Train the policy against the belief-weighted critic**
- When we do run online continual training, the same belief-weighted critic $Q_b$ drives learning.
- *(Reveal actor objective)* The policy $\pi_\theta$ maximizes $Q_b$, conditioned on both context $c_t$ and belief $b_t$.
- *(Reveal parameter updates)* On the left, each ensemble member's Bellman error is weighted by its detached belief $\bar b_{t,k}$ so consistent heads refine cleanly; on the right, the actor updates with Flow-BC regularization to prevent drift.
- *(Reveal callout)* Crucially, **both $\psi$ and $z^*$ stay frozen** — so all online updates focus strictly on adapting dynamics representations and control.

---

### Slide 10 · Method · Task-compatible exploration (`0:55` · cumulative `7:40`)
**Explore to reduce uncertainty that matters for the task**
- Under a tight online budget, *which* transitions we collect matters enormously. Exploring arbitrarily causes forgetting; exploiting greedily gets stuck.
- *(Reveal 1 — Feasible set)* We sample candidate skill latents $z_i^E$ and filter to the **task-compatible set** $\mathcal{Z}_\epsilon$ — skills whose predicted task value under $z^*$ stays within $\epsilon$ of the best candidate. (Sampling uniformly here gives our **random-feasible** baseline.)
- *(Reveal 2 — Belief ER)* Within $\mathcal{Z}_\epsilon$, we rank candidates by **predicted successor-belief entropy reduction** $\Delta \mathcal{H}_{\mathrm{succ}}$: each ensemble head supplies a counterfactual next outcome, we compute the resulting counterfactual belief update, and measure how much belief entropy drops in expectation.
- *(Reveal 3)* We execute the highest-scoring behavior $z_t^E$, observe the real transition, and update both belief and parameters — all reward-free.

---

### Slide 11 · Qualitative illustration (`0:35` · cumulative `8:15`)
**Entropy reduction vs. successor disagreement**
- Why is belief entropy reduction better than naive ensemble disagreement?
- Here's a qualitative maze illustration across episodes 0, 3, and 5.
- *(Reveal 1 — Belief ER)* Initially, entropy reduction spikes right at the blocking wall — directing the agent to probe the ambiguous corridor. By episode 5, once the wall layout is resolved, the hotspot fades away so the agent focuses on the goal.
- *(Reveal 2 — SF disagreement)* By contrast, raw successor-feature disagreement stays high across the maze, continually distracting the agent in task-irrelevant regions.

---

### Slide 12 · Results · Overview (`0:40` · cumulative `8:55`)
**Reward-free continual training improves adaptation across domains**
- Now for the results. Across **38 unseen-dynamics configurations** — spanning procedurally generated PointMaze, **ODRL** off-dynamics benchmarks (AntMaze, locomotion, manipulation), and Unitree G1 humanoid tracking on **LAFAN1** walking references — AdaBFM (or $\mathrm{AdaBFM}_{-\mathrm{LCL}}$) achieves the highest mean in **28/38 zero-shot** and **30/38 after reward-free CT**.
- In aggregate across the four benchmark suites, reward-free continual training boosts AdaBFM by **+28% relative** over zero-shot — compared to **+20%** for MetaBFM and **+10%** for GRU-TD-JEPA.
- *(Reveal takeaways)* Two big messages: first, our task-compatible random-feasible continual training helps BFM baselines broadly improve online; second, AdaBFM with Belief-ER exploration achieves the strongest performance after continual training.

---

### Slide 13 · Results · Navigation (`0:50` · cumulative `9:45`)
**Adaptation improves navigation under unseen layouts**
- **Scene 1 (Quantitative)**: On the left, memoryless TD-JEPA collapses on unseen mazes, while AdaBFM climbs from **44.1% to 78.9%** on 60 unseen PointMaze layouts and nearly **doubles** on unseen AntMaze-Large (**20.8% → 40.8%**) with zero target offline data. *(Reveal ablation)* Holding the pretrained initialization and budget fixed on Hard PointMaze, **Belief ER** reaches **56.7%** — **+10% over SF disagreement (46.7%)** and **+9.2% over random-feasible (47.5%)**.
- **Scene 2 (Qualitative successor geometry)**: To see *why* intuitively, we visualize cosine similarity between the successor prediction $T_\phi(\phi(s),a,z_g)$ and the goal feature $\psi(g)$ on an unseen maze after CT, alongside the final rollout. Intuitively, this captures whether representations reflect true reachability and horizon distance. Baselines either collapse away from the goal (TD-JEPA, BFB) or spread uniformly high similarity far from the goal (GRU-TD-JEPA, MetaBFM) — reflecting overly optimistic predictions averaged across dynamics. **AdaBFM** explicitly reweights successor hypotheses by observed transitions, resolving corridor structure and reaching the goal.

---

### Slide 14 · Results · Locomotion & Humanoid (`1:00` · cumulative `10:45`)
**Reward-free adaptation beyond navigation**
- **Scene 1 — Locomotion (HalfCheetah & Ant)**: Across the 12 morphology and friction shifts (Tables 3 & 6), AdaBFM / $\mathrm{AdaBFM}_{-\mathrm{LCL}}$ achieve the highest mean in **9/12 zero-shot** and **8/12 after CT**. Figure 12 shows raw return progression through 10k reward-free interactions: full AdaBFM excels under structural morphology shifts, while $\mathrm{AdaBFM}_{-\mathrm{LCL}}$ shines on recoverable friction shifts.
- *(Reveal Scene 2 — G1 Humanoid)* On the Unitree G1 humanoid across **14 unseen friction, wind, slope, and roughness shifts** (proprioception only), **$\mathrm{AdaBFM}_{-\mathrm{LCL}}$ wins 13 / 14 shifts** in both zero-shot and after CT — reaching **74.5% (+35% over TD-JEPA)**.
- This gives a crisp design rule: explicit context (LCL) helps when spatial layouts or morphology change drastically, while **recursive successor beliefs alone** avoid history overfitting in high-dimensional humanoid control. *(Gesture to the five 30-second tracking replays on the right: slope, friction, crosswind, headwind, roughness.)*

---

### Slide 15 · Results · Continual shifts (`0:40` · cumulative `11:25`)
**Adapt as the environment keeps changing**
- Finally, what if deployment dynamics never stop changing? Here we alternate PointMaze blocking gates every 1,000 interactions.
- **Scene 1**: Watch the top trajectories reroute smoothly each time gates G and H flip, while the belief heatmap below reassigns posterior mass across ensemble heads without ever seeing a reward.
- *(Reveal Scene 2)* Quantitatively across 20 held-out layouts, reward-free continual training lifts AdaBFM from **33.3% to 50.8%** — **+12.5% ahead of MetaBFM (38.3%)**, while memoryless TD-JEPA stays at **0%**.

---

### Slide 16 · Takeaways & Open directions (`0:35` · cumulative `12:00`)
**Pretrained representations can keep adapting**
- To wrap up: **fast online reward-free continual training enables dynamics adaptation** when we reframe a BFM as an adaptive dynamics prior — linking context and successor beliefs, Belief-ER exploration, and continual updates.
- Four open directions we're excited about *(reveal briefly)*:
  1. **Offline goal coverage** — combining frozen $z^*$ with sparse online reward updates when target goals lie outside offline coverage.
  2. **Posterior approximation** — scaling beyond finite successor ensembles to parameter-efficient dynamics posteriors.
  3. **High-dimensional visual domains** — moving from proprioception to pixels and real robots.
  4. **Hard failure cases** — severe shifts with narrow pretraining diversity (like Ant 2× friction or broken manipulation joints).
- Thank you — happy to take questions!
