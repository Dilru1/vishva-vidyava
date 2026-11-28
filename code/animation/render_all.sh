#!/usr/bin/env bash
# Rebuild all 39 clips, posters and stills from scratch.
# Run from this folder:  bash render_all.sh      (needs ffmpeg, Manim, and ~3 GB free disk)
set -e
python3 fields_hd.py      # Gaussian fields, CMB, cosmic web, EoR bubbles   -> frames_hd/
python3 precompute.py     # lensing, N-body, BAO shell, wedge, bias...       -> frames_b/

render () {  # render <file.py> <SceneClass> <output id>
  manim -qh --disable_caching -o "$3" "$1" "$2"
}
for s in ch06_1_powers_of_ten ch06_1_parallax ch06_2_homogeneity ch07_3_hubble_any_galaxy ch07_5_redshift_wave; do render b06_07.py $s ${s/_/-}; done
for s in ch08_1_dust_sphere ch09_2_photon_path ch10_6_cooling_universe; do render b08_10.py $s ${s/_/-}; done
for s in ch12_4_sound_shell ch13_2_hubble_sphere ch13_3_inflaton_roll; do render b12_13.py $s ${s/_/-}; done
for s in ch14_1_rotation_curve ch14_2_bullet_cluster ch14_3_lensing ch15_2_jeans ch15_6_spherical_collapse ch15_7_hierarchical_merging; do render b14_15.py $s ${s/_/-}; done
for s in ch16_5_bias ch16_6_today_galaxies_on_web ch16_7_survey_wedge ch17_5_lyman_alpha_forest ch17_6_21cm_lightcone ch18_2_lambda_dilution ch18_4_bao_ruler ch19_3_sbi_loop; do render b16_19.py $s ${s/_/-}; done
for s in ch08_4_density_eras ch08_5_expansion_histories ch11_2_bbn_abundances ch12_1_blackbody_cooling ch15_3_growth_factor ch17_6_global_21cm ch18_8_fates; do render c_graphs.py $s ${s/_/-}; done
render clips.py C1_Inflation      ch13-4_inflation_fluctuations
render clips.py C2_Nucleosynthesis ch11-3_helium_formation
render clips.py C3_Recombination  ch12-2_recombination
render clips.py C4_CMB            ch12-3_cmb_sky
render clips.py C5_DarkAges       ch15-3_dark_ages_web_growth
render clips.py C6_CosmicDawn     ch17-2_first_stars
render clips.py C7_Reionization   ch17-4_reionization_bubbles

# Web encoding (small files, fast start, short fade in/out) + poster images
mkdir -p ../../animations/videos ../../animations/posters
for f in media/videos/*/1080p60/*.mp4 media/videos/*/*/*.mp4; do
  [ -f "$f" ] || continue
  id=$(basename "$f" .mp4); d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  ffmpeg -y -loglevel error -i "$f" -vf "fade=in:0:15,fade=out:st=$(echo "$d-0.5" | bc):d=0.5,format=yuv420p" \
         -c:v libx264 -crf 24 -preset veryfast -movflags +faststart -an "../../animations/videos/$id.mp4"
  ffmpeg -y -loglevel error -ss $(echo "$d*0.7" | bc) -i "$f" -frames:v 1 -q:v 3 "../../animations/posters/$id.jpg"
done

# Still images for the book and website
python3 chapter_banners.py   # long chapter panoramas  -> output/banners/
python3 chapter_stills.py    # square chapter stills   -> output/chapters/
python3 scale_cone_white.py  # scale-of-the-universe cone figure -> output/scale/
python3 inflation_funnel.py  # inflation funnel figure -> output/inflation/
