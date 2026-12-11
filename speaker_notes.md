# AdaBFM — Speaker Notes (NeurIPS 2026 PTA Workshop Oral)

Target duration: **~11.5–12 minutes** (16 slides). Notes are kept strictly separate from the slides (the in-deck notes drawer is disabled so nothing can pop up on screen).

---

### Slide 1 · Title (`0:25`)
**Adaptive Behavioral Foundation Models: Continual Training from Reward-Free Experience**
- Hello everyone, I'm Akash Karthikeyan from Mila and Université de Montréal, presenting joint work with Tianwei Ni and Pierre-Luc Bacon.
- Behavioral Foundation Models promise fast downstream adaptation across any reward, but can fail when inference-time dynamics shift.
- Today I'll present **AdaBFM**, which reframes a pretrained BFM as an **adaptive dynamics prior** that adapts both zero-shot and through fast reward-free continual training.

---

### Slide 2 · Motivation (`0:45`)
**Pretrained agents may fail under novel dynamics**
- Reveal the three domains one at a time:
  1. **Navigation**: Pretrained on offline trajectories from training layouts, then deployed in a novel maze where the agent gets stuck.
  2. **Humanoid tracking**: Pretrained on nominal flat terrain, then deployed on a 5-degree slope where it loses balance and falls.
  3. **Dexterous manipulation**: Pretrained on a nominal hand, then deployed with broken finger joints where it drops the pen.
- *(Click to bottom question)* This raises our core question: **Can pretrained BFMs adapt to unseen dynamics without online reward feedback?**

---

### Slide 3 · Overview (`0:35`)
**We propose AdaBFM**
- Our central idea is to treat a pretrained BFM as an **adaptive dynamics prior** operating on two timescales:
  1. **Zero-shot adaptation**: Combine causal context and recursive successor beliefs to adapt behavior immediately without parameter updates.
  2. **Task-compatible exploration**: Select informative behaviors using predicted successor-belief entropy reduction.
  3. **Reward-free continual training**: Rapidly refine successor predictions and the policy from online transitions within a limited interaction budget, keeping the task specification fixed.

---

### Slide 4 · Preliminaries (`0:40`)
**Behavioral foundation models**
- Like foundation models in vision and language, BFM pretraining is task-agnostic (reward-free here).
- Stage 1: From reward-free offline data $\mathcal{D}$, pretrain a family of latent-conditioned policies $\{\pi_z(a\mid s)\}$ where each $z$ indexes a linear reward $R_z(s) = \psi(s)^\top z$.
- Stage 2: At test time, offline reward-labeled samples specify the downstream task coordinate $z^*$ by regression.
- Stage 3: Prior works on zero-shot RL stop right here at policy retrieval $\pi_{z^*}$ with no parameter updates.
- However, this assumes fixed dynamics and does not address unseen deployment dynamics, which is the problem we study here.

---

### Slide 5 · Preliminaries (`0:45`)
**TD-JEPA: our BFM backbone**
- We build on TD-JEPA (Bagatella et al., 2025), using our paper's notation throughout for consistency into AdaBFM.
- It learns a state encoder $\phi$, task encoder $\psi$, and a policy-conditioned latent predictor $T_\phi(\phi(s), a, z)$ approximating **successor features** $F_\psi^{\pi_z}(s, a)$ (the discounted sum of future task features under $\pi_z$).
- $T_\phi$ is trained off-policy with a Bellman TD loss (plus a reciprocal loss swapping $\phi$ and $\psi$), using stop-gradient target networks.
- Because rewards are linear in $\psi$, the critic is simply the dot product $Q_{\mathrm{SF}} = T_\phi^\top z$, decoupling dynamics ($T_\phi$) from the task ($z$), and the actor $\pi_z$ maximizes it.

---

