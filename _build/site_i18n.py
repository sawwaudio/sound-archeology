#!/usr/bin/env python3
"""Build the public site pages (home.html, links.html) in every language.

    python3 _build/site_i18n.py

Japanese goes to the repository root (home.html, links.html); every other
language goes to <lang>/home.html and <lang>/links.html. Text lives in
strings.py, styles in home.css and links.css. GitHub Pages does not serve
folders whose names start with "_", so this folder stays private.
"""
import html
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from strings import LANGS, LANG_NAMES, HTML_LANG, S  # noqa: E402

BASE = "https://sawwaudio.github.io/sound-archeology/"
SAE_PLANS = "https://sawwaudio.github.io/audio-ecosystem/#plansSection"
IG_REEL = "https://www.instagram.com/reel/DgrGPD-ysx4/"
IG_PROFILE = "https://www.instagram.com/saww_sound_archeology/"
YT = "https://www.youtube.com/@sawwsoundarcheology"

# Han characters differ between Japanese, Korean and Chinese typefaces: put the right one first.
FONT = {
    "ko": '"Pretendard","Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",system-ui,sans-serif',
    "zh": '"PingFang SC","Noto Sans SC","Microsoft YaHei","Hiragino Sans GB",system-ui,sans-serif',
}

LOGO = ('<svg viewBox="0 0 64 64" aria-hidden="true" style="width:{w}px;height:{w}px">'
        '<circle cx="24" cy="42" r="10" fill="#ff4f86"/>'
        '<path d="M34 41 V12" stroke="#f4f3ff" stroke-width="4.2" stroke-linecap="round"/>'
        '<path d="M34 12 C42 15 47 20 46 29" stroke="#f4f3ff" stroke-width="4.2" fill="none" stroke-linecap="round"/>'
        '<path d="M15.40 54.29 A15 15 0 0 1 11.71 33.40" stroke="#2fe0c6" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
        '<path d="M12.53 58.38 A20 20 0 0 1 7.62 30.53" stroke="#ffbf2e" stroke-width="2.6" fill="none" stroke-linecap="round"/></svg>')

EXTRA_HOME_CSS = """
.eyebrow{margin:0 0 14px;color:var(--acc);font:800 clamp(1rem,1.6vw,1.15rem)/1.3 var(--disp);font-stretch:112%;letter-spacing:.06em}
.eyebrow:lang(ja){font-family:var(--font);letter-spacing:.18em}
.hero h1.motto-h{font-size:clamp(2.6rem,6.4vw,5rem);line-height:1.12;margin-bottom:22px}
.hero h1.motto-h.long{font-size:clamp(2.2rem,4.8vw,3.9rem)}
.hero .lead{font-size:1.08rem;line-height:1.85}
.langsw ul{position:absolute;right:0;top:calc(100% + 8px);margin:0;padding:6px;list-style:none;background:var(--card);border:1px solid var(--line);border-radius:16px;min-width:170px;box-shadow:0 18px 40px #0007;z-index:10}
.langsw a{display:block;padding:9px 12px;border-radius:10px;color:var(--ink2);text-decoration:none;font-size:.92rem}
.langsw a:hover{background:var(--raised);color:var(--ink)}
.langsw a[aria-current]{color:var(--ink);background:var(--raised);font-weight:700}
.langsw summary:focus-visible{outline:3px solid var(--acc);outline-offset:3px}
.auto{display:grid;grid-template-columns:auto minmax(0,1fr);gap:22px;align-items:center;background:linear-gradient(120deg,#221e52,#1d2a5c);border:1px solid var(--line);border-radius:24px;padding:26px 28px;margin:0 0 72px}
.auto .ic{width:56px;height:56px;border-radius:16px;background:var(--raised);display:grid;place-items:center;color:var(--acc)}
.auto .ic svg{width:28px;height:28px}
.auto small{display:block;color:var(--acc);font-weight:700;letter-spacing:.08em;font-size:.82rem}
.auto b{display:block;font-size:1.2rem;margin:2px 0 4px}
.auto p{margin:0;color:var(--ink2);font-size:.95rem}
.ig{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,400px);gap:40px;align-items:center;margin-top:44px;background:var(--card);border-radius:24px;padding:28px}
.ig h3{margin:0 0 8px;font-size:1.3rem}.ig p{margin:0 0 18px;color:var(--ink2)}
.ig .frame{border-radius:18px;overflow:hidden;background:#fff;width:100%;max-width:400px;justify-self:center}
.ig iframe{display:block;width:100%;height:690px;border:0}
.flang{display:flex;flex-wrap:wrap;gap:6px 14px;margin-top:22px}.flang a{color:var(--ink3);text-decoration:none;font-size:.88rem}.flang a[aria-current]{color:var(--ink)}.flang a:hover{color:var(--ink)}
@media (max-width:860px){.ig{grid-template-columns:1fr}.auto{grid-template-columns:1fr}header .wrap{gap:10px}}
@media (max-width:520px){header .btn.pri{display:none}}
"""

