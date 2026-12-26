"""Builds the app pages of yevolve.github.io and the sitemap.

What it writes:
- tossle/, orizu/ and hush-hare/index.html (English);
- <app>/<lang>/index.html for the other 9 languages;
- sitemap.xml with every page and its language versions (home page from tools/build_home.py).

Where the content lives (edit these, then run the script again):
- tools/landing/tossle.json, orizu.json, hush-hare.json: page texts per language,
  taken from the store listings of the apps (Hush Hare: feature names as in the game's client/ui/text_<lang>.lua);
- tools/landing/ui.json: button, link and language names per language;
- tools/landing/head.html, tossle.html, orizu.html, hush-hare.html: page templates ($name = a text from the files above).
- <app>/img/promo.mp4 and promo.jpg (optional): a promo video in a phone frame, its own section after the top.

Run from the site root (standard library only):
    python3 tools/build_landing.py
The legal pages (*/privacy/, */terms/) are made elsewhere; this script only lists them in the sitemap.
Images come from tools/make_images.py.
"""
import json
from html import escape
from pathlib import Path
from string import Template

SITE = "https://yevolve.github.io"
DATA = Path("tools/landing")
ENGLISH = "en"
UI = json.loads((DATA / "ui.json").read_text(encoding="utf-8"))
LANGUAGES = list(UI)  # Site folder names; English first, it lives in the app folder itself.

APPS = {
    "tossle": {
        "play": "https://play.google.com/store/apps/details?id=io.github.yevolve.tossle",
        "category": "UtilitiesApplication",
        "theme": ("#FAF9F6", "#121117"),
    },
    "orizu": {
        "play": "https://play.google.com/store/apps/details?id=io.github.yevolve.orizu",
        "category": "BusinessApplication",
        "theme": ("#F5F0E6", "#121317"),
    },
    "hush-hare": {
        "play": "https://play.google.com/store/apps/details?id=io.github.yevolve.hush_hare",
        "category": "GameApplication",
        "theme": ("#151629", "#151629"),
        "shots": "en",  # one set of screenshots for every language
    },
}
HUSH_HARE_SHOTS = ["01-run.webp", "02-hide.webp", "03-dark.webp", "04-station.webp", "05-europe.webp", "06-spring.webp"]
# Hush Hare cards: background and text colour, in hush-hare.json order.
COVER_STYLES = [("#FFC31F", "#151629"), ("#3550C9", "#fff"), ("#D42A35", "#fff"), ("#3DFFB5", "#151629"),
                ("#7448E8", "#fff"), ("#FF9ED0", "#151629"), ("#2A2C52", "#fff"), ("#9E1C26", "#fff")]
REGION_COLOURS = ["#3C5BD6", "#C8312F", "#F08A1C"]
SEASON_GRADIENTS = ["linear-gradient(150deg,#FFE7A3,#9BE39A)", "linear-gradient(150deg,#FFD08A,#E88A3C)",
                    "linear-gradient(150deg,#EAF4FF,#9CC3F0)", "linear-gradient(150deg,#FFE3EE,#F7A8C8)"]

# Tossle randomizers in store-listing order: key used by motion.js, card colour, text colour.
RANDOMIZER_STYLES = [
    ("Wheel", "#C42F15", "#FFFFFF"),
    ("Coin", "#FFC93C", "#16141A"),
    ("Numbers", "#1A62D1", "#FFFFFF"),
    ("Dice", "#6A47F0", "#FFFFFF"),
    ("Yes / No", "#007A6A", "#FFFFFF"),
    ("Finger", "#FF5FA2", "#16141A"),
    ("Teams", "#19B5D8", "#16141A"),
    ("Order", "#FF9A1F", "#16141A"),
    ("Secret Santa", "#157A43", "#FFFFFF"),
    ("Hot potato", "#A0522D", "#FFFFFF"),
]
# Orizu feature cards: "g" = gold card, "d" = dark card, "" = paper card.
FEATURE_STYLES = ["g", "", "d", "", "g", "", "d", "", "g"]

ARROW = ('<svg class="arr" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M3 8h9M8 4l4 4-4 4" '
         'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
BACK = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M15 5 8 12l7 7" fill="none" '
        'stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>')
