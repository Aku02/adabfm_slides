# AdaBFM slides

Open `index.html`, or run `python3 -m http.server 8000` and visit `http://localhost:8000`.

A 16-slide, 12-minute talk. Edit titles, text, LaTeX and speaker notes in `index.html`. Styling lives in `assets/css/slides.css`. Equations, figures and videos work offline.

Click, Right arrow or Space reveals the next point, then advances. Left arrow reverses a reveal. Diagrams and text never advance automatically. **A** reveals the whole slide. **S** shows speaker notes. **F** toggles fullscreen. **R** restarts the slide. Click a video to pause or play it. Use `#3` to open slide3, or `?all=1` for a static review.

The overview reveals three high-level points. The detailed method slide pairs block A with context, successor and belief-weighted actor objectives, then reveals B–D as separate scenes. Add `class="fragment"` for a reveal, or use the existing `.scene-stack` pattern for replacement scenes.

Editable figure sources are in `assets/method/adabfm.drawio`. Result plots are SVGs with CSV/JSON values in `assets/experiments`. Run `python tools/plot_results.py` with NumPy and Matplotlib to redraw the result charts. Their protocols and qualitative selections are documented in speaker notes and adjacent provenance JSON files.

`assets/experiments/locomotion_figure12/` contains the original Figure 12, its per-checkpoint mean and SD, the seed means, and the episode returns. Run `python tools/plot_locomotion_returns.py` to redraw the separate HalfCheetah and Ant panels.

Review: [all slides](review/contactsheet.png), [validation](review/validation.json). Individual reveal states are in `review/`. The talk's per-slide timings sum to720seconds, excluding Q&A.

The BFM preliminaries use static skill-space spheres and a three-stage inference/deployment process. The detailed belief slide follows the diagram/equations arrangement of the supplied neon template. Backgrounds remain plain white, with no decorative blobs or timed diagram motion. Equation fitting starts from a fixed font size, including after resizing and repeated navigation.
