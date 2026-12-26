"""Builds the Yevolve home page in every site language.

What it writes:
- index.html (English) and <lang>/index.html for the other 9 languages.

Where the content lives (edit these, then run the script again):
- tools/landing/home.json: home page texts per language;
- tools/landing/tossle.json, orizu.json: each app's one-line tagline, taken from its page;
- tools/landing/ui.json: language names and the Google Play button text;
- tools/landing/icon-*.svg, home-logo.svg, home-ghost.svg: app icons and the Yevolve logo.

The English page also picks the visitor's language on the first visit (browser language)
and then follows the choice remembered by motion.js ("yv-lang" in localStorage).

Run from the site root (standard library only):
    python3 tools/build_home.py
"""
import json
from html import escape
from pathlib import Path

from build_landing import (ARROW, DATA, ENGLISH, GLOBE, LANGUAGES, SITE, UI, head, og_alternates, read_template,
                           text_direction)

HOME = json.loads((DATA / "home.json").read_text(encoding="utf-8"))
APP_TEXTS = {app: json.loads((DATA / f"{app}.json").read_text(encoding="utf-8")) for app in ("tossle", "orizu")}
CSS = (DATA / "home.css").read_text(encoding="utf-8")

# Card order and the parts of each card that do not depend on the language.
CARDS = [
    ("tossle", "Tossle", "https://play.google.com/store/apps/details?id=io.github.yevolve.tossle", True),
    ("orizu", "Orizu", "https://play.google.com/store/apps/details?id=io.github.yevolve.orizu", True),
    ("hush-hare", None, "https://play.google.com/store/apps/details?id=io.github.yevolve.hush_hare", False),
]

# Small line icons for the "how we make apps" rules, in the order of home.json "rules".
RULE_ICONS = [
    '<circle cx="12" cy="12" r="8.5"/><path d="M6 6l12 12"/>',
    '<circle cx="12" cy="8.5" r="3.5"/><path d="M5 20c1-4 4-6 7-6s6 2 7 6"/>',
    '<path d="M3 9.5a14 14 0 0 1 18 0M6.5 13a9 9 0 0 1 11 0M10 16.5a4 4 0 0 1 4 0"/><path d="M4 4l16 16"/>',
    '<rect x="5" y="10.5" width="14" height="9.5" rx="2.5"/><path d="M8.5 10.5V7.5a3.5 3.5 0 0 1 7 0v3"/>',
]
YOUTUBE = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M21.6 7.2a2.5 '
           '2.5 0 0 0-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4A2.5 2.5 0 0 0 2.4 7.2 26 26 0 0 0 2 12a26 26 0 0 0 .4 4.8 '
           '2.5 2.5 0 0 0 1.8 1.8C5.8 19 12 19 12 19s6.2 0 7.8-.4a2.5 2.5 0 0 0 1.8-1.8A26 26 0 0 0 22 12a26 26 0 0 0-.4'
           '-4.8zM10 15V9l5.2 3z"/></svg>')
MAIL = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><g fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="3"/>'
        '<path d="M4 7l8 6 8-6"/></g></svg>')

# Sends a first-time visitor of the English page to their language; respects a remembered choice.
PICK_LANGUAGE = ('<script>(function(){try{var L=%s,c=localStorage.getItem("yv-lang");if(!c){var n=navigator.languages'
                 '||[navigator.language||""];for(var i=0;i<n.length&&!c;i++){var t=String(n[i]).toLowerCase();'
                 'c=t.indexOf("pt")===0?"pt-br":t.slice(0,2);if(L.indexOf(c)<0&&c!=="en")c=null}}'
                 'if(c&&c!=="en"&&L.indexOf(c)>=0)location.replace(c+"/"+location.hash)}catch(e){}})()</script>'
                 % json.dumps([lang for lang in LANGUAGES if lang != ENGLISH]))


def svg(name):
    return (DATA / name).read_text(encoding="utf-8").strip()


def fix_spacing(lang, text):
    """French puts a no-break space before : ? ! ;"""
    if lang != "fr":
        return text
    for mark in ":?!;":
        text = text.replace(f" {mark}", f"\u00a0{mark}")
    return text