GLOBE = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><g fill="none" stroke="currentColor" '
         'stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9'
         'M12 3C9.5 5.6 8.2 8.6 8.2 12s1.3 6.4 3.8 9"/></g></svg>')


def read_template(name):
    return Template((DATA / name).read_text(encoding="utf-8"))


def page_path(app, lang):
    """Path of a page from the site root, like 'tossle/' or 'tossle/ru/'."""
    return f"{app}/" if lang == ENGLISH else f"{app}/{lang}/"


def page_url(app, lang):
    return f"{SITE}/{page_path(app, lang)}"


def relative_link(from_lang, to_lang):
    """Link from one language version of an app page to another."""
    app_root = "" if from_lang == ENGLISH else "../"
    target = "" if to_lang == ENGLISH else f"{to_lang}/"
    return (app_root + target) or "./"


def home_dir(lang):
    """Folder of the home page in this language, relative to the site root."""
    return "" if lang == ENGLISH else f"{lang}/"


def text_direction(lang):
    return "rtl" if lang == "ar" else "ltr"


def list_items(items):
    return "".join(f"<li>{escape(item)}</li>" for item in items)


def alternates(app):
    lines = [f'<link rel="alternate" hreflang="{UI[lang]["hreflang"]}" href="{page_url(app, lang)}">'
             for lang in LANGUAGES]
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{page_url(app, ENGLISH)}">')
    return "\n".join(lines)


def og_alternates(lang):
    return "\n".join(f'<meta property="og:locale:alternate" content="{UI[other]["og_locale"]}">'
                     for other in LANGUAGES if other != lang)


def shot_lang(app, lang):
    """Folder of the screenshots: the page's language, or one shared set."""
    return APPS[app].get("shots", lang)


def og_image(app, lang):
    """Share image in this language, English if there is none."""
    name = f"og-{lang}.jpg" if Path(app, "img", f"og-{lang}.jpg").exists() else f"og-{ENGLISH}.jpg"
    return f"{SITE}/{app}/img/{name}"


def structured_data(app, lang, text):
    screenshots = [f"{SITE}/{app}/img/{shot_lang(app, lang)}/{shot['file']}" for shot in text["screenshots"]]
    data = {
        "@context": "https://schema.org",
        "@type": "VideoGame" if app == "hush-hare" else "SoftwareApplication",
        "name": text.get("name", app.capitalize()),
        "description": text["description"],
        "url": page_url(app, lang),
        "image": og_image(app, lang),
        "operatingSystem": "Android",
        "applicationCategory": APPS[app]["category"],
        **({"gamePlatform": "Android", "genre": "Arcade"} if app == "hush-hare" else {}),
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "downloadUrl": APPS[app]["play"],
        "installUrl": APPS[app]["play"],
        "inLanguage": [UI[code]["hreflang"] for code in LANGUAGES],
        "screenshot": screenshots,
        "publisher": {"@type": "Organization", "name": "Yevolve", "url": f"{SITE}/",
                      "email": "yevolve.dev@gmail.com"},
    }
    # "</" inside a script block would end it early.
    return json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")


def head(app, lang, text, root):
    light, dark = APPS[app]["theme"]
    return read_template("head.html").substitute(
        title=escape(text["title"]), description=escape(text["description"]), url=page_url(app, lang),
        alternates=alternates(app), og_image=og_image(app, lang),
        og_image_alt=escape(text.get("og_alt", text["title"])), og_locale=UI[lang]["og_locale"], og_alternates=og_alternates(lang),
        theme_light=light, theme_dark=dark, root=root, json_ld=structured_data(app, lang, text))


def top_bar(lang, root):
    ui = UI[lang]
    links = []
    for other in LANGUAGES:
        current = ' aria-current="page"' if other == lang else ""
        rtl = ' dir="rtl"' if other == "ar" else ""
        links.append(f'<li><a href="{relative_link(lang, other)}" hreflang="{UI[other]["hreflang"]}" '
                     f'lang="{UI[other]["hreflang"]}"{rtl}{current}>{escape(UI[other]["name"])}</a></li>')
    return (f'<div class="band top"><div class="wrap">\n'
            f'  <a class="back" href="{root}{home_dir(lang)}">{BACK}{escape(ui["back"])}</a>\n'
            f'  <details class="langsw"><summary>{GLOBE}<span class="sr">{escape(ui["langs_label"])}: </span>'
            f'{escape(ui["name"])}</summary><ul>{"".join(links)}</ul></details>\n'
            f'</div></div>')


