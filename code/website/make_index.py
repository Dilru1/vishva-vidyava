"""Builds index.html (gallery grouped by chapter) and captions.md from the caption table below."""
import os, html

C = {
 "ch06-1_powers_of_ten": ("Powers of ten", "Zoom out from the Earth to the observable Universe: Earth's orbit, the solar neighbourhood, the Milky Way, the Local Group, the cosmic web and the observable Universe (orange rim = CMB). Each object is drawn at its true size relative to the next (galaxy glyphs in the Local Group enlarged for visibility)."),
 "ch06-1_parallax": ("Trigonometric parallax", "As the Earth (blue) orbits the Sun, the nearby star (orange) appears to shift against the distant background stars (top band). The yellow triangle shows the 1 AU baseline and the parallax angle."),
 "ch06-2_homogeneity": ("Homogeneity on large scales", "The cosmic web is averaged in ever larger cells (8 to 256 pixels). The contrast between cells fades: on large enough scales the Universe is homogeneous. Toy 2D Zel'dovich density field."),
 "ch07-3_hubble_any_galaxy": ("Hubble's law from any galaxy", "Homogeneous expansion: arrows show each galaxy's velocity relative to the ringed observer, proportional to distance. The view then moves to another galaxy and the same law appears; there is no centre."),
 "ch07-5_redshift_wave": ("Cosmological redshift", "A light wave travels from a galaxy (left) to the observer (right) while space expands (grey markers spread apart). Its wavelength stretches with the scale factor; here a doubles, so the wavelength doubles (z = 1)."),
 "ch08-1_dust_sphere": ("Newtonian ball of dust", "Three expanding spheres with the same mass and different energy: red E < 0 (recollapses), white E = 0 (critical), blue E > 0 (expands forever). The graph shows radius versus time."),
 "ch08-4_density_eras": ("The eras of cosmic history", "Text-free graph. x: log a (from 10^-6 to 10); y: log energy density. Yellow radiation (a^-4), purple matter (a^-3), teal vacuum energy (constant). The shaded band shows which component dominates."),
 "ch08-5_expansion_histories": ("Histories of model universes", "Text-free graph. x: time (today = dashed line), y: scale factor a (a = 1 today, dot). Red closed (Omega_m = 3), white Einstein-de Sitter, blue open (Omega_m = 0.3), teal LCDM (0.3, 0.7). All share today's H0."),
 "ch09-2_photon_path": ("Light in an expanding Universe", "Physical coordinates, matter-dominated Universe. A photon (yellow) emitted toward us from a distant galaxy (orange) is first carried away by the expansion, then turns round when the Hubble sphere (dashed teal) overtakes it, and finally reaches us (centre)."),
 "ch10-6_cooling_universe": ("Annihilation as the Universe cools", "Heavy particle-antiparticle pairs (purple, filled and hollow) annihilate first into photons (yellow); later electron-positron pairs (blue) annihilate, leaving photons and a small excess of electrons and protons (red). Background colour tracks the temperature."),
 "ch11-2_bbn_abundances": ("Abundances during BBN", "Schematic graph. x: log time from 1 s to about 3 hours; y: log mass fraction (10^-10 to 1). Grey neutrons, red protons, gold helium-4, blue deuterium, cyan helium-3, green lithium-7."),
 "ch11-3_helium_formation": ("Helium formation", "Protons (red) and neutrons (grey) in the hot plasma, with n/p = 1/7; every neutron ends up in a helium-4 nucleus, giving a helium mass fraction of about 25 per cent."),
 "ch12-1_blackbody_cooling": ("A cooling blackbody", "Text-free log-log graph of the Planck spectrum (intensity vs frequency) as the temperature falls by a factor of 30. The shape is unchanged; the peak moves to lower frequency and the amplitude drops. Faint curves are earlier spectra."),
 "ch12-2_recombination": ("Recombination", "Photons random-walk through the opaque plasma (orange); electrons (blue) bind to protons (red), the fog clears and photons stream freely: the origin of the CMB."),
 "ch12-3_cmb_sky": ("The CMB sky", "An illustrative all-sky map of temperature anisotropies (red warmer, blue cooler, about 1 part in 10^5), then a zoom into its texture. Toy random field, not Planck data."),
 "ch12-4_sound_shell": ("The acoustic sound shell", "One initial overdensity: dark matter (purple) stays put while the baryon-photon shell (orange + yellow) moves outward at the sound speed. At decoupling the photons escape and the baryon shell stalls. Gravity mixes the two, leaving a peak at the centre and a ring at the sound horizon (about 150 Mpc): the BAO scale."),
 "ch13-2_hubble_sphere": ("The shrinking Hubble sphere", "Comoving view. The shaded band is the comoving Hubble length. Waves of different wavelength oscillate while inside it (blue) and freeze while outside (violet). During inflation the band shrinks and modes leave (largest first); afterwards it grows and they re-enter (smallest first)."),
 "ch13-3_inflaton_roll": ("Slow-roll inflation", "The inflaton (blue) rolls slowly along a flat potential with small quantum jitters, then falls into the minimum and oscillates, producing particles (reheating)."),
 "ch13-4_inflation_fluctuations": ("Inflation stretches fluctuations", "A tiny patch of quantum fluctuations is expanded exponentially to cosmic size: the seeds of all later structure."),
 "ch14-1_rotation_curve": ("Galaxy rotation curves", "Left: Keplerian rotation expected from the visible mass alone (outer stars slow, orange curve). Right: the observed flat rotation curve (blue), explained by a dark-matter halo (purple glow)."),
 "ch14-2_bullet_cluster": ("The Bullet Cluster", "Two clusters collide. Dark matter (purple) and galaxies (white) pass through each other; the hot gas (pink) collides, is slowed and stays in the middle, with a bow shock ahead of the smaller cluster."),
 "ch14-3_lensing": ("Gravitational lensing", "A massive cluster (gold) moves across a field of background galaxies. Their images are stretched tangentially and, near the cluster core, form arcs and an Einstein ring. Real ray-tracing through a singular isothermal sphere lens."),
 "ch15-2_jeans": ("The Jeans criterion", "Left: a small cloud in which pressure wins; it oscillates. Right: a cloud larger than the Jeans length in which gravity wins; it collapses and heats its core."),
 "ch15-3_dark_ages_web_growth": ("Growth of the cosmic web", "Small density fluctuations grow by gravity into filaments, sheets and voids. Toy 2D Zel'dovich approximation."),
 "ch15-3_growth_factor": ("The linear growth factor", "Text-free graph. x: scale factor a (today = dashed line); y: growth factor D(a). Grey: matter-only Universe (D = a). Teal: LCDM, where growth slows once dark energy dominates."),
 "ch15-6_spherical_collapse": ("Spherical collapse", "An overdense sphere (orange) first expands with the background (grey), turns around, collapses and virializes into a halo while the rest of the Universe keeps expanding."),
 "ch15-7_hierarchical_merging": ("Hierarchical structure formation", "A 2D N-body toy simulation: small clumps form first and merge into ever larger haloes."),
 "ch16-5_bias": ("Galaxy bias", "Galaxies (white) form only where the underlying density field exceeds a threshold. As the threshold is lowered, galaxies fill in; the rarest (highest-threshold) galaxies are the most strongly clustered."),
 "ch16-6_today_galaxies_on_web": ("Today: galaxies light up the web", "Galaxies (white) trace the filaments and nodes of the dark-matter cosmic web."),
 "ch16-7_survey_wedge": ("A redshift survey", "A survey wedge fills outward from the observer (blue) as more distant galaxies are mapped; the cosmic web appears, thinning with distance because only bright galaxies are detected far away."),
 "ch17-2_first_stars": ("Cosmic Dawn", "The first luminous sources switch on at the density peaks of the cosmic web."),
 "ch17-4_reionization_bubbles": ("Reionization", "21-cm brightness temperature map: ionized bubbles (dark) grow around the first galaxies and merge until the neutral hydrogen (green) is gone. Toy model."),
 "ch17-5_lyman_alpha_forest": ("The Lyman-alpha forest", "Quasar light (right) crosses hydrogen clouds (green) on its way to us (left). Each cloud prints an absorption line in the spectrum (bottom) blueward of the quasar's Lyman-alpha emission peak. Then a higher-redshift sightline: many more neutral clouds and the forest merges into the Gunn-Peterson trough."),
 "ch17-6_21cm_lightcone": ("A 21-cm lightcone", "Top: 2D slices of the 21-cm signal as reionization proceeds. Bottom: the lightcone built from them, one column per redshift (high z on the left, low z on the right), as a radio telescope would see it."),
 "ch17-6_global_21cm": ("The global 21-cm signal", "Text-free graph. x: redshift, decreasing from 200 (left) to about 6 (right); y: sky-averaged brightness temperature (about -180 to +45 mK, dashed line = 0). Bands: Dark Ages, Cosmic Dawn, Reionization. Illustrative shape."),
 "ch18-2_lambda_dilution": ("Why dark energy takes over", "A comoving box expands. Matter (purple) thins out as a^-3, radiation (yellow) fades and reddens as a^-4, but the vacuum energy density (teal fill) stays the same, so it eventually dominates."),
 "ch18-4_bao_ruler": ("BAO as a standard ruler", "The same comoving BAO ring placed at three distances subtends ever smaller angles at the observer (bottom). Measuring the angle gives the distance."),
 "ch18-8_fates": ("The fate of the Universe", "Text-free graph of a(t), matched today (dot). Red recollapse (big crunch), teal LCDM (exponential expansion), blue quintessence (w = -0.8), orange phantom dark energy (w = -1.5, big rip)."),
 "ch19-3_sbi_loop": ("Simulation-based inference", "Simulate a universe, compress it with a neural network, update the posterior over the parameters. With each round of simulations the posterior contours (teal) tighten around the true parameters (star)."),
}