EXTRA_LINKS_CSS = """
.motto { margin:2px 0 0; text-align:center; line-height:1.5; } .motto b { display:block; color:#2fe0c6; letter-spacing:.04em; font-size:1.15rem; } .motto span { color:#c6c2ef; letter-spacing:.06em; font-weight:700; }
.langs { display:flex; flex-wrap:wrap; justify-content:center; gap:6px 12px; margin-top:6px; }
.langs a { color:var(--ink3); text-decoration:none; font-size:.85rem; } .langs a[aria-current] { color:var(--ink); } .langs a:hover { color:var(--ink); }
"""

GLOBE = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
         'stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/>'
         '<path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/></svg>')
REFRESH = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
           'stroke-linejoin="round" aria-hidden="true"><path d="M21 12a9 9 0 1 1-2.64-6.36"/><path d="M21 3v6h-6"/></svg>')


CUR = ' aria-current="page"'


def e(s):
    return html.escape(s, quote=False)


def a(s):
    return html.escape(s, quote=True)


def prefix(lang):
    return "" if lang == "ja" else "../"


def page_url(lang, page):
    return BASE + ("" if lang == "ja" else lang + "/") + page


def rel_page(cur, target, page):
    """Relative link from the page in language `cur` to `page` in language `target`."""
    if cur == target:
        return page
    if cur == "ja":
        return f"{target}/{page}"
    return f"../{page}" if target == "ja" else f"../{target}/{page}"


def html_lang(lang):
    return HTML_LANG.get(lang, lang)


