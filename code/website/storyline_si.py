"""Storyline page (Sinhala). Text is typed in singlish (the book's phonetic scheme) and converted
with singlish.lua; anything inside {...} is kept as Latin text."""
import re, subprocess, html, json

import os
BOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "singlish")


def si(s):
    parts = re.split(r"(\{[^}]*\})", s)
    out = []
    for p in parts:
        if p.startswith("{"):
            out.append(p[1:-1])
        elif p.strip():
            r = subprocess.run(["texlua", f"{BOOK}/singlish.lua", p], capture_output=True, text=True, cwd=BOOK)
            lead = p[:len(p) - len(p.lstrip())]
            trail = p[len(p.rstrip()):]
            out.append(lead + r.stdout.strip() + trail)
        else:
            out.append(p)
    return "".join(out)


# (chapter number, chapter title [singlish], [(clip id, title, description)])
STORY = [
 (0, "ahasa dhesa baeliima", [
  ("ch06-1_powers_of_ten", "parimaaNa iNimaga",
   "pRThiviyee sita suurya maNdalaya, aasanna thaarakaa, kSiirapaThaya, {Andromeda} haa vishva jaalaya harahaa niriikSaNaya kaLa haeki vishvaya dhakvaa api pitathata yamu. siyalla niyama pramaaNayen aezda aetha."),
  ("ch06-1_parallax", "lambanaya",
   "pRThiviya suuryayaa vataa gaman karana vita, aasanna thaarakaavak dhura pasubima idhiriyee ehaa mehaa yana bavak penee. mema koNayen thaarakaavata aethi dhura maeniya haeka."),
  ("ch06-2_homogeneity", "vishaala parimaaNayakadhii ekasamaana vishvaya",
   "vishva jaalaya kramayen vishaala kotu valata bedhaa ehi saamaanya agaya gath vita, kotu athara venasa kramayen naethi vee. vishaala parimaaNayakadhii vishvaya saeema thaenakama ekasamaana ya."),
 ]),
 (1, "mul mohotha", [
  ("ch13-4_inflation_fluctuations", "udhDhamanaya",
   "kvaantam kampana sahitha ithaa kudaa kalaapayak athishaya veegayen vishaala vee. mema kampana pasuva mandhaakini haa vishva jaalaya saedhiimata biija bavata path vee."),
  ("ch13-2_hubble_sphere", "hakuLana {Hubble} goolaya",
   "udhDhamanaya athareedhii {Hubble} dhura (nil patiya) hakuLaa yayi. tharaxga eyata vadaa dhigu vuu vita nishchala vee; pasuva eya naevatha vishaala vana vita tharaxga naevatha kampanaya vee."),
  ("ch13-3_inflaton_roll", "udhDhamana kSeethraya peraLiima",
   "udhDhamanaya aethi karana kSeethraya samathala bhuumiyak dhigee hemin peraLii, pasuva pahaLama sThaanayata vaetii kampanaya vee. ema shakthiyen unu axshu supa saedhee."),
 ]),
 (2, "mul thathparaya", [
  ("ch10-6_cooling_universe", "sisil vana vishvaya",
   "vishvaya sisil vana vita axshu haa prathi-axshu yugala ekineka vinaasha vii footoona bavata path vee. padhaarThayee kudaa athirikthayak pamaNak ithiri vee."),
  ("ch08-4_density_eras", "vikiraNaya, padhaarThaya haa azduru shakthiya",
   "vishvaya prasaaraNaya vana vita vikiraNayee Ganathvaya vadaath veegayen adu vee, padhaarThayee Ganathvaya madhak hemin adu vee, azduru shakthiya venas novee. ebaevin ekin eka yugaya aaDhipathya karayi."),
 ]),
 (3, "vishvayee mul minithdhu thuna", [
  ("ch11-3_helium_formation", "hiiliyam saedhiima",
   "unu plaasmaava thuLa prootoona (rathu) haa nyuutroona (aLu) ekathu vii hiiliyam nyaShti saedhee. miniththu kihipayakin padhaarThayen hatharen ekak pamaNa hiiliyam bavata path vee."),
  ("ch11-2_bbn_abundances", "mul miniththu vala muulaavayava",
   "kaalaya samaga nyuutroona, prootoona, dyuteriyam, hiiliyam haa lithiyam pramaaNayan venas vana aakaarayayi. miniththu 20 kata pasu saxyuthiya sThira vee."),
 ]),
 (4, "dhiirGa miidhuma", [
  ("ch12-4_sound_shell", "vishvayee shabdha tharaxgaya",
   "Gana kalaapayakin plaasmaava thuLa shabdha tharaxgayak pitathata gaman karayi. aalookaya nidhahas vuu vita eya nathara vii, vishva jaalayee adhatath penena salakuNak ithiri karayi."),
 ]),
 (5, "paeraNithama aalookaya", [
  ("ch12-2_recombination", "miidhuma paehaedhili vee",
   "nidhahas ilektroona aalookaya visuruvaa harina nisaa plaasmaava miidhumak vaeni ya. ilektroona prootoona samaga ekathu vuu vita miidhuma paehaedhili vii aalookaya nidhahasee gaman karayi."),
  ("ch12-3_cmb_sky", "vishva kSudhra tharaxga pasubima",
   "ahasee saeema dhishaavakama ekama uShNathvayen yuthu, eheth lakShayen ekak pamaNa kudaa venasviim sahitha paeraNithama aalookaya. rathu madhak unu, nil madhak siithala."),
  ("ch12-1_blackbody_cooling", "sisil vana vikiraNaya",
   "vishvaya prasaaraNaya vana vita vikiraNayee varNaavaliyee haedaya elesama pavathii; eheth ehi shakthiya adu vii uchchathama lakSaya adu saxKyaathayakata maaru vee."),
 ]),
 (6, "azduru yugaya", [
  ("ch15-3_dark_ages_web_growth", "vishva jaalaya vaediima",
   "thaarakaa nomaethi azduru yugayee guruthvaya magin kudaa Ganathva venasviim varDhanaya vii vishva jaalaya saedhee."),
  ("ch07-5_redshift_wave", "rathu vichalanaya",
   "aalooka tharaxgayak gaman karana athara avakaashaya prasaaraNaya vana nisaa ehi tharaxga aayaamaya dhigu vee. nil aalookaya rathu dhesata maaru vee."),
  ("ch07-3_hubble_any_galaxy", "vishvayata kendhrayak naetha",
   "saeema mandhaakiniyakma anith mandhaakini thamangen ivathata yana bava dhakii; dhura vaedi vana tharamata veegaya dha vaedi vee. kumana mandhaakiniyaka sita baeluva dha ekama ruupaya penee."),
  ("ch08-1_dust_sphere", "guruthvaya yatathee prasaaraNaya",
   "ekama skanDhaya saha venas shakthiin sahitha dhuuvili goola thunak: ekak naevatha hakuLaa vaetee (rathu), ekak siimaavee pavathii (sudhu), ekak sadhaakaalikava prasaaraNaya vee (nil)."),
  ("ch08-5_expansion_histories", "vishva aakRthi vala ithihaasaya",
   "viviDha vishva aakRthi valata anuva prasaaraNayee parimaaNaya kaalaya samaga venas vana aakaarayayi. siyalla adha (sudhu thitha) ekama veegayen prasaaraNaya vee."),
  ("ch15-3_growth_factor", "vyuuha vala varDhanaya",
   "padhaarThaya pamaNak aethi vishvayaka (aLu) Ganathva venasviim nonaevathii vaedee; azduru shakthiya aaDhipathya karana vita varDhanaya mandhagaamii vee (koLa)."),
  ("ch17-6_global_21cm", "gooliiya sentimiitar 21 saxGNaava",
   "ahasee saamaanya sentimiitar 21 saxGNaava kaalaya samaga venas vana aakaarayayi: azduru yugayee nogaezburu avashooShaNaya, vishva udhaavee gaezburu avashooShaNaya, pasuva vimoochanaya."),
 ]),
 (7, "paLamu thaarakaa", [
  ("ch17-2_first_stars", "paLamu thaarakaa",
   "vishva jaalayee vadaath Gana kalaapa vala paLamu thaarakaa dhalvee. mema aalookaya vishvayee azduru yugaya avasan karayi."),
  ("ch15-2_jeans", "guruthvaya haa piidanaya",
   "kudaa valaakulaka piidanaya jaya gena eya kampanaya vee. vishaala valaakulaka guruthvaya jaya gena eya kadaa vaetii maedha unu vee."),
  ("ch15-6_spherical_collapse", "goolaakaara kadaa vaetiima",
   "Gana goolayak (thaembili) mulin vishvaya samaga prasaaraNaya vii, nathara vii, kadaa vaetii sThaayii {halo} ekak bavata path vee; anith padhaarThaya dhigatama prasaaraNaya vee."),
  ("ch15-7_hierarchical_merging", "kudaa kotas ekathu vii vishaala vee",
   "kudaa padhaarTha guli mulinma saedhii, kramayen ekathu vii vishaala {halo} bavata path vee."),
 ]),
 (8, "vishvaya eLiya vee", [
  ("ch17-4_reionization_bubbles", "punarayaniikaraNaya",
   "mul mandhaakini valin pitavana paarajambula aalookaya avata hayidrajan ayaniikaraNaya kara bubulu saadhayi. bubulu vaedii ekathu vii avasaanayee muLu vishvayama ayaniikaraNaya vee. azduru = ayaniikRtha, koLa = udhaasiina hayidrajan."),
  ("ch17-6_21cm_lightcone", "sentimiitar 21 aalooka koonuva",
   "ihaLa: punarayaniikaraNaya athara venas vana sentimiitar 21 sithiyama. pahaLa: ema kotas valin saedhuu aalooka koonuva; vamee sita dhakuNata kaalaya idhiriyata yayi."),
  ("ch17-5_lyman_alpha_forest", "{Lyman-α} vanaya",
   "kvaasaarayaka aalookaya apa vetha ena athara hayidrajan valaakulu ekin eka avashooShaNa reekhaa saadhayi. vadaa paeraNi, udhaasiina vishvayaka mema reekhaa ekathu vii aalookaya sampuurNayenma naethi vee."),
 ]),
 (9, "mandhaakini haa vishva dhaelaya", [
  ("ch16-6_today_galaxies_on_web", "mandhaakini vishva jaalaya eLiya karayi",
   "mandhaakini azduru padhaarTha vishva jaalayee thanthu haa granThi dhigee pihitayi."),
  ("ch16-5_bias", "mandhaakini pakShagraahiithvaya",
   "mandhaakini saedhennee Ganathvaya siimaavakata vadaa vaedi thaena vala pamaNi. siimaava adu karana vita vaedi mandhaakini penee; vadaath dhurlabha mandhaakini vadaath ekathu vii pihitayi."),
  ("ch14-3_lensing", "guruthvaakarShaNa kaacha",
   "vishaala mandhaakini pokurak pitupasa aethi mandhaakini vala aalookaya naemii, ovungee ruupa dhigu vii chaapa haa valalu bavata path vee."),
  ("ch14-2_bullet_cluster", "{Bullet} pokura",
   "mandhaakini pokuru dhekak gaetena vita azduru padhaarThaya (dham) haa mandhaakini (sudhu) ekineka harahaa yayi; unu vaayuva (roosa) gaetii maedha nathara vee."),
 ]),
 (10, "suuryayaa haa pRThiviya", [
  ("ch14-1_rotation_curve", "mandhaakini bhramaNaya",
   "vamata: penena padhaarThaya pamaNak aethnam pitatha thaarakaa hemin bhramaNaya vee. dhakuNata: niriikSitha paethali bhramaNa vakraya, azduru padhaarTha {halo} ekak (dham) magin paehaedhili vee."),
 ]),
 (11, "vishvaya veegaya vaedi karayi", [
  ("ch18-2_lambda_dilution", "azduru shakthiya jaya gannee aeyi?",
   "avakaashaya prasaaraNaya vana vita padhaarThaya (dham) vihidhii yayi, vikiraNaya (kaha) mandha vii rathu vee; eheth azduru shakthiyee Ganathvaya (koLa) venas novee. ebaevin avasaanayee eya aaDhipathya karayi."),
  ("ch18-4_bao_ruler", "minum patiyak lesa shabdha salakuNa",
   "ekama vishaalathvayen yuthu {BAO} valalla vaedi dhurak thaebuu vita niriikSakayata penena koNaya kudaa vee; koNaya maeniimen dhura dhaena gatha haeka."),
 ]),
 (12, "adha", [
  ("ch16-7_survey_wedge", "mandhaakini sithiyam gatha kiriima",
   "niriikSakayaa (nil) sita mandhaakini sithiyamak pitathata varDhanaya vana vita vishva jaalaya ruupaya ganii; dhura yana vita dhiiptha mandhaakini pamaNak penena nisaa eya vihidhee."),
  ("ch19-3_sbi_loop", "anukaraNa paadhaka anumaanaya",
   "vishvayak anukaraNaya kara, snaayu jaalayakin sampiidanaya kara, paraamithiin gaena dhaenuma yaavathkaaliina karayi. vaara gaNanak samaga vishvaasa pradheeshaya (koLa) sathya agaya (tharuva) vataa kudaa vee."),
 ]),
 (13, "heta", [
  ("ch18-8_fates", "vishvayee anaagathaya",
   "ekama adha (sudhu thitha) sita venas anaagatha: naevatha hakuLaa vaetiima (rathu), Gaathiiya prasaaraNaya (koLa), {w = −0.8} (nil) haa mahaa iriima (thaembili)."),
  ("ch09-2_photon_path", "prasaaraNaya vana vishvayaka aalookaya",
   "dhura mandhaakiniyakin pitavuu aalookaya mulin prasaaraNaya magin apen ivathata gena yayi; {Hubble} goolaya (koLa iri) eya pasu karana vita eya aapasu haerii apa vetha paemiNee."),
 ]),
]