def home_path(lang):
    return "" if lang == ENGLISH else f"{lang}/"


def app_path(app, lang):
    """Localized app page; Hush Hare has its page in English only."""
    if app == "hush-hare" or lang == ENGLISH:
        return f"{app}/"
    return f"{app}/{lang}/"


def legal_path(app, lang, kind):
    return f"{app}/{kind}/" if lang == ENGLISH else f"{app}/{lang}/{kind}/"


def alternates():
    lines = [f'<link rel="alternate" hreflang="{UI[lang]["hreflang"]}" href="{SITE}/{home_path(lang)}">'
             for lang in LANGUAGES]
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{SITE}/">')
    return "\n".join(lines)


def language_switcher(lang, root):
    links = []
    for other in LANGUAGES:
        current = ' aria-current="page"' if other == lang else ""
        rtl = ' dir="rtl"' if other == "ar" else ""
        links.append(f'<li><a href="{root}{home_path(other)}" hreflang="{UI[other]["hreflang"]}" '
                     f'lang="{UI[other]["hreflang"]}"{rtl}{current}>{escape(UI[other]["name"])}</a></li>')
    return (f'<details class="langsw"><summary>{GLOBE}<span class="sr">{escape(UI[lang]["langs_label"])}: </span>'
            f'{escape(UI[lang]["name"])}</summary><ul>{"".join(links)}</ul></details>')


def card(app, name, play, lang, text, root, index):
    css_class = app.replace("-", "")
    if app == "hush-hare":
        name, line = text["hushhare_name"], text["hushhare_line"]
    else:
        source = APP_TEXTS[app][lang]
        line = source["tagline"] if app == "tossle" else source["promise"]
    t = lambda s: escape(fix_spacing(lang, s))
    about = text["about"].replace("{name}", name)
    icon = svg(f"icon-{css_class}.svg")
    return f'''      <article class="app {css_class}" data-reveal style="--i:{index}">
        <a class="art" href="{root}{app_path(app, lang)}" tabindex="-1" aria-hidden="true"><span class="tile">{icon}</span><span class="glare"></span></a>
        <div class="body">
          <p class="kind">{t(text["kind_" + css_class])}</p>
          <h3><a href="{root}{app_path(app, lang)}">{escape(name)}</a></h3>
          <p class="line">{t(line)}</p>
          <div class="row">
            <a class="play" href="{play}" rel="noopener">{escape(UI[lang]["play"])}{ARROW}</a>
            <a class="more" href="{root}{app_path(app, lang)}">{t(about)}</a>
          </div>
          <p class="legal"><a href="{root}{legal_path(app, lang, "privacy")}">{t(text["privacy"])}</a><a href="{root}{legal_path(app, lang, "terms")}">{t(text["terms"])}</a></p>
        </div>
      </article>'''