### Slide 6 · Motivation (`0:25`)
**The unlearning problem**
- Why not just run standard online RL fine-tuning at test time?
- On shifted locomotion tasks under a tight interaction budget, direct online RL fine-tuning (initialized TD3) can initially undo pretrained behavior before recovering.
- Constrained latent search (RLOO) avoids collapse, showing the issue is unconstrained updates rather than reward feedback alone.
- This motivates keeping the task fixed and adapting the successor representation and policy directly from reward-free transitions.

---

### Slide 7 · Method (`1:00`)
**AdaBFM, from pretraining to adaptation**
- Walk through the four stages `(A) -> (B) -> (C) -> (D)` using the paper overview diagram:
  - **(A) Pretraining**: Learn causal context $c_t = \mathrm{LCL}(H_t)$ via self-supervised dynamics losses (LDM, IDM, FDM), train a bootstrapped successor ensemble $\{T_{\phi,k}\}_{k=1}^K$ (context detached), and train a belief-conditioned policy regularized with Flow-BC.
  - **(B) Task inference**: Infer $z^*$ once offline from the task specification.
  - **(C) Zero-shot adaptation**: Keep network weights frozen and update context $c_t$ and belief $b_t$ online from observed transitions.
  - **(D) Reward-free continual training**: Collect task-compatible transitions and update LCL, the successor ensemble, and the policy while keeping $\psi$ and $z^*$ fixed.

---

### Slide 8 · Method · Zero-shot adaptation (`1:00`)
**Causal context and successor beliefs**
- On the left is the architecture, matching the colors in the equations on the right: amber context $c_t$, purple successor ensemble $T_{\phi,k}$, crimson belief weights $b_{t,k}$, green task $z$, and blue policy $\pi_\theta$.
- **Belief-weighted critic**: Instead of committing to one dynamics estimate, we weight each ensemble member's value readout by its current belief $b_{t,k}$.
- **Feature-space Bellman consistency**: After observing a reward-free transition, we compute each ensemble member's Bellman residual $\delta_{k,t}$ in task-feature space and weight it by $C_\psi$ to get a compatibility score $D_{k,t}$.
- **Recursive belief update**: Lower residual gets higher weight via an exponential Bayes-like update. Because this uses task features rather than environment rewards, it is completely reward-free.

---

### Slide 9 · Method · Continual training (`0:45`)
**Train the policy against the belief-weighted critic**
- Both during pretraining and reward-free continual training, we combine the ensemble into $Q_b$ and train the belief-conditioned actor $\pi_\theta(\cdot \mid s_t, c_t, b_t, z)$ to maximize it (with Flow-BC regularization).
- During continual training, we weight each ensemble member's Bellman error by its stopped belief $\mathrm{sg}[b_{t,k}]$, and update the actor with $\mathcal{L}_\pi^{\mathrm{reg}}$.
- Crucially, the task encoder $\psi$ and task coordinate $z^*$ stay frozen throughout continual training.

---

### Slide 10 · Method · Task-compatible exploration (`0:45`)
**Explore to reduce uncertainty that matters for the task**
- Under a tight interaction budget, unconstrained curiosity wastes steps on task-irrelevant states.
- We sample candidate skills $z_i^E$ (blue) and actions $a_i$:
  1. **Retain task-compatible candidates**: Evaluate each candidate's value under the target task $z^*$ (green) using the belief-weighted ensemble, and keep only the feasible set $\mathcal{Z}_\epsilon$ within $\epsilon$ of the best candidate. *(Uniform sampling from $\mathcal{Z}_\epsilon$ is our random-feasible baseline.)*
  2. **Rank by predicted successor-belief entropy reduction**: Treating each ensemble member's prediction as a hypothetical outcome, compute the counterfactual belief update and pick the candidate maximizing expected entropy drop $\Delta\mathcal{H}_{\mathrm{succ}}$.
- Execute $z_t^E$, observe the transition, and update both the belief and the model.

---