BANNER_CAP = {0: 'vamee sita dhakuNata: pRThiviya, suurya maNdalaya, aasanna thaarakaa, kSiirapaThaya, apee mandhaakini kaNdaayama haa vishva jaalaya. saeema ruupayakama, vamee ruupaya kudaa kotasak lesa aethuLath vee.', 1: 'udhDhamanaya athareedhii ekama kalaapaya kaala pahakadhii: eya vishaala vana vita kvaantam kampana nishchala vii, dhigu vii ithiri vee.', 2: 'vamee sita dhakuNata vishvaya sisil vee: axshu haa prathi-axshu yugala vinaasha vii (sudhu dhiipthi) footoona (kaha) saedhee; padhaarThayee kudaa athirikthayak pamaNak ithiri vee.', 3: 'nidhahas prootoona (rathu) haa nyuutroona (aLu) mulin dyuteriyam bavata, pasuva hiiliyam bavata ekathu vee. avasaanayee padhaarThayen hatharen ekak pamaNa hiiliyam vee (valalla).', 4: 'plaasmaava thuLa footoona (kaha) bebadhdhaa yamin nithara visiree; Gana kalaapa vataa shabdha tharaxga valalu kramayen vishaala vee.', 5: 'vamee miidhuma thuLa footoona visiree; ilektroona prootoona samaga ekathu vuu vita miidhuma paehaedhili vii, aalookaya kelinma paeraNithama aalookaya ({CMB}) lesa gaman karayi.', 6: 'vamee sita dhakuNata kaalaya: guruthvaya magin susara vishvaya kramayen vishva jaalaya bavata path vee.', 7: 'vamee sita dhakuNata: vishva jaalayee Gana granThi vala paLamu thaarakaa ekin eka dhalvee.', 8: 'vamee sita dhakuNata: udhaasiina hayidrajan (koLa) thuLa ayaniikRtha bubulu (azduru) vaedii ekathu vee.', 9: 'mandhaakini (sudhu) vishva jaalayee thanthu haa granThi dhigee pihitayi; dhakuNata eka mandhaakiniyak vishaala kara aetha.', 10: 'kSiirapaThaya haa ehi suuryayaa (kaha thitha), suurya maNdalaya, haa pRThiviya.', 11: 'ekama kotuva kaala hathara kadhii: padhaarThaya (dham) vihidhee, vikiraNaya (kaha) mandha vee, eheth azduru shakthiya (koLa) venas novee.', 12: 'niriikSakayaa (vamee nil thitha) sita mandhaakini sithiyamak: dhura yana vita vishva jaalaya penee.', 13: 'adha (sudhu thitha) sita venas anaagatha: naevatha hakuLaa vaetiima (rathu), Gaathiiya prasaaraNaya (koLa), mandha prasaaraNaya (nil) haa mahaa iriima (thaembili).'}

