"""Makes the web images for the app pages from the apps' store graphics.

What it writes:
- <app>/img/<lang>/NN-name.webp: phone screenshots, 540x960 WebP, one set per language;
- <app>/img/og-<lang>.jpg: 1200x630 share images cut from the Play feature graphic;
- img/og-home.jpg: 1200x630 share image for the home page, cut from the Play developer header.

Run from the site root when the store graphics change (needs Pillow):
    python3 tools/make_images.py ~/Git/eeny ~/Git/orizu ~/Git/hush-hare
The paths are the Tossle, Orizu and Hush Hare repositories. Hush Hare gets only share images:
its page uses one set of screenshots (hush-hare/img/en/) for every language.
"""
import sys
from pathlib import Path

from PIL import Image

# Site language folder -> folder or suffix used in the store graphics.
LANGUAGES = {
    "en": "en", "es": "es", "zh": "zh-CN", "hi": "hi", "ar": "ar",
    "pt-br": "pt-BR", "ru": "ru", "ja": "ja", "de": "de", "fr": "fr",
}
SHOT_SIZE = (540, 960)
OG_SIZE = (1200, 630)


def cover(image, size):
    """Scales the image to fill the size and cuts the overflow evenly from both sides."""
    image = image.convert("RGB")
    scale = max(size[0] / image.width, size[1] / image.height)
    resized = image.resize((round(image.width * scale), round(image.height * scale)), Image.LANCZOS)
    left = (resized.width - size[0]) // 2
    top = (resized.height - size[1]) // 2
    return resized.crop((left, top, left + size[0], top + size[1]))


def make_screenshots(store, app):
    for site_lang, store_lang in LANGUAGES.items():
        target = Path(app, "img", site_lang)
        target.mkdir(parents=True, exist_ok=True)
        for shot in sorted(Path(store, "screenshots", store_lang).glob("*.jpg")):
            picture = cover(Image.open(shot), SHOT_SIZE)
            picture.save(target / (shot.stem + ".webp"), "WEBP", quality=78, method=6)


def make_share_images(store, app, pattern):
    for site_lang, store_lang in LANGUAGES.items():
        source = Path(store, "graphics", pattern.format(store_lang))
        cover(Image.open(source), OG_SIZE).save(Path(app, "img", f"og-{site_lang}.jpg"), quality=86)


def main():
    tossle_repo, orizu_repo, hush_hare_repo = (Path(p).expanduser() for p in sys.argv[1:4])
    make_screenshots(tossle_repo / "store", "tossle")
    make_screenshots(orizu_repo / "store", "orizu")
    make_share_images(tossle_repo / "store", "tossle", "feature-{}.jpg")
    make_share_images(orizu_repo / "store", "orizu", "feature-graphic-{}.png")
    make_share_images(hush_hare_repo / "store", "hush-hare", "feature-graphic-{}.png")
    Path("img").mkdir(exist_ok=True)
    header = Image.open(tossle_repo / "store/developer-page/play/header-4096x2304.png")
    cover(header, OG_SIZE).save("img/og-home.jpg", quality=86)


if __name__ == "__main__":
    main()
