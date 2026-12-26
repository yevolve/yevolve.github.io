"""Puts the shared site frame on the privacy and terms pages.

The legal pages are built in each app's own repo (eeny, orizu, hush-hare: site/build.py) and copied here.
After copying them, run this script so they get the same frame as the rest of the site:
- a top bar with the way back to the app page and the language switcher (same as on the app pages);
- the same footer (copyright, YouTube, contact email);
- favicons, theme colour and the shared stylesheet /frame.css;
- Hush Hare pages get Hush Hare's own colours (they were built with Orizu's).
The old plain list of language links is replaced by the switcher. Running it again changes nothing.

Run from the site root (standard library only):
    python3 tools/frame.py
"""
import json
import re
from html import escape
from pathlib import Path

from build_landing import APPS, BACK, DATA, ENGLISH, GLOBE, LANGUAGES, UI

HOME = json.loads((DATA / "home.json").read_text(encoding="utf-8"))
NAMES = {"tossle": lambda lang: "Tossle", "orizu": lambda lang: "Orizu",
         "hush-hare": lambda lang: HOME[lang]["hushhare_name"]}
THEMES = {**{app: APPS[app]["theme"] for app in APPS}, "hush-hare": ("#FFF8EA", "#0F1022")}
HUSH_HARE_COLOURS = (
    'body{margin:0;background:#FFF8EA;color:#151629;font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}\n'
    'main{max-width:680px;margin:0 auto;padding:40px 20px 24px}\n'
    'h1{font-size:30px;line-height:1.15;margin:0 0 8px;letter-spacing:-.01em}\n'
    'h2{font-size:19px;margin:32px 0 8px}\n'
    'a{color:#151629;text-decoration-color:#E09A00;text-decoration-thickness:2px;text-underline-offset:3px}\n'
    '.note{background:#FFE9B0;border-radius:12px;padding:12px 16px}\n'
    '@media (prefers-color-scheme:dark){body{background:#0F1022;color:#F5F0E4}a{color:#FFC31F;text-decoration-color:currentColor}'
    '.note{background:#2A2C52}}\n')
START, END = "<!--yv-frame-->", "<!--/yv-frame-->"


def lang_dir(lang):
    return "" if lang == ENGLISH else f"{lang}/"


def app_page(app, lang):
    return f"/{app}/" if app == "hush-hare" else f"/{app}/{lang_dir(lang)}"


def block(html):
    return f"{START}{html}{END}"


def head_part(app):
    light, dark = THEMES[app]
    return block(
        '\n<link rel="icon" href="/favicon.svg" type="image/svg+xml">'
        '\n<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">'
        '\n<link rel="apple-touch-icon" href="/apple-touch-icon.png">'
        f'\n<meta name="theme-color" content="{light}" media="(prefers-color-scheme: light)">'
        f'\n<meta name="theme-color" content="{dark}" media="(prefers-color-scheme: dark)">'
        '\n<link rel="stylesheet" href="/frame.css">'
        '\n<script src="/motion.js" defer></script>\n')


def top_part(app, lang, kind):
    links = []
    for other in LANGUAGES:
        current = ' aria-current="page"' if other == lang else ""
        rtl = ' dir="rtl"' if other == "ar" else ""
        links.append(f'<li><a href="/{app}/{lang_dir(other)}{kind}/" hreflang="{UI[other]["hreflang"]}" '
                     f'lang="{UI[other]["hreflang"]}"{rtl}{current}>{escape(UI[other]["name"])}</a></li>')
    return block(
        f'\n<div class="yv-top"><a class="yv-back" href="{app_page(app, lang)}">{BACK}{escape(NAMES[app](lang))}</a>'
        f'<details class="langsw"><summary>{GLOBE}<span class="sr">{escape(UI[lang]["langs_label"])}: </span>'
        f'{escape(UI[lang]["name"])}</summary><ul>{"".join(links)}</ul></details></div>\n')


def foot_part(lang):
    return block(
        f'\n<footer class="yv-foot"><span>© 2026 <a href="/{lang_dir(lang)}">Yevolve</a></span>'
        '<span><a href="https://www.youtube.com/@YevolveDev">YouTube</a> · '
        '<a href="mailto:yevolve.dev@gmail.com">yevolve.dev@gmail.com</a></span></footer>\n')


def frame(path, app, lang, kind):
    html = path.read_text(encoding="utf-8")
    html = re.sub(re.escape(START) + ".*?" + re.escape(END), "", html, flags=re.S)
    html = re.sub(r"\n?<nav>.*?</nav>", "", html, flags=re.S)
    if app == "hush-hare":
        html = re.sub(r"<style>.*?</style>", lambda m: f"<style>\n{HUSH_HARE_COLOURS}</style>", html, count=1,
                      flags=re.S)
    html = html.replace("</head>", head_part(app) + "</head>", 1)
    html = html.replace("<body>", "<body>" + top_part(app, lang, kind), 1)
    html = html.replace("</body>", foot_part(lang) + "</body>", 1)
    path.write_text(html, encoding="utf-8")


def main():
    for app in ("tossle", "orizu", "hush-hare"):
        for lang in LANGUAGES:
            for kind in ("privacy", "terms"):
                path = Path(app, lang_dir(lang), kind, "index.html")
                if path.exists():
                    frame(path, app, lang, kind)
                else:
                    print("missing", path)


if __name__ == "__main__":
    main()