PAGE_TITLE = si("vishva vidhyaava: sajiivikaraNa kathaava")
PAGE_SUB = si("mahaa pipiriimee sita adha dhakvaa, vishvayee kathaava kudaa sajiivikaraNa valin. ")
NOTE = si("saeema sajiivikaraNayakma saralakaLa aakRthiyaki. vaedi visthara pothee adhaaLa parichCeedhayee aetha.")
CH = si("parichCeedhaya")

secs, n = [], 0
for ch, ctitle, clips in STORY:
    tiles = []
    for cid, t, d in clips:
        n += 1
        tiles.append(f'''      <figure class="tile" id="{cid}">
        <div class="frame"><video src="videos/{cid}.mp4" poster="posters/{cid}.jpg" muted loop playsinline preload="none"></video><span class="num">{n}</span></div>
        <figcaption><h3>{html.escape(si(t))}</h3><p>{html.escape(si(d))}</p></figcaption>
      </figure>''')
    secs.append(f'''  <section class="chapter">
    <div class="marker"><span>{ch}</span></div>
    <div class="body">
      <h2><small>{CH} {ch}</small>{html.escape(si(ctitle))}</h2>
      <figure class="hero"><img src="banners/s{ch:02d}.jpg" alt="" loading="lazy"><figcaption>{html.escape(si(BANNER_CAP[ch]))}</figcaption></figure>
      <div class="grid">
{chr(10).join(tiles)}
      </div>
    </div>
  </section>''')