names = sorted(f[:-4] for f in os.listdir("clips") if f.endswith(".mp4"))
missing = [n for n in names if n not in C]
assert not missing, missing
chapters = {}
for n in names:
    chapters.setdefault(int(n[2:4]), []).append(n)

md = ["# Animation library: captions\n"]
cards = []
for ch in sorted(chapters):
    md.append(f"\n## Chapter {ch}\n")
    cards.append(f'<h2>Chapter {ch}</h2><div class="grid">')
    for n in chapters[ch]:
        t, c = C[n]
        md.append(f"- **{n}**: {t}. {c}")
        cards.append(f'''<figure id="{n}"><video src="videos/{n}.mp4" poster="posters/{n}.jpg" muted loop playsinline preload="none"></video>
<figcaption><b>§{n[2:4].lstrip("0")}.{n.split("_")[0].split("-")[1]} · {html.escape(t)}</b><br>{html.escape(c)}</figcaption></figure>''')
    cards.append("</div>")

page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cosmology animation library</title>
<style>
body{{background:#05060f;color:#dfe5f0;font-family:Inter,system-ui,sans-serif;max-width:1440px;margin:0 auto;padding:24px}}
h1{{font-weight:600}} h2{{margin-top:40px;font-weight:600;color:#7fc8ff}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(380px,100%),1fr));gap:26px}}
figure{{margin:0}} video{{width:100%;aspect-ratio:1/1;border-radius:12px;display:block;background:#05060f;cursor:pointer}}
figcaption{{font-size:13px;line-height:1.45;color:#9aa3b5;margin-top:8px}} figcaption b{{color:#dfe5f0}}
</style></head><body><h1>Cosmology animation library</h1>
<p>{len(names)} text-free clips. Clips play when they scroll into view; click a clip to pause or play it. Each section of the book can link to <code>index.html#&lt;clip-id&gt;</code>.</p>
{''.join(cards)}
<script>
const io=new IntersectionObserver(es=>es.forEach(e=>{{const v=e.target; if(e.isIntersecting){{v.play().catch(()=>{{}});}}else{{v.pause();}}}}),{{threshold:0.35}});
document.querySelectorAll("video").forEach(v=>{{io.observe(v); v.addEventListener("click",()=>v.paused?v.play():v.pause());}});
</script></body></html>"""
open("gallery_en.html", "w").write(page)
open("captions.md", "w").write("\n".join(md) + "\n")
print(len(names), "clips,", len(chapters), "chapters")
