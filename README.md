# Wood Pigeon public site

The website for Wood Pigeon (林鸽), a wood pigeon that lives on your Mac desktop: a home page, a privacy policy and support pages, in English and Simplified Chinese. It is plain HTML and CSS with one small script, published by GitHub Pages from the root of `main` at <https://x0x888.github.io/macpet-rebuilt-public/>.

## Addresses that must not move

| Page    | English      | Chinese         |
| ------- | ------------ | --------------- |
| Home    | `/`          | `/zh/`          |
| Privacy | `/privacy/`  | `/zh/privacy/`  |
| Support | `/support/`  | `/zh/support/`  |

The English pages are the App Store's marketing, privacy policy and support URLs, and the app's **Help → Wood Pigeon Support** opens `/support/`. Links can also point at a section or an answer, such as `/support/#away`, so treat ids as addresses too. Both languages use the same ids in the same order, so a link works in either language and switching language keeps your place.

## Preview

Links between pages are relative. The exception is `404.html`, which GitHub Pages serves at any depth, so it uses absolute paths under `/macpet-rebuilt-public/`. To preview the site as it is published, serve the parent folder:

```sh
cd .. && python3 -m http.server 8091 --bind 127.0.0.1
```

Then open <http://127.0.0.1:8091/macpet-rebuilt-public/>. Python's server does not show the 404 page for a missing address; open `/macpet-rebuilt-public/404.html` instead.

## Check

```sh
python3 -B -m unittest discover -s tests
```

The tests use only the standard library and finish in well under a second. They check that:

- every page is well formed;
- every link, image and answer anchor resolves;
- the two languages mirror each other;
- images reserve their space and have alternative text;
- no page loads anything from another site, as the privacy policy promises.

They also check every app label the pages name against the app's own localization. The tests look for it in a sibling `macpet-rebuilt` checkout, or at the path in `MACPET_LOCALIZATION`. If they can't find it, that test is skipped.

## Writing the pages

- Name the app's buttons, menus and settings in `<b>`, exactly as the app shows them in that language, such as `<b>Away protection</b>` or `<b>离开保护</b>`.
- Where the app fills in a name, put a stand-in for it in `<i>`. For example, `<b>Look after <i>your pigeon’s name</i></b>` matches the app's `Look after {0}`.
- When bold text names part of macOS rather than the app, give it `class="mac"`, as in `<b class="mac">About This Mac</b>`.
- Put keys in `<kbd>`.
- Each answer is a `<details>` with an id. `assets/site.js` opens the answer a link points to, and puts the address of an answer you open in the location bar.
- Make every change in both languages.

## Images

- **`assets/pigeon*`**: the app's own 3D bird, rendered with `tools/render_bird.gd` and cut to size with `python3 tools/build_images.py bird`.
- **`assets/screens/`**: the App Store screenshots, converted with `python3 tools/build_images.py screenshots`.
- **`assets/social.png`**: the link-preview card, `tools/social-card.html` captured at 1200 × 630.
- **`assets/app-icon.png`**: the 180-pixel tile from the app icon.

`build_images.py` needs Pillow and `cwebp`.

## Publishing

GitHub Pages publishes the root of `main` without a build step; `.nojekyll` turns off Jekyll. Every push to `main` starts GitHub's Pages build and deployment workflow.
