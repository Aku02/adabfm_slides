# AdaBFM slides

Open `index.html`, or run `python3 -m http.server 8000` here and visit `http://localhost:8000`.

Edit slide headings, sentences and LaTeX directly in `index.html`. Styling is in `assets/css/slides.css`. Add `class="fragment"` to reveal an element on the next keypress.

Right arrow or Space reveals the next point, then advances. Left arrow goes back. **A** reveals the current slide. **S** opens speaker notes. **F** toggles fullscreen. **R** restarts the slide and its videos. Append `?all=1` to show all points, or use `#3` to jump to slide 3.

This review contains the first six slides of the planned 12-minute talk. KaTeX, figures and selected videos are bundled locally. Source notes and selection details are in `assets/manifest.json` and `assets/videos/motivation_provenance.json`.

The combined motivation slide uses all50 recorded offline trajectories from a different training maze, plus ten translucent nominal-rollout snapshots for G1 and Pen. All three failure videos use frozen TD-JEPA policies. The G1 nominal and slope captures share the same pretrained weights and reference codes. Detailed rendering provenance is in `assets/motivation/`. Additional paper figures and RF-CT videos are available in the asset folders for later slides. Click a video to pause or play it.

Review previews: [Title](review/slide_01.png) · [Transfer failures](review/slide_02.png) · [AdaBFM](review/slide_03.png) · [Successor measures/features](review/slide_04.png) · [BFMs](review/slide_05.png) · [TD-JEPA](review/slide_06.png). Videos play in the HTML presentation.

The humanoid and broken-joint failure panels overlay selected TD-JEPA rollouts. Original relative timing is retained, and each rollout holds its terminal pose after it ends. These illustrate failure modes rather than aggregate success rates. Their metadata are saved next to the MP4 files.

Preliminaries follow the paper: successor measures and features, BFMs with task inference, then TD-JEPA. Slides have small number-only footers. The method overview uses predicted successor-belief entropy reduction terminology.