### Slide 11 · Qualitative illustration (`0:35`)
**Entropy reduction vs. successor disagreement**
- Quick qualitative illustration on an unseen maze across episodes 0, 3, and 5.
- Row 1 shows the rollout improving from getting stuck at walls to reaching the goal cleanly.
- Row 2 shows **successor-belief entropy reduction**: once the local wall structure is explored and updated, the hotspot subsides.
- Row 3 shows **raw SF disagreement**: it stays diffuse and active in task-irrelevant regions even after the route is solved.

---

### Slide 12 · Results · Overview (`0:40`) *(keep results brisk!)*
**Reward-free continual training improves adaptation across domains**
- Here is the headline picture across all four reward-free suites: PointMaze unseen layouts, large AntMaze layouts, severe locomotion shifts, and 14 Unitree G1 humanoid shifts.
- Two clear takeaways:
  1. Our **task-compatible random-feasible continual training** helps BFM baselines broadly improve online.
  2. **AdaBFM** (with belief-entropy-reduction exploration) achieves the strongest performance after continual training.
- Notice also the Memory-free vs. Memory-based split: memory-free TD-JEPA struggles on unseen mazes, while memory-based methods adapt strongly (and $\mathrm{AdaBFM}_{-\mathrm{LCL}}$ remains memory-based through recursive beliefs).

---

### Slide 13 · Results · Navigation (`0:35`)
**Adaptation improves navigation under unseen layouts**
- Zooming in on navigation: AdaBFM improves PointMaze from **44.1% to 78.9%** and AntMaze-Large from **20.8% to 40.8%**.
- On the controlled Hard PointMaze ablation (same initialization and budget), **Belief ER** reaches **56.7%** vs. **47.5%** random-feasible and **46.7%** SF disagreement.
- Takeaway: the exploration rule matters most when exploratory choices have long-horizon reachability consequences.

---

### Slide 14 · Results · Locomotion & Humanoid (`0:55`)
**Reward-free adaptation beyond navigation**
- **Scene 1 (HalfCheetah)**. Figure 12 shows evaluation return through 10,000 online interactions for each shift. Point to the three morphology severities and the three friction settings. The bands show sample SD across three training seeds.
- **Scene 2 (Ant)**. Show the same breakdown for Ant. Performance depends on the type and severity of the shift. Both environments use reward-free transitions for continual training.
- **Scene 3 (G1 humanoid across 14 shifts)**. $\mathrm{AdaBFM}_{-\mathrm{LCL}}$ leads on 13 of 14 shifts (**71.9% to 74.5%**), showing a clean design rule: explicit context (LCL) helps for diverse layouts and morphology shifts, while recursive successor beliefs alone suffice for more recoverable shifts like friction and humanoid tracking. *(Play the 16-second reel of five selected successful replays from the 5,000-update checkpoint.)*

---

### Slide 15 · Results · Continual shifts (`0:40`)
**Adapt as the environment keeps changing**
- **Scene 1 (Heatmap)**: What if dynamics never stop changing? Alternating maze gates every 1,000 interactions, you can see the trajectories reroute as gates flip and posterior mass shifts across ensemble members.
- **Scene 2 (Aggregate bars)**: Reward-free continual training boosts AdaBFM from **33.3% to 50.8%**, while memory-free TD-JEPA stays at 0%.

---

### Slide 16 · Takeaways & Open directions (`0:45`)
**Pretrained representations can keep adapting**
- Main message: **Fast online reward-free continual training enables dynamics adaptation** when we treat a pretrained BFM as an adaptive dynamics prior (context + beliefs, task-compatible exploration, continual updates).
- Four honest limitations and open directions:
  1. **Offline goal coverage**: Frozen $z^*$ requires coverage of target goals; combining with sparse online rewards helps when coverage is thin.
  2. **Posterior approximation**: Finite ensembles are a coarse proxy; parameter-efficient dynamics posteriors are a great next step.
  3. **High-dimensional visual domains**: Scaling from proprioception to pixels and real hardware.
  4. **Hard failure cases**: Severe shifts with narrow pretraining diversity (such as Ant friction 2x or broken manipulation joints) remain challenging without online feedback.
- Thank you, and I'm happy to take questions!