def legal_and_footer(lang, root):
    ui = UI[lang]
    return (f'<section class="band legal" aria-label="{escape(ui["privacy"])}">\n'
            f'  <div class="wrap links"><a href="privacy/">{escape(ui["privacy"])}</a>'
            f'<a href="terms/">{escape(ui["terms"])}</a></div>\n</section>\n\n'
            f'<footer class="band">\n  <div class="wrap">\n    <span>© 2026 <a href="{root}{home_dir(lang)}">Yevolve</a></span>\n'
            f'    <span><a href="https://www.youtube.com/@YevolveDev">YouTube</a> · <a href="mailto:yevolve.dev@gmail.com">yevolve.dev@gmail.com</a></span>\n  </div>\n</footer>')


def play_button(app, lang):
    return f'<a class="play" href="{APPS[app]["play"]}" rel="noopener">{escape(UI[lang]["play"])}{ARROW}</a>'


SPEAKER = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9H4z" fill="currentColor"/>'
           '<path class="w" d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" '
           'stroke-width="2" stroke-linecap="round"/></svg>')


def promo(app, lang, text):
    """Section with the promo video inside a phone frame; empty if the app has no <app>/img/promo.mp4."""
    if not Path(app, "img", "promo.mp4").exists():
        return ""
    image_root = "img" if lang == ENGLISH else "../img"
    return (f'<section class="band promo" aria-labelledby="promo">\n  <div class="wrap">\n'
            f'    <div class="phone"><video src="{image_root}/promo.mp4" poster="{image_root}/promo.jpg" '
            f'width="540" height="960" muted loop playsinline preload="metadata"></video></div>\n'
            f'    <div class="say"><h2 id="promo">{escape(text["promo_heading"])}</h2>\n'
            f'      <button type="button" class="sound" aria-pressed="false">{SPEAKER}{escape(UI[lang]["sound"])}</button>\n'
            f'      {play_button(app, lang)}</div>\n  </div>\n</section>')


def screenshots(app, lang, text):
    image_root = "img" if lang == ENGLISH else "../img"
    items = []
    for shot in text["screenshots"]:
        items.append(f'      <li><img src="{image_root}/{shot_lang(app, lang)}/{shot["file"]}" width="540" height="960" '
                     f'loading="lazy" decoding="async" alt="{escape(shot["alt"])}"></li>')
    return "\n".join(items)


def tossle_randomizers(text):
    cards = []
    for index, (item, (key, colour, ink)) in enumerate(zip(text["randomizers"], RANDOMIZER_STYLES)):
        cards.append(f'      <li data-k="{key}" style="--i:{index};--c:{colour};--k:{ink}">'
                     f'<b>{escape(item["name"])}</b><span>{escape(item["text"])}</span></li>')
    return "\n".join(cards)


def orizu_sections(text):
    cards = []
    for index, (section, style) in enumerate(zip(text["sections"], FEATURE_STYLES)):
        css_class = f' class="{style}"' if style else ""
        cards.append(f'      <li{css_class} data-reveal style="--i:{index % 4}"><h3>{escape(section["heading"])}</h3>'
                     f'<ul>{list_items(section["items"])}</ul></li>')
    return "\n".join(cards)


def common_fields(app, lang, text):
    root = "../" if lang == ENGLISH else "../../"
    return dict(hreflang=UI[lang]["hreflang"], dir=text_direction(lang), root=root,
                head=head(app, lang, text, root), topbar=top_bar(lang, root),
                legal=legal_and_footer(lang, root), play=play_button(app, lang),
                screenshots=screenshots(app, lang, text), promo=promo(app, lang, text), h1_sub=escape(text["h1_sub"]),
                lead=escape(text["lead"]), intro=escape(text["intro"]),
                screens_heading=escape(text["screens_heading"]))