def head_common(lang, page, title, desc, og_desc):
    # Keep the complete mark in both square share sheets and wide link cards.
    image = BASE + "share-note.png"
    alt = {
        "ja": "sound archeologyの音符ロゴ",
        "en": "sound archeology musical note logo",
        "es": "Logotipo de sound archeology con una nota musical",
        "pt": "Logotipo do sound archeology com uma nota musical",
        "de": "Notenlogo von sound archeology",
        "fr": "Logo de sound archeology en forme de note de musique",
        "ko": "sound archeology의 음표 로고",
        "zh": "sound archeology 音符标志",
    }[lang]
    p = prefix(lang)
    alts = "".join(f'<link rel="alternate" hreflang="{html_lang(l)}" href="{page_url(l, page)}">' for l in LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{page_url("ja", page)}">'
    return (f'<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>SSA</title><meta name="apple-mobile-web-app-title" content="SSA"><meta name="application-name" content="SSA">\n<meta name="description" content="{a(desc)}">\n'
            f'<link rel="canonical" href="{page_url(lang, page)}">\n{alts}\n'
            f'<link rel="icon" href="{p}logo.svg"><link rel="apple-touch-icon" href="{p}apple-touch-icon.png">'
            f'<link rel="manifest" href="{p}manifest.webmanifest">\n'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="sound archeology">\n'
            f'<meta property="og:title" content="{a(title)}"><meta property="og:description" content="{a(desc)}">\n'
            f'<meta property="og:url" content="{page_url(lang, page)}">\n'
            f'<meta property="og:image" content="{image}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            f'<meta property="og:image:alt" content="{a(alt)}">\n'
            f'<meta name="twitter:image" content="{image}"><meta name="twitter:image:alt" content="{a(alt)}">\n'
            f'<meta property="og:locale" content="{OG_LOCALE.get(lang, lang)}"><meta name="twitter:card" content="summary_large_image">\n')


# SAE と同じく og:locale は「言語_地域」
OG_LOCALE = {"ja": "ja_JP", "en": "en_US", "es": "es_ES", "pt": "pt_BR", "de": "de_DE", "fr": "fr_FR", "ko": "ko_KR", "zh": "zh_CN"}


def lang_menu(lang, page):
    items = "".join(
        f'<li><a href="{rel_page(lang, l, page)}" hreflang="{html_lang(l)}" lang="{html_lang(l)}"'
        f'{CUR if l == lang else ""}>{LANG_NAMES[l]}</a></li>' for l in LANGS)
    return (f'<details class="langsw language-picker" translate="no"><summary aria-label="{a(S[lang]["lang_label"])}">'
            '<svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.6">'
            '<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/></svg>'
            f'<span>{lang.upper()}</span></summary><ul>{items}</ul></details>')


def lang_links(lang, page, cls):
    return f'<nav class="{cls}" aria-label="{a(S[lang]["lang_label"])}">' + "".join(
        f'<a href="{rel_page(lang, l, page)}" hreflang="{html_lang(l)}" lang="{html_lang(l)}"'
        f'{CUR if l == lang else ""}>{LANG_NAMES[l]}</a>' for l in LANGS) + "</nav>"


def sister_url(lang):
    # 2026-12-08：SAE 公式サイトへの流入を測るため utm を付ける
    u = "https://sawwaudio.github.io/" if lang == "ja" else "https://sawwaudio.github.io/en/"
    return u + "?utm_source=sound_archeology&utm_medium=referral&utm_campaign=sister"


def home(lang):
    t = S[lang]
    p = prefix(lang)
    app = f"./?lang={lang}" if lang == "ja" else f"../?lang={lang}"
    css = (HERE / "home.css").read_text(encoding="utf-8") + EXTRA_HOME_CSS
    if lang in FONT:
        css += f":root{{--font:{FONT[lang]}}}\n"
    shot = f"{p}media/library-{lang}.jpg"
    if lang in ("ja", "en"):
        library = f'''<video src="{p}media/library-{lang}.mp4" poster="{shot}" controls playsinline muted preload="none" aria-label="{a(t['screen_alt'])}"></video>
<figcaption>{e(t["demo_label"])}</figcaption>'''
    else:
        library = f'<img src="{shot}" alt="{a(t["screen_alt"])}" width="780" height="1700" loading="lazy" decoding="async">'
    # The motto pairs with the other language's wording above it.
    if lang == "en":
        eyebrow = '<p class="eyebrow" lang="ja">音の叡智で遊ぶ</p>'
    else:
        eyebrow = '<p class="eyebrow" lang="en">Play with sound wisdom</p>'
    long_cls = " long" if len(t["motto_h1"]) > 24 else ""
    faq = "\n".join(f"<details><summary>{e(q)}</summary><p>{e(ans)}</p></details>" for q, ans in t["faq"])
    ens = "".join(f"<span>{e(x)}</span>" for x in t["ens"])
    return f"""<!doctype html>
<html lang="{html_lang(lang)}">
<head>
{head_common(lang, "home.html", t["title"], t["desc"], t["og_desc"])}<meta name="theme-color" content="#131034">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@112,500;112,700;125,800&family=Zen+Kaku+Gothic+New:wght@400;500;700&display=swap" rel="stylesheet">
<style>
{css}</style>
<link rel="stylesheet" href="/assets/language-menu.css?v=2">
</head>
<body>
<header><div class="wrap"><a class="brand" href="#top">{LOGO.format(w=30)}sound archeology</a>
<nav aria-label="{a(t["nav_label"])}"><a href="#features">{e(t["nav_features"])}</a><a href="#videos">{e(t["nav_videos"])}</a><a href="#pricing">{e(t["nav_pricing"])}</a><a href="#where">{e(t["nav_where"])}</a><a href="#faq">{e(t["nav_faq"])}</a></nav>
{lang_menu(lang, "home.html")}
<a class="btn pri" href="{app}">{e(t["open_browser"])}</a></div></header>
<main id="top">
<div class="wrap">
<div class="hero">
<div>
{eyebrow}
<h1 class="motto-h{long_cls}">{e(t["motto_h1"])}</h1>
<p class="lead">{e(t["lead"])}</p>
<div class="row"><a class="btn pri" href="{app}">{e(t["open_browser"])}</a><a class="btn sec" href="#videos">{e(t["watch_videos"])}</a></div>
<p class="small">{e(t["small_free"])}</p>
</div>
<div class="phone"><video src="{p}media/01-haydn-emperor-strings.mp4" poster="{p}media/01-haydn-emperor-strings.jpg" muted loop playsinline autoplay aria-label="{a(t["hero_video_label"])}"></video></div>
</div>
<div class="stats" aria-label="{a(t["stats_label"])}">
<div class="stat"><b>288</b><span>{e(t["st_songs"])}</span></div>
<div class="stat"><b>29</b><span>{e(t["st_instr"])}</span></div>
<div class="stat"><b>100</b><span>{e(t["st_fx"])}</span></div>
<div class="stat"><b>3</b><span>{e(t["st_voices"])}</span></div>
<div class="stat"><b>6ch</b><span>{e(t["st_looper"])}</span></div>
</div>
</div>

<section id="features"><div class="wrap library">
<div>
<h2>{e(t["library_h"])}</h2>
<h3><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="var(--mel)" d="M12 21 3.7 12.7C-1.9 6.8 6.3-.6 12 5.6 17.7-.6 25.9 6.8 20.3 12.7Z"/></svg>{e(t["save_h"])}</h3>
<p>{e(t["save_p"])}</p>
<h3><svg viewBox="0 0 24 24" fill="none" stroke="var(--acc)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/></svg>{e(t["recent_h"])}</h3>
<p>{e(t["recent_p"])}</p>
<a class="btn sec" href="{app}">{e(t["choose_piece"])} <span aria-hidden="true">→</span></a>
</div>
<figure>{library}</figure>
</div></section>

<section><div class="wrap split">
<div><h2>{e(t["feat_h2"])}</h2>
<p class="sec-lead">{e(t["feat_p"])}</p>
<ul class="check"><li>{e(t["feat_li1"])}</li><li>{e(t["feat_li2"])}</li><li>{e(t["feat_li3"])}</li></ul></div>
<div><div class="prov"><b>{e(t["prov1_t"])}</b>OpenScore String Quartets · CC0 1.0<br>{e(t["prov1_i"])}</div>
<div class="prov"><b>Satie — Gymnopédie No.1</b>Mutopia Project · Evin Robertson · Public Domain<br>{e(t["prov2_i"])}</div>
<div class="prov"><b>{e(t["prov3_t"])}</b>{e(t["prov3_s"])} · Mutopia · Public Domain</div></div>
</div></section>

<section><div class="wrap">
<h2>{e(t["ens_h2"])}</h2>
<p class="sec-lead">{e(t["ens_p"])}</p>
<div class="ens">{ens}</div>
</div></section>

<section><div class="wrap">
<h2>{e(t["make_h2"])}</h2>
<div class="cards">
<div class="card"><i style="background:var(--mel)"></i><h3>{e(t["c1_h"])}</h3><p>{e(t["c1_p"])}</p></div>
<div class="card"><i style="background:var(--acc)"></i><h3>{e(t["c2_h"])}</h3><p>{e(t["c2_p"])}</p></div>
<div class="card"><i style="background:var(--bass)"></i><h3>{e(t["c3_h"])}</h3><p>{e(t["c3_p"])}</p></div>
</div></div></section>

<section id="videos"><div class="wrap">
<h2>{e(t["vid_h2"])}</h2>
<p class="sec-lead">{e(t["vid_p"])}</p>
<div class="reels">
<div><div class="reel"><video src="{p}media/01-haydn-emperor-strings.mp4" poster="{p}media/01-haydn-emperor-strings.jpg" controls playsinline preload="none"></video></div><p class="reel-cap">{e(t["cap1"])}</p></div>
<div><div class="reel"><video src="{p}media/02-gymnopedie1-harp.mp4" poster="{p}media/02-gymnopedie1-harp.jpg" controls playsinline preload="none"></video></div><p class="reel-cap">{e(t["cap2"])}</p></div>
<div><div class="reel"><video src="{p}media/04-sakura-koto.mp4" poster="{p}media/04-sakura-koto.jpg" controls playsinline preload="none"></video></div><p class="reel-cap">{e(t["cap3"])}</p></div>
</div>
<div class="ig"><div><h3>{e(t["ig_h"])}</h3><p>{e(t["ig_p"])}</p><a class="btn sec" href="{IG_REEL}" target="_blank" rel="noopener">{e(t["ig_open"])}</a></div>
<div class="frame"><iframe src="{IG_REEL}embed/" title="{a(t["ig_h"])}" loading="lazy" allowfullscreen scrolling="no"></iframe></div></div>
<div class="social"><a href="{YT}"><b>YouTube</b><small>{e(t["yt_small"])}</small></a><a href="{IG_PROFILE}"><b>Instagram</b><small>{e(t["ig_small"])}</small></a></div>
</div></section>

<section><div class="wrap">
<h2>{e(t["who_h2"])}</h2>
<div class="cards">
<div class="card"><h3>{e(t["w1_h"])}</h3><p>{e(t["w1_p"])}</p></div>
<div class="card"><h3>{e(t["w2_h"])}</h3><p>{e(t["w2_p"])}</p></div>
<div class="card"><h3>{e(t["w3_h"])}</h3><p>{e(t["w3_p"])}</p></div>
</div></div></section>

<section id="next"><div class="wrap">
<h2>{e(t["next_h2"])}</h2>
<div class="cards">
<div class="card"><i style="background:var(--mel)"></i><h3>{e(t["n1_h"])}</h3><p>{e(t["n1_p"])}</p></div>
<div class="card"><i style="background:var(--acc)"></i><h3>AXIOM VISION</h3><p>{e(t["n2_p"])}</p></div>
<div class="card"><i style="background:var(--bass)"></i><h3>DAWW</h3><p>{e(t["n3_p"])}</p></div>
</div></div></section>

<section id="pricing"><div class="wrap">
<h2>{e(t["price_h2"])}</h2>
<p class="sec-lead">{e(t["price_p"])}</p>
<div class="plans">
<div class="plan"><h3>FREE</h3><div class="price">$0 <small>{e(t["forever_free"])}</small></div><ul><li>{e(t["f_li1"])}</li><li>{e(t["f_li2"])}</li><li>{e(t["f_li3"])}</li></ul><a class="btn sec" href="{app}">{e(t["open_free"])}</a></div>
<div class="plan"><h3>SEMI-PRO</h3><div class="price">US$5 <small>{e(t["per_month_year"])}</small></div><ul><li>{e(t["sp_li1"])}</li><li>{e(t["sp_li2"])}</li><li>{e(t["sp_li3"])}</li></ul><a class="btn sec" href="{SAE_PLANS}">{e(t["subscribe"])}</a></div>
<div class="plan top"><span class="badge">{e(t["popular"])}</span><h3>PRO</h3><div class="price">US$9.99 <small>{e(t["per_month"])}</small></div><ul><li>{e(t["p_li1"])}</li><li>{e(t["p_li2"])}</li><li>{e(t["p_li3"])}</li></ul><a class="btn pri" href="{SAE_PLANS}">{e(t["subscribe"])}</a></div>
</div></div></section>

<section id="where"><div class="wrap">
<h2>{e(t["where_h2"])}</h2>
<p class="sec-lead">{e(t["where_p"])}</p>
<div class="auto" role="note"><div class="ic">{REFRESH}</div><div><small>{e(t["auto_tag"])}</small><b>{e(t["auto_h"])}</b><p>{e(t["auto_p"])}</p></div></div>
<div class="where"><div><b>{e(t["wb"])}</b><span>{e(t["wb_s"])}</span></div><div><b>iPhone・iPad</b><span>{e(t["wi_s"])}</span></div><div><b>Android</b><span>{e(t["wa_s"])}</span></div></div>
</div></section>

<section id="faq"><div class="wrap">
<h2>{e(t["faq_h2"])}</h2>
{faq}
</div></section>

<div class="wrap cta"><h2>{e(t["cta_h2"])}</h2><p class="sec-lead" style="margin:0 auto">{e(t["cta_p"])}</p><div class="row"><a class="btn pri" href="{app}">{e(t["open_browser"])}</a><a class="btn sec" href="links.html">{e(t["links_btn"])}</a></div></div>
</main>
<footer><div class="wrap">
<div class="cols">
<div><a class="brand" href="#top" style="padding:0;margin-bottom:10px">{LOGO.format(w=28)}sound archeology</a><span lang="en">Play with sound wisdom</span>{"" if lang == "en" else " — " + e(t["motto_h1"])}<br>{e(t["foot_tag"])}</div>
<div><h4>{e(t["foot_app"])}</h4><a href="{app}">{e(t["open_browser"])}</a><a href="#where">{e(t["foot_home_add"])}</a><a href="#pricing">{e(t["nav_pricing"])}</a></div>
<div><h4>{e(t["foot_watch"])}</h4><a href="{YT}">YouTube</a><a href="{IG_PROFILE}">Instagram</a><a href="links.html">{e(t["links_btn"])}</a></div>
<div><h4>{e(t["foot_sister"])}</h4><a href="{sister_url(lang)}">saww audio ecosystem</a><span>{e(t["foot_sister_desc"])}</span></div>
</div>
{lang_links(lang, "home.html", "flang")}
<div class="copy"><span>© 2026 SAW SOUND LAB. All rights reserved.</span><span>{e(t["copy_scores"])}</span></div>
</div></footer>
</body>
</html>
"""


ICON_PLAY = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="6 4 20 12 6 20 6 4"/></svg>'
ICON_IG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg>'
ICON_YT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="5" width="20" height="14" rx="4"/><polygon points="10 9 15 12 10 15 10 9" fill="currentColor"/></svg>'
ICON_WAVE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12c3-6 6-6 9 0s6 6 9 0"/></svg>'


def links(lang):
    t = S[lang]
    app = f"./?lang={lang}" if lang == "ja" else f"../?lang={lang}"
    css = (HERE / "links.css").read_text(encoding="utf-8") + EXTRA_LINKS_CSS
    if lang in FONT:
        css += f"body {{ font-family:{FONT[lang]}; }}\n"
    sub = '<span lang="ja">音の叡智で遊ぶ</span>' if lang in ("ja", "en") else f"<span>{e(t['motto_h1'])}</span>"
    return f"""<!doctype html>
<html lang="{html_lang(lang)}">
<head>
{head_common(lang, "links.html", t["l_title"], t["l_desc"], t["og_desc"])}<meta name="theme-color" content="#191640">
<style>
{css}</style>
</head>
<body>
<main>
<div class="mark" aria-hidden="true">{LOGO.format(w=96)}</div>
<h1>sound archeology</h1>
<p class="motto"><b lang="en">Play with sound wisdom</b>{sub}</p>
<p class="lead">{e(t["l_lead"])}</p>
<a class="link main" href="{app}">{ICON_PLAY}<span><b>{e(t["l_open"])}</b><small>{e(t["l_open_s"])}</small></span></a>
<a class="link" href="home.html">{GLOBE}<span><b>{e(t["l_site"])}</b><small>{e(t["l_site_s"])}</small></span></a>
<a class="link" href="{IG_PROFILE}">{ICON_IG}<span><b>Instagram</b><small>@saww_sound_archeology</small></span></a>
<a class="link" href="{YT}">{ICON_YT}<span><b>YouTube</b><small>@sawwsoundarcheology</small></span></a>
<a class="link" href="{sister_url(lang)}">{ICON_WAVE}<span><b>{e(t["l_sister"])}</b><small>{e(t["foot_sister_desc"])}</small></span></a>
{lang_links(lang, "links.html", "langs")}
<footer>© 2026 SAW SOUND LAB. All rights reserved.<br>{e(t["l_foot"])}</footer>
</main>
</body>
</html>
"""


def main():
    keys = set(S["ja"])
    for lang in LANGS:
        missing = keys - set(S[lang])
        extra = set(S[lang]) - keys
        assert not missing and not extra, (lang, missing, extra)
        assert len(S[lang]["faq"]) == len(S["ja"]["faq"]) and len(S[lang]["ens"]) == len(S["ja"]["ens"]), lang
        out = ROOT if lang == "ja" else ROOT / lang
        out.mkdir(exist_ok=True)
        (out / "home.html").write_text(home(lang), encoding="utf-8")
        (out / "links.html").write_text(links(lang), encoding="utf-8")
        print("wrote", (out / "home.html").relative_to(ROOT), (out / "links.html").relative_to(ROOT))


if __name__ == "__main__":
    main()