page = f'''<!DOCTYPE html>
<html lang="si">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{PAGE_TITLE}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Abhaya+Libre:wght@400;700&family=Noto+Sans+Sinhala:wght@400;600;700&display=swap" rel="stylesheet">
<style>
  :root {{ --bg:#05060f; --card:#0c1020; --line:#1d2336; --ink:#e8ecf4; --dim:#9aa3b5; --accent:#7fc8ff; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
         font-family:"Abhaya Libre","Noto Sans Sinhala","Iskoola Pota","Sinhala Sangam MN",serif;
         font-size:18px; line-height:1.75; }}
  h1, h2, h3, .num, .marker {{ font-family:"Noto Sans Sinhala","Iskoola Pota","Sinhala Sangam MN",sans-serif; }}
  header {{ max-width:1440px; margin:0 auto; padding:56px 24px 8px; }}
  header h1 {{ font-size:clamp(28px,4vw,42px); line-height:1.35; margin:0 0 10px; }}
  header p {{ color:var(--dim); margin:0 0 6px; max-width:760px; }}
  main {{ max-width:1440px; margin:0 auto; padding:16px 24px 80px; position:relative; }}
  main::before {{ content:""; position:absolute; left:47px; top:30px; bottom:60px; width:2px;
                  background:linear-gradient(var(--accent),#3a78c2 40%,#ff9f43); opacity:.45; }}
  .chapter {{ display:grid; grid-template-columns:48px 1fr; gap:22px; margin:42px 0 0; }}
  .marker span {{ display:grid; place-items:center; width:48px; height:48px; border-radius:50%;
                  background:var(--card); border:2px solid var(--accent); color:var(--accent);
                  font-weight:700; position:relative; z-index:1; }}
  h2 {{ font-size:24px; line-height:1.4; margin:4px 0 16px; }}
  h2 small {{ display:block; font-size:14px; font-weight:400; color:var(--dim); }}
  .hero {{ margin:0 0 22px; }}
  .hero img {{ width:100%; aspect-ratio:3/1; object-fit:cover; display:block; border-radius:14px; border:1px solid var(--line); }}
  .hero figcaption {{ color:var(--dim); font-size:16px; margin-top:8px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(min(380px,100%),1fr)); gap:26px; }}
  .tile {{ margin:0; background:var(--card); border:1px solid var(--line); border-radius:14px; overflow:hidden; }}
  .frame {{ position:relative; aspect-ratio:1/1; background:#000; }}
  .frame video {{ width:100%; height:100%; display:block; object-fit:cover; cursor:pointer; }}
  .num {{ position:absolute; top:10px; left:10px; min-width:30px; height:30px; padding:0 8px; border-radius:15px;
          background:rgba(5,6,15,.7); border:1px solid var(--accent); color:var(--accent);
          font-size:14px; display:grid; place-items:center; }}
  figcaption {{ padding:14px 16px 18px; }}
  figcaption h3 {{ font-size:20px; line-height:1.45; margin:0 0 6px; color:#fff; }}
  figcaption p {{ margin:0; font-size:17px; color:#c9d2e3; }}
  footer {{ max-width:1440px; margin:0 auto; padding:0 24px 48px; color:var(--dim); font-size:15px; }}
  @media (max-width:600px) {{
    main::before {{ left:39px; }} .chapter {{ grid-template-columns:32px 1fr; gap:14px; }}
    .marker span {{ width:32px; height:32px; font-size:14px; }}
  }}
</style>
</head>
<body>
<header>
  <h1>{PAGE_TITLE}</h1>
  <p>{PAGE_SUB}</p>
</header>
<main>
{chr(10).join(secs)}
</main>
<footer>{NOTE}</footer>
<script>
  // play a clip only while it is on screen; click to pause or play
  const io = new IntersectionObserver(es => es.forEach(e => {{
    const v = e.target;
    if (e.isIntersecting) {{ v.play().catch(() => {{}}); }} else {{ v.pause(); }}
  }}), {{ threshold: 0.35 }});
  document.querySelectorAll("video").forEach(v => {{
    io.observe(v);
    v.addEventListener("click", () => v.paused ? v.play() : v.pause());
  }});
</script>
</body>
</html>
'''
open("story_si.html", "w", encoding="utf-8").write(page)
print("tiles:", n)