def tossle_page(lang, text):
    wheel = text["wheel"]
    return read_template("tossle.html").substitute(
        common_fields("tossle", lang, text),
        moe_alt=escape(text["moe_alt"]), randomizers_heading=escape(text["randomizers_heading"]),
        randomizers=tossle_randomizers(text), tagline=escape(text["tagline"]),
        fair_heading=escape(text["fair"]["heading"]), fair_text=escape(text["fair"]["text"]),
        sharing_heading=escape(text["sharing"]["heading"]), sharing_items=list_items(text["sharing"]["items"]),
        private_heading=escape(text["private"]["heading"]), private_items=list_items(text["private"]["items"]),
        moe_line=escape(text["moe_line"]), wheel_label=escape(wheel["label"]), wheel_tap=escape(wheel["tap"]),
        wheel_spinning=escape(wheel["spinning"]), wheel_picked=escape(wheel["picked"]))


def orizu_page(lang, text):
    return read_template("orizu.html").substitute(
        common_fields("orizu", lang, text),
        crane_alt=escape(text["crane_alt"]), promise=escape(text["promise"]),
        features_heading=escape(text["features_heading"]), sections=orizu_sections(text),
        disclaimer=escape(text["disclaimer"]), cta=escape(text["cta"]))


def name_and_text(items, styles, card):
    return "\n".join(card(index, escape(name), escape(text), style)
                     for index, ((name, text), style) in enumerate(zip(items, styles)))


def hush_hare_page(lang, text):
    text = dict(text, screenshots=[{"file": file, "alt": alt} for file, alt in zip(HUSH_HARE_SHOTS, text["shots"])])
    root = "../" if lang == ENGLISH else "../../"
    covers = name_and_text(text["covers"], COVER_STYLES, lambda i, name, line, style:
                           f'      <li style="--c:{style[0]};--k:{style[1]}"><b>{name}</b><span>{line}</span></li>')
    regions = name_and_text(text["regions"], REGION_COLOURS, lambda i, name, line, colour:
                            f'      <li data-reveal style="--i:{i};--c:{colour}"><h3>{name}</h3><p>{line}</p></li>')
    seasons = name_and_text(text["seasons"], SEASON_GRADIENTS, lambda i, name, line, gradient:
                            f'      <li data-s="{i}" data-reveal style="--i:{i};--g:{gradient}"><b>{name}</b><span>{line}</span></li>')
    plain = {key: escape(value) for key, value in text.items() if isinstance(value, str)}
    easy, normal, hard = (escape(level) for level in text["levels"])
    return read_template("hush-hare.html").substitute(
        plain, hreflang=UI[lang]["hreflang"], dir=text_direction(lang), root=root,
        app_root="" if lang == ENGLISH else "../", head=head("hush-hare", lang, text, root),
        topbar=top_bar(lang, root), legal=legal_and_footer(lang, root), play=play_button("hush-hare", lang),
        screenshots=screenshots("hush-hare", lang, text), sound=escape(UI[lang]["sound"]),
        now=plain["now"].replace('"', ""), covers=covers, regions=regions, seasons=seasons,
        level_easy=easy, level_normal=normal, level_hard=hard,
        commute_items=list_items(text["commute_items"]), private_items=list_items(text["private_items"]))


def build_pages():
    builders = {"tossle": tossle_page, "orizu": orizu_page, "hush-hare": hush_hare_page}
    for app, build in builders.items():
        texts = json.loads((DATA / f"{app}.json").read_text(encoding="utf-8"))
        for lang in LANGUAGES:
            target = Path(page_path(app, lang), "index.html")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(build(lang, texts[lang]), encoding="utf-8")


def sitemap_group(paths):
    """Sitemap entries for one page that exists in every language; paths maps language to path."""
    links = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{UI[lang]["hreflang"]}" href="{SITE}/{path}"/>'
                    for lang, path in paths.items())
    links += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}/{paths[ENGLISH]}"/>'
    return [f"  <url>\n    <loc>{SITE}/{path}</loc>{links}\n  </url>" for path in paths.values()]


def build_sitemap():
    entries = sitemap_group({lang: "" if lang == ENGLISH else f"{lang}/" for lang in LANGUAGES})
    for app in APPS:
        entries += sitemap_group({lang: page_path(app, lang) for lang in LANGUAGES})
        for kind in ("privacy", "terms"):
            entries += sitemap_group({lang: f"{page_path(app, lang)}{kind}/" for lang in LANGUAGES})
    Path("sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(entries) + "\n</urlset>\n", encoding="utf-8")


if __name__ == "__main__":
    build_pages()
    build_sitemap()
