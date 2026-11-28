# Source code

Everything used to make the animations, figures and web pages on this site.
All physics is computed with simple toy models in NumPy (Gaussian random fields, 2D Zel'dovich
approximation, a tanh reionization history, a small 2D N-body run, ray-traced lensing, ...).
The pictures are qualitatively right, not simulations to quote numbers from.

| Folder | What is inside |
|---|---|
| `animation/` | Manim scenes for the 39 clips, the NumPy precomputation, and the still-image scripts |
| `website/` | Scripts that write the English gallery, the Sinhala storyline page and the mosaic |
| `book-figures/` | The "cosmic thermometer" figure (pgfplots, LuaLaTeX) and its data |
| `singlish/` | Phonetic Sinhala input for LaTeX (`singlish.sty` + `singlish.lua`), also used to write the Sinhala web text |

## Install

```bash
# Ubuntu/Debian system libraries for Manim
sudo apt install ffmpeg libcairo2-dev libpango1.0-dev pkg-config bc texlive-luatex
pip install -r requirements.txt
```

## Rebuild everything

```bash
cd animation
bash render_all.sh
```

Order matters: `fields_hd.py` and then `precompute.py` create cached frames
(`frames_hd/`, `frames_b/`, about 2.5 GB, not stored in the repository); the Manim scenes read them.

Render a single clip, e.g. the reionization bubbles:

```bash
cd animation
python3 fields_hd.py                     # once
manim -qh clips.py C7_Reionization       # -ql for a quick low-quality preview
```

The scene class names match the clip names: `ch14_3_lensing` in `b14_15.py` makes
`ch14-3_lensing.mp4`. `clips.py` holds the seven "big picture" clips (C1 to C7).

## Web pages

```bash
cd website
python3 make_index.py      # English gallery  (gallery_en.html, captions.md)
python3 storyline_si.py    # Sinhala storyline (story_si.html), needs texlua
python3 make_mosaic.py     # cover mosaic from the posters (SVG/PDF/PNG)
```

Copy the resulting pages into `../animations/` (as `index.html` and `story_si.html`).

## Licence

Code by දෙහිවලගේ දොන් දිල්රුවන් (Dilruwan). Add a licence of your choice (e.g. MIT for code, CC BY 4.0 for the videos).
