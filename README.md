# Conscientia

An international network of ancestral knowledge, for connection, sharing and spiritual evolution.

A static website (no build step). The home page, `index.html`, has:

- **About**: the three pillars of the network (connection, sharing, spiritual evolution)
- **Knowledge library**: teachings with their community of origin, filterable by theme and searchable
- **Circles**: a moon-rhythm calendar of gatherings
- **Ethics**: agreements for caring for ancestral knowledge (consent, attribution, reciprocity, not for sale, elders lead)
- **Share a teaching** and **Join** forms

**Ancestral medicines** (*Medicinas Ancestrales*) have their own pages, reached from the
nav bar menu: `medicinas-ancestrales.html` (overview) and `ninos-santos.html`,
`ayahuasca.html`, `rape.html` and `kambo.html`. Each page covers where the medicine comes
from, how it is honoured, what it means, care and safety, and respect for its peoples.
All pages share a top bar with the ES/EN switch, `assets/site.css`, `assets/nav.js` (menu) and `assets/i18n.js` (ES/EN switch).
**Resources** (`recursos.html`) lists recommended books, music, films and handouts. To add an
entry or a new category (podcasts, for example), add it to `RES_CATS` in the build script.

**Student portal** (`portal.html`, linked in the top bar and footer) is protected by one
shared password. Because the repository and GitHub Pages are public, its content is never
committed in plain text: `tools/portal.py build` encrypts `portal-content/` (ignored by git)
into `assets/portal/` with AES-256-GCM and a PBKDF2 key from the password, and the browser
decrypts it. To edit the portal, run `PORTAL_PASSWORD=... python3 tools/portal.py extract`,
change `portal-content/`, then run `build`. To change the password, extract with the old one
and build with the new one. Handouts go in `portal-content/files/` as `<name>-en.pdf` and
`<name>-es.pdf`. Keep the password safe: if it is lost, the content cannot be recovered.

**Accessibility** (`accesibilidad.html`, linked in the footer) is the accessibility statement.
The site aims at WCAG 2.2 AA (the standard used for the ADA): skip link, landmarks, keyboard
menus, visible focus, AA contrast in light and dark mode, 44px touch targets on phones,
reflow down to 320px and reduced motion. Re-check pages with axe-core after changes.

These pages are written by `tools/build-pages.py`, which holds their text and copies
the header and footer from `index.html`: edit the script and run it from the repository root
(`python3 tools/build-pages.py`) rather than editing the pages by hand. Their text is
an example introduction and should be reviewed with keepers of each tradition.

`404.html` is the page-not-found page: GitHub Pages shows it automatically for any
missing address, and its links work whether the site is served at the domain root or
under `/conscientia/`.

Open `index.html` in a browser, or serve the folder with GitHub Pages.

The library entries and circle dates are examples. The forms have no server yet:
offerings are saved in the visitor's browser only, and join requests are not sent anywhere.

## Hero video

The home page hero plays `assets/video/forest.mp4` (a Pexels video, free to use under the
Pexels license), muted and looping, with a pause button; `assets/video/forest.jpg` is shown
while it loads. It is compressed to 1280×720 at 24 fps, about 4 MB. If the video is missing
or fails to load, the drawn illustration shows instead. To swap it, replace both files
(keep the video small, for example
`ffmpeg -i in.mp4 -an -vf scale=1280:-2,fps=24 -c:v libx264 -crf 33 -movflags +faststart forest.mp4`)
and update its description (`sceneVid`) in `index.html`.

## Brand

The `brand/` folder holds the Conscientia logo package: SVG masters, PNG versions,
favicons and the brand guide (`brand/README_brand_guide.txt`).

The site uses an earthy sage palette: stone `#D9D5CB` background, off-white `#FAF8F3`
for cards, sage gray `#AAA99A` and sage `#777B68` for accents and
illustrations, and deep olive `#393D35` for text, buttons and the logo. Small secondary text
uses the darker `#4F5347`/`#55594C` so it meets WCAG AA contrast. The site always shows this light
theme, even when a device is set to dark mode (the `light-dark()` values for dark are kept
for later). After changing `assets/site.css`, bump the `?v=` number on its link in
`index.html` and run `tools/build-pages.py`, so browsers load the new file. The site favicons are redrawn from the symbol in these colours; the PNGs in
`brand/` keep the original midnight and platinum colours.

## Search engines

Every page carries `<meta name="robots" content="noindex, nofollow">`, so search engines that respect it will not list the site or follow its links. The generators (`tools/build-pages.py`, `tools/build-hero-options.py`) add it to the pages they write; `index.html` and `404.html` have it by hand. Remove those tags when the site should become public.

There is deliberately no `robots.txt` blocking crawlers: a crawler that is blocked never reads the `noindex` tag, and Google can then still list the bare address. (On a GitHub Pages project site a `robots.txt` in this folder would not be read anyway; only the one at the domain root counts.)

## Site search

The **Search** button in the top bar (or the `/` key) opens a search box that looks through every public page in the current language, ignoring accents and capitals. It reads `assets/search.json`. After changing any page text, rebuild that index:

```
node tools/build-search.js
```

It needs Node and Playwright, because it opens each page in a headless browser in English and Spanish. The portal's private content is encrypted and is never indexed.

## La Dieta del Perdón page

`dieta-del-perdon.html` is the public reading version of the handout, generated by `tools/build-pages.py` from `content/dieta-del-perdon.txt`. The text file is the exact wording and must not be edited for style; the generator only adds layout (headings, day cards, the affirmation quotes). The English version comes from `content/dieta-del-perdon.en.txt`, which has one line for each line of the Spanish file (same order, same blank lines), and the language switch moves between the two. The writing template and the full PDF are only in La Maloka, the password-protected student space.

## Motion

`assets/motion.js` and the "motion" block at the end of `assets/site.css`: pages dissolve into each other (cross-document view transitions, in browsers that support them), the home hero opens like a film, and sections drift into focus as they scroll into view. A line in each page's `<head>` turns this on only when the device does not ask for reduced motion; with reduced motion, everything appears at once.

## Building

Run `tools/build.sh` after any change. It regenerates the pages and the writing template (a password-protected PDF: `tools/build-template.js` writes it to `portal-content/files/plantilla-es.pdf`, then `tools/portal.py build` encrypts it into La Maloka), rebuilds the search index, removes `.html` from every internal link (`tools/clean-urls.js`; GitHub Pages serves `recursos` as `recursos.html`) and then strips every comment from the HTML, CSS and JavaScript the browser loads (`tools/strip-comments.js`, which needs Node with `terser` available, e.g. `npm i -g terser`). The site's own code is kept comment-free.

Titles are shown in Title Case with a two-colour accent by `assets/titles.js`.