def page(lang):
    text = HOME[lang]
    t = lambda s: escape(fix_spacing(lang, s))
    root = "" if lang == ENGLISH else "../"
    json_ld = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Organization", "@id": f"{SITE}/#org", "name": "Yevolve", "url": f"{SITE}/",
             "logo": f"{SITE}/apple-touch-icon.png", "email": "yevolve.dev@gmail.com",
             "sameAs": ["https://www.youtube.com/@YevolveDev"]},
            {"@type": "WebSite", "name": "Yevolve", "url": f"{SITE}/{home_path(lang)}",
             "inLanguage": UI[lang]["hreflang"], "publisher": {"@id": f"{SITE}/#org"}},
        ],
    }, ensure_ascii=False, indent=1)
    head_html = read_template("head.html").substitute(
        title=t(text["title"]), description=t(text["description"]), url=f"{SITE}/{home_path(lang)}",
        alternates=alternates(), og_image=f"{SITE}/img/og-home.jpg", og_image_alt=t(text["og_alt"]),
        og_locale=UI[lang]["og_locale"], og_alternates=og_alternates(lang), theme_light="#08262C",
        theme_dark="#08262C", root=root, json_ld=json_ld)
    head_html = head_html.replace('<meta name="color-scheme" content="light dark">',
                                  '<meta name="color-scheme" content="dark">')
    pick = PICK_LANGUAGE if lang == ENGLISH else ""
    cards = "\n".join(card(app, name, play, lang, text, root, 4 + 2 * i)
                      for i, (app, name, play, _) in enumerate(CARDS))
    rules = "\n".join(
        f'      <li data-reveal style="--i:{i}"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
        f'<g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        f'{RULE_ICONS[i]}</g></svg><h3>{t(title)}</h3><p>{t(body)}</p></li>'
        for i, (title, body) in enumerate(text["rules"]))
    logo = svg("home-logo.svg")
    return f'''<!DOCTYPE html>
<html lang="{UI[lang]["hreflang"]}" dir="{text_direction(lang)}">
<head>
{pick}{head_html}
<script>matchMedia("(prefers-reduced-motion: reduce)").matches||(document.documentElement.classList.add("m"),setTimeout(function(){{window.__mo||document.documentElement.classList.remove("m")}},3000))</script>
<script src="{root}motion.js" defer></script>
<style>
{CSS}</style>
</head>
<body>
<header class="band hero">
  <div class="sky" aria-hidden="true"><span class="orb o1"></span><span class="orb o2"></span><span class="orb o3"></span></div>
  {svg("home-ghost.svg")}
  <div class="wrap top">
    <a class="mark" href="{root}{home_path(lang)}" aria-label="Yevolve"><svg viewBox="0 0 100 100" aria-hidden="true" focusable="false"><path d="M50 56 Q83.54 42.9 79.36 7.14 Q45.82 20.24 50 56Z" fill="#74E3A4"/><path d="M29 28 L50 56 L50 89" fill="none" stroke="currentColor" stroke-width="19" stroke-linecap="round" stroke-linejoin="round"/></svg></a>
    {language_switcher(lang, root)}
  </div>
  <div class="wrap intro-wrap">
    <div class="brand">{logo}</div>
    <p class="eyebrow intro">{t(text["eyebrow"])}</p>
    <h1 class="intro">{t(text["h1"])}</h1>
    <p class="lead intro">{t(text["lead"])}</p>
    <div class="cta intro">
      <a class="btn primary" href="#apps">{t(text["cta_apps"])}{ARROW}</a>
      <a class="btn ghostbtn" href="https://www.youtube.com/@YevolveDev" rel="noopener">{YOUTUBE}{t(text["youtube"])}</a>
    </div>
  </div>
</header>

<main>
  <section class="band apps-band" id="apps" aria-labelledby="apps-h">
    <div class="wrap">
      <div class="head" data-reveal>
        <h2 id="apps-h">{t(text["apps_heading"])}</h2>
        <p>{t(text["apps_intro"])}</p>
      </div>
      <div class="apps">
{cards}
      </div>
    </div>
  </section>

  <section class="band how" aria-labelledby="how-h">
    <div class="wrap">
      <div class="head" data-reveal>
        <h2 id="how-h">{t(text["how_heading"])}</h2>
        <p>{t(text["how_intro"])}</p>
      </div>
      <ul class="rules">
{rules}
      </ul>
    </div>
  </section>

  <section class="band contact" aria-labelledby="contact-h">
    <div class="wrap">
      <div class="hello" data-reveal>
        <div>
          <h2 id="contact-h">{t(text["contact_heading"])}</h2>
          <p>{t(text["contact_text"])}</p>
        </div>
        <div class="cta">
          <a class="btn primary" href="mailto:yevolve.dev@gmail.com">{MAIL}<span dir="ltr">yevolve.dev@gmail.com</span></a>
          <a class="btn ghostbtn" href="https://www.youtube.com/@YevolveDev" rel="noopener">{YOUTUBE}YouTube</a>
        </div>
      </div>
    </div>
  </section>
</main>

<footer class="band">
  <div class="wrap">
    <span>© 2026 <a href="{root}{home_path(lang)}">Yevolve</a></span>
    <span><a href="https://www.youtube.com/@YevolveDev">YouTube</a> · <a href="mailto:yevolve.dev@gmail.com">yevolve.dev@gmail.com</a></span>
  </div>
</footer>
</body>
</html>
'''


def build():
    for lang in LANGUAGES:
        target = Path(home_path(lang), "index.html")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page(lang), encoding="utf-8")


if __name__ == "__main__":
    build()
