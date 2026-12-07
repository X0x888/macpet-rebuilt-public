"""Rebuild the site's images from the app's own sources. Needs Pillow and cwebp.

Screenshots, from the App Store screenshot folder (it holds en-GB/ and zh-Hans/):

    python3 tools/build_images.py screenshots PATH/TO/screenshots

The bird, from a transparent render made with tools/render_bird.gd:

    python3 tools/build_images.py bird PATH/TO/bird-2048.png
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ASSETS = Path(__file__).resolve().parent.parent / 'assets'
# The name on the site, the App Store file and the widths the pages ask for.
SCREENS = {
    'meet': ('01-welcome.png', [800]),
    'care': ('03-daily-care.png', [960, 1600]),
    'garden': ('04-garden.png', [800]),
    'play': ('06-play.png', [800]),
}
LANGUAGES = {'en': 'en-GB', 'zh': 'zh-Hans'}


def scaled(image, width):
    return image.resize((width, round(image.height * width / image.width)), Image.Resampling.LANCZOS)


def webp(image, path, *options):
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / 'source.png'
        image.save(source)
        subprocess.run(['cwebp', '-quiet', '-m', '6', '-sharp_yuv', *options, str(source), '-o', str(path)], check=True)


def screenshots(folder):
    for lang, store in LANGUAGES.items():
        for name, (file, widths) in SCREENS.items():
            shot = Image.open(Path(folder) / store / file).convert('RGB')
            for width in widths:
                webp(scaled(shot, width), ASSETS / 'screens' / lang / f'{name}-{width}.webp', '-q', '82')


def bird(render):
    image = Image.open(render).convert('RGBA')
    left, top, right, bottom = image.getbbox()
    margin = round(image.width / 170)  # 12 px around a 2048 px render
    image = image.crop((left - margin, top - margin, right + margin, bottom + margin))
    scaled(image, 512).save(ASSETS / 'pigeon.png', optimize=True)
    for width in (640, 1000):
        webp(scaled(image, width), ASSETS / f'pigeon-{width}.webp', '-q', '88', '-alpha_q', '100')


if __name__ == '__main__':
    tasks = {'screenshots': screenshots, 'bird': bird}
    if len(sys.argv) != 3 or sys.argv[1] not in tasks:
        sys.exit(__doc__)
    tasks[sys.argv[1]](sys.argv[2])
